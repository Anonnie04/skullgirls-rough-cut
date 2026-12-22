#pragma once

#include <array>
#include <cstdint>
#include <vector>

namespace skullgirls {

// Original Windows input snapshots, not SDL button ordinals. Adapters must
// populate the native slots before using the button-configuration functors.
// Reference: SkullGirls.exe SHA-256
// c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509.
struct OriginalControlsPad {
    bool assigned = false;
    bool connected = false;
    std::array<float, 42> previous{}, current{};

    bool pressed(unsigned slot) const {
        return assigned && connected && previous[slot] < 0.5f && current[slot] >= 0.5f;
    }
};

// FUN_00454e70: button priority precedes directions, then the two trigger
// slots, analog directions and extended buttons. 41 is the native sentinel.
inline int original_controls_pad_code(const OriginalControlsPad& pad, bool directions) {
    for (unsigned i = 8; i < 18; ++i) if (pad.pressed(i)) return int(i);
    if (directions) {
        for (unsigned i = 0; i < 6; ++i) if (pad.pressed(i)) return int(i);
        if (pad.pressed(29)) return 29;
        if (pad.pressed(28)) return 28;
        for (unsigned i = 22; i < 26; ++i) if (pad.pressed(i)) return int(i);
        for (unsigned i = 30; i < 40; ++i) if (pad.pressed(i)) return int(i);
    }
    return 41;
}

// FUN_00686ba0, 00686d58..00686ed3: capture eligibility is deliberately
// distinct from code selection (slots 6/7 are eligible but not selected).
inline bool original_controls_pad_capture(const OriginalControlsPad& pad) {
    for (unsigned i = 0; i < 18; ++i) if (pad.pressed(i)) return true;
    for (unsigned i = 22; i < 26; ++i) if (pad.pressed(i)) return true;
    if (pad.pressed(29) || pad.pressed(28)) return true;
    for (unsigned i = 30; i < 40; ++i) if (pad.pressed(i)) return true;
    return false;
}

struct OriginalControlsKeyboard {
    std::array<std::int32_t, 225> previous{}, current{};
    bool pressed(unsigned key) const { return previous[key] == 0 && current[key] == 1; }
};

// FUN_00458620: scans every native virtual-key slot, including keys excluded
// by the capture eligibility predicate. Do not merge the two scans.
inline int original_controls_keyboard_code(const OriginalControlsKeyboard& keyboard) {
    for (unsigned i = 0; i <= 224; ++i) if (keyboard.pressed(i)) return int(i);
    return 224;
}

// FUN_00458150 and FUN_0051e8e0. The first range includes 58..64 as in the
// original; this is not a reconstructed alphanumeric-only predicate.
inline bool original_controls_keyboard_capture(const OriginalControlsKeyboard& keyboard) {
    for (unsigned i = 48; i <= 90; ++i) if (keyboard.pressed(i)) return true;
    for (unsigned i = 96; i <= 105; ++i) if (keyboard.pressed(i)) return true;
    for (unsigned i = 37; i <= 40; ++i) if (keyboard.pressed(i)) return true;
    constexpr unsigned others[] = {186, 188, 190, 191, 219, 220, 221, 222,
        13, 32, 33, 34, 36, 45, 107, 109, 111, 106, 160, 161, 162, 163, 46, 35, 20};
    for (auto key : others) if (keyboard.pressed(key)) return true;
    return false;
}

struct OriginalControlsUsedInput {
    bool gamepad;
    int code;
};

enum class OriginalControlsCaptureKind { None, Duplicate, Gamepad, Keyboard };
struct OriginalControlsCapture {
    OriginalControlsCaptureKind kind = OriginalControlsCaptureKind::None;
    int code = -1;
};

// FUN_00686ba0 from 00686d58 through the duplicate feedback / assignment
// handoffs. Config All records the input BEFORE assignment; a later assignment
// failure must not silently roll this back. A single-binding edit neither
// rejects duplicates nor extends this list (its assignment functor swaps them).
// The original branches on each record's device flag but compares the same
// numeric candidate in either branch. Do not add a device-kind equality test.
inline OriginalControlsCapture original_controls_capture(
        const OriginalControlsPad& pad, const OriginalControlsKeyboard& keyboard,
        bool config_all, std::vector<OriginalControlsUsedInput>& used) {
    const bool gamepad = original_controls_pad_capture(pad);
    if (!gamepad && !original_controls_keyboard_capture(keyboard)) return {};
    const int code = gamepad ? original_controls_pad_code(pad, true)
                             : original_controls_keyboard_code(keyboard);
    if (config_all) {
        for (const auto& prior : used)
            if (prior.code == code) return {OriginalControlsCaptureKind::Duplicate, code};
        used.push_back({gamepad, code});
    }
    return {gamepad ? OriginalControlsCaptureKind::Gamepad
                    : OriginalControlsCaptureKind::Keyboard, code};
}

} // namespace skullgirls
