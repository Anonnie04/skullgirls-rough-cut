#include "original_controls_input.hpp"
#include <bit>
#include <cstdint>
#include <iostream>

// Native-comparison protocol: every row supplies complete live device banks,
// policy, and (for 'a') both binding tables. No default mapping is assumed.
int main() {
    using namespace skullgirls;
    char kind;
    while (std::cin >> kind) {
        unsigned player, action;
        int slot;
        OriginalControlsPad pad;
        OriginalControlsKeyboard keyboard;
        OriginalControlsInputPolicy policy;
        OriginalControlBinding binding;
        std::cin >> player >> action >> slot >> pad.assigned >> pad.connected
                 >> policy.restrict_keyboard >> policy.exclusive_input;
        for (auto& value : pad.current) {
            std::uint32_t bits;
            std::cin >> bits;
            value = std::bit_cast<float>(bits);
        }
        for (auto& value : keyboard.current) std::cin >> value;
        bool held;
        if (kind == 'b') {
            std::cin >> binding.gamepad >> binding.code;
            held = original_controls_binding_held(binding, pad, keyboard, policy);
        } else if (kind == 'a') {
            OriginalControlBindingTables tables;
            for (unsigned side = 0; side < 2; ++side)
                for (auto* table : {&tables.keyboard[side], &tables.pad[side]})
                    for (auto& value : *table) std::cin >> value.gamepad >> value.code;
            std::array<int, 2> slots{0, 1};
            slots[player] = slot;
            held = original_controls_action_held(player, action, slots, tables, pad, keyboard, policy);
        } else return 2;
        if (!std::cin) return 3;
        std::cout << (held ? 3 : 4) << '\n';
    }
}
