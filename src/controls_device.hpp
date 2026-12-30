#pragma once

#include "controller_input.hpp"
#include "controls_profile.hpp"
#include <algorithm>
#include <bitset>
#include <cmath>

namespace skullgirls {

// SDL's stable logical buttons -> the original 42-slot input bank. Native
// 0051EF00 stores XInput button bits in slots 0..15, triggers in 16/17,
// signed sticks in 18..21, and their positive directional halves in 22..29.
// SDL's Y axis points down; the native signed Y slots point up. Normalize
// signed endpoints as in the original DirectInput path before splitting.
inline std::array<float, 42> controls_native_slots(const ControllerSample& sample) {
    std::array<float, 42> result{};
    if (!sample.connected) return result;
    constexpr int buttons[] = {12, 13, 14, 15, 5, -1, 4, 6, 7, 8, 9, 0, 1, 2, 3};
    for (unsigned i = 0; i < std::size(buttons); ++i)
        if (buttons[i] >= 0 && (sample.buttons & (1u << i))) result[buttons[i]] = 1.f;
    // Generic additional buttons use the native Button 11..20 slots.
    for (unsigned i = 15; i < 25; ++i)
        if (sample.buttons & (1u << i)) result[i + 15] = 1.f;
    const auto axis = [](short value) { return value > 0 ? float(value) / 32767.f : float(value) / 32768.f; };
    result[16] = std::max(0.f, axis(sample.axes[4]));
    result[17] = std::max(0.f, axis(sample.axes[5]));
    result[18] = axis(sample.axes[0]);
    result[19] = -axis(sample.axes[1]);
    result[20] = axis(sample.axes[2]);
    result[21] = -axis(sample.axes[3]);
    for (unsigned axis_index = 0; axis_index < 4; ++axis_index) {
        const auto value = result[18 + axis_index];
        result[22 + axis_index * 2] = std::max(0.f, -value);
        result[23 + axis_index * 2] = std::max(0.f, value);
    }
    return result;
}

struct ConfiguredControllerFrame : ControllerFrame {
    bool start_pressed = false, select_pressed = false;
};

// Device-choice uses fixed native buttons, independent of each player's
// gameplay bindings. Host focus/reconnect guards require a neutral sample.
struct ControllerChoiceSnapshot {
    OriginalControlsPad pad;
    bool armed=false;
    std::uint32_t instance_id=0;
    void update(const ControllerSample& sample,bool focused) {
        if(!sample.connected||!pad.connected||sample.instance_id!=instance_id)armed=false;
        instance_id=sample.instance_id;
        pad.previous=pad.current;
        pad.assigned=pad.connected=sample.connected;
        const auto current=controls_native_slots(sample);
        if(!focused||!sample.connected) {armed=false;pad.previous=pad.current={};return;}
        if(!armed) {
            armed=std::none_of(current.begin(),current.end(),[](float value){return std::abs(value)>=0.5f;})&&!sample.buttons;
            pad.previous=pad.current={};return;
        }
        pad.current=current;
    }
};

// Host key events retain the native VK bank. Snapshot boundaries are explicit
// so Controls can consume simultaneous presses once per update, while combat
// can preserve short taps between simulation frames.
struct ConfiguredKeyboard {
    OriginalControlsKeyboard state;
    std::array<bool,225> blocked{};
    std::bitset<225> presses;
    void event(unsigned key, bool down, bool repeated=false) {
        if (key >= state.current.size()) return;
        if (!down) blocked[key] = false;
        if (down && (blocked[key] || (repeated && !state.current[key]))) return;
        if (down && !repeated) presses.set(key);
        state.current[key] = down ? 1 : 0;
    }
    // Gallery and Replay sample both players after the host drains key events.
    // Expose only presses already released so they never become held inputs.
    bool released_taps(OriginalControlsKeyboard& taps) const {
        if (presses.none()) return false;
        bool any = false;
        for (unsigned key = 0; key < presses.size(); ++key)
            if (presses[key] && !state.current[key]) { taps.current[key] = 1; any = true; }
        return any;
    }
    void next_frame() { state.previous = state.current; presses.reset(); }
    void inhibit_held() {
        for(unsigned key=0;key<blocked.size();++key)blocked[key]=blocked[key]||state.current[key]!=0;
        state={};presses.reset();
    }
    void clear() { state = {}; blocked = {}; presses.reset(); }
};

// Raw native snapshots also feed the original Controls capture routines.
// Arming/repeat are host focus/navigation rules retained from ControllerMapper.
// Suppress capture edges too until a neutral sample arms the device again.
struct ConfiguredControllerMapper {
    OriginalControlsPad pad;
    unsigned previous = 0, navigation_ticks = 0;
    std::uint32_t buttons = 0;
    std::uint32_t instance_id = 0;
    bool connected = false, armed = false, start = false, select = false;

    void inhibit() {
        armed = start = select = false;
        previous = buttons = navigation_ticks = 0;
        pad.previous = pad.current = {};
    }

    ConfiguredControllerFrame update(const ControllerSample& sample, bool focused,
            const ControlsProfile& profile, unsigned side) {
        ConfiguredControllerFrame out;
        const bool replaced=connected&&sample.connected&&sample.instance_id!=instance_id;
        out.disconnected = connected && (!sample.connected||replaced);
        if(replaced)inhibit();
        instance_id=sample.instance_id;
        connected = sample.connected;
        pad.previous = pad.current;
        pad.assigned = pad.connected = sample.connected;
        pad.current = controls_native_slots(sample);
        if (!focused || !sample.connected) { inhibit(); return out; }
        const auto mapped = profile.input(side, pad, {});
        if (!armed) {
            pad.previous = pad.current;
            if (!mapped.held && !mapped.start && !mapped.select && !sample.buttons) armed = true;
            previous = mapped.held;
            start = mapped.start;
            select = mapped.select;
            buttons = sample.buttons;
            return out;
        }
        out.held = mapped.held;
        out.pressed = mapped.held & ~previous;
        out.start_pressed = mapped.start && !start;
        out.select_pressed = mapped.select && !select;
        out.buttons_pressed = sample.buttons & ~buttons;
        if ((mapped.held & 15) != (previous & 15)) navigation_ticks = 0;
        else if (mapped.held & 15) {
            ++navigation_ticks;
            if (navigation_ticks >= 18 && (navigation_ticks - 18) % 6 == 0) out.pressed |= mapped.held & 15;
        }
        previous = mapped.held;
        start = mapped.start;
        select = mapped.select;
        buttons = sample.buttons;
        return out;
    }
};

} // namespace skullgirls
