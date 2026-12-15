#pragma once

#include "cerebella.hpp"

namespace skullgirls {

struct ValentinePlayback : CerebellaPlayback {
    static constexpr unsigned stand = 20, crouch = 21, normals = 117;
    static constexpr unsigned first_attack = 119, last_attack = 255;

    // The host implements movement, normals, ordinary throws, Dead Cross,
    // Savage Bypass, vial loading/tossing, Checkmate Incision and EKG Flatliner.
    // Mortuary Drop and Operation use the native toss/recapture timeline.
    // Poison controllers and Countervenom use native hit/source callbacks.
    // Countervenom uses the last contact's point and reserve slots to select the dummy.
    ValentinePlayback() {
        mirror_script_positions=true;
        for (auto& bit : state.bits) bit = false;
        state.variables[0x44] = 1.0f;
        state.variables[0x8e] = 0.0f;
        for(auto slot:{0x09,0x1b,0x1e,0x62,0x63,0x64,0x65,0x68,0x69,0x6a,0x7e,0x7f,0x81,0x82,0x89,0x8a,0x8f,0x90,0x95,0x96,0x98})state.variables[slot]=0.0f;
        state.variables[0x1b]=1.0f; // Point body; the assist adapter sets this to zero.
        throw_damage_slot = 0x73;
    }

    void start(unsigned target) { CerebellaPlayback::start(target);state.variables[0x09]=0.0f; }

    bool attacking() const { return move >= first_attack && move <= last_attack; }
    unsigned grab_successor() const { return move == 152 ? 153 : move == 161 ? 163 : move == 188 ? 189 : move == 238 ? 239 : move == 190 ? 191 : move == 240 ? 241 : 0; }

    void animate(const FoitMoveTable& moves) {animate(moves,[]{});}

    template<class Recheck>
    void animate(const FoitMoveTable& moves,Recheck recheck) {
        bind_defaults(moves);
        if(animate_movement(moves,stand,normals))return;
        if(move<moves.categories.size())state.move_categories=moves.categories[move];
        const bool continuing=ticks!=0&&record!=0;
        unsigned passes = 0;
        while (!ticks && passes++ < 32) {
            const auto& clip = moves.animations.at(move);
            if (record < clip.size()) {
                load_frame(clip[record++]);
                if(value(0x3a)) {
                    recheck();
                    if(move<moves.categories.size())state.move_categories=moves.categories[move];
                }
            }
            else {
                // CounterSuper_LoseMeter_Hit spends its two bars above.
                // On a failed counter the caller still resolves the incoming
                // hit. Leave s.Hit to that path so both teams get meter once.
                if(move==229 && state.native_hit_pending.value_or(false))break;
                const auto target = transition(moves, move, [&](unsigned id) {
                    return (move >= 52 && move <= 70 && id >= 60 && id <= 97) ||
                        (move >= 119 && move <= 147 && id >= 119 && id <= 147) ||
                        (move >= 186 && move <= 250 && id >= 186 && id <= 250) ||
                        (move==174 && (id==175 || id==176)) || (move==180 && (id==181 || id==182));
                });
                const bool recover = attacking();
                start(target != move ? target : moves.successors.at(move));
                if (recover && animate_movement(moves, stand, normals, MotionEntry::recovery)) return;
                if(move<moves.categories.size())state.move_categories=moves.categories[move];
            }
        }
        if(continuing) {
            const auto& frame=moves.animations.at(move).at(record-1);
            const auto live=[&](const auto& data) {
                if(data.script_flags&1)return;
                const auto saved=state;
                apply(data.script);
                if(data.script_flags&2) {
                    for(unsigned i=0;i<state.variables.size();++i)
                        if(i!=0x5d&&i!=0x54&&i!=0x56&&i!=0x5b)state.variables[i]=saved.variables[i];
                } else if(data.script_flags&(4|8))
                    for(auto i:{0xa0,0xa1,0x9e,0x9f})state.variables[i]=saved.variables[i];
                if(data.clear_hit)hit=nullptr;
                if(data.hit&&hit!=&*data.hit){hit=&*data.hit;hit_resolved=false;}
                FoitAnimationFrame events{};events.script=data.script;
                visual.enter(events,state,inputs,facing_right);
                for(const auto& spawn:data.spawns)visual.pending.push_back({0,&spawn,0,0,1,false,state});
            };
            // FUN_0049a7f0 evaluates unflagged records and their conditions
            // every tick; entry-only scripts keep their authored flag.
            live(frame);
            for(const auto& variant:frame.variants)if(match_foit_condition(variant.condition,inputs,facing_right,state))live(variant);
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
