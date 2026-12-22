#pragma once

#include "original_controls_mapping.hpp"

namespace skullgirls {

// FUN_00454830: explicit pad-code assignment, not the capture-input mapper.
// Only actions 8..19 participate in swaps, and every numeric collision swaps.
inline int original_controls_map_pad_code(unsigned player, int assigned_pad,
        std::string_view action, int code, OriginalControlBindingTables& tables) {
    if (assigned_pad == -1) return 40;
    auto& selected = tables.pad.at(player);
    const auto old = selected[original_controls_binding_index(action)];
    for (unsigned i = 8; i < 20; ++i)
        if (selected[i].code == code) selected[i] = old;
    selected[original_controls_binding_index(action)] = {true, code};
    return code;
}

// FUN_00457bf0 checks DAT_00842000[player], including on the keyboard path.
// Same-player collision ends the ownership scan; prior ownership discoveries
// preserve any swap but return the old code without the final assignment.
inline int original_controls_map_keyboard_code(unsigned player, int assigned_pad,
        std::string_view action, int code, OriginalControlBindingTables& tables) {
    if (assigned_pad == -1) return 0;
    auto& selected = tables.keyboard.at(player);
    const auto old = selected[original_controls_binding_index(action)];
    bool direction = false, owned = false;
    for (const auto& table : tables.keyboard)
        for (unsigned i = 0; i < 4; ++i)
            if (table[i].code == old.code) direction = true;
    for (unsigned i = 0; i < 20; ++i) {
        if (selected[i].code == code) {
            if (i < 8) selected[i % 4] = selected[i % 4 + 4] = old;
            else selected[i] = old;
            break;
        }
        if (tables.keyboard[1 - player][i].code == code) owned = true;
    }
    if (owned) return old.code;
    if (direction) {
        const auto partner = original_controls_partner_action(action);
        const bool dpad = action.find("D-Pad") != std::string_view::npos;
        selected[original_controls_binding_index(dpad ? action : partner)] = {false, code};
        selected[original_controls_binding_index(dpad ? partner : action)] = {false, code};
    } else selected[original_controls_binding_index(action)] = {false, code};
    return code;
}

} // namespace skullgirls
