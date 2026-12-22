#pragma once

#include "original_controls_mapping.hpp"

namespace skullgirls {

struct OriginalControlsCaptureUpdate {
    OriginalControlsCapture capture;
    int mapped_code = -1;
    bool owned = false;
    OriginalControlsAssignment assignment;
};

// FUN_00686ba0: the complete data-update path, with duplicate feedback exposed
// by capture.kind for the scene/audio caller. Capture history records the
// selector's candidate BEFORE mapping; mapping rescans using its own priority.
// An ownership rejection or failed mapping must not roll that history back.
// Original usable keyboard-slot mappings are 0/1. Invalid mappings do not
// authorize out-of-bounds host table access.
inline OriginalControlsCaptureUpdate original_controls_capture_update(
        unsigned player, const std::array<int, 2>& keyboard_slots,
        const OriginalControlsPad& pad, const OriginalControlsKeyboard& keyboard,
        bool config_all, std::string_view action,
        std::vector<OriginalControlsUsedInput>& used,
        OriginalControlBindingTables& tables, OriginalControlsSettings& settings) {
    OriginalControlsCaptureUpdate result;
    std::string normalized(action);
    if (action == "Up" || action == "Down" || action == "Left" || action == "Right")
        normalized = "D-Pad " + normalized;
    result.capture = original_controls_capture(pad, keyboard, config_all, used);
    if (result.capture.kind == OriginalControlsCaptureKind::Gamepad) {
        result.mapped_code = original_controls_map_pad(player, normalized, pad, tables);
        result.assignment = original_controls_assign_pad(player, result.mapped_code, normalized, settings);
    } else if (result.capture.kind == OriginalControlsCaptureKind::Keyboard) {
        const auto slot = unsigned(keyboard_slots.at(player));
        result.mapped_code = original_controls_map_keyboard(slot, keyboard_slots.at(slot),
            normalized, keyboard, result.owned, tables);
        if (!result.owned)
            result.assignment = original_controls_assign_keyboard(slot, keyboard_slots.at(slot),
                result.mapped_code, normalized, settings);
    }
    return result;
}

} // namespace skullgirls
