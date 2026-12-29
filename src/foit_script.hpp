#pragma once

#include "foit.hpp"
#include "move_categories.hpp"

#include <algorithm>
#include <map>
#include <memory>

namespace skullgirls {

struct FoitInputSample {
    std::uint8_t direction = 8;
    std::array<std::uint8_t, 15> buttons = {4,4,4,4,4,4,4,4,4,4,4,4,4,4,4};
};

using FoitInputHistory = std::array<FoitInputSample, 64>;

// Original palette numbers are one-based. Zero describes a non-character
// entity; its palette queries return zero. Colors retain the DDS BGRA order.
struct FoitScriptPalette {
    std::int32_t number = 0;
    SpriteBytes colors;
};

// A missing value means that the host has not implemented that engine variable.
struct FoitScriptState {
    // Native +0x2d0 distinguishes live actors (00495f80 -> 00491850(1))
    // from definition objects (00491c30 -> 00491850(0)). Children are actors.
    bool runtime_entity = true;
    // Stage DAT_00C5D9AD: ordinary point commands are locked between
    // downs. Explicit flag-2 links and OKWithButtonsLocked remain legal.
    bool buttons_locked = false;
    // Native operand 0x11 follows entity + 0x2d8 (the opponent).
    // Immutable input keeps snapshots independent of later opponent updates.
    std::shared_ptr<const std::array<std::optional<float>, 0xb1>> opponent_variables;
    std::shared_ptr<const std::array<std::optional<bool>,128>> opponent_bits;
    std::optional<std::vector<std::uint32_t>> opponent_categories;
    std::optional<std::int32_t> opponent_voice_choice;
    bool opponent_runtime_entity = true;
    void bind_opponent(const FoitScriptState& other) {
        opponent_variables=std::make_shared<const decltype(other.variables)>(other.variables);
        opponent_bits=std::make_shared<const decltype(other.bits)>(other.bits);
        opponent_categories=other.category_move ? other.categories(*other.category_move) : other.move_categories;
        opponent_voice_choice=other.voice_choice;
        opponent_runtime_entity=other.runtime_entity;
    }
    // Native entity +0x2e0: last contact, which may be a projectile rather
    // than the opposing point character. Immutable for rollback snapshots.
    std::shared_ptr<const FoitScriptState> last_contact;
    std::uint64_t last_contact_id=0;
    std::shared_ptr<const std::array<float,0xb1>> last_contact_defaults;
    std::vector<FoitExpression> contact_writes;
    std::vector<FoitExpression> opponent_writes;
    std::optional<bool> native_hit_pending;
    // Definition +35c, written by 00493a00 from 0057bd80's voice selection.
    // Non-character entities expose zero; an absent value is unbound context.
    std::optional<std::int32_t> voice_choice;
    using TeamCategories = std::array<std::vector<std::uint32_t>,3>;
    std::array<std::optional<TeamCategories>,2> team_categories;
    // Position in the native team's current order, for live self queries.
    std::optional<unsigned> team_member;
    std::shared_ptr<const FoitScriptPalette> palette;
    std::vector<FoitNamedPoint> points;
    // FUN_0044d080 subtracts the layer offset before FUN_004971f0 adds
    // layer-offset minus origin: the combined point offset is -origin.
    std::array<std::int32_t,2> point_offset{};
    std::optional<std::vector<std::uint32_t>> move_categories;
    // FUN_0069dd30 stores additions by actor and move definition. This is
    // distinct from authored categories and from the training action lock.
    // The immutable table outlives playback; its address is never hashed.
    const std::vector<std::vector<std::uint32_t>>* category_definitions = nullptr;
    std::optional<unsigned> category_move;
    std::map<unsigned, std::vector<std::uint32_t>> added_categories;
    void enter_category_move(unsigned move) {
        // 0049cdf0 clears additions for the incoming definition, including
        // self links, before the new move's authored scripts execute.
        added_categories.erase(move);
        category_move = move;
        if (category_definitions && move < category_definitions->size())
            move_categories = (*category_definitions)[move];
    }
    std::optional<std::vector<std::uint32_t>> categories(unsigned move) const {
        std::optional<std::vector<std::uint32_t>> result;
        if (category_move == move && move_categories) result = move_categories;
        else if (category_definitions && move < category_definitions->size())
            result = (*category_definitions)[move];
        if (result) {
            const auto found = added_categories.find(move);
            if (found != added_categories.end())
                result->insert(result->end(), found->second.begin(), found->second.end());
        }
        return result;
    }
    // Locked actions belong to an actor, even when the opponent uses the same table.
    MoveCategories locked;
    bool permits(const FoitMoveTable& table,unsigned target) const {
        return locked.tags.empty() || target>=table.categories.size() || !locked.matches(table.categories[target]);
    }
    bool permits_transition(const FoitTransition& link) const {
        if(!buttons_locked || variables[0x1b].value_or(0.f)==0 || (link.condition.flags&2u))return true;
        const auto tags=categories(link.target);
        return tags && std::find(tags->begin(),tags->end(),95925708u)!=tags->end();
    }
    std::array<std::optional<float>, 0xb1> variables{};
    std::array<std::optional<bool>, 128> bits{};
    std::array<std::optional<float>, 0xb1> team_variables{};
    // Native actor +0x367 bit 6. This is engine state, independent of the
    // 96 authored script flags at actor +0x2c4 (0048bfa8/0048c180).
    bool move_entry_latch = false;

    // Common scalar/flag portion of 0049cdf0 (0049ce7d..0049cf81).
    // Current/previous move are numeric operands as well as category keys.
    // The engine latch preserves the outgoing command in slot 29.
    void enter_move(unsigned target, const FoitScriptState& defaults, unsigned outgoing) {
        const auto previous = variables[0x27].value_or(float(outgoing));
        variables[0x28] = previous;
        if (move_entry_latch) variables[0x29] = previous;
        move_entry_latch = false;
        variables[0x27] = float(target);
        for (auto slot : {0x01,0x02,0x03,0x66,0x67,0x6f,0x84,0x8e,0x51})
            variables[slot] = 0.f;
        for (auto slot : {0xa4,0xa5,0x36,0x37,0x50,0x52})
            variables[slot] = defaults.variables[slot];
        variables[0x85] = 1.f;
        variables[0x75] = .75f;
        variables[0x76] = .30000001192092896f;
        enter_category_move(target);
    }
};

FoitInputSample foit_input_sample(unsigned direction, unsigned pressed, unsigned held, unsigned released);
std::optional<unsigned> match_foit_condition(const FoitCondition& condition, const FoitInputHistory& history,
                                             bool facing_right, const FoitScriptState& state,
                                             unsigned oldest_trigger = FoitInputHistory{}.size() - 1);

// FUN_0044e300 moves serialized bit 1 to record +0x1b bit 7.
// FUN_0049a7f0 copies the base bit and ANDs in enabled conditional records.
// This governs physical separation, independently of attack and hurt boxes.
template<class Matches>
bool foit_frame_pushes(const FoitMoveTable& table, unsigned move, unsigned record, Matches matches) {
    if (move>=table.animations.size() || !record || record>table.animations[move].size()) return true;
    const auto& frame=table.animations[move][record-1];
    constexpr unsigned push=2u;
    if (!(frame.serialized_flags & push)) return false;
    const auto disables=[&](const FoitFrameVariant& v) {
        return !(v.serialized_flags & push) && matches(v.condition);
    };
    if (std::any_of(frame.variants.begin(),frame.variants.end(),disables)) return false;
    if (move<table.tick_overrides.size()) {
        const auto& tick=table.tick_overrides[move];
        if (tick && !(tick->frame.serialized_flags & push) && matches(tick->condition)) return false;
        if (tick && std::any_of(tick->frame.variants.begin(),tick->frame.variants.end(),disables)) return false;
    }
    return true;
}
// Named sprite coordinates; transformed points are offsets, not absolute positions.
float foit_named_point(const FoitScriptState& state, std::uint32_t name, bool y, bool transformed);
// FUN_0049a7f0, including the native positive-zero stop result.
float foit_horizontal_drag(float velocity,float friction);
// 0058D05A..0058D0CB: point move type and the stage's per-team assist latch.
float foit_assist_availability(std::optional<std::uint8_t> move_type,
                              const FoitScriptState& point, bool team_locked);
std::optional<bool> foit_palette_matches(const FoitScriptState& state, FoitOperand number,
                                         const FoitScriptState& variables);
std::optional<bool> foit_voice_matches(const FoitScriptState& state, FoitOperand number,
                                       const FoitScriptState& variables);
std::optional<bool> foit_team_category(const FoitScriptState& state, FoitOperand category,
                                       const FoitScriptState& variables);
std::optional<bool> foit_category_matches(const FoitScriptState& actor, FoitOperand move,
                                         FoitOperand category, const FoitScriptState& variables);
inline bool capture_operand(FoitOperand operand) {
    return operand.flags==0x41 || operand.flags==0x60 || operand.flags==0x62;
}
inline bool contact_operand(FoitOperand operand) {
    return operand.flags==0x81 || operand.flags==0xa0 || operand.flags==0xa2;
}
void apply_foit_assignment(const FoitExpression& expression, FoitScriptState& state);
// Fresh 004985C0 scan: ordinary links retain table order. Flag-1 links
// compete by buffered age, with the later ordinal winning an equal age.
// 00499980 takes the earlier of the surviving ordinary/flag-1 ordinals.
template<class Accept,class Match>
std::optional<std::size_t> select_foit_transition(const std::vector<FoitTransition>& links,Accept accept,Match match,
                                               const FoitScriptState* context=nullptr) {
    std::optional<std::size_t> ordinary, priority;
    unsigned newest = unsigned(FoitInputHistory{}.size());
    for(std::size_t i=0;i<links.size();++i) {
        const auto& link=links[i];
        if(context && !context->permits_transition(link))continue;
        if(!accept(link.target))continue;
        const auto age=match(link.condition);
        if(!age)continue;
        if(link.condition.flags&1u) {
            if(*age<=newest) {priority=i;newest=*age;}
        } else if(!ordinary)ordinary=i;
        if(ordinary && (!priority || *ordinary<*priority))return ordinary;
    }
    if(!ordinary)return priority;
    if(!priority)return ordinary;
    return std::min(*ordinary,*priority);
}
template<class Accept>
std::optional<std::size_t> select_foit_transition(const std::vector<FoitTransition>& links,
    const FoitInputHistory& history, bool facing_right, const FoitScriptState& state, Accept accept) {
    return select_foit_transition(links,accept,[&](const FoitCondition& condition) {
        return match_foit_condition(condition,history,facing_right,state);
    },&state);
}
void advance_foit_record_timers(FoitScriptState& state);
// Record adapters transfer recovery to the common movement player before
// returning. This scope keeps the one post-record countdown on either path.
struct FoitRecordTimerTick {
    FoitScriptState& state;
    ~FoitRecordTimerTick(){advance_foit_record_timers(state);}
};
bool test_foit_expressions(const std::vector<FoitExpression>& expressions, const FoitScriptState& state);
void apply_foit_script(const std::vector<FoitExpression>& expressions, FoitScriptState& state,
                       const FoitScriptState& defaults);
// The capture relation is native entity + 0x2dc. Resolve sources before
// redirecting the destination, including default-value and bit operands.
void apply_foit_capture_expression(const FoitExpression& expression, FoitScriptState& state,
    const FoitScriptState& defaults, FoitScriptState* captured,
    const std::array<float, 0xb1>* captured_defaults = nullptr);
// FUN_0048bec0/0048c150 last-contact relation (+0x2e0). Related writes
// are evaluated immediately and queued for the host's actual source entity.
void apply_foit_contact_expression(const FoitExpression& expression,FoitScriptState& state,
    const FoitScriptState& defaults);
void apply_foit_opponent_expression(const FoitExpression& expression,FoitScriptState& state,
    const FoitScriptState& defaults);
// Capture pose selection and the camera use the same sprite-space point.
// The pose rotates this offset. Camera tracking only scales and mirrors it.
inline std::array<float,2> foit_capture_offset(const SpriteFrame* frame, int selector) {
    constexpr std::string_view names[]{"","Head","Shoulder","Hips","Knees","Feet","Victim"};
    if(!frame || selector<1 || selector>6)return {};
    const auto name=category_hash(names[selector]);
    for(const auto& point:frame->points)if(point.name==name)
        return {float(point.position[0]-frame->origin[0]),float(point.position[1]-frame->origin[1])};
    return {};
}

std::array<float,2> foit_capture_position(const FoitScriptState& controller,
    const FoitScriptState& victim,const SpriteFrame* attacker_frame,const SpriteFrame* victim_frame,
    float x,float y);

}
