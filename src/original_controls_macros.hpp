#pragma once

#include <array>
#include <set>
#include <string>
#include <string_view>
#include <vector>
#include "original_controls_bindings.hpp"

namespace skullgirls {

inline constexpr std::array<std::string_view, 6> original_controls_macro_tokens{
    "lp", "mp", "hp", "lk", "mk", "hk"
};

// FUN_00523ba0: copy to a NUL-terminated buffer, strtok on '}', discard
// each token's first byte without validating '{', then insert exact names.
inline std::set<unsigned> original_controls_parse_macro(std::string_view text) {
    text = text.substr(0, text.find('\0'));
    std::set<unsigned> buttons;
    while (!text.empty()) {
        const auto start = text.find_first_not_of('}');
        if (start == std::string_view::npos) break;
        text.remove_prefix(start);
        const auto end = text.find('}');
        const auto token = text.substr(0, end).substr(1);
        for (unsigned i = 0; i < original_controls_macro_tokens.size(); ++i)
            if (token == original_controls_macro_tokens[i]) buttons.insert(i);
        if (end == std::string_view::npos) break;
        text.remove_prefix(end + 1);
    }
    return buttons;
}

// FUN_00523e50: ascending set traversal, omitting any value outside 0..5.
inline std::string original_controls_format_macro(const std::set<unsigned>& buttons) {
    std::string result;
    for (const auto button : buttons)
        if (button < original_controls_macro_tokens.size())
            result += "{" + std::string(original_controls_macro_tokens[button]) + "}";
    return result;
}

struct OriginalControlsMacroEditState {
    bool started = false, waiting = false, handler_dirty = false, pane_dirty = false;
    int highlight = -1;
};
struct OriginalControlsMacroEditResult {
    bool edited = false, changed = false;
    std::string read_key, value;
};

struct OriginalControlsMacroBindings {
    std::array<std::array<std::vector<unsigned>, 2>, 2> pad, keyboard;
};

// FUN_004560c0: replace the pad combination, but append to the keyboard
// combination. Preserve this asymmetry, including an empty-set publication.
inline void original_controls_publish_macro(unsigned player, unsigned macro,
        const std::set<unsigned>& buttons, OriginalControlsMacroBindings& bindings) {
    auto& pad = bindings.pad[player][macro];
    auto& keyboard = bindings.keyboard[player][macro];
    pad.clear();
    for (const auto button : buttons) {
        pad.push_back(button);
        keyboard.push_back(button);
    }
}

// FUN_00684a50, selected shortcut-row edit branch (00684ce5..00685368).
// Called after the outer pane/capture/release gates and input selection.
// A 0..5 attack takes priority over a shortcut-button clear request.
// highlight is the ChoiceHighlightOn animation result (frames 10..39).
inline OriginalControlsMacroEditResult original_controls_edit_macro(unsigned player,
        unsigned macro, int attack, bool shortcut_pressed, int highlight,
        OriginalControlsMacroEditState& state, OriginalControlsSettings& settings,
        OriginalControlsMacroBindings& bindings) {
    OriginalControlsMacroEditResult result;
    const bool add = attack >= 0 && attack <= 5;
    if (!add && !shortcut_pressed) return result;
    const bool fresh = !state.started || !add;
    state.started = true;
    result.edited = true;
    result.read_key = std::string(macro == 0 ? "OPT_STR_MACRO1" : "OPT_STR_MACRO2") + std::to_string(player);
    const auto found = settings.find(result.read_key);
    std::string previous = found == settings.end() ? "" : found->second;
    if (previous == "-999") previous = macro == 0 ? "{lk}{mp}" : "{mp}{hk}";
    auto buttons = fresh ? std::set<unsigned>{} : original_controls_parse_macro(previous);
    if (add) buttons.insert(unsigned(attack));
    state.highlight = highlight;
    result.value = original_controls_format_macro(buttons);
    if (result.value != previous) {
        result.changed = true;
        original_controls_publish_macro(player, macro, buttons, bindings);
        settings[result.read_key] = result.value;
        state.handler_dirty = state.pane_dirty = state.waiting = true;
    }
    return result;
}

} // namespace skullgirls
