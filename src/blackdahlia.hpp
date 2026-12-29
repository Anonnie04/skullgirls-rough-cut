#pragma once

#include "cerebella.hpp"

namespace skullgirls {

struct BlackDahliaPlayback : CerebellaPlayback {
    static constexpr unsigned stand = 21, crouch = 22, normals = 104;
    static constexpr float gravity=1.6666667461395264f;
    static constexpr unsigned first_attack = 106, last_attack = 250;
    static constexpr float initial_ammunition = 6111111.f;

    // TODO(BLACKDAHLIA): validate counter/empower and secondary projectile
    // interactions, ammunition HUD and team/DHC behavior.
    FoitScriptState opponent;
    bool native_hit_pending=false;
    std::uint32_t random_state=0x9e3779b9u;

    BlackDahliaPlayback() {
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
        state.variables[0x63]=initial_ammunition;
        state.variables[0x75]=0.75f;
        state.variables[0x76]=0.30000001192092896f;
        state.variables[0x7c]=1.0f;
        state.variables[0x7d]=1.0f;
        state.variables[0x80]=8.0f;
        state.variables[0x81]=15.0f;
        state.variables[0xa2]=1.0f;
        state.variables[0xa3]=1.0f;
        state.variables[0xa4]=1.0f;
        state.variables[0xa5]=1.0f;
        state.variables[0xa6]=1.0f;
        state.variables[0x1b]=1.0f;throw_damage_slot=0x73;defer_throw_damage=true;
    }
    void start(unsigned target) {
        const auto* previous_hit=hit;const bool resolved=hit_resolved;
        const bool carry=(move==118&&target==119)||(move==119&&target==120)||(move==120&&target==121)||
            (move==121&&target==121)||(move==501&&target==502)||(move==502&&target==503);
        CerebellaPlayback::start(target);state.variables[0x09]=captured_target?1.0f:0.0f;
        state.variables[0x36]=script_defaults().variables[0x36];state.variables[0xa4]=state.variables[0xa5]=1.0f;
        if(carry){hit=previous_hit;hit_resolved=resolved;}
    }

    FoitExpression bind_opponent(FoitExpression e) const {
        // A root fighter is its own character owner. Its native table also
        // uses owner operands in shared root/child routines.
        for(auto* item:{&e.left,&e.right,&e.destination}) {
            if(item->flags==9)item->flags=1;
            if(item->flags==0x28)item->flags=0x20;
        }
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
    std::optional<unsigned> match(FoitCondition condition,unsigned oldest=63,const FoitMoveTable* table=nullptr) const {
        for(auto& step:condition.steps)for(auto& test:step.tests) {
            test=bind_opponent(test);
            if(table && (test.opcode==0x20 || test.opcode==0x21) &&
               test.left.flags==1 && test.left.value==0x28 && test.destination.flags==0x24) {
                const auto previous=native_integer(value(0x28));
                if(previous<0 || std::size_t(previous)>=table->categories.size())return std::nullopt;
                const auto& tags=table->categories[previous];
                const bool found=std::find(tags.begin(),tags.end(),test.destination.value)!=tags.end();
                test={0x12,true,{0,found?0x3f800000u:0u},{0,0},{0,test.opcode==0x20?0x3f800000u:0u}};
            }
        }
        if(condition.reject)for(auto& test:condition.reject->tests)test=bind_opponent(test);
        return match_foit_condition(condition,inputs,facing_right,state,oldest);
    }
    bool matches(FoitCondition condition,unsigned oldest=63,const FoitMoveTable* table=nullptr) const {
        return match(std::move(condition),oldest,table).has_value();
    }
    template<class Accept>
    unsigned transition(const FoitMoveTable& moves,unsigned source,Accept accept,unsigned /*oldest*/=63) const {
        // The reserve opening marker publishes ammunition before selection.
        if(source==move && !record && !age && !value(0x1b) && attacking())return source;
        const auto choice=select_foit_transition(moves.transitions[source],
            [&](unsigned target){return target!=source&&accept(target)&&state.permits(moves,target);},
            [&](const FoitCondition& condition){return match(condition,63,&moves);},&state);
        return choice?moves.transitions[source][*choice].target:source;
    }
    void apply(const std::vector<FoitExpression>& script) {
        for(const auto& e:script) {
            if(e.opcode==0x2b&&e.left.flags==1){native_hit_pending=false;continue;}
            // Grab scripts can write a victim slot and read it again in the
            // same record. Bind each expression against the live target.
            auto expression=bind_opponent(e);
            // Native random operands select a chamber during reload. Keep the
            // generator in the actor so rollback restores the same selection.
            for(auto* operand:{&expression.left,&expression.right})if(operand->flags==4){
                float limit;std::memcpy(&limit,&operand->value,4);
                random_state^=random_state<<13;random_state^=random_state>>17;random_state^=random_state<<5;
                const float number=std::trunc(limit*float(random_state&0xffffffu)/16777216.0f);
                operand->flags=0;std::memcpy(&operand->value,&number,4);
            }
            CerebellaPlayback::apply({expression});
        }
    }

    void flush_capture_damage() {
        // The native damage trigger consumes the completed record, including
        // conditional damage variants, rather than a partially bound expression.
        if(captured_target&&value(0x73)!=0&&value(0x74)>0) {
            queue_capture_damage(unsigned(value(0x74)));state.variables[0x73]=0.0f;
        }
    }
    void load_frame(const FoitAnimationFrame& frame,const FoitMoveTable* table=nullptr) {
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
        state.variables[0x3a]=state.variables[0x3d]=0.0f;
        apply(frame.script);descriptor(frame);ticks=frame.ticks;
        if(frame.sprites[1]>1)pose=frame.sprites[1];
        present(frame);
        for(const auto& variant:frame.variants) {
            if(!matches(variant.condition,63,table))continue;
            apply(variant.script);descriptor(variant);if(variant.duration)ticks=*variant.duration;
            // Evaluate each conditional record once before its own state writes.
            present(variant);
        }
        flush_capture_damage();
        record_duration=ticks;
        record_protection=value(0x3d);
        if(value(0x3a)!=0)ticks=0;
    }

    bool attacking() const { return (move>=106&&move<=250)||(move>=501&&move<=505); }
    unsigned grab_successor() const { return move==138?139u:move==149||move==151?152u:0; }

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
            if (matches(tick->condition,63,&moves)) execute(frame);
            for (const auto& variant : frame.variants) {
                if (!matches(variant.condition,63,&moves)) continue;
                execute(variant);
            }
        }
    }

    void enter_normal_dispatch(const FoitMoveTable& moves) {
        // The Normals selector has an immediate marker. Its grounded
        // variant saves facing in a8 before the incoming attack runs.
        start(normals);
        state.move_categories=moves.categories.at(normals);
        apply(moves.scripts.at(normals));
        load_frame(moves.animations.at(normals).at(record++), &moves);
        apply_tick(moves);
    }

    void animate(const FoitMoveTable& moves) { animate(moves, [this]{return move;}); }

    template<class Recheck>
    void animate(const FoitMoveTable& moves, Recheck recheck, bool* prior_threat = nullptr) {
        bind_defaults(moves);
        if(animate_movement(moves,stand,normals))return;
        if(move<moves.categories.size())state.move_categories=moves.categories[move];
        const bool continuing=ticks!=0&&record!=0;
        unsigned passes = 0;
        while (!ticks && passes++ < 32) {
            const auto& clip = moves.animations.at(move);
            if (record < clip.size()) {
                load_frame(clip[record++],&moves);
                // The outgoing immediate marker can still advertise a
                // strike when the visible successor has returned to idle.
                if (!ticks && prior_threat)
                    *prior_threat |= (clip[record-1].serialized_flags & 0x100000u) != 0;
                if (!ticks && value(0x3a) && move==237 && record<clip.size()) {
                    // A successful link back to SuperReload_Flick
                    // restarts its clock before the final visible record.
                    for (const auto& link:moves.transitions[move]) {
                        if ((link.target==237 || link.target==238) && state.permits(moves,link.target)
                            && matches(link.condition,63,&moves)) {
                            start(link.target);
                            state.move_categories=moves.categories.at(move);
                            break;
                        }
                    }
                }
                if (!ticks && value(0x3a) && value(0x1b) &&
                    ((move>=106 && move<=133) || move==181 || (move>=190 && move<=192))) {
                    // 0049A7F0's immediate normal markers open follow-up
                    // flags before 0049876D rescans this tick's input.
                    const auto next=recheck();
                    if (next!=move) { start(next);state.move_categories=moves.categories.at(move); }
                }
                if(!ticks && value(0x3a)!=0 && !value(0x1b) && attacking()) {
                    const auto next=transition(moves,move,[](unsigned id) {
                        return id>=first_attack && id<=last_attack;
                    });
                    if(next!=move) {
                        start(next);
                        state.move_categories=moves.categories.at(move);
                    }
                }
            }
            else {
                const auto target = transition(moves, move, [&](unsigned id) {
                    return (move>=54&&move<=65&&id>=56&&id<=101)||
                        (move>=106&&move<=250&&id>=106&&id<=250)||
                        (move>=501&&move<=505&&id>=501&&id<=505);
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
            for(const auto& variant:frame.variants)if(matches(variant.condition,63,&moves))live(variant);
        }
        if (ticks) --ticks;
        state.variables[0x3a] = 0.0f;
        apply(moves.scripts.at(move));
        apply_tick(moves);
        flush_capture_damage();
        state.variables[0x3a] = 0.0f;
        // 0049B931..0049BA07 runs after the final immediate record.
        // CommandJump writes 80 on takeoff; the following buffered shot
        // must see that first decrement on the same update.
        for(auto slot:{0x80,0x81,0x82,0x89,0x8a}) {
            const auto timer=value(slot);
            if(timer!=0)state.variables[slot]=timer>0?std::max(0.0f,timer-1):std::min(0.0f,timer+1);
        }
        age = std::min(age + 1, static_cast<unsigned>(inputs.size()));
    }
};

}
