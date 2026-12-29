#pragma once

#include "cerebella.hpp"

namespace skullgirls {

struct ParasoulPlayback : CerebellaPlayback {
    static constexpr unsigned stand = 20, crouch = 21, normals = 110;
    static constexpr unsigned first_attack = 112, last_attack = 229;
    static constexpr unsigned down_mk_bounce = 142;

    ParasoulPlayback() {
        mirror_script_positions = true;
        // Shot and Egret links test 4c on diagonal and delayed finishes.
        // An absent value fails the comparison, unlike its initial zero.
        state.variables[0x4c] = 0.f;
        for (auto& bit:state.bits) bit=false;
        state.variables[0x44] = 1.0f;
        state.variables[0x8e] = 0.0f;
        state.variables[0x63] = state.variables[0x64] = 0.0f; // set-tear count and rotating tear slot
        throw_damage_slot = 0x73;
    }

    bool attacking() const { return move >= first_attack && move <= last_attack; }
    unsigned grab_successor() const { return move == 165 ? 167 : move == 174 ? 176 : 0; }

    void animate(const FoitMoveTable& moves) {animate(moves,[]{});}

    template<class Recheck>
    void animate(const FoitMoveTable& moves,Recheck recheck) {
        bind_defaults(moves);
        if(animate_movement(moves,stand,normals))return;
        const FoitRecordTimerTick timer_tick{state};
        // The move script runs before each entering record, including
        // j.MK_Float's immediate velocity clamp on the way to the dive.
        if (ticks) apply(moves.scripts.at(move));
        unsigned passes = 0;
        while (!ticks && passes++ < 32) {
            const auto& clip = moves.animations.at(move);
            if (record < clip.size()) {
                apply(moves.scripts.at(move));
                load_frame(clip[record++]);
                if(value(0x3a))recheck();
            } else {
                const auto target = transition(moves, move, [&](unsigned id) {
                    return (move >= 51 && move <= 68 && id >= 59 && id <= 86) ||
                        // EndBranch selects a fall using the sign of local horizontal velocity.
                        (move == 108 && (id == 98 || id == 100)) ||
                        (move == 138 && (id == 139 || id == 140)) || (move == 222 && id == 223);
                });
                const bool leaving_attack = attacking();
                start(target != move ? target : moves.successors.at(move));
                // The first Stand marker can take a held walking link in
                // the same update that finishes a charged attack.
                if (leaving_attack && move == stand &&
                    animate_movement(moves, stand, normals, MotionEntry::recovery_after_timers)) return;
            }
        }
        if (ticks) --ticks;
        state.variables[0x3a] = 0.0f;
        if (const auto& tick = moves.tick_overrides.at(move); tick) {
            const auto& frame = tick->frame;
            const auto execute = [&](const auto& data) {
                FoitAnimationFrame events{};
                events.script = data.script; events.sounds = data.sounds;
                visual.enter(events, state, inputs, facing_right);
                for (const auto& spawn : data.spawns)
                    visual.pending.push_back({0, &spawn, 0, 0, 1, false, state});
                apply(data.script);
                if (data.clear_hit) hit = nullptr;
                if (data.hit) { hit = &*data.hit; hit_resolved = false; }
            };
            if (match_foit_condition(tick->condition, inputs, facing_right, state)) execute(frame);
            for (const auto& variant : frame.variants) {
                if (!match_foit_condition(variant.condition, inputs, facing_right, state)) continue;
                execute(variant);
            }
        }
        state.variables[0x3a] = 0.0f;
        age = std::min(age + 1, static_cast<unsigned>(inputs.size()));
    }
};

}
