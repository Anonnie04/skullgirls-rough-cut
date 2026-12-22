#pragma once

#include "original_controls_bindings.hpp"

namespace skullgirls {

// FUN_0066bfe0: exact keyword membership, before the optional PAD suffix.
inline bool original_controls_player_setting(std::string_view keyword) {
    constexpr std::string_view keywords[]{
        "OPT_STR_LP", "OPT_STR_MP", "OPT_STR_HP", "OPT_STR_LK", "OPT_STR_MK", "OPT_STR_HK",
        "OPT_STR_UP", "OPT_STR_DOWN", "OPT_STR_LEFT", "OPT_STR_RIGHT", "OPT_STR_START",
        "OPT_STR_SELECT", "OPT_STR_CNTRLR_SELECTION", "OPT_STR_GLYPH_SET",
        "OPT_STR_SHORTCUT1", "OPT_STR_SHORTCUT2", "OPT_STR_RIGHTSTICKASSIST"
    };
    for (const auto candidate : keywords) if (keyword == candidate) return true;
    return false;
}

struct OriginalControlsChoiceSelection {
    int index = -1;
    bool alternate_store = false;
    std::string read_key;
};

// FUN_0066c350. Row +e7 appends PAD; row +e6 chooses game+2afc rather
// than game+2aec. Missing/unmatched values return -1, leaving the caller's
// existing selected index intact. Duplicate choices select their first match.
inline OriginalControlsChoiceSelection original_controls_selected_choice(
        std::string_view keyword, bool pad_suffix, bool alternate_store, int player,
        const std::vector<std::string>& choices, const OriginalControlsSettings& settings,
        const OriginalControlsSettings& alternate_settings) {
    OriginalControlsChoiceSelection result;
    result.alternate_store = alternate_store;
    result.read_key = std::string(keyword);
    if (pad_suffix) result.read_key += "PAD";
    if (original_controls_player_setting(keyword)) result.read_key += std::to_string(player);
    const auto& source = alternate_store ? alternate_settings : settings;
    const auto found = source.find(result.read_key);
    if (found != source.end()) {
        for (unsigned i = 0; i < choices.size(); ++i) {
            if (choices[i] == found->second) { result.index = int(i); break; }
        }
    }
    return result;
}

struct OriginalControlsChoiceRow {
    int type = 1;
    std::string keyword;
    bool pad_suffix = false, alternate_store = false;
    std::vector<std::string> choices;
    int selected = 0;
};

// Selection pass of FUN_006740e0 (00674144..006741af), before rendering.
// Pane byte +45 suppresses the entire pass; only row types 1 and 5 query
// settings. Failed lookups preserve the existing selection, even out of range.
inline std::vector<OriginalControlsChoiceSelection> original_controls_refresh_choices(
        std::vector<OriginalControlsChoiceRow>& rows, bool refresh_disabled, int player,
        const OriginalControlsSettings& settings, const OriginalControlsSettings& alternate_settings) {
    std::vector<OriginalControlsChoiceSelection> reads;
    if (refresh_disabled) return reads;
    for (auto& row : rows) {
        if (row.type != 1 && row.type != 5) continue;
        auto selected = original_controls_selected_choice(row.keyword, row.pad_suffix,
            row.alternate_store, player, row.choices, settings, alternate_settings);
        if (selected.index != -1) row.selected = selected.index;
        reads.push_back(std::move(selected));
    }
    return reads;
}

} // namespace skullgirls
