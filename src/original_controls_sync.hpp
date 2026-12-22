#pragma once

#include "original_controls_defaults.hpp"

namespace skullgirls {

// FUN_005222b0: exact long keyboard names only; missing/unrecognized is zero.
// The long-name table is copied from FUN_00523560 in the bindings header.
inline int original_controls_parse_keyboard(std::string_view text) {
    if (text.empty()) return 0;
    for (unsigned code = 0; code <= 223; ++code)
        if (original_controls_keyboard_label(code) == text) return int(code);
    return 0;
}

// FUN_00521a10: both authored glyph tokens and long pad names. Unknown text
// maps to 40 (INVALID Button), which differs from capture's sentinel 41.
inline int original_controls_parse_pad(std::string_view text) {
    constexpr std::pair<std::string_view, int> aliases[] = {
        {"{btn1}", 12}, {"{btn2}", 13}, {"{btn3}", 14}, {"{btn4}", 15},
        {"{l1}", 8}, {"{l2}", 16}, {"{r1}", 9}, {"{r2}", 17},
        {"{dpad_up}", 0}, {"{dpad_down}", 1}, {"{dpad_left}", 2}, {"{dpad_right}", 3},
        {"{analog_up}", 25}, {"{analog_down}", 24}, {"{analog_left}", 22}, {"{analog_right}", 23},
        {"{select}", 5}, {"{start}", 4}
    };
    for (const auto& [name, code] : aliases) if (text == name) return code;
    if (!text.empty()) for (unsigned code = 0; code <= 40; ++code)
        if (original_controls_pad_label(code) == text) return int(code);
    return 40;
}

inline std::string original_controls_storage_keyword(unsigned action) {
    if (action == 18) return "OPT_STR_RIGHT_ANALOG_UP";
    if (action == 19) return "OPT_STR_RIGHT_ANALOG_DOWN";
    return std::string(original_controls_keywords.at(action));
}

// FUN_0052a520 publishes both native tables into their PAD/KEY option strings.
// It is not a device-application or disk-save function.
inline std::vector<std::pair<std::string, std::string>> original_controls_publish_tables(
        unsigned player, OriginalControlsSettings& settings, const OriginalControlBindingTables& tables) {
    constexpr unsigned order[] = {0, 1, 2, 3, 4, 5, 6, 7, 18, 19, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17};
    std::vector<std::pair<std::string, std::string>> writes;
    for (bool pad : {true, false}) {
        const auto& bank = (pad ? tables.pad : tables.keyboard).at(player);
        for (auto action : order) {
            const auto key = original_controls_storage_keyword(action) + (pad ? "PAD" : "KEY") + std::to_string(player);
            const auto value = pad ? original_controls_pad_label(unsigned(bank[action].code))
                                   : original_controls_keyboard_label(unsigned(bank[action].code));
            settings[key] = value;
            writes.emplace_back(key, value);
        }
    }
    return writes;
}

// FUN_00527d50 reuses one string across all 40 reads. FUN_0055f850 leaves
// that string unchanged on a missing key, even across the KEY/PAD boundary.
// Do not replace missing rows with empty strings or independent defaults.
inline std::vector<std::string> original_controls_reload_tables(
        unsigned player, const OriginalControlsSettings& settings, OriginalControlBindingTables& tables) {
    constexpr unsigned keyboard_order[] = {0, 1, 2, 3, 4, 5, 6, 7, 18, 19, 8, 11, 9, 12, 10, 13, 14, 15, 16, 17};
    constexpr unsigned pad_order[] = {0, 1, 2, 3, 4, 5, 6, 7, 18, 19, 14, 15, 8, 11, 9, 12, 10, 13, 16, 17};
    std::string text;
    std::vector<std::string> reads;
    for (bool pad : {false, true}) {
        auto& bank = (pad ? tables.pad : tables.keyboard).at(player);
        const auto* order = pad ? pad_order : keyboard_order;
        for (unsigned i = 0; i < 20; ++i) {
            const auto action = order[i];
            const auto key = original_controls_storage_keyword(action) + (pad ? "PAD" : "KEY") + std::to_string(player);
            reads.push_back(key);
            const auto found = settings.find(key);
            if (found != settings.end()) text = found->second;
            bank[action] = {pad, pad ? original_controls_parse_pad(text) : original_controls_parse_keyboard(text)};
        }
    }
    return reads;
}

// Complete the four synchronization calls in FUN_00526220 using the copied
// functions above. OS input adapters, authored UI and disk persistence remain
// separate consumers of this option/table state.
inline OriginalControlsAssignment original_controls_restore_and_sync(
        unsigned player, unsigned keyboard_slot, OriginalControlsSettings& settings,
        OriginalControlBindingTables& tables) {
    OriginalControlsAssignment result;
    auto initial = original_controls_restore_pad(player, keyboard_slot, settings, tables,
        [&](unsigned side) {
            auto writes = original_controls_publish_tables(side, settings, tables);
            result.writes.insert(result.writes.end(), writes.begin(), writes.end());
        }, [&](unsigned side) {
            auto reads = original_controls_reload_tables(side, settings, tables);
            result.reads.insert(result.reads.end(), reads.begin(), reads.end());
        });
    result.writes.insert(result.writes.begin(), initial.begin(), initial.end());
    result.accepted = true;
    return result;
}

} // namespace skullgirls
