#pragma once

#include "original_controls_defaults.hpp"

namespace skullgirls {

// FUN_005ea0d0: exchange the four D-pad/analog direction pairs. Other
// codes, including capture sentinels and right-stick directions, pass through.
inline int original_controls_direction_alias(int code) {
    switch (code) {
    case 0: return 25;
    case 1: return 24;
    case 2: return 22;
    case 3: return 23;
    case 25: return 0;
    case 24: return 1;
    case 22: return 2;
    case 23: return 3;
    default: return code;
    }
}

// FUN_006865f0. The caller supplies DAT_00842628[player] as keyboard_slot.
// Start skips only these four optional actions. Pad matching takes priority;
// the native function changes only the code, leaving the device flag intact.
// No settings publication, history mutation or disk save occurs here.
inline bool original_controls_skip(unsigned player, unsigned keyboard_slot,
        int pad_code, int keyboard_code, std::string_view action,
        OriginalControlBindingTables& tables) {
    const int pad_start = tables.pad.at(player)[14].code;
    const int key_start = tables.keyboard.at(keyboard_slot)[14].code;
    unsigned target;
    if (action == "Macro 1") target = 16;
    else if (action == "Macro 2") target = 17;
    else if (action == "Right Analog Up") target = 18;
    else if (action == "Right Analog Down") target = 19;
    else return false;
    if (pad_code == pad_start || original_controls_direction_alias(pad_code) == pad_start) {
        tables.pad[player][target].code = 10;
        return true;
    }
    if (keyboard_code == key_start) {
        tables.keyboard[keyboard_slot][target].code = 223;
        return true;
    }
    return false;
}

} // namespace skullgirls
