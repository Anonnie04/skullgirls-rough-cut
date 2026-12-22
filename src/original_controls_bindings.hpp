#pragma once

#include <array>
#include <map>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace skullgirls {

// FUN_00687a90/FUN_00689c20 collision traversal order, and FUN_00680260
// action-to-setting conversion. Right Analog actions intentionally have no
// keyword in this original conversion functor.
inline constexpr std::array<std::string_view, 20> original_controls_actions = {
    "D-Pad Up", "D-Pad Down", "D-Pad Left", "D-Pad Right",
    "Analog Up", "Analog Down", "Analog Left", "Analog Right",
    "Light Punch", "Medium Punch", "Hard Punch", "Light Kick", "Medium Kick", "Hard Kick",
    "Start Button", "Select Button", "Macro 1", "Macro 2", "Right Analog Up", "Right Analog Down"
};
inline constexpr std::array<std::string_view, 20> original_controls_keywords = {
    "OPT_STR_DPAD_UP", "OPT_STR_DPAD_DOWN", "OPT_STR_DPAD_LEFT", "OPT_STR_DPAD_RIGHT",
    "OPT_STR_ANALOG_UP", "OPT_STR_ANALOG_DOWN", "OPT_STR_ANALOG_LEFT", "OPT_STR_ANALOG_RIGHT",
    "OPT_STR_LP", "OPT_STR_MP", "OPT_STR_HP", "OPT_STR_LK", "OPT_STR_MK", "OPT_STR_HK",
    "OPT_STR_START", "OPT_STR_SELECT", "OPT_STR_SHORTCUT1", "OPT_STR_SHORTCUT2", "", ""
};
inline std::string original_controls_keyword(std::string_view action) {
    for (unsigned i = 0; i < original_controls_actions.size(); ++i)
        if (action == original_controls_actions[i]) return std::string(original_controls_keywords[i]);
    return {};
}

// FUN_006843f0 / FUN_006845e0 / FUN_006847e0, preserving unknown strings.
inline std::string original_controls_direction_key(std::string_view key, int form) {
    constexpr std::string_view generic[] = {"OPT_STR_UP", "OPT_STR_DOWN", "OPT_STR_LEFT", "OPT_STR_RIGHT"};
    for (unsigned i = 0; i < 4; ++i)
        if (key == original_controls_keywords[i] || key == original_controls_keywords[i + 4])
            return std::string(form == 0 ? generic[i] : original_controls_keywords[i + (form == 2 ? 4 : 0)]);
    return std::string(key);
}

// The long-label branch of FUN_00523560. Unknown virtual keys produce an
// empty string, not a synthesized key name. Short glyph tokens remain separate.
inline std::string original_controls_keyboard_label(unsigned code) {
    if ((code >= 0x30 && code <= 0x39) || (code >= 0x41 && code <= 0x5a))
        return std::string(1, char(code)) + " Key";
    if (code >= 0x60 && code <= 0x69) return std::string(1, char(code - 0x30)) + " NumPad Key";
    switch (code) {
    case 0: return "INVALID Key";
    case 13: return "Return Key";
    case 20: return "Caps Lock Key";
    case 32: return "Space Key";
    case 33: return "Page Up Key";
    case 34: return "Page Down Key";
    case 35: return "End Key";
    case 36: return "Home Key";
    case 37: return "Left Arrow Key";
    case 38: return "Up Arrow Key";
    case 39: return "Right Arrow Key";
    case 40: return "Down Arrow Key";
    case 45: return "Insert Key";
    case 46: return "Delete Key";
    case 106: return "Multiply Key";
    case 107: return "Add Key";
    case 109: return "Subtract Key";
    case 111: return "Divide Key";
    case 160: return "LShift Key";
    case 161: return "RShift Key";
    case 162: return "LCtrl Key";
    case 163: return "RCtrl Key";
    case 186: return "Semicolon Key";
    case 188: return "Comma Key";
    case 190: return "Period Key";
    case 191: return "Forward Slash Key";
    case 219: return "Left Brace Key";
    case 220: return "Back Slash Key";
    case 221: return "Right Brace Key";
    case 222: return "Quote Key";
    case 223: return "UNMAPPED Key";
    default: return {};
    }
}

using OriginalControlsSettings = std::map<std::string, std::string>;
struct OriginalControlsAssignment {
    bool accepted = false;
    std::vector<std::string> reads;
    std::vector<std::pair<std::string, std::string>> writes;
};

// FUN_00523180 uses native input slots, not sequential button numbers.
inline std::string original_controls_pad_label(unsigned code) {
    if (code >= 30 && code <= 39) return "Button " + std::to_string(code - 19);
    switch (code) {
    case 0: return "DUp";
    case 1: return "DDown";
    case 2: return "DLeft";
    case 3: return "DRight";
    case 4: return "Button 10";
    case 5: return "Button 9";
    case 8: return "Button 5";
    case 9: return "Button 7";
    case 10: return "UNMAPPED Button";
    case 12: return "Button 1";
    case 13: return "Button 2";
    case 14: return "Button 3";
    case 15: return "Button 4";
    case 16: return "Button 6";
    case 17: return "Button 8";
    case 22: return "ALeft";
    case 23: return "ARight";
    case 24: return "ADown";
    case 25: return "AUp";
    case 28: return "RADown";
    case 29: return "RAUp";
    case 40: return "INVALID Button";
    default: return {};
    }
}

// FUN_006840d0 and FUN_00684260. Only the four exact left-stick/D-pad
// names are converted; right-stick, button and unknown strings pass through.
inline std::string original_controls_pad_direction(std::string_view label, bool analog) {
    constexpr std::string_view dpad[] = {"DUp", "DDown", "DLeft", "DRight"};
    constexpr std::string_view stick[] = {"AUp", "ADown", "ALeft", "ARight"};
    for (unsigned i = 0; i < 4; ++i)
        if (label == (analog ? dpad[i] : stick[i])) return std::string(analog ? stick[i] : dpad[i]);
    return std::string(label);
}

// FUN_00687a90, copied from the pinned original documented in
// original_controls.hpp. Keep player and mapped keyboard slot distinct: the
// original uses the player suffix for horizontal directions and non-direction
// targets' final KEY writes, but the mapped slot for vertical directions.
// This updates the option strings only; applying/persisting them is a separate
// original call chain and must not be inferred from this function's success.
inline OriginalControlsAssignment original_controls_assign_keyboard(
        int player, int keyboard_slot, unsigned code, std::string_view action,
        OriginalControlsSettings& settings) {
    OriginalControlsAssignment result;
    if (!code) return result;
    const auto read = [&](const std::string& key) {
        result.reads.push_back(key);
        const auto found = settings.find(key);
        return found == settings.end() ? std::string{} : found->second;
    };
    const auto write = [&](const std::string& key, const std::string& value) {
        // FUN_0055f430 rejects keys lacking an option type. All keys generated
        // here either contain OPT_STR or are the original empty-key fallback.
        if (key.find("OPT_STR") == std::string::npos) return;
        result.writes.emplace_back(key, value);
        settings[key] = value;
    };
    const std::string side = std::to_string(player), slot = std::to_string(keyboard_slot);
    const auto key = original_controls_keyword(action);
    const auto old_value = read(key + "KEY" + slot);
    const auto value = original_controls_keyboard_label(code);
    const bool direction = !key.empty() && original_controls_direction_key(key, 0) != key;
    for (const auto candidate : original_controls_keywords) {
        const std::string other(candidate);
        if (read(other + "KEY" + slot) != value) continue;
        if (direction && !other.empty() && original_controls_direction_key(other, 0) != other) {
            write(original_controls_direction_key(other, 0) + side, old_value);
            write(original_controls_direction_key(other, 1) + "KEY" + slot, old_value);
            write(original_controls_direction_key(other, 2) + "KEY" + slot, old_value);
        } else {
            write(other + side, old_value);
            write(other + "KEY" + slot, old_value);
        }
        break;
    }
    if (direction) {
        const auto generic = original_controls_direction_key(key, 0);
        const auto& target_slot = generic == "OPT_STR_LEFT" || generic == "OPT_STR_RIGHT" ? side : slot;
        write(generic + side, value);
        write(original_controls_direction_key(key, 1) + "KEY" + target_slot, value);
        write(original_controls_direction_key(key, 2) + "KEY" + target_slot, value);
    } else {
        write(key + side, value);
        write(key + "KEY" + side, value);
    }
    result.accepted = true;
    return result;
}

// FUN_00689c20: pad assignment has its own value-alias conversion and uses
// the player suffix throughout. Do not apply the keyboard suffix conventions.
inline OriginalControlsAssignment original_controls_assign_pad(
        int player, unsigned code, std::string_view action, OriginalControlsSettings& settings) {
    OriginalControlsAssignment result;
    if (code == 40) return result;
    const auto read = [&](const std::string& key) {
        result.reads.push_back(key);
        const auto found = settings.find(key);
        return found == settings.end() ? std::string{} : found->second;
    };
    const auto write = [&](const std::string& key, const std::string& value) {
        if (key.find("OPT_STR") == std::string::npos) return;
        result.writes.emplace_back(key, value);
        settings[key] = value;
    };
    const std::string side = std::to_string(player);
    const auto key = original_controls_keyword(action);
    const auto old_value = read(key + "PAD" + side);
    const auto value = original_controls_pad_label(code);
    const bool direction = !key.empty() && original_controls_direction_key(key, 0) != key;
    for (const auto candidate : original_controls_keywords) {
        const std::string other(candidate);
        if (read(other + "PAD" + side) != value) continue;
        if (direction && !other.empty() && original_controls_direction_key(other, 0) != other) {
            const auto dpad = original_controls_pad_direction(old_value, false);
            write(original_controls_direction_key(other, 0) + side, dpad);
            write(original_controls_direction_key(other, 1) + "PAD" + side, dpad);
            write(original_controls_direction_key(other, 2) + "PAD" + side,
                  original_controls_pad_direction(old_value, true));
        } else {
            write(other + side, old_value);
            write(other + "PAD" + side, old_value);
        }
        break;
    }
    if (direction) {
        const auto dpad = original_controls_pad_direction(value, false);
        write(original_controls_direction_key(key, 0) + side, dpad);
        write(original_controls_direction_key(key, 1) + "PAD" + side, dpad);
        write(original_controls_direction_key(key, 2) + "PAD" + side,
              original_controls_pad_direction(value, true));
    } else {
        write(key + side, value);
        write(key + "PAD" + side, value);
    }
    result.accepted = true;
    return result;
}

// FUN_0052d480. This is only the keyboard part of Restore Defaults; it does
// not apply bindings, reset the pad, refresh the menu or save the settings.
// The nonzero-player branch deliberately leaves most keys unmapped.
inline std::vector<std::pair<std::string, std::string>> original_controls_restore_keyboard(
        int player, OriginalControlsSettings& settings) {
    constexpr std::string_view keys[] = {
        "DPAD_UP", "DPAD_DOWN", "DPAD_LEFT", "DPAD_RIGHT",
        "ANALOG_UP", "ANALOG_DOWN", "ANALOG_LEFT", "ANALOG_RIGHT",
        "RIGHT_ANALOG_UP", "RIGHT_ANALOG_DOWN", "LP", "MP", "HP", "LK", "MK", "HK",
        "START", "SELECT", "SHORTCUT1", "SHORTCUT2"
    };
    constexpr std::string_view first[] = {
        "Up Arrow Key", "Down Arrow Key", "Left Arrow Key", "Right Arrow Key",
        "Up Arrow Key", "Down Arrow Key", "Left Arrow Key", "Right Arrow Key",
        "H Key", "B Key", "A Key", "S Key", "D Key", "Z Key", "X Key", "C Key",
        "Return Key", "F Key", "V Key", "G Key"
    };
    std::vector<std::pair<std::string, std::string>> writes;
    for (unsigned i = 0; i < 20; ++i) {
        const auto key = "OPT_STR_" + std::string(keys[i]) + "KEY" + std::to_string(player);
        const std::string value(player == 0 ? first[i] :
            i == 13 ? "Back Slash Key" : i == 17 ? "Right Brace Key" : "UNMAPPED Key");
        settings[key] = value;
        writes.emplace_back(key, value);
    }
    return writes;
}

} // namespace skullgirls
