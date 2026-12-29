#pragma once

#include "original_controls.hpp"
#include "original_controls_defaults.hpp"

namespace skullgirls {

// Results of the original mode queries 0046AA80 and 0046BD00. They are
// supplied by the owning screen/session, rather than inferred from a key.
struct OriginalControlsInputPolicy {
    bool restrict_keyboard = false;
    bool exclusive_input = false;
};

// FUN_004544B0, including the 0051E940 analog fallback. Gameplay uses a
// strict > 0.5 comparison; the binding screen's >= 0.5 edge predicate is
// deliberately different. NaN is released, as with COMISS/SETBE.
inline bool original_controls_binding_held(const OriginalControlBinding& binding,
        const OriginalControlsPad& pad, const OriginalControlsKeyboard& keyboard,
        OriginalControlsInputPolicy policy = {}) {
    if (!binding.gamepad) {
        if (policy.restrict_keyboard &&
            (policy.exclusive_input || (pad.assigned && pad.connected))) return false;
        return binding.code >= 0 && unsigned(binding.code) < keyboard.current.size() &&
               keyboard.current[binding.code] != 0;
    }
    if (!pad.assigned || !pad.connected || binding.code < 0 ||
        unsigned(binding.code) >= pad.current.size()) return false;
    if (pad.current[binding.code] > 0.5f) return true;
    constexpr unsigned analog[] = {25, 24, 22, 23};
    return binding.code < 4 && pad.current[analog[binding.code]] > 0.5f;
}

// FUN_004545B0: keyboard ownership gates BOTH banks. The keyboard bank is
// selected by the assigned keyboard slot; the pad bank remains player-local.
// A binding's stored device flag is honored even in the other device's bank.
// 'action' is in original_controls_actions order, not the interleaved byte
// layout of the native table. Native 00453A60 falls back to LP for other IDs.
inline bool original_controls_action_held(unsigned player, unsigned action,
        const std::array<int, 2>& keyboard_slots,
        const OriginalControlBindingTables& tables, const OriginalControlsPad& pad,
        const OriginalControlsKeyboard& keyboard, OriginalControlsInputPolicy policy = {}) {
    if (player >= 2 || keyboard_slots[player] < 0 || keyboard_slots[player] >= 2) return false;
    if (action >= original_controls_actions.size()) action = 8;
    return original_controls_binding_held(tables.keyboard[keyboard_slots[player]][action],
                                          pad, keyboard, policy) ||
           original_controls_binding_held(tables.pad[player][action], pad, keyboard, policy);
}

} // namespace skullgirls
