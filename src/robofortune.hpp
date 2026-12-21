#pragma once

#include "cerebella.hpp"

namespace skullgirls {

struct RoboFortunePlayback : CerebellaPlayback {
    static constexpr unsigned stand = 21, crouch = 23, normals = 106;
    static constexpr unsigned first_attack = 108, last_attack = 217;

    RoboFortunePlayback() {
        mirror_script_positions=true;
        for (unsigned bit = 10; bit <= 35; ++bit) state.bits[bit] = false;
        for (auto slot : {0x09,0x0a,0x11,0x12,0x1b,0x1e,0x68,0x69,0x6a,0x7e,0x7f,0x81,0x82,
                          0x89,0x8a,0x90,0x95,0x96,0x98,0xa2,0xa3}) state.variables[slot]=0.0f;
        state.variables[0xa4]=state.variables[0xa5]=state.variables[0xa6]=1.0f;
        state.variables[0x6a]=4.0f; // Free head slots, including the body head.
        state.variables[0xa2]=state.variables[0xa3]=1.0f;
        state.variables[0x40] = state.variables[0x41] = 14300.0f;
        state.variables[0x44] = 1.0f;
        state.variables[0x7c] = state.variables[0x7d] = 1.0f;
        state.variables[0x80] = 8.0f;
        state.variables[0x8e] = 0.0f;
        state.bits[20] = true;
        move = 20;
        throw_damage_slot = 0x73;
    }

    FoitPlaybackState<FoitEffectPlayback> reaction;

    bool attacking() const { return move >= first_attack && move <= last_attack; }
    unsigned grab_successor() const { return move == 145 ? 146u : move == 153 ? 155u : (move == 189 || move == 190) ? 192u : 0; }

    void animate(const FoitMoveTable& moves) { animate(moves, [this]{return move;}); }

    template<class Recheck>
    void animate(const FoitMoveTable& moves, Recheck recheck) {
        bind_defaults(moves);
        if(animate_movement(moves,stand,normals))return;
        if(move<moves.categories.size())state.move_categories=moves.categories[move];
        // FUN_00499980 advances signed engine timers once per unfrozen tick.
        for(auto slot:{0x80,0x81,0x82,0x89,0x8a}) {
            const auto timer=value(slot);
            if(timer!=0)state.variables[slot]=timer>0?std::max(0.0f,timer-1):std::min(0.0f,timer+1);
        }
        if (move==185 || move==186) {
            const auto next=transition(moves,move,[](unsigned id){return id==187 || id==188;});
            if (next!=move) {start(next);state.move_categories=moves.categories.at(move);}
        }
        const bool held = ticks != 0;
        unsigned passes = 0;
        while (!ticks && passes++ < 32) {
            const auto& clip = moves.animations.at(move);
            if (record < clip.size()) {
                // 0049a7f0 runs the move script and tick override on
                // every record. An override can advance the clock again
                // (s.MP) or install a hit before a later marker (Spinny).
                apply(moves.scripts.at(move));
                load_frame(clip[record++]);
                apply_tick_override(moves);
                if (value(0x3a)) ticks = 0;
                // Drone Salvo rotates between head deployments. Each
                // marker rescans the links against the current free
                // head count, including the immediate end branch.
                if (!ticks && value(0x3a) && !value(0x1b) && (move == 127 || move == 128)) {
                    const auto next = transition(moves, move, [](unsigned id) {
                        return id == 128 || id == 126;
                    });
                    if (next != move) {
                        start(next);
                        state.move_categories = moves.categories.at(move);
                    }
                }
                if (!ticks && value(0x3a) && ((move>=162 && move<=164) || (move>=176 && move<=179))) {
                    const auto next=recheck();
                    if (next!=move) {start(next);state.move_categories=moves.categories.at(move);}
                }
            }
            else {
                const auto target = transition(moves, move, [&](unsigned id) {
                    return (move >= 55 && move <= 72 && id >= 63 && id <= 96) ||
                        (move >= 180 && move <= 209 && id >= 180 && id <= 209);
                });
                const bool recover = attacking();
                start(target != move ? target : moves.successors.at(move));
                if (recover && animate_movement(moves, stand, normals, MotionEntry::recovery_after_timers)) return;
                if(move<moves.categories.size())state.move_categories=moves.categories[move];
            }
        }
        if (held) {
            apply(moves.scripts.at(move));
            apply_tick_override(moves);
        }
        if (ticks) --ticks;
        state.variables[0x3a] = 0.0f;
        age = std::min(age + 1, static_cast<unsigned>(inputs.size()));
    }
};

}
