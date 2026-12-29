#pragma once

#include "cerebella.hpp"

namespace skullgirls {

struct FukuaPlayback : CerebellaPlayback {
    static constexpr unsigned stand = 21, crouch = 23, normals = 89;
    static constexpr float gravity=1.5f;
    static constexpr unsigned first_attack = 91, last_attack = 200;

    FukuaPlayback() {
        move=20; // CreatePersistentObjects precedes the playable idle.
        mirror_script_positions=true;
        for (auto& bit : state.bits) bit = false;
        // Nonzero defaults from Fukua's original 0xb1-float root FOIT block.
        // Initialize the complete block so optional unknown operands do not
        // accidentally inherit another character's values.
        for(unsigned slot=0;slot<0xb1;++slot)state.variables[slot]=0.0f;
        state.variables[0x26]=240.0f;
        state.variables[0x36]=script_defaults().variables[0x36];state.variables[0x37]=1.5f;
        state.variables[0x38]=1.0f;state.variables[0x3e]=2.0f;
        state.variables[0x40]=state.variables[0x41]=14300.0f;
        state.variables[0x44]=1.0f;state.variables[0x45]=1.35f;
        state.variables[0x53]=1.0f;
        state.variables[0x75]=0.75f;
        state.variables[0x76]=0.3f;state.variables[0x7c]=1.0f;
        state.variables[0x80]=5.0f;state.variables[0x81]=15.0f;
        for(auto slot:{0xa2,0xa3,0xa4,0xa5,0xa6})state.variables[slot]=1.0f;
        state.variables[0x1b]=1.0f; // Point body; the assist adapter sets this to zero.
        defer_throw_damage = true;
    }

    void start(unsigned target) {
        // The on-hit stop/recovery records continue the same j.RH input
        // window. 0049876d can cache HP pressed before contact once their
        // bit-0 cancel gate opens; entering the internal record must not
        // discard that earlier input by resetting the host age bound.
        const auto input_age=age;
        const bool roundhouse_followup=move>=113 && move<=116 && target>=114 && target<=116;
        CerebellaPlayback::start(target);state.variables[0x09]=captured_target?1.0f:0.0f;state.variables[0x36]=script_defaults().variables[0x36];
        if(roundhouse_followup)age=input_age;
    }

    bool attacking() const { return move >= first_attack && move <= last_attack; }
    unsigned grab_successor() const { switch(move){
        case 120:case 122:return 125;case 121:case 123:return 126;
        case 133:case 134:return 136;
        case 152:case 155:return 156;case 168:return 170;case 192:return 194;
        default:return 0;
        } }

    void animate(const FoitMoveTable& moves) { animate(moves, [this]{return move;}); }

    template<class Recheck>
    void animate(const FoitMoveTable& moves, Recheck recheck) {
        bind_defaults(moves);
        if(animate_movement(moves,stand,normals))return;
        if(move<moves.categories.size())state.move_categories=moves.categories[move];
        const FoitRecordTimerTick timer_tick{state};
        // Held records update the sweep's velocity before drag, the
        // drill counters and the sustained fireball's descent clamp.
        if ((move == 106 || move == 149 || move == 150 || move == 165 || move == 182) && ticks && record)
            load_frame(moves.animations.at(move).at(record - 1), true);
        unsigned passes = 0;
        while (!ticks && passes++ < 32) {
            const auto& clip = moves.animations.at(move);
            if (record < clip.size()) {
                // FUN_0049a7f0 clears the capture counters per record.
                // Some catches advance the counter before any damage.
                state.variables[0x73] = state.variables[0x74] = state.variables[0x78] = 0.0f;
                if (move>=162 && move<=164) apply(moves.scripts.at(move));
                load_frame(clip[record++]);
                // TagOut_Taunt hands the visible action to the spawned
                // shadows. Its hidden sprite replaces the entry pose.
                if (moves.names[move] == "TagOut_Taunt" && clip[record-1].sprites[1] == 1) pose = 1;
                // The first Super Drill Kick marker also advances its hit ordinal.
                if (!ticks && value(0x3a) && move == 182) apply_tick_override(moves);
                if (value(0x3a) || value(0x6f)) flush_capture_damage();
                // 00498ae0 scans rapid-fire and crouch-chain links on the
                // immediate recovery marker before its next visible frame.
                if (!ticks && value(0x3a) && move >= 91 && move <= 119) {
                    const auto next=transition(moves,move,[](unsigned id){return id>=91 && id<=119;});
                    if(next!=move) {start(next);state.move_categories=moves.categories.at(move);}
                }
                if (!ticks && value(0x3a) && (move == 108 || (move >= 144 && move <= 146) || move == 148)) {
                    const auto next=recheck();
                    if (next!=move) {start(next);state.move_categories=moves.categories.at(move);}
                }
            } else {
                const auto target = transition(moves, move, [&](unsigned id) {
                    return (move>=45&&move<=59&&id>=53&&id<=86) ||
                        (move>=91&&move<=119&&id>=91&&id<=119) ||
                        (move>=144&&move<=195&&id>=144&&id<=195);
                });
                const bool recover = attacking();
                start(target != move ? target : moves.successors.at(move));
                if (recover && animate_movement(moves, stand, normals, MotionEntry::recovery_after_timers)) return;
                if(move<moves.categories.size())state.move_categories=moves.categories[move];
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
