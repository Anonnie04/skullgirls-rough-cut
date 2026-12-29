#include "foit_script.hpp"

#include <algorithm>
#include <cmath>
#include <cstring>
#include <limits>

namespace skullgirls {
namespace {

std::optional<float> literal(std::uint32_t bits)
{
    float value;
    static_assert(sizeof(value) == sizeof(bits));
    std::memcpy(&value, &bits, sizeof(value));
    return std::isfinite(value) ? std::optional<float>{value} : std::nullopt;
}

std::optional<std::int32_t> script_integer(float value)
{
    // Use double for the range check because INT32_MAX rounds up as a float.
    const auto truncated = std::trunc(static_cast<double>(value));
    if (truncated >= std::numeric_limits<std::int32_t>::min() &&
        truncated <= std::numeric_limits<std::int32_t>::max()) {
        return static_cast<std::int32_t>(truncated);
    }
    return std::nullopt;
}

// FUN_005d4a60 extracts a decimal digit, with position zero at the units.
// The dispatchers select positions 0..9 and truncate both numeric operands.
std::optional<float> digit_operation(std::uint8_t opcode, float left, float right)
{
    if (opcode < 0x37 || opcode > 0x72) return std::nullopt;
    const auto number = script_integer(left);
    if (!number) return std::nullopt;
    const unsigned position = opcode <= 0x40 ? opcode - 0x37 : (opcode - 0x41) % 10;
    std::int32_t divisor = 1;
    for (unsigned i = 0; i < position; ++i) divisor *= 10;
    const auto digit = *number < divisor ? 0 : (*number / divisor) % 10;
    if (opcode <= 0x40) return float(digit);
    const auto expected = script_integer(right);
    if (!expected) return std::nullopt;
    switch ((opcode - 0x41) / 10) {
    case 0: return float(digit == *expected);
    case 1: return float(digit < *expected);
    case 2: return float(digit > *expected);
    case 3: return float(digit <= *expected);
    case 4: return float(digit >= *expected);
    }
    return std::nullopt;
}

std::optional<std::size_t> bit_index(FoitOperand operand)
{
    const auto value = literal(operand.value);
    if (value && *value >= 0 && *value < 128 && std::trunc(*value) == *value)
        return static_cast<std::size_t>(*value);
    return std::nullopt;
}

std::optional<float> read_operand(FoitOperand operand, const FoitScriptState& state)
{
    switch (operand.flags) {
    case 0: case 0x24:
        return literal(operand.value);
    case 1:
        if (operand.value < state.variables.size()) return state.variables[operand.value];
        break;
    // FUN_0048bec0 selects +0x2d8 before FUN_0048bf30 reads the flag.
    case 0x30: case 0x32:
        if (const auto i=bit_index(operand); state.opponent_bits && i && *i<96)
            return (*state.opponent_bits)[*i];
        break;
    case 0x11:
        if(state.opponent_variables && operand.value<state.opponent_variables->size())
            return (*state.opponent_variables)[operand.value];
        break;
    case 0x81:
        if(state.last_contact && operand.value<state.last_contact->variables.size())
            return state.last_contact->variables[operand.value];
        break;
    case 0xa0: case 0xa2:
        if(state.last_contact) {
            if(const auto index=bit_index(operand))return state.last_contact->bits[*index]?
                std::optional<float>{float(*state.last_contact->bits[*index])}:std::nullopt;
        }
        break;
    case 0x19:
        if (operand.value < state.team_variables.size()) return state.team_variables[operand.value];
        break;
    case 0x22:
    case 0x20:
        if (const auto index = bit_index(operand); index && state.bits[*index])
            return *state.bits[*index] ? 1.0f : 0.0f;
        break;
    }
    return std::nullopt;
}

// A tag is a 32-bit identifier. Effect bindings can also deliver an
// entity slot as an immediate word, including a NaN bit pattern.
std::optional<std::uint32_t> operand_word(FoitOperand operand, const FoitScriptState& state)
{
    if (operand.flags == 0 || operand.flags == 0x24) return operand.value;
    const auto value = read_operand(operand, state);
    if (!value) return std::nullopt;
    std::uint32_t word;
    std::memcpy(&word, &*value, sizeof(word));
    return word;
}

std::optional<unsigned> category_index(FoitOperand operand, const FoitScriptState& state)
{
    if (operand.flags != 1) return std::nullopt;
    if (operand.value == 0x27 && state.category_move) return state.category_move;
    const auto value = read_operand(operand,state);
    const auto index = value ? script_integer(*value) : std::nullopt;
    if (!index || *index < 0) return std::nullopt;
    return unsigned(*index);
}

// FUN_0048ce00 compares operands A and C. Operand B belongs to arithmetic.
std::optional<bool> compare(const FoitExpression& expression, const FoitScriptState& state)
{
    if (!expression.comparison) return std::nullopt;
    if(expression.opcode==0x2a && expression.left.flags==1)return state.native_hit_pending;
    // FUN_00491b40 tests the current move's category list, not a numeric hash.
    const auto* category_state=expression.left.flags==1?&state:
        expression.left.flags==0x81?state.last_contact.get():nullptr;
    if((expression.opcode==0x20 || expression.opcode==0x21) && category_state) {
        const auto found=foit_category_matches(*category_state,expression.left,expression.destination,state);
        if(found)return expression.opcode==0x20?*found:!*found;
    }
    if (expression.opcode == 0x32 && expression.left.flags == 1) {
        return foit_palette_matches(state, expression.destination, state);
    }
    if (expression.opcode == 0x36) {
        if (expression.left.flags==1 || expression.left.flags==9) return foit_voice_matches(state,expression.destination,state);
        if (expression.left.flags==0x81 && state.last_contact)
            return foit_voice_matches(*state.last_contact,expression.destination,state);
        if (expression.left.flags==0x11) {
            FoitScriptState other;other.voice_choice=state.opponent_voice_choice;
            return foit_voice_matches(other,expression.destination,state);
        }
        return std::nullopt;
    }
    if (expression.opcode == 0x16 || expression.opcode == 0x17) {
        const auto left = operand_word(expression.left, state);
        const auto right = operand_word(expression.destination, state);
        if (!left || !right) return std::nullopt;
        return expression.opcode == 0x16 ? *left == *right : *left != *right;
    }
    const auto left = read_operand(expression.left, state);
    const auto right = read_operand(expression.destination, state);
    if (!left || !right) return std::nullopt;
    if (expression.opcode >= 0x41 && expression.opcode <= 0x72) {
        const auto result = digit_operation(expression.opcode, *left, *right);
        return result ? std::optional<bool>{*result != 0} : std::nullopt;
    }
    switch (expression.opcode) {
    case 0x10: return *left < *right;
    case 0x11: return *left > *right;
    case 0x12: return *left == *right;
    case 0x13: return *left >= *right;
    case 0x14: return *left <= *right;
    case 0x15: return *left != *right;
    case 0x18: return true;
    default: return std::nullopt;
    }
}

bool button_matches(unsigned expected, unsigned actual)
{
    if (expected == actual || expected == 10 || actual == 10) return true;
    if (expected == 2) return actual <= 1;
    if (actual == 2) return expected <= 1;
    switch (expected) {
    case 5: return actual != 0;
    case 6: return actual != 1;
    case 7: return actual >= 3;
    case 8: return actual != 3;
    case 9: return actual != 4;
    default: return false;
    }
}

std::optional<bool> matches_step(const FoitInputStep& step, const FoitInputSample& input,
                                 bool facing_right, const FoitScriptState& state)
{
    constexpr unsigned mirrored[] = {4,3,2,1,0,7,6,5,8,9,10};
    if (input.direction >= std::size(mirrored) || input.direction == 10 || step.directions[0] == 10)
        return false;
    const auto direction = facing_right ? input.direction : mirrored[input.direction];
    if (step.directions[0] != 9 && direction != 9) {
        const auto matches = std::find(step.directions.begin(), step.directions.end(), direction) != step.directions.end();
        if (matches == step.invert_direction) return false;
    }
    for (std::size_t i = 0; i < step.buttons.size(); ++i)
        if (!button_matches(step.buttons[i], input.buttons[i])) return false;
    for (const auto& test : step.tests) {
        const auto result = compare(test, state);
        if (!result || !*result) return result;
    }
    return true;
}

bool matches_command(const FoitCondition& condition, const FoitInputHistory& history, unsigned start,
                     bool facing_right, const FoitScriptState& state)
{
    const auto matches = [&](const FoitInputStep& step, unsigned age) {
        return matches_step(step, history[age], facing_right, state).value_or(false);
    };
    const auto rejected = [&](unsigned age) {
        return condition.reject && matches_step(*condition.reject, history[age], facing_right, state).value_or(true);
    };
    const auto& steps = condition.steps;
    if (!matches(steps.front(), start)) return false;
    if (condition.window != 1 && rejected(start)) return false;
    if (steps.size() == 1) return true;

    // FUN_0046dd60 walks from the trigger toward older samples. Holding a
    // previous step across multiple samples leaves the next step eligible.
    const auto end = std::min<unsigned>(start + condition.window, static_cast<unsigned>(history.size()));
    std::size_t step = 1;
    bool matched_older_step = false;
    for (unsigned age = start + 1; age < end; ++age) {
        if (rejected(age)) return false;
        const auto& wanted = steps[step];
        // FUN_0046dd60 compares the additional held samples with the
        // remaining window inclusively. The last one may sit exactly
        // on the boundary. History is a ring in the original matcher.
        bool match = wanted.hold <= start + condition.window - age && matches(wanted, age);
        for (unsigned held = 1; match && held <= wanted.hold; ++held)
            match = matches(wanted, (age + held) % history.size());
        if (match) {
            if (++step == steps.size()) return true;
            matched_older_step = true;
        } else if (matches(steps[step - 1], age)) {
            if (!matched_older_step) return false;
        } else {
            matched_older_step = false;
        }
    }
    return false;
}

}

FoitInputSample foit_input_sample(unsigned direction, unsigned pressed, unsigned held, unsigned released)
{
    FoitInputSample sample;
    sample.direction = static_cast<std::uint8_t>(direction);
    for (unsigned i = 0; i < 6; ++i) {
        const unsigned bit = 1u << i;
        sample.buttons[i] = pressed & bit ? 0 : held & bit ? 3 : released & bit ? 1 : 4;
    }
    // FUN_0046c440/0046c5b0 synthesize the Any/Two/Three Punch and Kick states.
    for (unsigned group = 0; group < 2; ++group) {
        const auto first = sample.buttons.begin() + group * 3;
        const auto fresh = std::count(first, first + 3, 0);
        const auto down = std::count(first, first + 3, 3);
        const auto up = std::count(first, first + 3, 1);
        for (unsigned required = 1; required <= 3; ++required) {
            sample.buttons[6 + (required - 1) * 2 + (1 - group)] =
                fresh >= required ? 0 : up >= required ? 1 : down >= required ? 3 : 4;
        }
    }
    // FUN_0046c440 also feeds slot 0x0f to FUN_0046c5b0: LP and LK,
    // plus at least one other button in either group, all in the same state.
    // A fresh third button must not turn held LP+LK into a fresh chord edge.
    const auto chord = [&](std::uint8_t value) {
        return sample.buttons[0] == value && sample.buttons[3] == value &&
            (sample.buttons[1] == value || sample.buttons[2] == value ||
             sample.buttons[4] == value || sample.buttons[5] == value);
    };
    sample.buttons[12] = chord(0) ? 0 : chord(1) ? 1 : chord(3) ? 3 : 4;
    return sample;
}

// Find the newest buffered sample that satisfies the command. Age zero is the newest sample.
std::optional<unsigned> match_foit_condition(const FoitCondition& condition, const FoitInputHistory& history,
                                             bool facing_right, const FoitScriptState& state,
                                             unsigned oldest_trigger)
{
    if (condition.steps.empty()) return std::nullopt;
    // FUN_004985c0 clamps slot 8d to 0..10 and passes it as the first
    // history age to FUN_0046dc00. Valentine Type C authors this delay.
    const auto delay=unsigned(std::clamp(script_integer(state.variables[0x8d].value_or(0)).value_or(0),0,10));
    const auto last = std::min({unsigned(condition.buffer), oldest_trigger, unsigned(history.size() - 1)-delay});
    for (unsigned age = 0; age <= last; ++age)
        if (matches_command(condition, history, age+delay, facing_right, state)) return age;
    return std::nullopt;
}

bool test_foit_expressions(const std::vector<FoitExpression>& expressions, const FoitScriptState& state)
{
    for (const auto& expression : expressions) {
        const auto result = compare(expression, state);
        if (!result || !*result) return false;
    }
    return true;
}

void advance_foit_record_timers(FoitScriptState& state)
{
    // 0049B931..0049BA07: signed integer countdown after record scripts.
    // Slot 80 writes a truncated zero; the other four preserve fractions
    // whose integer conversion is zero.
    for(const auto slot:{0x80,0x81,0x82,0x89,0x8a}) {
        auto& value=state.variables[slot];
        if(!value || (slot==0x80 && *value==0.f))continue;
        const auto timer=script_integer(*value).value_or(std::numeric_limits<std::int32_t>::min());
        if(timer || slot==0x80)*value=float(timer>0?timer-1:timer<0?timer+1:0);
    }
}

std::optional<bool> foit_category_matches(const FoitScriptState& actor, FoitOperand move,
                                         FoitOperand category, const FoitScriptState& variables)
{
    const auto hash=operand_word(category,variables);
    if(!hash)return std::nullopt;
    if(!actor.runtime_entity)return false; // 00491b40, before 0069dc70
    move.flags=1;
    const auto index=category_index(move,actor);
    auto tags=index?actor.categories(*index):std::nullopt;
    if(!tags && move.value==0x27)tags=actor.move_categories;
    if(!tags)return std::nullopt;
    return std::find(tags->begin(),tags->end(),*hash)!=tags->end();
}

float foit_horizontal_drag(float velocity,float friction)
{
    if(velocity>friction)return velocity-friction;
    if(velocity < -friction)return velocity+friction;
    return 0.0f;
}

float foit_assist_availability(std::optional<std::uint8_t> move_type,
                              const FoitScriptState& point, bool team_locked)
{
    if(move_type) {
        const auto flags=script_integer(point.variables[0x8f].value_or(0.f)).value_or(INT32_MIN);
        if(flags & 0x800)return -1.f;
        if(*move_type==0)return 0.f;
        if(*move_type==1)return -1.f;
        if(*move_type==3 && !(point.variables[0x7e].value_or(0.f)>0.f))return 0.f;
    }
    return team_locked?0.f:1.f;
}

float foit_named_point(const FoitScriptState& state, std::uint32_t name, bool y, bool transformed)
{
    const auto point = std::find_if(state.points.begin(), state.points.end(),
        [&](const auto& item) { return item.name == name; });
    if (point == state.points.end()) return 0.0f;
    if (!transformed) return float(point->position[y]);
    // FUN_004971f0: apply the sprite origin and scale, truncate to an integer,
    // then mirror X unless facing is exactly +1; Y changes coordinate systems.
    const auto offset = std::int64_t(point->position[y]) + state.point_offset[y];
    const auto scaled = script_integer(float(offset) * state.variables[y ? 0xa5 : 0xa4].value_or(1.0f));
    if (!scaled) return 0.0f;
    const float value = float(*scaled);
    return y || state.variables[0x38].value_or(1.0f) != 1.0f ? -value : value;
}

std::optional<bool> foit_palette_matches(const FoitScriptState& state, FoitOperand number,
                                         const FoitScriptState& variables)
{
    // FUN_00491b80 returns palette index + 1 for characters, zero otherwise.
    if (!state.palette) return std::nullopt;
    const auto value = read_operand(number, variables);
    const auto requested = value ? script_integer(*value) : std::nullopt;
    if (!requested) return std::nullopt;
    return state.palette->number == *requested;
}

std::optional<bool> foit_voice_matches(const FoitScriptState& state,FoitOperand number,
                                      const FoitScriptState& variables)
{
    if(!state.voice_choice)return std::nullopt;
    const auto value=read_operand(number,variables);
    const auto requested=value?script_integer(*value):std::nullopt;
    if(!requested)return std::nullopt;
    return *state.voice_choice==*requested;
}

std::optional<bool> foit_team_category(const FoitScriptState& state,FoitOperand category,
                                      const FoitScriptState& variables)
{
    // 0048c260:2f resolves the selected entity's team, then scans all three
    // order entries. A missing actor contributes no categories.
    const auto side=state.variables[0x19]?script_integer(*state.variables[0x19]):std::nullopt;
    const auto tag=operand_word(category,variables);
    if(!side || !tag)return std::nullopt;
    if(*side!=1 && *side!=2)return false;
    const auto& team=state.team_categories[*side-1];
    if(!team)return std::nullopt;
    for(unsigned i=0;i<team->size();++i) {
        const auto current=state.team_member==i && state.category_move ? state.categories(*state.category_move) : std::nullopt;
        const auto& tags=current?*current:(*team)[i];
        if(std::find(tags.begin(),tags.end(),*tag)!=tags.end())return true;
    }
    return false;
}

static void assign_with_bits(const FoitExpression& expression, FoitScriptState& state,
    decltype(FoitScriptState::bits)& bits)
{
    if (expression.comparison) return;
    std::optional<float> pending_result;
    if ((expression.opcode==0x76 || expression.opcode==0x77) && expression.left.flags==1) {
        // 0048c260 -> 0069dd30: adding an existing dynamic tag returns 0.
        // Removal searches only the actor's dynamic vector, leaving authored
        // tags untouched. The callback runs even if its result is unwritable.
        const auto index=category_index(expression.left,state);
        const auto tag=operand_word(expression.right,state);
        if (!index || !tag || !state.category_definitions || *index>=state.category_definitions->size()) return;
        auto entry=state.added_categories.find(*index);
        bool changed=false;
        if (expression.opcode==0x76) {
            if (entry==state.added_categories.end())
                entry=state.added_categories.emplace(*index,std::vector<std::uint32_t>{}).first;
            auto& tags=entry->second;
            if (std::find(tags.begin(),tags.end(),*tag)==tags.end()) { tags.push_back(*tag);changed=true; }
        } else if (entry!=state.added_categories.end()) {
            auto& tags=entry->second;
            const auto found=std::find(tags.begin(),tags.end(),*tag);
            if (found!=tags.end()) { tags.erase(found);changed=true; }
            if (tags.empty()) state.added_categories.erase(entry);
        }
        pending_result=float(changed);
    }
    if((expression.opcode==0x2a || expression.opcode==0x2b) && expression.left.flags==1 && state.native_hit_pending) {
        pending_result=float(*state.native_hit_pending);
        if(expression.opcode==0x2b)state.native_hit_pending=false;
    }
    const auto destination = expression.destination;
    // Only emulate writable state that the caller explicitly enabled.
    std::optional<float>* variable = nullptr;
    std::optional<bool>* bit = nullptr;
    if (destination.flags == 1 && destination.value < state.variables.size() && state.variables[destination.value])
        variable = &state.variables[destination.value];
    else if (destination.flags == 0x19 && destination.value < state.team_variables.size() && state.team_variables[destination.value])
        variable = &state.team_variables[destination.value];
    else if (destination.flags == 0x20) {
        if (const auto index = bit_index(destination); index && bits[*index]) bit = &bits[*index];
    }
    // FUN_0048c150 fills one of three 32-bit words for flag 0x22.
    const auto word = destination.flags==0x22 ? bit_index(destination) : std::nullopt;
    if (!variable && !bit && (!word || *word>=96)) return;
    const auto store = [&](float value) {
        if (variable) { *variable=value; return; }
        const auto integer=script_integer(value);
        if (!integer) return;
        if (bit) *bit=*integer!=0;
        else {
            const auto start=(*word/32)*32;
            for(auto i=start;i<start+32;++i)
                if(bits[i]) bits[i]=*integer!=0;
        }
    };
    // Store the complete identifier before numeric literal validation.
    // Dahlia's barrel kick sends 0x7fdbbbfa through slot ad.
    if (variable && expression.opcode == 1 && expression.left.flags == 0x24) {
        std::memcpy(&variable->value(), &expression.left.value, sizeof(float));
        return;
    }
    if(pending_result) {
        store(*pending_result);
        return;
    }

    if (expression.opcode == 0x32 && expression.left.flags == 1) {
        const auto result = foit_palette_matches(state, expression.right, state);
        if (result) {
            store(float(*result));
        }
        return;
    }

    if ((expression.opcode==0x2f || expression.opcode==0x36) && expression.left.flags==1) {
        const auto result=expression.opcode==0x2f ? foit_team_category(state,expression.right,state) :
            foit_voice_matches(state,expression.right,state);
        if(result)store(float(*result));
        return;
    }

    // Native named-point queries resolve the entity and hash, not arithmetic operands.
    if ((expression.opcode == 0x28 || expression.opcode == 0x29 ||
         expression.opcode == 0x2c || expression.opcode == 0x2d) &&
        expression.left.flags == 1 && expression.right.flags == 0x24) {
        const float result = foit_named_point(state, expression.right.value,
            expression.opcode == 0x29 || expression.opcode == 0x2d,
            expression.opcode == 0x28 || expression.opcode == 0x29);
        store(result);
        return;
    }
    const auto* category_state=expression.left.flags==1?&state:
        expression.left.flags==0x81?state.last_contact.get():nullptr;
    if(expression.opcode==0x26 || expression.opcode==0x27) {
        // FUN_00491b40 takes the category word by value. Motor Brigade
        // reads the hash from the same slot that receives the boolean.
        FoitScriptState opponent;
        if(expression.left.flags==0x11) {
            opponent.runtime_entity=state.opponent_runtime_entity;
            opponent.move_categories=state.opponent_categories;
            category_state=&opponent;
        }
        if(!category_state)return;
        const auto found=foit_category_matches(*category_state,expression.left,expression.right,state);
        if(found)store(float(expression.opcode==0x26?*found:!*found));
        return;
    }
    const auto left = read_operand(expression.left, state);
    const auto right = read_operand(expression.right, state);
    if (!left || !right) return;
    float result;
    switch (expression.opcode) {
    case 1: result = *left; break;
    case 2: result = *left + *right; break;
    case 3: result = *left - *right; break;
    case 4: result = *left * *right; break;
    case 5: if (*right == 0) return; result = *left / *right; break;
    case 6: result = std::abs(*left); break;
    case 7: result = std::trunc(*left); break;
    // FUN_0048c260's trigonometric operands are degrees.
    case 9: result = float(std::sin(double(*left) * 0.017453292519943295)); break;
    case 10: result = float(std::cos(double(*left) * 0.017453292519943295)); break;
    case 0x0b: result = std::max(*left, *right); break;
    case 0x0c: result = std::min(*left, *right); break;
    // At 0048c502 B is loaded before A for the x87 atan2 helper:
    // fpatan computes atan2(B, A). The zero vector explicitly returns zero.
    case 0x0d:
        result = (*left == 0 && *right == 0) ? 0.0f :
            (float(std::atan2(double(*right), double(*left))) * 180.0f) / 3.1415927f;
        break;
    case 0x0e: if (*right == 0) return; result = *left; break;
    case 0x0f: if (*right != 0) return; result = *left; break;
    case 0x1b: {
        // FUN_004a18a0 returns R/G/B (0/1/2), not alpha. The dispatcher
        // queries the current entity; A is a color index, not an entity slot.
        if (!state.palette) return;
        result = 0.0f;
        if (state.palette->number != 0) {
            const auto index = script_integer(*left);
            const auto channel = script_integer(*right);
            if (!index || !channel) return;
            const auto& colors = state.palette->colors;
            if (*index >= 0 && std::size_t(*index) < colors.size() / 4 && *channel >= 0 && *channel < 3)
                result = float(colors[std::size_t(*index) * 4 + 2 - *channel]);
        }
        break;
    }
    case 0x1c: case 0x1d: case 0x1e: {
        const auto a = script_integer(*left);
        const auto b = script_integer(*right);
        if (!a || !b) return;
        if (expression.opcode == 0x1c) {
            result = static_cast<float>(*a | *b);
        } else if (expression.opcode == 0x1d) {
            result = static_cast<float>(*a & *b);
        } else {
            if (*b == 0) return;
            // Widen the division so INT32_MIN % -1 is defined.
            result = static_cast<float>(static_cast<std::int64_t>(*a) % *b);
        }
        break;
    }
    // FUN_0048c260 dispatches 0x1f to FUN_0048bbf0 (square root).
    // Squigly's homing sphere uses it to normalize its direction and speed.
    case 0x1f: if (*left < 0) return; result = std::sqrt(*left); break;
    case 0x22: result = float(std::pow(double(*left),double(*right))); if(!std::isfinite(result))return; break;
    // FUN_0048c260 reads C before overwriting it: lerp(A, B, C).
    // Dahlia evaluates this three times for a quadratic bullet trajectory.
    case 0x73: {
        const auto weight=read_operand(expression.destination,state);
        if(!weight)return;
        result=(1.0f-*weight)* *left+*weight* *right;
        if(!std::isfinite(result))return;
        break;
    }
    // The inverse also reads C before writing it. Native equal endpoints
    // return zero; values outside the interval are not clamped.
    case 0x74: {
        const auto value = read_operand(expression.destination, state);
        if (!value) return;
        const auto range = *right - *left;
        result = range == 0 ? 0.0f : (*value - *left) / range;
        if (!std::isfinite(result)) return;
        break;
    }
    // 0048c3fe calls acos (006f1180, fallback 007029af) and rounds to float before
    // multiplying by the original double radians-to-degrees constant.
    case 0x75:
        if (*left < -1.0f || *left > 1.0f) return;
        result = float(double(float(std::acos(double(*left)))) * 57.29577951308232);
        break;
    case 0x23: result = *left == *right ? 1.0f : 0.0f; break;
    case 0x24: result = *left != *right ? 1.0f : 0.0f; break;
    case 0x25: result = *left < *right ? 1.0f : 0.0f; break;
    default: {
        const auto digit = digit_operation(expression.opcode, *left, *right);
        if (!digit) return;
        result = *digit;
        break;
    }
    }
    store(result);
}

void apply_foit_assignment(const FoitExpression& expression, FoitScriptState& state)
{
    assign_with_bits(expression,state,state.bits);
}

std::array<float,2> foit_capture_position(const FoitScriptState& controller,
    const FoitScriptState& victim,const SpriteFrame* attacker_frame,const SpriteFrame* victim_frame,
    float x,float y)
{
    const auto value=[&](unsigned slot){return controller.variables[slot].value_or(0.0f);};
    const auto anchor=foit_capture_offset(attacker_frame,6);
    const auto facing=value(0x38)==1?1.0f:-1.0f;
    x=std::trunc(x)+(anchor[0]+std::trunc(value(0x70)))*facing;
    y=std::trunc(y)-anchor[1]+std::trunc(value(0x71));
    const int selector=int(value(0x72));
    if(selector && attacker_frame && victim_frame) {
        const auto offset=foit_capture_offset(victim_frame,selector);
        const float origin_x=float(victim_frame->origin[0]-victim_frame->primary_layer_offset[0]);
        const float origin_y=float(victim_frame->origin[1]-victim_frame->primary_layer_offset[1]);
        const float radians=-((victim.variables[0x7a].value_or(0)*3.1415927f)/180.0f);
        const float cosine=float(std::cos(double(radians))),sine=float(std::sin(double(radians)));
        const float px=origin_x+offset[0],py=origin_y+offset[1];
        const float dx=std::trunc(cosine*px-sine*py)-std::trunc(cosine*origin_x-sine*origin_y);
        const float dy=std::trunc(sine*px+cosine*py)-std::trunc(sine*origin_x+cosine*origin_y);
        x-=std::trunc(dx*victim.variables[0xa4].value_or(1))*(victim.variables[0x38].value_or(1)==1?1:-1);
        y+=std::trunc(dy*victim.variables[0xa5].value_or(1));
    }
    return {x,y};
}

void apply_foit_capture_expression(const FoitExpression& original, FoitScriptState& state,
    const FoitScriptState& defaults, FoitScriptState* captured,
    const std::array<float, 0xb1>* captured_defaults)
{
    if (original.comparison) return;
    auto expression = original;
    const bool destination_captured = capture_operand(expression.destination);
    if (destination_captured && !captured) return;
    // FUN_0048c150 leaves the engine-owned slots 0..0x24 read-only.
    if(expression.destination.flags==0x41 && expression.destination.value<=0x24)return;
    const auto source = [&](FoitOperand operand) -> const FoitScriptState* {
        return capture_operand(operand) ? captured : &state;
    };
    const auto number = [](float value) {
        FoitOperand operand{0, 0}; std::memcpy(&operand.value, &value, 4); return operand;
    };
    const auto bind = [&](FoitOperand operand) {
        if (!capture_operand(operand) && !destination_captured) return operand;
        const auto* context = source(operand);
        if (!context) return FoitOperand{0xff, 0};
        if (operand.flags == 0x41) operand.flags = 1;
        else if (operand.flags == 0x60 || operand.flags == 0x62) operand.flags = 0x20;
        const auto value = read_operand(operand, *context);
        return value ? number(*value) : FoitOperand{0xff, 0};
    };
    const auto* context = source(original.left);
    if ((expression.opcode==0x19 || expression.opcode==0x1a) && original.left.flags==0x24) {
        // FUN_0048c260 queries entity +2dc implicitly for these two
        // operations; A is the captured sprite's point name, not a slot.
        const float value=captured?foit_named_point(*captured,original.left.value,expression.opcode==0x1a,true):0.0f;
        expression.opcode=1;expression.left=number(value);expression.right={0,0};
    } else if (expression.opcode == 8 && (original.left.flags == 1 || original.left.flags == 0x41)) {
        const auto slot = original.left.value;
        std::optional<float> value;
        if (original.left.flags == 0x41) {
            if (captured && captured_defaults && slot < captured_defaults->size()) value = (*captured_defaults)[slot];
        } else if (slot < defaults.variables.size()) value = defaults.variables[slot];
        if (!value) return;
        expression.opcode = 1; expression.left = number(*value); expression.right = {0, 0};
    } else if ((original.left.flags == 0x41 || (destination_captured && original.left.flags == 1)) && context &&
        (expression.opcode == 0x32 || expression.opcode == 0x36 || expression.opcode == 0x2f || expression.opcode == 0x28 || expression.opcode == 0x29 ||
         expression.opcode == 0x2c || expression.opcode == 0x2d || expression.opcode == 0x26 || expression.opcode == 0x27)) {
        // These operations query an entity, rather than reading its numeric slot.
        std::optional<float> result;
        if(expression.opcode==0x32 || expression.opcode==0x36) {
            auto argument=original.right;
            const auto* argument_state=source(argument);
            if(!argument_state)return;
            if(argument.flags==0x41)argument.flags=1;
            else if(argument.flags==0x60 || argument.flags==0x62)argument.flags=0x20;
            const auto value=read_operand(argument,*argument_state);
            if(!value)return;
            const auto match=expression.opcode==0x32?foit_palette_matches(*context,number(*value),state):foit_voice_matches(*context,number(*value),state);
            if(match)result=float(*match);
        } else if(original.right.flags==0x24) {
            if(expression.opcode==0x2f) {
                if(const auto match=foit_team_category(*context,original.right,state))result=float(*match);
            } else if(expression.opcode==0x26 || expression.opcode==0x27) {
                const auto found=foit_category_matches(*context,original.left,original.right,state);
                if(found)result=float(expression.opcode==0x26?*found:!*found);
            } else result=foit_named_point(*context,original.right.value,
                expression.opcode==0x29 || expression.opcode==0x2d,
                expression.opcode==0x28 || expression.opcode==0x29);
        }
        if(!result)return;
        expression.opcode=1;expression.left=number(*result);expression.right={0,0};
    } else {
        expression.left = bind(expression.left); expression.right = bind(expression.right);
    }
    if (destination_captured) {
        expression.destination.flags = original.destination.flags & 0x23;
        apply_foit_assignment(expression, *captured);
    } else apply_foit_assignment(expression, state);
}

// Send only modeled changes so deferred writes preserve unrelated target flags.
static void queue_flag_changes(const decltype(FoitScriptState::bits)& before,
    const decltype(FoitScriptState::bits)& after, std::vector<FoitExpression>& writes)
{
    for(unsigned i=0;i<after.size();++i) {
        if(!after[i] || after[i]==before[i])continue;
        const float number=float(i);
        std::uint32_t raw;
        std::memcpy(&raw,&number,4);
        writes.push_back({1,false,{0,*after[i]?0x3f800000u:0u},{0,0},{0x20,raw}});
    }
}

void apply_foit_contact_expression(const FoitExpression& original,FoitScriptState& state,
    const FoitScriptState& defaults)
{
    if(!state.last_contact || original.comparison)return;
    auto contact=std::make_shared<FoitScriptState>(*state.last_contact);
    auto expression=original;
    for(auto* operand:{&expression.left,&expression.right,&expression.destination}) {
        if(operand->flags==0x81)operand->flags=0x41;
        else if(operand->flags==0xa0 || operand->flags==0xa2)operand->flags-=0x40;
    }
    apply_foit_capture_expression(expression,state,defaults,contact.get(),state.last_contact_defaults.get());
    if(original.destination.flags==0x81 && original.destination.value>0x24 &&
       original.destination.value<contact->variables.size()) {
        const auto slot=original.destination.value;
        if(contact->variables[slot]!=state.last_contact->variables[slot] && contact->variables[slot]) {
            std::uint32_t bits;const float value=*contact->variables[slot];std::memcpy(&bits,&value,4);
            state.contact_writes.push_back({1,false,{0,bits},{0,0},{1,slot}});
        }
    } else if(original.destination.flags==0xa0 || original.destination.flags==0xa2) {
        queue_flag_changes(state.last_contact->bits,contact->bits,state.contact_writes);
    }
    state.last_contact=std::move(contact);
}

void apply_foit_opponent_expression(const FoitExpression& original,FoitScriptState& state,
    const FoitScriptState& defaults)
{
    if(original.comparison)return;
    if(original.destination.flags==0x30 || original.destination.flags==0x32) {
        const auto index=bit_index(original.destination);
        if(!state.opponent_bits || !index || *index>=96)return;
        auto expression=original;
        expression.destination.flags=original.destination.flags==0x30?0x20:0x22;
        // Evaluate inputs against the caller while redirecting just the output.
        auto flags=*state.opponent_bits;
        assign_with_bits(expression,state,flags);
        if(flags==*state.opponent_bits)return;
        queue_flag_changes(*state.opponent_bits,flags,state.opponent_writes);
        state.opponent_bits=std::make_shared<const decltype(flags)>(flags);
        return;
    }
    if(!state.opponent_variables || original.destination.flags!=0x11 ||
       original.destination.value<=0x24 || original.destination.value>=state.variables.size())return;
    FoitScriptState opponent;opponent.variables=*state.opponent_variables;
    auto expression=original;
    for(auto* operand:{&expression.left,&expression.right,&expression.destination})
        if(operand->flags==0x11)operand->flags=0x41;
    apply_foit_capture_expression(expression,state,defaults,&opponent);
    const auto slot=original.destination.value;
    if(opponent.variables[slot] && opponent.variables[slot]!=(*state.opponent_variables)[slot]) {
        std::uint32_t bits;const float value=*opponent.variables[slot];std::memcpy(&bits,&value,4);
        state.opponent_writes.push_back({1,false,{0,bits},{0,0},{1,slot}});
    }
    state.opponent_variables=std::make_shared<const decltype(opponent.variables)>(opponent.variables);
}

void apply_foit_script(const std::vector<FoitExpression>& expressions, FoitScriptState& state,
                       const FoitScriptState& defaults)
{
    // FUN_004918c0 executes each arithmetic node. Comparisons belong to the
    // separate condition evaluator and are ignored by FUN_0048c260.
    for (const auto& expression : expressions) {
        if (expression.comparison) continue;
        if (expression.destination.flags==0x11 || expression.destination.flags==0x30 || expression.destination.flags==0x32) {
            apply_foit_opponent_expression(expression,state,defaults);
            continue;
        }
        if (expression.opcode == 8 && expression.left.flags == 1 &&
            expression.left.value < defaults.variables.size() && defaults.variables[expression.left.value]) {
            // FUN_0048c0d0 reads the source slot's default; FUN_0048c150
            // then writes through the ordinary destination resolver.
            auto assignment = expression;
            assignment.opcode = 1;
            assignment.left = {0, 0};
            const float value = *defaults.variables[expression.left.value];
            std::memcpy(&assignment.left.value, &value, sizeof(value));
            assignment.right = {0, 0};
            apply_foit_assignment(assignment, state);
        } else {
            apply_foit_assignment(expression, state);
        }
    }
}

}
