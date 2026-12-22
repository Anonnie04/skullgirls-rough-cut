#pragma once

#include "original_controls_bindings.hpp"

namespace skullgirls {

struct OriginalControlBinding {
    bool gamepad = false;
    int code = 223;
};
using OriginalControlBindingTable = std::array<OriginalControlBinding, 20>;
struct OriginalControlBindingTables {
    // Indexed in original_controls_actions order, rather than native byte
    // layout (which interleaves punch/kick entries).
    std::array<OriginalControlBindingTable, 2> keyboard, pad;
};

// FUN_0052ffe0, including its player-zero-only conflict removal from the
// second keyboard table. Comparison is by code, without a device-flag test.
inline void original_controls_reset_keyboard_table(unsigned slot, OriginalControlBindingTables& tables) {
    constexpr int first[] = {38, 40, 37, 39, 38, 40, 37, 39,
        65, 83, 68, 90, 88, 67, 13, 70, 86, 71, 72, 66};
    auto& selected = tables.keyboard.at(slot);
    for (unsigned i = 0; i < 20; ++i)
        selected[i] = {false, slot == 0 ? first[i] : i == 11 ? 220 : i == 15 ? 221 : 223};
    if (slot != 0) return;
    for (const auto& first_binding : tables.keyboard[0])
        for (auto& second_binding : tables.keyboard[1])
            if (first_binding.code == second_binding.code) second_binding = {false, 223};
}

// FUN_0052f8b0. The settings strings are changed separately by FUN_00526220.
inline void original_controls_reset_pad_table(unsigned player, OriginalControlBindingTables& tables) {
    constexpr int codes[] = {0, 1, 2, 3, 25, 24, 22, 23,
        14, 15, 9, 12, 13, 17, 4, 5, 8, 16, 29, 28};
    auto& selected = tables.pad.at(player);
    for (unsigned i = 0; i < 20; ++i) selected[i] = {true, codes[i]};
}

// FUN_00526220. String settings are type 0 and save-enabled in the original
// store. Sync callbacks represent FUN_0052a520 and FUN_00527d50 respectively;
// they are required because resetting option strings alone is not this action.
// The caller supplies the keyboard slot from original DAT_00842628[player].
// Original valid player/table slots are 0/1; .at preserves checked host access.
template<class PublishTables, class ReloadTables>
inline std::vector<std::pair<std::string, std::string>> original_controls_restore_pad(
        unsigned player, unsigned keyboard_slot, OriginalControlsSettings& settings,
        OriginalControlBindingTables& tables, PublishTables&& publish_tables, ReloadTables&& reload_tables) {
    tables.pad.at(player);
    tables.keyboard.at(keyboard_slot);
    constexpr std::string_view keys[] = {
        "LPPAD", "MPPAD", "HPPAD", "LKPAD", "MKPAD", "HKPAD",
        "DPAD_UPPAD", "DPAD_DOWNPAD", "DPAD_LEFTPAD", "DPAD_RIGHTPAD",
        "ANALOG_UPPAD", "ANALOG_DOWNPAD", "ANALOG_LEFTPAD", "ANALOG_RIGHTPAD",
        "RIGHT_ANALOG_UPPAD", "RIGHT_ANALOG_DOWNPAD", "STARTPAD", "SELECTPAD",
        "SHORTCUT1PAD", "SHORTCUT2PAD", "MACRO1", "MACRO2", "RIGHTSTICKASSIST", "GLYPH_SET"
    };
    constexpr std::string_view values[] = {
        "Button 3", "Button 4", "Button 7", "Button 1", "Button 2", "Button 8",
        "DUp", "DDown", "DLeft", "DRight", "AUp", "ADown", "ALeft", "ARight",
        "RAUp", "RADown", "Button 10", "Button 9", "Button 5", "Button 6",
        "{lk}{mp}", "{mp}{hk}", "On", "AutoDetect"
    };
    std::vector<std::pair<std::string, std::string>> writes;
    for (unsigned i = 0; i < 24; ++i) {
        const auto key = "OPT_STR_" + std::string(keys[i]) + std::to_string(player);
        const std::string value(values[i]);
        settings[key] = value;
        writes.emplace_back(key, value);
    }
    original_controls_reset_keyboard_table(keyboard_slot, tables);
    original_controls_reset_pad_table(player, tables);
    publish_tables(0);
    publish_tables(1);
    reload_tables(0);
    reload_tables(1);
    return writes;
}

} // namespace skullgirls
