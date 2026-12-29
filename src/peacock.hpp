#pragma once

#include "cerebella.hpp"

namespace skullgirls {

// Shared FOIT record/script mechanics; Peacock keeps her own move indices.
struct PeacockPlayback : CerebellaPlayback {
    static constexpr unsigned stand = 20, crouch = 21, normals = 118;
    static constexpr unsigned first_attack = 120, last_attack = 219;

    bool attacking() const { return move >= first_attack && move <= last_attack; }

    PeacockPlayback() {
        mirror_script_positions=true;
        // The native flag words start clear. Goodfellas signals its bomb
        // through bit 20, and the shadow reads flags outside bits 22-27.
        for (auto& bit:state.bits) bit=false;
        // Taunt primes the next large item. Its landing sequence consumes
        // this slot after the shadow passes it on to the falling object.
        state.variables[0x63]=0.f;
        state.variables[0x44] = 1.0f;
        throw_damage_slot = 0x73;
    }

    unsigned spent_meter = 0;

    unsigned grab_successor() const { return move == 147 ? 148 : move == 157 ? 159 : 0; }

    void animate(const FoitMoveTable& moves) {animate(moves,[]{});}

    template<class Recheck>
    void animate(const FoitMoveTable& moves,Recheck recheck) {
        bind_defaults(moves);
        if(animate_movement(moves,stand,normals))return;
        const FoitRecordTimerTick timer_tick{state};
        // The Argus beam builds consecutive segments on seven immediate
        // passes. Its barrage then decrements the counter on each real tick.
        for (unsigned pass=0;pass<500;++pass) {
            const auto& clip = moves.animations.at(move);
            if (!ticks && record>=clip.size()) {
                const auto target = transition(moves, move, [&](unsigned id) {
                    return ((move == 52 || move == 53 || move == 64 || move == 66 || move == 69) &&
                        id >= 60 && id <= 87) || (move == 204 && id == 205) ||
                        (move == 209 && id == 210) || (move == 149 && id == 208);
                });
                if (move == 149 && target == 208) spent_meter += 3;
                const bool leaving_attack = attacking();
                start(target != move ? target : moves.successors.at(move));
                // At the end of an attack the original scans Stand's
                // links before displaying its first animation record.
                if (leaving_attack && move == stand) recheck();
                // On a crouching return, the recovery marker can select
                // TurnStanding before the off-screen exit is evaluated.
                const auto entry = leaving_attack && move == crouch && !value(0x1b) ?
                    MotionEntry::recovery_after_timers : MotionEntry::successor_after_timers;
                if (animate_movement(moves, stand, normals, entry)) return;
                continue;
            }
            if (move<moves.categories.size()) state.move_categories=moves.categories[move];
            if (!ticks) ++record;
            state.variables[0x96]=0.0f;
            state.variables[0x3d]=0.f;
            apply(moves.scripts.at(move));
            load_frame(clip[record-1],true);
            apply_tick(moves);
            if (ticks) --ticks;
            if (!value(0x3a)) break;
            // 0049a7f0 calls 004985c0 with no new sample before the
            // next immediate record. Bang can enable another shot here.
            recheck();
        }
        state.variables[0x3a] = 0.0f;
        age = std::min(age + 1, static_cast<unsigned>(inputs.size()));
    }

    void apply_tick(const FoitMoveTable& moves) {
        if (const auto& tick = moves.tick_overrides.at(move); tick) {
            const auto& frame = tick->frame;
            const auto present=[&](const auto& data) {
                FoitAnimationFrame events{};events.script=data.script;events.sounds=data.sounds;
                visual.enter(events,state,inputs,facing_right);
                for(const auto& spawn:data.spawns)visual.pending.push_back({0,&spawn,0,0,1,false,state});
            };
            if (match_foit_condition(tick->condition,inputs,facing_right,state)) {
                apply(frame.script);
                if (frame.clear_hit) hit = nullptr;
                if (frame.hit) { hit = &*frame.hit; hit_resolved = false; }
                present(frame);
            }
            for (const auto& variant : frame.variants) {
                if (!match_foit_condition(variant.condition, inputs, facing_right, state)) continue;
                apply(variant.script);
                if (variant.clear_hit) hit = nullptr;
                if (variant.hit) { hit = &*variant.hit; hit_resolved = false; }
                present(variant);
            }
        }
    }
};

}
