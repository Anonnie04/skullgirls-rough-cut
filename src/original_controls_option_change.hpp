#pragma once

#include "original_controls_choices.hpp"

namespace skullgirls {

enum class OriginalControlsDisplayOption { GlyphSet, RightStickAssist };

struct OriginalControlsOptionChange {
    bool accepted = false;
    // Ordered requests to the original scene/settings/audio services.
    std::vector<std::pair<std::string, std::string>> events;
};

// FUN_00678090, Controls handler kind 15, Setting rows for these two keywords.
// Other row kinds, binding/shortcut remaps and narration need their own paths.
// The caller supplies whether this row has a visible authored scene instance.
inline OriginalControlsOptionChange original_controls_change_display_option(
        OriginalControlsDisplayOption option, OriginalControlsChoiceRow& row,
        unsigned requested, int player, int input_kind, bool visible, bool restart_required,
        bool& restart_dirty, bool& handler_dirty, bool& pane_dirty,
        OriginalControlsSettings& settings, OriginalControlsSettings& alternate_settings) {
    OriginalControlsOptionChange result;
    if (requested == unsigned(row.selected) || requested >= row.choices.size()) {
        if (input_kind != 2) result.events.emplace_back("audio", "MenuSelectEnd");
        return result;
    }
    result.accepted = true;
    if (restart_required) restart_dirty = true;
    const auto& value = row.choices[requested];
    if (visible) {
        result.events.emplace_back("animation", row.selected < int(requested) ? "ChoiceRight" : "ChoiceLeft");
        result.events.emplace_back("localized-text", value);
    }
    std::string key = option == OriginalControlsDisplayOption::GlyphSet
        ? "OPT_STR_GLYPH_SET" : "OPT_STR_RIGHTSTICKASSIST";
    if (row.pad_suffix) key += "PAD";
    key += std::to_string(player);
    (row.alternate_store ? alternate_settings : settings)[key] = value;
    result.events.emplace_back("write", key);
    row.selected = int(requested);
    if (visible) {
        // Last-choice test precedes first-choice test, including single-choice rows.
        result.events.emplace_back("animation", requested == row.choices.size() - 1 ? "HideRArrow" : "ShowRArrow");
        result.events.emplace_back("animation", requested == row.choices.size() - 1 || requested != 0 ? "ShowLArrow" : "HideLArrow");
    }
    handler_dirty = pane_dirty = true;
    result.events.emplace_back("audio", "MenuSelectH");
    return result;
}

} // namespace skullgirls
