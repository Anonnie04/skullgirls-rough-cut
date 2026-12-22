#pragma once

#include "original_controls.hpp"
#include "original_controls_defaults.hpp"
#include "original_controls_skip.hpp"

namespace skullgirls {

// FUN_00453b60. Unknown names alias Light Punch in the native table.
inline unsigned original_controls_binding_index(std::string_view action) {
    constexpr std::string_view directions[] = {"Up", "Down", "Left", "Right"};
    for (unsigned i = 0; i < 4; ++i) if (action == directions[i]) return i;
    for (unsigned i = 0; i < original_controls_actions.size(); ++i)
        if (action == original_controls_actions[i]) return i;
    return 8;
}

// FUN_00454050 does not recognize the short direction names accepted by lookup.
inline std::string_view original_controls_partner_action(std::string_view action) {
    for (unsigned i = 0; i < 8; ++i)
        if (action == original_controls_actions[i]) return original_controls_actions[i ^ 4];
    return "NOTMAPPED";
}

// FUN_00457420: mutate native keyboard bindings before option-string assignment.
// DAT_00842628[player] is only an availability check here: the mutated table
// uses player, not the mapped slot. The output ownership flag is not cleared.
// The loop stops at the first same-player collision, so only earlier indices
// of the other player have been checked when a swap occurs. Such a swap stays
// applied even if that earlier check marked the input as owned.
inline int original_controls_map_keyboard(unsigned player, int keyboard_slot,
        std::string_view action, const OriginalControlsKeyboard& keyboard,
        bool& owned, OriginalControlBindingTables& tables) {
    if (keyboard_slot < 0) return 0;
    int code = 0;
    for (unsigned i = 1; i <= 224; ++i)
        if (keyboard.pressed(i)) { code = int(i); break; }
    if (!code) return 0;
    auto& selected = tables.keyboard.at(player);
    const auto old = selected[original_controls_binding_index(action)];
    bool direction = false;
    for (const auto& table : tables.keyboard)
        for (unsigned i = 0; i < 4; ++i)
            if (table[i].code == old.code) direction = true;
    for (unsigned i = 0; i < 20; ++i) {
        if (selected[i].code == code) {
            if (i < 8) {
                selected[i % 4] = old;
                selected[i % 4 + 4] = old;
            } else selected[i] = old;
            break;
        }
        if (tables.keyboard[1 - player][i].code == code) owned = true;
    }
    if (owned) return code;
    if (direction) {
        const auto partner = original_controls_partner_action(action);
        const bool dpad = action.find("D-Pad") != std::string_view::npos;
        selected[original_controls_binding_index(dpad ? action : partner)] = {false, code};
        selected[original_controls_binding_index(dpad ? partner : action)] = {false, code};
    } else selected[original_controls_binding_index(action)] = {false, code};
    return code;
}

// FUN_00454fb0. Its selection order differs from FUN_00454e70: analog
// directions precede right-stick inputs, and failure returns 40 rather than 41.
inline int original_controls_map_pad(unsigned player, std::string_view action,
        const OriginalControlsPad& pad, OriginalControlBindingTables& tables) {
    int code = 40;
    constexpr unsigned order[] = {8,9,10,11,12,13,14,15,16,17,0,1,2,3,4,5,
        22,23,24,25,29,28,30,31,32,33,34,35,36,37,38,39};
    for (auto i : order) if (pad.pressed(i)) { code = int(i); break; }
    if (code == 40) return code;
    auto& selected = tables.pad.at(player);
    const auto old = selected[original_controls_binding_index(action)];
    bool old_direction = false, new_direction = false;
    for (unsigned i = 0; i < 8; ++i) {
        if (selected[i].code == old.code) old_direction = true;
        if (selected[i].code == code) new_direction = true;
    }
    const auto is_dpad = [](int value) { return value >= 0 && value <= 3; };
    for (unsigned i = 0; i < 20; ++i) {
        if (selected[i].code != code && selected[i].code != original_controls_direction_alias(code)) continue;
        if (i < 8) {
            if (!old_direction) {
                selected[i % 4] = selected[i % 4 + 4] = old;
            } else if (is_dpad(old.code)) {
                selected[i % 4] = old;
                selected[i % 4 + 4] = {true, original_controls_direction_alias(old.code)};
            } else {
                selected[i % 4] = {true, original_controls_direction_alias(old.code)};
                selected[i % 4 + 4] = old;
            }
        } else selected[i] = !old_direction || is_dpad(old.code)
            ? old : OriginalControlBinding{true, original_controls_direction_alias(old.code)};
        break;
    }
    if (old_direction) {
        const auto partner = original_controls_partner_action(action);
        const bool dpad = action.find("D-Pad") != std::string_view::npos;
        const auto first = original_controls_binding_index(dpad ? action : partner);
        const auto second = original_controls_binding_index(dpad ? partner : action);
        selected[first] = {true, new_direction && !is_dpad(code) ? original_controls_direction_alias(code) : code};
        selected[second] = {true, new_direction && is_dpad(code) ? original_controls_direction_alias(code) : code};
    } else selected[original_controls_binding_index(action)] =
        {true, is_dpad(code) ? code : original_controls_direction_alias(code)};
    return code;
}

} // namespace skullgirls
