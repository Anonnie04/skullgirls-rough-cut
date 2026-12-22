#pragma once

#include "original_controls.hpp"
#include "original_controls_capture_update.hpp"
#include "original_controls_sync.hpp"

namespace skullgirls {

// FUN_00458370, used by FUN_006836d0 and FUN_00684a50. This is neither
// the full ascending scan nor the capture eligibility predicate. In particular
// Page Down, Escape and F1/F2 are absent; Return precedes punctuation.
inline int original_controls_sequence_key(const OriginalControlsKeyboard& keyboard) {
    for (unsigned i = 48; i <= 90; ++i) if (keyboard.pressed(i)) return int(i);
    for (unsigned i = 96; i <= 105; ++i) if (keyboard.pressed(i)) return int(i);
    for (unsigned i = 37; i <= 40; ++i) if (keyboard.pressed(i)) return int(i);
    constexpr unsigned rest[] = {13, 186, 188, 190, 191, 219, 221, 220, 222,
        32, 33, 36, 45, 107, 106, 109, 111, 160, 161, 162, 163, 46, 35, 20};
    for (auto key : rest) if (keyboard.pressed(key)) return int(key);
    return 224;
}

// FUN_006836d0, 006839cc..00683a35. The four byte gates are taken from
// the original menu-input packet at offsets 0x10, 0x11, 6, 7 respectively.
// Horizontal/vertical values are the handler's accumulated direction state,
// not raw axes. On a blocked frame the wait flag remains set. An unlatched
// frame bypasses these checks. Later menu/capture guards remain separate.
inline bool original_controls_release_gate(bool& waiting,
        const std::array<bool, 4>& gates, int pad_code, int key_code,
        int horizontal, int vertical) {
    if (!waiting) return true;
    if (!gates[0] || !gates[1] || !gates[2] || !gates[3]
            || pad_code != 41 || key_code != 224 || horizontal != 0 || vertical != 0)
        return false;
    waiting = false;
    return true;
}

inline constexpr std::array<std::string_view, 16> original_controls_capture_actions = {
    "Up", "Down", "Left", "Right", "Light Punch", "Medium Punch", "Hard Punch",
    "Light Kick", "Medium Kick", "Hard Kick", "Start Button", "Select Button",
    "Macro 1", "Macro 2", "Right Analog Up", "Right Analog Down"
};

struct OriginalControlsActiveCapture {
    unsigned action = 0;
    bool prompt_initialized = true;
    bool config_all = false;
    bool single_bind = false;
    bool waiting = false;
};
struct OriginalControlsActiveResult {
    bool skipped = false;
    bool completed = false;
    bool intro = false;
    std::string title;
    bool reposition_menu = false;
    std::array<float, 2> menu_position{};
    OriginalControlsCaptureUpdate update;
    std::vector<std::pair<std::string, std::string>> publication;
};

// FUN_00684a50 active-capture prompt initialization and transitions. The caller
// supplies UI guards, release processing and the selected option keyword.
// Intro/title/completion request original scene effects through the result;
// title initialization also requests white text. The MediumOptions layout
// moves P1_Menu and hides P1_BGFade after MenuIntro. Rendering remains separate.
inline OriginalControlsActiveResult original_controls_active_capture(
        unsigned player, OriginalControlsActiveCapture& state,
        const std::array<int, 2>& keyboard_slots, const OriginalControlsPad& pad,
        const OriginalControlsKeyboard& keyboard, std::vector<OriginalControlsUsedInput>& used,
        OriginalControlBindingTables& tables, OriginalControlsSettings& settings,
        std::string_view selected_keyword = {}, std::string_view layout = "MediumOptions2P") {
    OriginalControlsActiveResult result;
    if (state.waiting || (!state.config_all && !state.single_bind)) return result;
    if (!state.prompt_initialized) {
        if (state.action == 0) {
            result.intro = true;
            if (state.config_all) used.clear();
            else {
                constexpr std::string_view keywords[] = {
                    "OPT_STR_UP", "OPT_STR_DOWN", "OPT_STR_LEFT", "OPT_STR_RIGHT",
                    "OPT_STR_LP", "OPT_STR_MP", "OPT_STR_HP", "OPT_STR_LK", "OPT_STR_MK", "OPT_STR_HK",
                    "OPT_STR_START", "OPT_STR_SELECT", "OPT_STR_MACRO1", "OPT_STR_MACRO2",
                    "OPT_STR_RIGHT_ANALOG_UP", "OPT_STR_RIGHT_ANALOG_DOWN"
                };
                for (unsigned i = 0; i < 16; ++i)
                    if (selected_keyword == keywords[i]) { state.action = i; break; }
            }
            if (layout == "MediumOptions") {
                result.reposition_menu = true;
                result.menu_position = {426.0f, 229.0f};
            }
        }
        state.prompt_initialized = true;
        result.title = "Press the key or button to use for "
            + std::string(original_controls_capture_actions.at(state.action));
    }
    const auto action = original_controls_capture_actions.at(state.action);
    // Single-bind entry rescans with FUN_00458620 at 00685a52; Config All
    // retains FUN_00458370's earlier sequence-priority result.
    const int key_code = state.config_all ? original_controls_sequence_key(keyboard)
                                         : original_controls_keyboard_code(keyboard);
    result.skipped = original_controls_skip(player, unsigned(keyboard_slots.at(player)),
        original_controls_pad_code(pad, true), key_code, action, tables);
    if (!result.skipped)
        result.update = original_controls_capture_update(player, keyboard_slots, pad, keyboard,
            state.config_all, action, used, tables, settings);
    if (state.config_all) {
        if (result.skipped || result.update.assignment.accepted) {
            ++state.action;
            state.waiting = true;
            state.prompt_initialized = false;
        }
        if (state.action != 16) return result;
        state.action = 0;
        state.prompt_initialized = false;
        state.config_all = false;
    } else {
        if (!result.skipped && !result.update.assignment.accepted) return result;
        state.action = 0;
        state.prompt_initialized = false;
        state.single_bind = false;
        state.waiting = true;
    }
    result.publication = original_controls_publish_tables(player, settings, tables);
    result.completed = true;
    return result;
}

} // namespace skullgirls
