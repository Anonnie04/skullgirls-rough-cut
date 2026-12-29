#pragma once

#include "cerebella.hpp"
#include <limits>

namespace skullgirls {

struct BeowulfPlayback : CerebellaPlayback {
    static constexpr unsigned stand = 21, crouch = 22, normals = 110;
    static constexpr float gravity=1.6666667461395264f;
    static constexpr unsigned first_attack = 112, last_attack = 342;

    // TODO(BEOWULF): finish native pin/referee callbacks and validate the
    // full EX/regrab and Hype HUD/announcer presentation.
    FoitScriptState opponent;
    bool native_hit_pending=false;
    unsigned cached_link=std::numeric_limits<unsigned>::max();

    BeowulfPlayback() {
        move=20;mirror_script_positions=true;
        for(auto& bit:state.bits)bit=false;
        for(unsigned slot=0;slot<0xb1;++slot)state.variables[slot]=0.0f;
        state.variables[0x26]=240.0f;
        state.variables[0x36]=1.6666667461395264f;
        state.variables[0x37]=1.5f;
        state.variables[0x38]=1.0f;
        state.variables[0x3e]=2.0f;
        state.variables[0x40]=14300.0f;
        state.variables[0x41]=14300.0f;
        state.variables[0x44]=1.0f;
        state.variables[0x45]=1.350000023841858f;
        state.variables[0x53]=1.0f;
        state.variables[0x75]=0.75f;
        state.variables[0x76]=0.30000001192092896f;
        state.variables[0x81]=15.0f;
        state.variables[0xa2]=1.0f;
        state.variables[0xa3]=1.0f;
        state.variables[0xa4]=1.0f;
        state.variables[0xa5]=1.0f;
        state.variables[0xa6]=1.0f;
        state.variables[0x1b]=1.0f;throw_damage_slot=0x73;defer_throw_damage=true;
    }
    void start(unsigned target) {
        // 0049876d retains the buffered direction change across the
        // Tackle loop's self-entry. Its 81 gate may open several frames
        // after that restart, while the original button is still buffered.
        const auto input_age=age;
        const bool tackle_loop=target==move && move>=218 && move<=225;
        const auto* previous_hit=hit;const bool resolved=hit_resolved;
        const bool carry=(target==235&&(move==234||move==235))||(target==238&&(move==237||move==238))||
            (target==193&&move==192)||(target==198&&move==197)||
            (target==153&&(move==152||move==153))||(target==158&&(move==157||move==158))||
            (target==160&&(move==159||move==160))||(target==593&&(move==592||move==593));
        CerebellaPlayback::start(target);state.variables[0x09]=captured_target?1.0f:0.0f;
        if(tackle_loop)age=input_age;
        cached_link=std::numeric_limits<unsigned>::max();
        state.variables[0x36]=script_defaults().variables[0x36];state.variables[0xa4]=state.variables[0xa5]=1.0f;
        if(carry){hit=previous_hit;hit_resolved=resolved;}
    }

    FoitExpression bind_opponent(FoitExpression e) const {
        // FUN_00491ba0 / expression 0x2a tests the engine's pending-hit
        // pointer; 0x2b consumes it. Keep this host context out of FOIT slots.
        if(e.opcode==0x2a&&e.left.flags==1) {
            e.opcode=e.comparison?0x12:1;
            e.left={0,native_hit_pending?0x3f800000u:0u};e.right={0,0};
            if(e.comparison)e.destination={0,0x3f800000};
        }
        if((e.opcode==0x20||e.opcode==0x21||e.opcode==0x26||e.opcode==0x27)&&e.left.flags==0x11&&e.left.value==0x27&&opponent.move_categories) {
            const bool comparison=e.opcode==0x20||e.opcode==0x21;
            const auto hash=comparison?e.destination:e.right;
            bool found=std::find(opponent.move_categories->begin(),opponent.move_categories->end(),hash.value)!=opponent.move_categories->end();
            if(e.opcode==0x21||e.opcode==0x27)found=!found;
            e.left={0,found?0x3f800000u:0u};e.right={0,0};
            if(comparison){e.opcode=0x12;e.destination={0,0x3f800000};}else e.opcode=1;
        }
        for(auto* item:{&e.left,&e.right,&e.destination}) {
            if(item==&e.destination&&!e.comparison)continue;
            if(e.comparison&&item->flags==0x41&&captured_target&&item->value<target_state.variables.size())
                if(const auto number=target_state.variables[item->value]) {
                    item->flags=0;std::memcpy(&item->value,&*number,sizeof(float));
                }
            if(item->flags==0x11&&item->value<opponent.variables.size())
                if(const auto number=opponent.variables[item->value]) {
                    item->flags=0;std::memcpy(&item->value,&*number,sizeof(float));
                }
        }
        return e;
    }
    std::optional<unsigned> match(FoitCondition condition,unsigned oldest=63) const {
        for(auto& step:condition.steps)for(auto& test:step.tests)test=bind_opponent(test);
        if(condition.reject)for(auto& test:condition.reject->tests)test=bind_opponent(test);
        return match_foit_condition(condition,inputs,facing_right,state,oldest);
    }
    bool matches(FoitCondition condition,unsigned oldest=63) const {
        return match(std::move(condition),oldest).has_value();
    }
    template<class Accept>
    unsigned transition(const FoitMoveTable& moves,unsigned source,Accept accept,unsigned /*oldest*/=63,bool* selected=nullptr) const {
        const auto choice=select_foit_transition(moves.transitions[source],
            [&](unsigned target){return accept(target)&&state.permits(moves,target);},
            [&](const FoitCondition& condition){return match(condition);},&state);
        if(selected)*selected=choice.has_value();
        return choice?moves.transitions[source][*choice].target:source;
    }
    void apply(const std::vector<FoitExpression>& script) {
        for(const auto& e:script) {
            if(e.opcode==0x2b&&e.left.flags==1){native_hit_pending=false;continue;}
            // Grab scripts can write a victim slot and read it again in the
            // same record. Bind each expression against the live target.
            const bool released=release_target;const float released_pose=release_pose;
            CerebellaPlayback::apply({bind_opponent(e)});
            // Native attachment/release runs after the completed record chain.
            release_target=released;release_pose=released_pose;
        }
    }

    void reset_record_transients() {
        for(auto slot:{0x3d,0x3f,0x3a,0x3e,0x73,0x74,0x78,0x6b,0x6e,0x93,0x96,0x97,0x88,0x8c})
            state.variables[slot]=0.0f;
    }
    void advance_timers() {
        for(auto slot:{0x80,0x81,0x82,0x89,0x8a}) {
            const auto timer=native_integer(value(slot));
            // 80 stores a truncated zero too; the other native branches
            // leave sub-unit nonzero values alone when CVTTSS2SI returns zero.
            if(timer||slot==0x80)
                state.variables[slot]=float(timer>0?timer-1:timer<0?timer+1:0);
        }
    }
    void load_frame(const FoitAnimationFrame& frame,bool settle=true) {
        const auto descriptor=[&](const auto& data) {
            if(data.clear_hit)hit=nullptr;
            if(data.hit){hit=&*data.hit;hit_resolved=false;}
        };
        const auto present=[&](const auto& data) {
            FoitAnimationFrame events{};
            events.script=data.script;events.sounds=data.sounds;
            visual.enter(events,state,inputs,facing_right);
            for(const auto& spawn:data.spawns)visual.pending.push_back({0,&spawn,0,0,1,false,state});
        };
        reset_record_transients();apply(frame.script);descriptor(frame);ticks=frame.ticks;
        if(frame.sprites[1]>1)pose=frame.sprites[1];
        present(frame);
        for(const auto& variant:frame.variants) {
            if(!matches(variant.condition))continue;
            apply(variant.script);descriptor(variant);if(variant.duration)ticks=*variant.duration;
            // Evaluate each conditional record once before its own state writes.
            present(variant);
        }
        if(settle)flush_capture_damage();
        record_duration=ticks;
        record_protection=value(0x3d);
    }

    bool attacking() const { return (move>=112&&move<=342)||(move>=592&&move<=594)||move==543||move==544||move==400||move==558||move==559; }
    unsigned grab_successor() const { return move==169?170u:move==176?178u:move==229?230u:move==238?240u:move==254?255u:0; }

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
            if (matches(tick->condition)) execute(frame);
            for (const auto& variant : frame.variants) {
                if (!matches(variant.condition)) continue;
                execute(variant);
            }
        }
    }

    void animate(const FoitMoveTable& moves) {
        animate(moves,[]{});
    }
    template<class SettleCapture>
    void animate(const FoitMoveTable& moves,SettleCapture&& settle_capture, bool* prior_threat = nullptr) {
        bind_defaults(moves);
        // DashFwd_Loop can open the air normal window on the marker
        // between two visible records. Scan it before the next record
        // applies the looping hop motion a second time.
        if (move == 38 && !ticks && record && record < moves.animations[move].size()) {
            const auto& frame = moves.animations[move][record];
            const bool gate = std::any_of(frame.script.begin(), frame.script.end(), [](const auto& op) {
                // The local flag operand stores 18.0f as its raw bits.
                return op.destination.flags == 0x20 && op.destination.value == 0x41900000u;
            });
            if (gate) {
                load_frame(frame, false);
                ++record;
                apply(moves.scripts.at(move));
                apply_tick(moves);
                const auto next = transition(moves, move, [&](unsigned id) {
                    return moves.names.at(id).find("_FromDash") != std::string::npos;
                });
                if (next != move) start(next);
                else ticks = 0;
            }
        }
        if(animate_movement(moves,stand,normals))return;
        // FUN_00498ae0: one update, followed by at most 500 immediate
        // updates. FUN_004985c0 caches an eligible link; the next update
        // consumes it before advancing the record clock (FUN_00499980).
        for(unsigned pass=0;pass<=500;++pass) {
            if(cached_link!=std::numeric_limits<unsigned>::max()) {
                start(cached_link);
                if(animate_movement(moves,stand,normals,MotionEntry::successor))return;
            }
            if(move<moves.categories.size())state.move_categories=moves.categories[move];
            // Whiff loop variants read the current sign of vertical
            // velocity, published by the move script before each record.
            if (move == 244) apply(moves.scripts.at(move));
            bool enter=record==0;
            if(!enter) {
                if(ticks)--ticks;
                enter=ticks==0;
            }
            if(enter) {
                if(record>=moves.animations.at(move).size()) {
                    start(moves.successors.at(move));
                    // Consume the movement record on its own clock from
                    // the first display tick, including attack recovery.
                    if(animate_movement(moves,stand,normals,MotionEntry::successor))return;
                    if(move<moves.categories.size())state.move_categories=moves.categories[move];
                }
                const auto& clip=moves.animations.at(move);
                if(clip.empty())break;
                load_frame(clip.at(record++),false);
            } else {
                reset_record_transients();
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
                live(frame);
                for(const auto& variant:frame.variants)if(matches(variant.condition))live(variant);
            }
            if (move != 244) apply(moves.scripts.at(move));
            apply_tick(moves);
            // FUN_0049a7f0 republishes 3e after record scripts, before
            // immediate link tests. It is not left at its reset value.
            if(native_integer(value(0x3e))==0)
                state.variables[0x3e]=(value(5)==0||value(0xa1)>0)?1.0f:2.0f;
            const bool immediate=value(0x3a)!=0;
            // The non-immediate native path reaches its timer block before
            // the final attachment callback. Immediate passes skip timers.
            if(!immediate)advance_timers();
            if(immediate||value(0x6f)!=0)flush_capture_damage();
            // Health/hit bookkeeping must finish before a link reads the
            // captured victim. The host supplies settlement without storing
            // callbacks or host pointers in rollback state.
            if(!throw_damage_requests.empty())settle_capture();
            if(!immediate)break;
            if (prior_threat && record)
                *prior_threat |= (moves.animations.at(move).at(record-1).serialized_flags & 0x100000u) != 0;
            // An immediate normal can fund the command chosen on the same tick.
            if (state.team_variables[0x42]) state.variables[0x42] = state.team_variables[0x42];
            bool selected=false;
            const auto next=transition(moves,move,[](unsigned){return true;},63,&selected);
            if(selected)cached_link=next;
        }
        age=std::min(age+1,static_cast<unsigned>(inputs.size()));
    }
};

}
