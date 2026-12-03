#include "foit_effects.hpp"

#include <cstring>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>

namespace {
using namespace skullgirls;
void check(bool result, const char* message) { if (!result) throw std::runtime_error(message); }
std::uint32_t bits(float number) { std::uint32_t result; std::memcpy(&result, &number, 4); return result; }
float number(std::uint32_t bits) { float result; std::memcpy(&result, &bits, 4); return result; }
FoitOperand literal(float number) { return {0, bits(number)}; }
std::shared_ptr<const FoitScriptPalette> palette(int number) {
    auto value = std::make_shared<FoitScriptPalette>();
    value->number = number;
    if (number) for (unsigned i = 0; i < 256; ++i) {
        value->colors.push_back(std::uint8_t(i * 7 + number * 3)); // B
        value->colors.push_back(std::uint8_t(i * 11 + number * 5)); // G
        value->colors.push_back(std::uint8_t(i * 17 + number * 13)); // R
        value->colors.push_back(255);
    }
    return value;
}
FoitExpression query(float requested, bool comparison = false, unsigned flags = 1) {
    return {0x32, comparison, {std::uint8_t(flags), 0x27}, literal(requested),
            comparison ? literal(requested) : FoitOperand{1, 0x7f}};
}
void evaluate() {
    unsigned comparison, opcode; int selected; std::uint32_t left, right;
    while (std::cin >> comparison >> opcode >> selected >> left >> right) {
        FoitScriptState state;
        if (selected >= 0) state.palette = palette(selected);
        state.variables[0x7d] = number(left); state.variables[0x7e] = number(right); state.variables[0x7f] = 123.0f;
        FoitExpression op{std::uint8_t(opcode), comparison != 0, {1, 0x7d}, {1, 0x7e},
                          {1, comparison ? 0x7eu : 0x7fu}};
        if (comparison) std::cout << unsigned(test_foit_expressions({op}, state)) << '\n';
        else { apply_foit_assignment(op, state); std::cout << bits(*state.variables[0x7f]) << '\n'; }
    }
    if (!std::cin.eof()) throw std::runtime_error("Invalid native comparison input");
}
}

int main(int argc, char** argv) {
    using namespace skullgirls;
    try {
        if (argc == 2 && std::string(argv[1]) == "--evaluate") { evaluate(); return 0; }
        check(argc == 1, "Unexpected arguments");
        FoitScriptState state;
        state.variables[0x7f] = 123.0f;
        apply_foit_assignment(query(3), state);
        check(state.variables[0x7f] == 123.0f, "Unavailable palette preserves assignment destinations");
        check(!test_foit_expressions({query(3, true)}, state), "Unavailable palette gates conditions");
        for (int selected : {0, 1, 3, 30}) {
            state.palette = palette(selected);
            for (float requested : {-1.75f, -0.75f, 0.0f, 1.75f, 3.75f, 30.75f}) {
                const bool expected = selected == int(requested);
                apply_foit_assignment(query(requested), state);
                check(state.variables[0x7f] == float(expected), "Palette matching uses one-based numbers and truncates thresholds");
                auto condition = query(requested, true);
                condition.right = {1, 0xb0};
                check(test_foit_expressions({condition}, state) == expected, "Palette conditions read C and ignore B");
            }
        }
        state.palette = palette(3);
        state.bits[0] = false; state.team_variables[2] = 0.0f;
        auto op = query(3); op.destination = {0x20, 0}; apply_foit_assignment(op, state);
        check(state.bits[0] == true, "Palette query writes a boolean destination");
        op = query(1); op.destination = {0x19, 2}; apply_foit_assignment(op, state);
        check(state.team_variables[2] == 0.0f, "Nonmatching palette query writes zero team state");
        for (int selected : {0, 1, 3, 30}) {
            state.palette = palette(selected);
            for (int index : {-1, 0, 1, 255, 256}) for (int channel : {-1, 0, 1, 2, 3}) {
                apply_foit_assignment({0x1b, false, literal(float(index)), literal(float(channel)), {1, 0x7f}}, state);
                float expected = 0;
                if (selected && index >= 0 && index < 256 && channel >= 0 && channel < 3)
                    expected = state.palette->colors[index * 4 + 2 - channel];
                check(state.variables[0x7f] == expected, "Palette color returns RGB only with zero for invalid indices/channels/non-characters");
            }
        }
        state.palette = palette(1);
        apply_foit_assignment({0x1b, false, literal(1.75f), literal(0.75f), {0x19, 2}}, state);
        check(state.team_variables[2] == 30.0f, "RGB lookup truncates both arguments and writes team state");
        state.palette.reset(); state.variables[0x7f] = 123.0f;
        apply_foit_assignment({0x1b, false, literal(0), literal(0), {1, 0x7f}}, state);
        check(state.variables[0x7f] == 123.0f, "Unavailable colors preserve destinations");
        state.palette = palette(3);
        apply_foit_assignment(query(std::numeric_limits<float>::infinity()), state);
        check(state.variables[0x7f] == 123.0f, "Invalid palette thresholds preserve destinations");
        op = query(3); op.destination = {1, 0x7c}; apply_foit_assignment(op, state);
        check(!state.variables[0x7c], "Palette query does not enable an unsupported destination");

        FoitMoveTable definition;
        FoitEffectPlayback child; child.initialize(definition);
        FoitScriptState parent; parent.palette = palette(3);
        child.opponent.palette = palette(1);
        child.spawner.emplace().palette = palette(30);
        for (const auto& context : {std::pair<unsigned, int>{1, 0}, {9, 3}, {0x11, 1}, {0x91, 30}}) {
            child.apply({query(float(context.second), false, context.first)}, parent);
            check(child.value(0x7f) == 1, "Child palette assignments resolve self/owner/opponent/spawner independently");
            FoitInputStep step{}; step.directions = {9, 10, 10}; step.buttons.fill(10);
            step.tests = {query(float(context.second), true, context.first)};
            FoitCondition condition{1, 0, 0, {step}, {}};
            for (bool facing : {false, true}) {
                child.facing_right = facing;
                check(child.matches(condition, parent), "Related palette conditions work in both facings");
                condition.steps[0].tests[0].destination = literal(99);
                check(!child.matches(condition, parent), "Nonmatching related palette fails the condition");
                condition.steps[0].tests[0].destination = literal(float(context.second));
            }
        }
        parent.variables[0xa8] = 3.75f;
        op = query(0, false, 9); op.right = {9, 0xa8}; child.apply({op}, parent);
        check(child.value(0x7f) == 1, "Related palette query binds its threshold from the owner too");
        parent.palette.reset(); child.state.variables[0x7f] = 123.0f;
        child.apply({query(0, false, 9)}, parent);
        check(child.value(0x7f) == 123, "Unavailable owner palette does not fall back to the child's zero palette");
        parent.palette = palette(3);
        op = query(3, false, 9); op.destination = {9, 0x7f}; child.apply({op}, parent);
        parent.variables[0x7f] = 0.0f;
        for (const auto& write : child.parent_writes) apply_foit_assignment(write, parent);
        check(parent.variables[0x7f] == 1.0f, "Related palette results survive deferred owner writes");
        child.parent_writes.clear();
        op = query(0); op.right = {4, bits(1.0f)};
        const auto before = child;
        child.apply({op}, parent);
        check(child.value(0x7f) == 1 && child.random_state != before.random_state,
              "Palette queries resolve the host's random argument before binding");
        auto restored = before; restored.apply({op}, parent);
        check(restored.value(0x7f) == child.value(0x7f) && restored.random_state == child.random_state,
              "Restoring a palette query reproduces its random operand and stream");
        op.left = {9, 0x27}; child.apply({op}, parent);
        check(child.value(0x7f) == 0, "Owner palette queries also resolve random arguments before binding");
        const auto saved = child;
        check(saved.state.palette == child.state.palette, "Rollback copies share immutable palette data");
        return 0;
    } catch (const std::exception& error) { std::cerr << error.what() << '\n'; return 1; }
}
