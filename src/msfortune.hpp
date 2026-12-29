#pragma once

#include "cerebella.hpp"

namespace skullgirls {

struct MsFortunePlayback : CerebellaPlayback {
    static constexpr unsigned stand = 21, crouch = 23, normals = 105;
    static constexpr unsigned first_attack = 107, last_attack = 218;

    MsFortunePlayback() {
        // Like the other FOIT actors, an additive write to position 0xa0
        // expresses displacement relative to the fighter's current facing.
        mirror_script_positions = true;
        for (unsigned bit = 10; bit <= 35; ++bit) state.bits[bit] = false;
        state.variables[0x44] = 1.0f;
        state.variables[0x8e] = 0.0f;
        state.bits[20] = true;
        move = 20;
        throw_damage_slot = 0x73;
    }

    bool attacking() const { return move >= first_attack && move <= last_attack; }
    unsigned grab_successor() const { return move == 139 ? (value(0xb0) ? 141u : 140u) : move == 148 ? 150u : 0; }

    void bind_categories(const FoitMoveTable& moves) {
        if (move < moves.categories.size()) state.move_categories = moves.categories[move];
        else state.move_categories.reset();
    }

    void animate(const FoitMoveTable& moves) { animate(moves, []{}); }

    template<class Recheck>
    void animate(const FoitMoveTable& moves, Recheck recheck) {
        bind_defaults(moves);
        if(animate_movement(moves,stand,normals))return;
        const FoitRecordTimerTick timer_tick{state};
        bind_categories(moves);
        // A held j.MK record can acquire contact during hitstop. Its
        // variant clamps upward velocity once on the next active tick.
        // Headsplosion samples and toggles bit 20 while the invisible
        // start and wait records are held. The head reads it each scan.
        if (ticks && record && (move == 130 || move == 210 || move == 211))
            load_frame(moves.animations[move].at(record - 1), true);
        unsigned passes = 0;
        while (!ticks && passes++ < 32) {
            const auto& clip = moves.animations.at(move);
            if (record < clip.size()) {
                load_frame(clip[record++]);
                if (value(0x3a)) {
                    // HeadRecall_Loop's immediate record changes A8 from
                    // -1 to 0. The original scans its ordered attach/cancel
                    // links again before displaying the following record.
                    if (move == 161) {
                        const auto next = transition(moves, move, [](unsigned id) {
                            return id == 163 || id == 162;
                        });
                        if (next != move) { apply(moves.scripts.at(move)); start(next); bind_categories(moves); }
                    }
                    recheck();
                }
            } else {
                const auto target = transition(moves, move, [&](unsigned id) {
                    return (move >= 55 && move <= 72 && id >= 63 && id <= 84) ||
                        (move == 110 && id == 111) || (move == 116 && id == 117) ||
                        (move == 157 && id == 164) || (move == 161 && id == 163) ||
                        (move == 206 && (id == 207 || id == 208)) || (move == 211 && id == 212);
                });
                // Headsplosion reaches Burst_To_Ground through the fall
                // loop. Its immediate successor is the normal landing.
                const bool recover = attacking() || move == 424;
                start(target != move ? target : moves.successors.at(move));
                if (recover && animate_movement(moves, stand, normals, MotionEntry::recovery_after_timers)) return;
                bind_categories(moves);
            }
        }
        if (ticks) --ticks;
        state.variables[0x3a] = 0.0f;
        apply(moves.scripts.at(move));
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
