#pragma once

#include "cerebella.hpp"

namespace skullgirls {

struct DoublePlayback : CerebellaPlayback {
    static constexpr unsigned stand = 21, crouch = 22, normals = 109;
    static constexpr float gravity=1.8333332538604736f;
    static constexpr unsigned first_attack = 111, last_attack = 235;

    FoitScriptState opponent;
    std::array<int,2> rush_focus{};
    std::optional<float> rush_opponent_x;

    DoublePlayback() {
        move=20; // CreatePersistentObjects precedes the playable idle.
        mirror_script_positions=true;
        for (auto& bit : state.bits) bit = false;
        // Nonzero defaults from Double's original 0xb1-float root FOIT block.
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
        state.variables[0x80]=8.0f;state.variables[0x81]=15.0f;
        for(auto slot:{0xa2,0xa3,0xa4,0xa5,0xa6})state.variables[slot]=1.0f;
        state.variables[0x1b]=1.0f; // Point body; the assist adapter sets this to zero.
        throw_damage_slot = 0x73;
    }

    void start(unsigned target) {
        if (target != 187) rush_opponent_x.reset();
        const bool carry=((target==484&&(move==483||move==484)) || (target==486&&(move==485||move==486))) || (target==153&&(move==152||move==153)) || (target>=165&&target<=167&&move>=164&&move<=167) ||
            (target==172&&(move==171||move==172)) || (target==175&&(move==174||move==175)) ||
            (target==178&&(move==177||move==178));
        const auto* previous_hit=hit;const bool resolved=hit_resolved;
        CerebellaPlayback::start(target);state.variables[0x09]=0.0f;state.variables[0x36]=script_defaults().variables[0x36];
        // FUN_0049cdf0 restores both render scales on every move change.
        state.variables[0xa4]=state.variables[0xa5]=1.0f;
        if(carry){hit=previous_hit;hit_resolved=resolved;}
    }

    // The car's return animation reads the opponent's position/facing directly.
    // Bind only native opponent reads; capture writes remain in the shared host.
    void apply(const std::vector<FoitExpression>& script) {
        if(script.empty())return;
        auto bound=script;
        for(auto& expression:bound)for(auto* item:{&expression.left,&expression.right})
            if(item->flags==0x11 && item->value<opponent.variables.size())
                if(const auto number=opponent.variables[item->value]) {
                    item->flags=0;std::memcpy(&item->value,&*number,sizeof(float));
                }
        CerebellaPlayback::apply(bound);
    }

    void load_frame(const FoitAnimationFrame& frame) {
        const auto descriptor=[&](const auto& data) {
            if(data.clear_hit)hit=nullptr;
            if(data.hit){hit=&*data.hit;hit_resolved=false;}
        };
        bool threatens = false;
        const auto present=[&](const auto& data) {
            threatens |= (data.serialized_flags & 0x100000u) != 0;
            FoitAnimationFrame events{};
            events.script=data.script;events.sounds=data.sounds;
            visual.enter(events,state,inputs,facing_right);
            for(const auto& spawn:data.spawns)visual.pending.push_back({0,&spawn,0,0,1,false,state});
        };
        state.variables[0x3a]=state.variables[0x3d]=0.0f;
        apply(frame.script);descriptor(frame);ticks=frame.ticks;
        if(frame.sprites[1]>1)pose=frame.sprites[1];
        present(frame);
        for(const auto& variant:frame.variants) {
            if(!match_foit_condition(variant.condition,inputs,facing_right,state))continue;
            apply(variant.script);descriptor(variant);if(variant.duration)ticks=*variant.duration;
            // Luger sets its own projectile-active bit here. Do not reevaluate
            // that condition after its write and lose the associated spawn.
            present(variant);
        }
        record_duration=ticks;
        record_protection=value(0x3d);
        if (value(0x3a) != 0) {
            marker_threat |= threatens;
            ticks = 0;
        }
    }

    bool attacking() const { return (move >= first_attack && move <= last_attack) || (move>=483&&move<=487); }
    unsigned grab_successor() const { return move==136?137u:move==144?146u:0; }
    bool moai() const { return move>=218 && move<=229; }
    bool morphing() const { return move>=189 && move<=217; }

    // 0049a7f0 rescans links on immediate records. A teleport can
    // run its 500-tick variant repeatedly and shrink it to one tick
    // as soon as the countdown expires. Never rearm a held descriptor.
    std::array<float,2> animate_super(const FoitMoveTable& moves,float floor) {
        // Only the teleport records and final morph use absolute target Y.
        if(!morphing())floor=0.f;
        const float x=value(0xa0),world_y=value(0xa1)+floor;
        const auto target=state.last_contact;
        if(target && floor!=0.f && target->variables[0xa1]) {
            auto world=std::make_shared<FoitScriptState>(*target);
            *world->variables[0xa1]+=floor;
            state.last_contact=std::move(world);
        }
        std::array<float,2> delta{};
        for(unsigned pass=0;pass<64 && (morphing()||moai());++pass) {
            const auto& clip=moves.animations.at(move);
            if(!ticks && record>=clip.size()) {
                start(moves.successors[move]);
                continue;
            }
            state.move_categories=moves.categories[move];
            // 004981d0 starts each script at the current body position.
            // 004984b0 accumulates every delta before the floor test.
            state.variables[0xa0]=x;
            state.variables[0xa1]=world_y;
            state.variables[0x3d]=0.f;
            const auto first_spawn=visual.pending.size();
            CerebellaPlayback::apply(moves.scripts[move]);
            if(!ticks)++record;
            CerebellaPlayback::load_frame(clip.at(record-1),true);
            apply_tick(moves);
            // The effect host accepts coordinates relative to the floor.
            for(auto i=first_spawn;i<visual.pending.size() && floor!=0.f;++i)
                if(auto& y=visual.pending[i].parent.variables[0xa1];y)*y-=floor;
            delta[0]+=value(0xa0)-x;
            delta[1]+=value(0xa1)-world_y;
            const bool immediate=value(0x3a)!=0;
            state.variables[0x3a]=0.f;
            if(ticks)--ticks;
            if(immediate) {
                const auto link=transition(moves,move,[&](unsigned target){
                    return (target>=191 && target<=217) || (move==190 && (target==21 || target==107)) ||
                        (moai() && target>=220 && target<=228);
                });
                if(link!=move)start(link);
                continue;
            }
            age=std::min(age+1,unsigned(inputs.size()));
            break;
        }
        state.last_contact=target;
        state.variables[0xa0]=x+delta[0];
        state.variables[0xa1]=(world_y+delta[1])-floor;
        if(!morphing()&&!moai())return animate(moves,floor);
        return delta;
    }


    void apply_tick(const FoitMoveTable& moves) {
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
    }

    std::array<float,2> animate(const FoitMoveTable& moves,float floor=0.f) {
        bind_defaults(moves);
        if(animate_movement(moves,stand,normals))return {};
        if(move<moves.categories.size())state.move_categories=moves.categories[move];
        const FoitRecordTimerTick timer_tick{state};
        if(morphing()||moai())return animate_super(moves,floor);
        // s.MP tests the live contact count on the held attack record.
        // Its immediate flag skips the remaining whiff poses on a hit or block.
        if (move == 114 && ticks && record) {
            CerebellaPlayback::load_frame(moves.animations[move][record - 1], true);
            if (value(0x3a)) ticks = 0;
        }
        bool entry_tick=false;
        unsigned passes = 0;
        while (!ticks && passes++ < 32) {
            const auto& clip = moves.animations.at(move);
            if (record < clip.size()) {
                // Rush Hour's contact-driven override starts with aa=-1.
                // Its first record resets aa; evaluate the entry override first.
                if(move==186&&record==0){apply_tick(moves);entry_tick=true;}
                load_frame(clip[record++]);
                if (const auto next = meter_link(moves); next != move) {
                    start(next);
                    state.move_categories = moves.categories[move];
                }
                // 00498AE0 scans again after immediate records. Normal
                // recovery markers enable the repeat/crouch links through
                // bit 0 before the next visible record is loaded.
                if(value(0x3a) && move>=111 && move<=131) {
                    const auto next=transition(moves,move,[](unsigned target){return target>=111 && target<=131;});
                    if(next!=move) {start(next);state.move_categories=moves.categories[move];}
                }
            }
            else {
                const auto target = transition(moves, move, [&](unsigned id) {
                    return (move>=53&&move<=70&&id>=61&&id<=106) ||
                        (move>=483&&move<=487&&id>=483&&id<=487) ||
                        (move>=111&&move<=131&&id>=111&&id<=131) ||
                        (move>=152&&move<=230&&id>=152&&id<=230);
                });
                const bool recover = attacking();
                start(target != move ? target : moves.successors.at(move));
                if (recover && animate_movement(moves, stand, normals, MotionEntry::recovery_after_timers)) return {};
                if(move<moves.categories.size())state.move_categories=moves.categories[move];
            }
        }
        if (ticks) --ticks;
        state.variables[0x3a] = 0.0f;
        apply(moves.scripts.at(move));
        if(!entry_tick)apply_tick(moves);
        state.variables[0x3a] = 0.0f;
        age = std::min(age + 1, static_cast<unsigned>(inputs.size()));
        return {};
    }
};

}
