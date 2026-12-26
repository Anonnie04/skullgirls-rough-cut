#pragma once

#include "foit_effects.hpp"

namespace skullgirls {

// Explicit training choices and Cycle without held buttons start directly
// in the selected clip. Only an authored button link opts into pre-round input.
inline bool intro_button_link(const FoitEffectPlayback& body, unsigned held, unsigned dispatcher) {
    const unsigned buttons = (held >> 4) & 63u;
    if (!buttons || !body.table || body.table->transitions.size() <= dispatcher) return false;
    FoitInputHistory history{};
    history.front() = foit_input_sample(8, 0, buttons, 0);
    for (const auto& link : body.table->transitions[dispatcher]) {
        const auto& condition = link.condition;
        if (condition.steps.empty()) continue;
        const auto& keys = condition.steps.front().buttons;
        // Peacock's Car checks the synthesized Two Punch or Two Kick state.
        const auto last = body.table->entity_name == "Peacock" ? keys.end() : keys.begin() + 6;
        if (std::all_of(keys.begin(), last, [](auto b) { return b == 10; })) continue;
        if (match_foit_condition(condition, history, body.facing_right, body.state))
            return true;
    }
    return false;
}

inline bool filia_intro_held(const FoitEffectPlayback& body, unsigned held) {
    return body.table && body.table->entity_name == "Filia" && intro_button_link(body, held, 518);
}

inline unsigned intro_choice_start(const FoitEffectPlayback& body, unsigned held) {
    if (!(held & 0x3f0u) || !body.table) return 0;
    if (body.table->entity_name == "Filia") return filia_intro_held(body, held) ? 516u : 0u;
    const auto& names = body.table->names;
    for (unsigned start = 1; start + 2 < names.size(); ++start) {
        // Peacock's mixed punch/kick holds can reject every button link.
        // They still run the prelude and its authored random fallback.
        if (names[start] == "IntroPose" && names[start + 1] == "IntroPose_GetInput" &&
            names[start + 2] == "IntroPose_Choice" &&
            (intro_button_link(body, held, start + 2) || body.table->entity_name == "Peacock"))
            return start;
    }
    return 0;
}

inline void start_filia_choice(FoitEffectPlayback& body, unsigned side, std::uint32_t seed,
                               unsigned start = 516) {
    body.side = side;
    body.random_state = seed;
    // Swing and Flex use 3A to catch up inside multi-tick records.
    // Each immediate marker spends one timer tick, not the entire record.
    if (body.table->entity_name != "Filia") body.consume_immediate_ticks = true;
    body.state.variables[0x87] = 1.f;
    body.start(start);
}

inline void advance_filia_choice(FoitEffectPlayback& body, unsigned tick, unsigned held, float floor = 0.f) {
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
    if (body.table->entity_name == "Filia") body.advance({}, true);
    else body.advance({}, true, false, floor, &body.random_state);
}

}
