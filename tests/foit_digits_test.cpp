#include "foit_script.hpp"

#include <cmath>
#include <cstring>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>

namespace {

void check(bool result, const char* message)
{
    if (!result) throw std::runtime_error(message);
}

std::uint32_t bits(float value)
{
    std::uint32_t result;
    std::memcpy(&result, &value, sizeof(result));
    return result;
}

float number(std::uint32_t value)
{
    float result;
    std::memcpy(&result, &value, sizeof(result));
    return result;
}

skullgirls::FoitExpression expression(unsigned opcode, bool comparison)
{
    return {static_cast<std::uint8_t>(opcode), comparison,
            {1, 0x7d}, {1, 0x7e}, {1, comparison ? 0x7eu : 0x7fu}};
}

bool relation(unsigned group, int digit, int expected)
{
    switch (group) {
    case 0: return digit == expected;
    case 1: return digit < expected;
    case 2: return digit > expected;
    case 3: return digit <= expected;
    default: return digit >= expected;
    }
}

// A streaming interface for scripts/compare-foit-digits.py. Each input line is
// comparison opcode left-float-bits right-float-bits; outputs are raw result bits.
void evaluate()
{
    using namespace skullgirls;
    unsigned comparison, opcode;
    std::uint32_t left, right;
    while (std::cin >> comparison >> opcode >> left >> right) {
        FoitScriptState state;
        state.variables[0x7d] = number(left);
        state.variables[0x7e] = number(right);
        state.variables[0x7f] = 123.0f;
        const auto op = expression(opcode, comparison != 0);
        if (comparison) std::cout << unsigned(test_foit_expressions({op}, state)) << '\n';
        else {
            apply_foit_assignment(op, state);
            std::cout << bits(*state.variables[0x7f]) << '\n';
        }
    }
    if (!std::cin.eof()) throw std::runtime_error("Invalid native comparison input");
}

}

int main(int argc, char** argv)
{
    using namespace skullgirls;
    try {
        if (argc == 2 && std::string(argv[1]) == "--evaluate") {
            evaluate();
            return 0;
        }
        check(argc == 1, "Unexpected test arguments");
        const struct { float value; const char* digits; } numbers[] = {
            {-2147483648.0f, "0000000000"}, {-123.75f, "0000000000"},
            {-0.75f, "0000000000"}, {0.0f, "0000000000"}, {1.0f, "0000000001"},
            {9.75f, "0000000009"}, {10.0f, "0000000010"}, {99.75f, "0000000099"},
            {100.0f, "0000000100"}, {123.75f, "0000000123"},
            {1000000.0f, "0001000000"}, {987654336.0f, "0987654336"},
            {1000000000.0f, "1000000000"}, {2147483520.0f, "2147483520"}
        };
        for (const auto& input : numbers) {
            FoitScriptState state;
            state.variables[0x7d] = input.value;
            state.variables[0x7e] = 0.0f;
            state.variables[0x7f] = 123.0f;
            for (unsigned position = 0; position < 10; ++position) {
                const int digit = input.digits[9 - position] - '0';
                const auto extract = expression(0x37 + position, false);
                apply_foit_assignment(extract, state);
                check(state.variables[0x7f] == float(digit), "Native decimal digit order, padding and truncation");
                // Extraction opcodes are arithmetic only.
                check(!test_foit_expressions({expression(0x37 + position, true)}, state),
                      "Digit extraction is not a comparison opcode");
                for (float expected : {-2147483648.0f, -1.75f, -0.75f, 0.0f,
                                       0.75f, 4.0f, 4.75f, 5.75f, 9.75f, 10.75f, 2147483520.0f}) {
                    state.variables[0x7e] = expected;
                    for (unsigned group = 0; group < 5; ++group) {
                        const unsigned opcode = 0x41 + group * 10 + position;
                        const bool wanted = relation(group, digit, int(expected));
                        apply_foit_assignment(expression(opcode, false), state);
                        check(state.variables[0x7f] == float(wanted), "All five digit assignment relations truncate B");
                        auto test = expression(opcode, true);
                        // A condition reads C; B is deliberately unavailable.
                        test.right = {1, 0x7c};
                        check(test_foit_expressions({test}, state) == wanted,
                              "All five digit condition relations read A and C");
                    }
                }
            }
        }
        FoitScriptState state;
        state.variables[0x7d] = 123.75f;
        state.variables[0x7e] = 3.75f;
        state.variables[0x7f] = 123.0f;
        state.team_variables[2] = 0.0f;
        state.bits[0] = false;
        auto op = expression(0x37, false);
        op.destination = {0x19, 2};
        apply_foit_assignment(op, state);
        check(state.team_variables[2] == 3.0f, "Digit extraction writes enabled team state");
        op.opcode = 0x41;
        op.destination = {0x20, 0};
        apply_foit_assignment(op, state);
        check(state.bits[0] == true, "Digit comparison writes a true boolean result");
        state.variables[0x7e] = 4.0f;
        apply_foit_assignment(op, state);
        check(state.bits[0] == false, "Digit comparison clears a false boolean result");
        op.destination = {1, 0x7c};
        apply_foit_assignment(op, state);
        check(!state.variables[0x7c], "Digit operations do not enable unsupported destinations");
        for (float invalid : {2147483648.0f, -4294967296.0f,
                              std::numeric_limits<float>::infinity(),
                              std::numeric_limits<float>::quiet_NaN()}) {
            state.variables[0x7d] = invalid;
            state.variables[0x7f] = 123.0f;
            apply_foit_assignment(expression(0x37, false), state);
            check(state.variables[0x7f] == 123.0f, "Unrepresentable digit sources preserve the destination");
            check(!test_foit_expressions({expression(0x41, true)}, state), "Unrepresentable digit sources fail closed");
            state.variables[0x7d] = 123.0f;
            state.variables[0x7e] = invalid;
            apply_foit_assignment(expression(0x41, false), state);
            check(state.variables[0x7f] == 123.0f, "Unrepresentable digit thresholds preserve the destination");
            check(!test_foit_expressions({expression(0x41, true)}, state), "Unrepresentable digit thresholds fail closed");
            // The native dispatcher resolves B, but extraction does not convert it to an integer.
            apply_foit_assignment(expression(0x37, false), state);
            check(state.variables[0x7f] == 3.0f, "Digit extraction does not convert the unused operand");
        }
        state.variables[0x7d] = 123.0f;
        state.variables[0x7e].reset();
        state.variables[0x7f] = 123.0f;
        apply_foit_assignment(expression(0x37, false), state);
        check(state.variables[0x7f] == 123.0f, "An unavailable B still gates native digit extraction");
        state.variables[0x7e] = 3.0f;
        state.variables[0x7d].reset();
        apply_foit_assignment(expression(0x41, false), state);
        check(state.variables[0x7f] == 123.0f, "An unavailable source preserves digit comparison destinations");
        check(!test_foit_expressions({expression(0x41, true)}, state), "An unavailable source gates digit conditions");
        state.variables[0x7d] = 123.0f;
        FoitInputStep step{};
        step.directions = {9, 10, 10};
        step.buttons.fill(10);
        step.tests = {expression(0x41, true)};
        FoitInputHistory history{};
        for (bool facing : {false, true})
            check(match_foit_condition({1, 0, 0, {step}, {}}, history, facing, state) == 0,
                  "Digit comparisons participate in command conditions in either facing");
        auto saved = state;
        apply_foit_script({expression(0x37, false)}, state, {});
        apply_foit_script({expression(0x37, false)}, saved, {});
        check(state.variables == saved.variables, "Restored script state reproduces digit assignments");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
