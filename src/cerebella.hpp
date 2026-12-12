#pragma once

#include "filia_movement.hpp"
#include "foit_script.hpp"
#include "foit_effects.hpp"

#include <algorithm>
#include <cmath>
#include <cstring>
#include <memory>

namespace skullgirls {

// The Windows Cerebella move table has its own indices and default physics slots.
struct CerebellaPlayback {
    static constexpr unsigned stand = 20, crouch = 21, normals = 96;
    static constexpr unsigned first_attack = 98, last_attack = 238;
    static constexpr float gravity = 1.6666667461395264f;

    unsigned move = stand, record = 0, ticks = 0, age = 0, pose = 2, held = 0;
    bool facing_right = true, hit_resolved = false, reacting = false;
    bool captured_target = false, release_target = false;
    float release_pose = 0;
    bool capture_attached = false;
    bool mirror_script_positions = false;
    unsigned throw_damage = 0;
    std::vector<FoitDamageRequest> throw_damage_requests;
    unsigned throw_damage_slot = 0x78;
    bool defer_throw_damage = false;
    const std::array<float, 0xb1>* captured_defaults = nullptr;
    FoitScriptState target_state = [] {
        FoitScriptState value;
        for (auto& slot : value.variables) slot = 0.0f;
        value.variables[0x38] = -1.0f;
        value.variables[0x53] = 1.0f;
        return value;
    }();
    const FoitHit* hit = nullptr;
    FoitInputHistory inputs;
    FoitScriptState state = defaults();
    std::shared_ptr<const FoitScriptState> character_defaults;
    FoitVisualState visual;
    FoitPlaybackState<FoitEffectPlayback> movement;
    unsigned record_duration = 0;
    float meter_remainder = 0;

    void publish_meter(unsigned& meter) {
        const float exact=std::clamp(state.team_variables[0x42].value_or(float(meter)*100+meter_remainder),0.0f,500.0f);
        meter=unsigned(exact/100);meter_remainder=exact-float(meter)*100;
        state.variables[0x42]=exact;
    }

    void bind_defaults(const FoitMoveTable& table) {
        if (character_defaults) return;
        auto authored = std::make_shared<FoitScriptState>(defaults());
        for (unsigned i = 0; i < table.initial_variables.size(); ++i)
            authored->variables[i] = table.initial_variables[i];
        // Bind before the first authored frame. Do not reset live state on
        // subsequent ticks, or erase resources when restoring a snapshot.
        for(auto slot:{0x36,0x37,0x7c,0x7d,0x80,0x81,0x82})state.variables[slot]=authored->variables[slot];
        // FUN_00496c30 copies the defaults, then clears live undizzy. The
        // definition's 26 remains the limit queried by FUN_0049dd80.
        state.variables[0x26]=0.0f;
        character_defaults = std::move(authored);
    }

    const FoitScriptState& script_defaults() const {
        return character_defaults ? *character_defaults : defaults();
    }

    static const FoitScriptState& defaults() {
        static const auto slots = [] {
            FoitScriptState value;
            for (auto index : {0x01, 0x02, 0x03, 0x05, 0x06, 0x07, 0x17, 0x23, 0x25, 0x35,
                               0x3a, 0x3b, 0x3e, 0x42, 0x7e, 0x7f, 0x85, 0x9e, 0x9f, 0xa8,
                               0xa9, 0xaa, 0xab, 0xac, 0xad, 0xae, 0xaf, 0xb0}) value.variables[index] = 0.0f;
            for (unsigned i = 0x6b; i <= 0x78; ++i) value.variables[i] = 0.0f;
            for (auto index : {0x47, 0x48, 0x53, 0x5d, 0x5f, 0x60, 0x61, 0x84, 0x86, 0x88, 0x8b, 0xa0, 0xa1})
                value.variables[index] = 0.0f;
            value.variables[0x53] = 1.0f;
            value.variables[0x36] = gravity;
            value.variables[0x37] = 1.5f;
            value.variables[0x38] = 1.0f;
            value.variables[0x7c] = 1.0f;
            value.variables[0x7d] = 0.0f;
            value.variables[0x80] = 2.0f;
            value.variables[0x81] = 15.0f;
            for (auto index : {0, 5, 12, 13, 17, 19, 21, 24, 32, 64}) value.bits[index] = false;
            return value;
        }();
        return slots;
    }

    bool attacking() const { return move >= first_attack && move <= last_attack; }

    unsigned grab_successor() const {
        switch (move) {
        case 134: case 136: return 139;
        case 135: case 137: return 140;
        case 147: return 149;
        case 157: case 158: return 162;
        case 166: return 167;
        case 173: return 174;
        case 178: return 179;
        case 209: return 210;
        case 218: return 219;
        default: return 0;
        }
    }

    float value(unsigned slot) const { return state.variables[slot].value_or(0.0f); }

    void start(unsigned target) {
        movement.reset();record_duration=0;
        move = target;
        record = ticks = age = 0;
        // FUN_0049cdf0 resets contact counters, but the active descriptor
        // survives until a record explicitly clears or replaces it. Rush
        // Punch installs its descriptor before entering the active lunge.
        hit_resolved = false;
        // FUN_0049cdf0 runs for conditional links and default successors,
        // including a move's link back to itself.
        state.variables[0x01] = state.variables[0x02] = state.variables[0x03] = 0.0f;
        state.variables[0x36] = script_defaults().variables[0x36];
        state.variables[0x37] = script_defaults().variables[0x37];
        state.variables[0x6f] = state.variables[0x84] = 0.0f;
        state.variables[0x85] = 1.0f;
    }

    void report_contact(bool blocked) {
        hit_resolved = true;
        auto& counter = state.variables[blocked ? 0x02 : 0x01];
        *counter += 1.0f;
        state.variables[0x03] = value(0x03) + 1.0f;
    }

    void sample(unsigned direction, unsigned pressed, unsigned buttons, bool grounded, unsigned meter) {
        std::move_backward(inputs.begin(), inputs.end() - 1, inputs.end());
        inputs.front() = foit_input_sample(direction, pressed, buttons, held & ~buttons);
        held = buttons | pressed;
        state.variables[0x05] = grounded ? 1.0f : 0.0f;
        state.variables[0x3e] = grounded ? 2.0f : 1.0f;
        const float exact=std::clamp(float(meter)*100+meter_remainder,0.0f,500.0f);
        state.variables[0x42] = state.team_variables[0x42] = exact;
        state.variables[0x3a] = 0.0f;
    }

    bool showstopper_motion() const {
        int previous = -1, turn = 0;
        for (std::size_t i = 0; i < 30; ++i) {
            const int direction = inputs[i].direction;
            if (direction >= 8 || direction == previous) continue;
            if (previous >= 0) {
                const int step = (previous - direction + 12) % 8 - 4;
                if (std::abs(step) > 2 || (turn && (turn > 0) != (step > 0))) return false;
                turn += step;
                if (std::abs(turn) >= 6) return true;
            }
            previous = direction;
        }
        return false;
    }

    template<class Accept>
    unsigned transition(const FoitMoveTable& moves, unsigned source, Accept accept,
                        unsigned oldest = FoitInputHistory{}.size() - 1) const {
        for (const auto& link : moves.transitions[source]) {
            if (link.target != source && accept(link.target) &&
                match_foit_condition(link.condition, inputs, facing_right, state, oldest)) return link.target;
        }
        return source;
    }

    void load_frame(const FoitAnimationFrame& frame) {
        const auto descriptor = [&](const auto& data) {
            if (data.clear_hit) hit = nullptr;
            if (data.hit) {
                hit = &*data.hit;
                hit_resolved = false;
            }
        };
        const auto present = [&](const auto& data) {
            // Capture the chosen record before its writes can invalidate the
            // condition. Rechecking a hurt record after it clears bit 0 loses VO.
            FoitAnimationFrame events{};events.script=data.script;events.sounds=data.sounds;
            visual.enter(events,state,inputs,facing_right);
            for(const auto& spawn:data.spawns)visual.pending.push_back({0,&spawn,0,0,1,false,state});
        };
        state.variables[0x3a] = 0.0f;
        apply(frame.script);
        descriptor(frame);
        ticks = frame.ticks;
        if (frame.sprites[1] > 1) pose = frame.sprites[1];
        present(frame);
        for (const auto& variant : frame.variants) {
            if (!match_foit_condition(variant.condition, inputs, facing_right, state)) continue;
            apply(variant.script);
            descriptor(variant);
            if (variant.duration) ticks = *variant.duration;
            present(variant);
        }
        record_duration=ticks;
        if (value(0x3a) != 0) ticks = 0;
    }

    void apply(const std::vector<FoitExpression>& script) {
        const float previous_facing = value(0x38);
        for(const auto& expression:script) {
            if(expression.destination.flags==0x11) {
                apply_foit_opponent_expression(expression,state,script_defaults());continue;
            }
            const auto contact_operand=[](const FoitOperand& operand){return operand.flags==0x81||operand.flags==0xa0;};
            const auto capture_operand=[](const FoitOperand& operand){return operand.flags==0x41||operand.flags==0x60;};
            if((contact_operand(expression.left)||contact_operand(expression.right)||contact_operand(expression.destination)) &&
               !capture_operand(expression.left)&&!capture_operand(expression.right)&&!capture_operand(expression.destination)) {
                apply_foit_contact_expression(expression,state,script_defaults());continue;
            }
            const float previous_x=value(0xa0);
            apply_foit_capture_expression(expression,state,script_defaults(),
                captured_target ? &target_state : nullptr,captured_defaults);
            if(mirror_script_positions && value(0x38)<0 && expression.destination.flags==1 &&
               expression.destination.value==0xa0 && expression.left.flags==1 && expression.left.value==0xa0 &&
               (expression.opcode==2 || expression.opcode==3))state.variables[0xa0]=previous_x-(value(0xa0)-previous_x);
        }
        for (auto expression : script) {
            if (expression.destination.flags != 0x28) continue;
            expression.destination.flags = 0x20;
            apply_foit_assignment(expression, state);
        }
        if (value(0x38) != previous_facing) {
            facing_right = value(0x38) > 0;
            state.variables[0x9e] = -value(0x9e);
        }
        if (!captured_target) return;
        if (!defer_throw_damage && value(throw_damage_slot) != 0 && value(0x74) > 0) {
            queue_capture_damage(static_cast<unsigned>(value(0x74)));
            state.variables[throw_damage_slot] = 0.0f;
        }
        // FUN_0049a7f0 attaches using abs(6f), then severs the relation
        // when 6f is negative. Victim b0 selects its later exit reaction.
        if(value(0x6f)<0) {release_target=true;release_pose=value(0x6f);}
    }

    void queue_capture_damage(unsigned damage) {
        throw_damage_requests.push_back({damage,move,state,target_state,hit,nullptr});
        throw_damage+=damage;
    }

    bool animate_movement(const FoitMoveTable& table,unsigned first,unsigned end) {
        if(move<first || move>=end)return false;
        if(!movement) {
            auto& playback=movement.emplace();playback.root=&table;playback.initialize(table);
            playback.authored_timeline=true;playback.initialize_before_links=true;
            playback.movement_first=first;playback.movement_end=end;
        }
        auto& playback=*movement;
        playback.state=state;playback.visual=std::move(visual);playback.inputs=inputs;
        // Host presentation and native slots represent the same latched
        // controls. Preserve externally set freeze/mode until a script writes
        // them, instead of replaying stale zero-valued adapter slots.
        playback.state.variables[0x47]=playback.visual.freeze;
        playback.state.variables[0x48]=playback.visual.super_mode;
        playback.move=move;playback.record=record;playback.ticks=ticks;
        playback.record_duration=record_duration;playback.pose=pose;playback.facing_right=facing_right;
        playback.x=value(0xa0);playback.y=value(0xa1);
        if(state.opponent_variables)playback.opponent.variables=*state.opponent_variables;
        if(!record&&!ticks)playback.start(move);
        // The common native evaluator reads this character's move/default
        // tables. The host integrates once after records and live variants.
        playback.advance_authored(state,false);
        state=playback.state;visual=std::move(playback.visual);move=playback.move;
        record=playback.record;ticks=playback.ticks;record_duration=playback.record_duration;
        pose=playback.pose;facing_right=playback.facing_right;hit=playback.hit;hit_resolved=playback.hit_resolved;
        age=std::min(age+1,unsigned(inputs.size()));
        return true;
    }

    // Finish loaded records before reading their successor. The bound also keeps
    // asset-authored immediate cycles from stalling a Training tick.
    void animate(const FoitMoveTable& moves, bool follow_successors = true) {
        bind_defaults(moves);
        if(follow_successors && animate_movement(moves,stand,normals))return;
        if (move == 558 && value(0xa9) <= 0) start(559);
        unsigned passes = 0;
        while (!ticks && passes++ < 32) {
            const auto& clip = moves.animations[move];
            if (record < clip.size()) {
                load_frame(clip[record++]);
            } else if (follow_successors) {
                // The jump dispatch records are immediate. Select their directional link
                // before following the neutral successor in the same update.
                const auto target = transition(moves, move, [&](unsigned id) {
                    return (move == 55 || move == 57 || move == 60 || move == 94 || move == 95) &&
                        id >= 61 && id <= 93;
                });
                const auto successor = move == 127 && (held & 4u) ? 128u : moves.successors[move];
                start(target != move ? target : successor);
            } else {
                return;
            }
        }
        if (ticks) --ticks;
        apply(moves.scripts[move]);
        if (const auto& tick = moves.tick_overrides.at(move); tick) {
            const auto execute = [&](const auto& data) {
                const auto saved=state;
                FoitAnimationFrame events{};events.script=data.script;events.sounds=data.sounds;
                visual.enter(events,state,inputs,facing_right);
                for(const auto& spawn:data.spawns)visual.pending.push_back({0,&spawn,0,0,1,false,state});
                apply(data.script);
                if(data.clear_hit)hit=nullptr;
                if(data.hit){hit=&*data.hit;hit_resolved=false;}
                if(data.script_flags&2) {
                    for(unsigned i=0;i<state.variables.size();++i)
                        if(i!=0x5d && i!=0x54 && i!=0x56 && i!=0x5b)state.variables[i]=saved.variables[i];
                } else if(data.script_flags&(4|8)) {
                    for(auto i:{0xa0,0xa1,0x9e,0x9f})state.variables[i]=saved.variables[i];
                }
            };
            // Native override alternatives have independent conditions. The
            // lunge's contact alternative latches a9 so its recovery link can
            // end the attack before another loop resets the contact counters.
            if(match_foit_condition(tick->condition,inputs,facing_right,state))execute(tick->frame);
            for(const auto& variant:tick->frame.variants)
                if(match_foit_condition(variant.condition,inputs,facing_right,state))execute(variant);
        }
        state.variables[0x3a] = 0.0f;
        age = std::min(age + 1, static_cast<unsigned>(inputs.size()));
    }

    void integrate(float& x, float& height, float& velocity, float left, float right) {
        const int mode = int(value(0x3b));
        if (mode == 4) return;
        const float horizontal = value(0x9e);
        x = std::clamp(x + (facing_right ? horizontal : -horizontal), left, right);
        height = std::max(0.0f, height + value(0x9f));
        velocity = value(0x9f);
        if (mode == 1 || mode == 2) velocity -= value(0x36);
        // Landing links in the original tables test grounded AND 9f < 0.
        // Keep the incoming downward velocity until that link enters the
        // authored landing record, which clears both velocity components.
        state.variables[0x9f] = velocity;
        if (mode == 1 || mode == 3) {
            state.variables[0x9e] = foit_horizontal_drag(horizontal,value(0x37));
        }
    }
};

}
