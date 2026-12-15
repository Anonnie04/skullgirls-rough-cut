#pragma once

#include "foit_effects.hpp"

namespace skullgirls {

// Explicit training choices and Cycle without held buttons start directly
// in the selected clip. Only an authored button link opts into pre-round input.
inline bool filia_intro_held(const FoitEffectPlayback& body, unsigned held) {
    const unsigned buttons = (held >> 4) & 63u;
    if (!buttons || !body.table || body.table->entity_name != "Filia" ||
        body.table->transitions.size() <= 518) return false;
    FoitInputHistory history{};
    history.front() = foit_input_sample(8, 0, buttons, 0);
    for (const auto& link : body.table->transitions[518]) {
        const auto& condition = link.condition;
        if (condition.steps.empty()) continue;
        const auto& keys = condition.steps.front().buttons;
        if (std::all_of(keys.begin(), keys.begin() + 6, [](auto b) { return b == 10; })) continue;
        if (match_foit_condition(condition, history, body.facing_right, body.state))
            return true;
    }
    return false;
}

inline void start_filia_choice(FoitEffectPlayback& body, unsigned side, std::uint32_t seed) {
    body.side = side;
    body.random_state = seed;
    body.state.variables[0x87] = 1.f;
    body.start(516);
}

inline void advance_filia_choice(FoitEffectPlayback& body, unsigned tick, unsigned held) {
    // The round controller raises slot 87 to 2 at clocks 10 and 40.
    // The actual choice and the handoff to the animation are FOIT links.
    if (tick == (body.side == 0 ? 10u : 40u)) body.state.variables[0x87] = 2.f;
    unsigned previous = 0;
    for (unsigned i = 0; i < 6; ++i) {
        const auto button = body.inputs.front().buttons[i];
        if (button == 0 || button == 3) previous |= 1u << i;
    }
    const unsigned buttons = (held >> 4) & 63u;
    std::move_backward(body.inputs.begin(), body.inputs.end() - 1, body.inputs.end());
    body.inputs.front() = foit_input_sample(8, buttons & ~previous, buttons, previous & ~buttons);
    body.advance({}, true);
}

}
