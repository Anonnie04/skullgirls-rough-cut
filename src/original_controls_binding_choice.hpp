#pragma once

#include "original_controls_option_change.hpp"
#include "original_controls_direct_mapping.hpp"
#include "original_controls_sync.hpp"
#include <functional>
#include <stdexcept>

namespace skullgirls {

// FUN_00521350 returns keyboard for every string outside its exact pad list,
// including INVALID Button, UNMAPPED Button, empty and unknown strings.
inline bool original_controls_choice_is_keyboard(std::string_view value) {
    const int pad = original_controls_parse_pad(value);
    return pad == 40 || pad == 10;
}

// FUN_0067fd00. Macro/Right Analog setting names are not recognized here.
inline std::string_view original_controls_choice_action(std::string_view keyword) {
    constexpr std::string_view directions[] = {"OPT_STR_UP", "OPT_STR_DOWN", "OPT_STR_LEFT", "OPT_STR_RIGHT"};
    for (unsigned i = 0; i < 4; ++i) if (keyword == directions[i]) return original_controls_actions[i];
    for (unsigned i = 0; i < 18; ++i)
        if (keyword == original_controls_keywords[i]) return original_controls_actions[i];
    return {};
}

// FUN_00682fe0: the subset which takes the explicit-code remapping branch.
inline bool original_controls_remappable_setting(std::string_view keyword) {
    for (unsigned i = 8; i < 18; ++i) if (keyword == original_controls_keywords[i]) return true;
    return keyword == "OPT_STR_UP" || keyword == "OPT_STR_DOWN"
        || keyword == "OPT_STR_LEFT" || keyword == "OPT_STR_RIGHT";
}

// FUN_00678090, handler kind 15 / setting rows, ordinary choice presentation.
// apply_settings and refresh_choices are the FUN_005b9800 / FUN_006740e0 service
// boundaries. They execute while pane+67 is set and before selected is updated.
// This copies callback orchestration, not those services' implementations.
struct OriginalControlsBindingChoiceResult : OriginalControlsOptionChange {
    std::vector<std::pair<std::string, std::string>> writes;
};

inline OriginalControlsBindingChoiceResult original_controls_change_binding_choice(
        OriginalControlsChoiceRow& row, unsigned requested, unsigned player, int input_kind,
        bool visible, bool restart_required, bool& restart_dirty, bool& handler_dirty,
        bool& pane_dirty, bool& remapping, const std::array<int, 2>& assigned_pads,
        const std::array<int, 2>& keyboard_slots, OriginalControlBindingTables& tables,
        OriginalControlsSettings& settings, OriginalControlsSettings& alternate_settings,
        const std::function<void()>& apply_settings, const std::function<void(unsigned)>& refresh_choices) {
    if (!original_controls_remappable_setting(row.keyword))
        throw std::invalid_argument("Binding-choice callback requires an original remappable keyword");
    OriginalControlsBindingChoiceResult result;
    if (requested == unsigned(row.selected) || requested >= row.choices.size()) {
        if (input_kind != 2) result.events.emplace_back("audio", "MenuSelectEnd");
        return result;
    }
    result.accepted = true;
    if (restart_required) restart_dirty = true;
    const std::string value = row.choices[requested];
    if (visible) {
        result.events.emplace_back("animation", row.selected < int(requested) ? "ChoiceRight" : "ChoiceLeft");
        result.events.emplace_back("raw-text", value);
    }
    const auto key = row.keyword + (row.pad_suffix ? "PAD" : "") + std::to_string(player);
    (row.alternate_store ? alternate_settings : settings)[key] = value;
    result.events.emplace_back("write", key);
    result.writes.emplace_back(key, value);
    if (!remapping) {
        const auto action = original_controls_choice_action(row.keyword);
        const bool keyboard = original_controls_choice_is_keyboard(value);
        remapping = true;
        if (keyboard) {
            const unsigned slot = unsigned(keyboard_slots.at(player));
            original_controls_map_keyboard_code(slot, assigned_pads.at(slot), action,
                original_controls_parse_keyboard(value), tables);
        } else {
            original_controls_map_pad_code(player, assigned_pads.at(player), action,
                original_controls_parse_pad(value), tables);
        }
        // FUN_0052a520 always publishes to game+2afc, independently of row+e6.
        for (const auto& write : original_controls_publish_tables(player, alternate_settings, tables)) {
            result.events.emplace_back("write", write.first);
            result.writes.push_back(write);
        }
        result.events.emplace_back("apply-settings", "");
        apply_settings();
        result.events.emplace_back("refresh-choices", std::to_string(player));
        refresh_choices(player);
        remapping = false;
    }
    row.selected = int(requested);
    if (visible) {
        result.events.emplace_back("animation", requested == row.choices.size() - 1 ? "HideRArrow" : "ShowRArrow");
        result.events.emplace_back("animation", requested == row.choices.size() - 1 || requested != 0 ? "ShowLArrow" : "HideLArrow");
    }
    handler_dirty = pane_dirty = true;
    result.events.emplace_back("audio", "MenuSelectH");
    return result;
}

} // namespace skullgirls
