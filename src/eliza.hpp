#pragma once

#include "cerebella.hpp"
#include <functional>

namespace skullgirls {

struct ElizaPlayback : CerebellaPlayback {
    static constexpr unsigned stand = 21, crouch = 22, normals = 117;
    static constexpr float gravity=1.6666667461395264f;
    static constexpr unsigned first_attack = 119, last_attack = 318;

    // Sekhmet shares the point fighter's life, including fractional drain.
    FoitScriptState opponent;
    bool armored_contact=false;
    bool native_hit_pending=false;
    bool sekhmet() const {
        return state.move_categories&&std::find(state.move_categories->begin(),state.move_categories->end(),0xe929c2acu)!=state.move_categories->end();
    }

    ElizaPlayback() {
        move=20;mirror_script_positions=true;
        for(auto& bit:state.bits)bit=false;
        for(unsigned slot=0;slot<0xb1;++slot)state.variables[slot]=0.0f;
        state.variables[0x26]=240.0f;
        state.variables[0x36]=1.66666674614f;
        state.variables[0x37]=1.5f;
        state.variables[0x38]=1.0f;
        state.variables[0x3e]=2.0f;
        state.variables[0x40]=14300.0f;
        state.variables[0x41]=14300.0f;
        state.variables[0x43]=-1.0f;
        state.variables[0x44]=1.0f;
        state.variables[0x45]=1.35000002384f;
        state.variables[0x52]=1.5f;
        state.variables[0x53]=1.0f;
        state.variables[0x75]=0.75f;
        state.variables[0x76]=0.300000011921f;
        state.variables[0x7d]=1.0f;
        state.variables[0x80]=8.0f;
        state.variables[0x81]=15.0f;
        state.variables[0xa2]=1.0f;
        state.variables[0xa3]=1.0f;
        state.variables[0xa4]=1.0f;
        state.variables[0xa5]=1.0f;
        state.variables[0xa6]=1.0f;
        state.variables[0x1b]=1.0f;throw_damage_slot=0x73;
    }
    void start(unsigned target) {
        const auto* previous_hit=hit;const bool resolved=hit_resolved;
        const bool carry=(target==183&&(move>=180&&move<=182)) ||
            (target==186&&(move==184||move==185)) || (target==196&&move==195) ||
            (target==569&&(move==568||move==569));
        CerebellaPlayback::start(target);state.variables[0x09]=captured_target?1.0f:0.0f;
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
    unsigned transition(const FoitMoveTable& moves,unsigned source,Accept accept,unsigned /*oldest*/=63) const {
        const auto choice=select_foit_transition(moves.transitions[source],
            [&](unsigned target){return target!=source&&accept(target)&&state.permits(moves,target);},
            [&](const FoitCondition& condition){return match(condition);},&state);
        return choice?moves.transitions[source][*choice].target:source;
    }
    void apply(const std::vector<FoitExpression>& script) {
        std::vector<FoitExpression> bound;
        for(const auto& e:script) {
            if(e.opcode==0x2b&&e.left.flags==1){native_hit_pending=false;continue;}
            auto expression=bind_opponent(e);
            // Sekhmet's cost and Vampire's recovery address the owner.
            // A point actor is its own owner (+0x2d4).
            for(auto* op:{&expression.left,&expression.right,&expression.destination})
                if(op->flags==9 && op->value==0x40)op->flags=1;
            bound.push_back(expression);
        }
        CerebellaPlayback::apply(bound);
    }

    void load_frame(const FoitAnimationFrame& frame) {
        bool threatens = false;
        const auto descriptor=[&](const auto& data) {
            threatens |= (data.serialized_flags & 0x100000u) != 0;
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
            if(!matches(variant.condition))continue;
            apply(variant.script);descriptor(variant);if(variant.duration)ticks=*variant.duration;
            // Evaluate each conditional record once before its own state writes.
            present(variant);
        }
        record_duration=ticks;
        record_protection=value(0x3d);
        if(value(0x3a)!=0) {
            // c.HK advertises through its final immediate record
            // even when recovery displays Crouch on the same tick.
            marker_threat |= threatens;
            ticks=0;
        }
    }

    bool attacking() const { return (move>=119&&move<=258) || (move>=293&&move<=299) || (move>=314&&move<=318) || (move>=568&&move<=570); }
    unsigned grab_successor() const { return move==154?155u:move==162?164u:move==196?198u:move==243?247u:move==255||move==256?257u:0; }
    static bool supported_entry(unsigned id) { return id<=318; }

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

    void animate(const FoitMoveTable& moves,const std::function<void()>& vampire_damage={}) {
        animate(moves,vampire_damage,[]{});
    }

    template<class Recheck>
    void animate(const FoitMoveTable& moves,const std::function<void()>& vampire_damage,Recheck recheck) {
        bind_defaults(moves);
        if(animate_movement(moves,stand,normals))return;
        if(move<moves.categories.size())state.move_categories=moves.categories[move];
        const FoitRecordTimerTick timer_tick{state};
        // 0049a7f0 runs held records too. c.HK and Bird Dive update
        // motion, as do Sekhmet's airborne Axe, Lunge and Cartouche.
        // Anchor return reapplies its local speed on the held turn record.
        if ((move == 143 || move == 195 || move == 230 || move == 232 || move == 235 || move == 238 ||
             move == 248 || move == 255 || move == 256 || move == 274 || move == 276 || move == 295) && ticks && record)
            CerebellaPlayback::load_frame(moves.animations.at(move).at(record - 1), true);
        unsigned passes = 0;
        while (!ticks && passes++ < 32) {
            const auto& clip = moves.animations.at(move);
            if (record < clip.size()) {
                load_frame(clip[record++]);
                // The next zero-duration record reads post-scaling victim
                // health to compute the drain. Commit before following it.
                if(move==257 && throw_damage && captured_target && vampire_damage)vampire_damage();
                if(value(0x3a)) {
                    // Part 2's final marker arms the tick override that
                    // consumes A8 and sets A9 before Part 3 tests its links.
                    if (move == 249) apply_tick(moves);
                    recheck();
                    if(move<moves.categories.size())state.move_categories=moves.categories[move];
                }
            }
            else {
                const auto target = transition(moves, move, [&](unsigned id) {
                    return (move>=54&&move<=71&&id>=62&&id<=107) ||
                        (move>=119&&move<=149&&id>=119&&id<=149) ||
                        (move>=173&&move<=299&&id>=173&&id<=299) ||
                        (move>=164&&move<=167&&id>=164&&id<=167) ||
                        (move>=568&&move<=570&&id>=568&&id<=570);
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
        apply_tick(moves);
        state.variables[0x3a] = 0.0f;
        age = std::min(age + 1, static_cast<unsigned>(inputs.size()));
    }
};

}
