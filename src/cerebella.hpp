#pragma once

#include "filia_movement.hpp"
#include "foit_script.hpp"
#include "foit_effects.hpp"

#include <algorithm>
#include <cmath>
#include <cstring>
#include <limits>
#include <memory>

namespace skullgirls {

// The Windows Cerebella move table has its own indices and default physics slots.
struct CerebellaPlayback {
    static constexpr unsigned stand = 20, crouch = 21, normals = 96;
    static constexpr unsigned first_attack = 98, last_attack = 238;
    static constexpr float gravity = 1.6666667461395264f;

    unsigned move = stand, record = 0, ticks = 0, age = 0, pose = 2, held = 0;
    bool facing_right = true, hit_resolved = false, reacting = false;
    // An immediate attack marker and the first idle record can run
    // on one tick. The opposing guard reads their combined threat.
    bool marker_threat = false;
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
    float record_protection = 0;
    float contact_height = 0;
    std::optional<unsigned> frozen_command;
    float meter_remainder = 0;
    std::uint32_t script_random_state = 1;
    bool uses_script_random = false;

    void publish_meter(unsigned& meter) {
        const float exact=std::clamp(state.team_variables[0x42].value_or(float(meter)*100+meter_remainder),0.0f,500.0f);
        meter=unsigned(exact/100);meter_remainder=exact-float(meter)*100;
        state.variables[0x42]=exact;
    }

    void bind_defaults(const FoitMoveTable& table) {
        if (!state.voice_choice) state.voice_choice=0;
        state.category_definitions = &table.categories;
        state.category_move = move;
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
        frozen_command.reset();
        movement.reset();record_duration=0;
        state.variables[0x3d]=record_protection=0.f;
        state.enter_move(target, script_defaults(), move);
        // 0049CFBF, only on a fighter entering a qualifying move. The
        // record timer advances -5 to -4 before the next lesson callback.
        if (value(0x8a)>0.f && state.move_categories &&
            std::find(state.move_categories->begin(),state.move_categories->end(),
                      category_hash("PBGCFlashOK"))!=state.move_categories->end()) {
            constexpr auto flash=category_hash("PushblockGuardCancel");
            float packed;
            std::memcpy(&packed,&flash,sizeof(packed));
            state.variables[0x4d]=packed;
            state.variables[0x4e]=15.f;
            state.variables[0x8a]=-5.f;
            // 0049D070 requests the front forcefield once. Hitspark
            // chooses its own animation and attached effects.
            auto& request=visual.pending.emplace_back();
            request.effect=401;
            request.parent.variables[0x2f]=state.variables[0x2f];
        }
        move = target;
#ifdef SKULLGIRLS_FOIT_MOVE_OBSERVER
        SKULLGIRLS_FOIT_MOVE_OBSERVER(state,target);
#endif
        record = ticks = age = 0;
        // FUN_0049cdf0 resets the move's contact counters. An inherited
        // descriptor stays consumed until a record clears or replaces it.
        if (!hit) hit_resolved = false;
    }

    void report_contact(bool blocked,bool point=true) {
        if(point)hit_resolved = true;
        auto& counter = state.variables[blocked ? 0x02 : 0x01];
        *counter += 1.0f;
        state.variables[0x03] = value(0x03) + 1.0f;
    }

    void sample(unsigned direction, unsigned pressed, unsigned buttons, bool grounded, unsigned meter) {
        std::move_backward(inputs.begin(), inputs.end() - 1, inputs.end());
        inputs.front() = foit_input_sample(direction, pressed, buttons, held & ~buttons);
        sample_rotation(inputs.front().direction);
        held = buttons | pressed;
        state.variables[0x05] = grounded ? 1.0f : 0.0f;
        state.variables[0x3e] = grounded ? 2.0f : 1.0f;
        const float exact=std::clamp(float(meter)*100+meter_remainder,0.0f,500.0f);
        state.variables[0x42] = state.team_variables[0x42] = exact;
        state.variables[0x3a] = 0.0f;
    }

    // FUN_004a3810, called once per new input. The same-tick command
    // rescans read slot 23 without adding another direction sample.
    // The counter bytes at +341..343 survive move changes and rollback.
    int rotation_time = 0, rotation_steps = 0, rotation_direction = -1;

    void sample_rotation(int direction) {
        auto& turn = state.variables[0x23];
        if (direction == 8) {
            if (rotation_time > 0) {
                rotation_time = 0;
                return;
            }
            rotation_time = std::max(-9, rotation_time - 1);
            if (rotation_time < -5) {
                rotation_steps = 0;
                rotation_direction = -1;
            }
            // Neutral discards the partial circle before the last command
            // expires. A completed rotation can still trigger in this gap.
            if (rotation_time < -8) turn = 0.0f;
            return;
        }

        int delta = rotation_direction < 0 ? 0 : rotation_direction - direction;
        if (delta > 4) delta -= 8;
        if (delta < -4) delta += 8;
        rotation_direction = direction;
        if (!delta) {
            rotation_time = std::min(6, std::max(0, rotation_time) + 1);
            if (rotation_time == 6) {
                rotation_steps = 0;
                turn = 0.0f;
            }
            return;
        }
        rotation_time = 0;
        if (std::abs(delta) > 2 || rotation_steps * delta < 0) {
            rotation_steps = 0;
            rotation_direction = -1;
            turn = 0.0f;
            return;
        }
        rotation_steps = std::clamp(rotation_steps + delta, -48, 48);
        turn = float(rotation_steps) * (facing_right ? 1.0f : -1.0f);
    }

    template<class Accept>
    unsigned transition(const FoitMoveTable& moves, unsigned source, Accept accept,
                        unsigned /*oldest*/ = FoitInputHistory{}.size() - 1) const {
        // 004985C0 passes the authored buffer and slot 8d delay. Move age
        // does not truncate input history when a controller changes moves.
        const auto selected=select_foit_transition(moves.transitions[source],inputs,facing_right,state,
            [&](unsigned target){return target!=source && accept(target) && state.permits(moves,target);});
        return selected?moves.transitions[source][*selected].target:source;
    }

    // A marker can award team meter before 0049876d scans the same input
    // again. Only take a newly enabled link. Other immediate transitions
    // remain with the character's normal record dispatcher.
    unsigned meter_link(const FoitMoveTable& moves) {
        const float prior = value(0x42);
        const float now = state.team_variables[0x42].value_or(prior);
        if (!value(0x3a) || now <= prior) return move;
        state.variables[0x42] = now;
        for (const auto& link : moves.transitions.at(move)) {
            if (link.target == move || !state.permits(moves,link.target) ||
                !match_foit_condition(link.condition,inputs,facing_right,state)) continue;
            state.variables[0x42] = prior;
            const bool enabled = bool(match_foit_condition(link.condition,inputs,facing_right,state));
            state.variables[0x42] = now;
            return enabled ? move : link.target;
        }
        return move;
    }

    void load_frame(const FoitAnimationFrame& frame, bool evaluate_ticks=false,
                    const std::vector<std::uint32_t>* opponent_tags=nullptr) {
        const bool entering=!evaluate_ticks || !ticks;
        // A selected variant requests a fresh descriptor even when the
        // same variant was active on the previous held tick.
        const auto descriptor = [&](const auto& data, bool variant) {
            if (data.clear_hit) hit = nullptr;
            if (data.hit && (entering || variant || hit!=&*data.hit)) {
                hit = &*data.hit;
                hit_resolved = false;
            }
        };
        bool threatens = false;
        const auto present = [&](const auto& data) {
            threatens |= (data.serialized_flags & 0x100000u) != 0;
            // Capture the chosen record before its writes can invalidate the
            // condition. Rechecking a hurt record after it clears bit 0 loses VO.
            FoitAnimationFrame events{};events.script=data.script;
            if (entering) events.sounds=data.sounds;
            visual.enter(events,state,inputs,facing_right);
            for(const auto& spawn:data.spawns)visual.pending.push_back({0,&spawn,0,0,1,false,state});
        };
        state.variables[0x3a] = 0.0f;
        if(!evaluate_ticks)state.variables[0x3d]=0.f;
        if (entering || !(frame.script_flags&1)) apply(frame.script);
        descriptor(frame, false);
        unsigned duration = frame.ticks;
        if (frame.sprites[1] > 1) pose = frame.sprites[1];
        present(frame);
        const auto matches = [&](const FoitCondition& condition) {
            if (!opponent_tags) return match_foit_condition(condition, inputs, facing_right, state);
            // 00491b40 tests category membership against the selected
            // actor's move. Relation 11 addresses the opposing point.
            auto bound = condition;
            for (auto& step : bound.steps) for (auto& test : step.tests) {
                if ((test.opcode != 0x20 && test.opcode != 0x21) || test.left.flags != 0x11 ||
                    test.left.value != 0x27 || test.destination.flags != 0x24) continue;
                const auto end = opponent_tags->end();
                const bool found = std::find(opponent_tags->begin(), end, test.destination.value) != end;
                test.left = {0, found ? 0x3f800000u : 0u};
                test.destination = {0, test.opcode == 0x20 ? 0x3f800000u : 0u};
                test.opcode = 0x12;
            }
            return match_foit_condition(bound, inputs, facing_right, state);
        };
        for (const auto& variant : frame.variants) {
            if (!matches(variant.condition)) continue;
            if (entering || !(variant.script_flags&1)) apply(variant.script);
            descriptor(variant, true);
            if (variant.duration) duration = *variant.duration;
            present(variant);
        }
        ticks=entering ? duration : unsigned(std::max(0,int(ticks)+int(duration)-int(record_duration)));
        record_duration=duration;
        record_protection=value(0x3d);
        if (!evaluate_ticks && value(0x3a) != 0) {
            marker_threat |= threatens;
            ticks = 0;
        }
    }

    void apply(const std::vector<FoitExpression>& script) {
        const float previous_facing = value(0x38);
        for(auto expression:script) {
            // 0048BE70 resolves each random operand with one draw from
            // the match's 15-bit stream before evaluating the assignment.
            for(auto* operand:{&expression.left,&expression.right})if(uses_script_random && operand->flags==4) {
                float limit;std::memcpy(&limit,&operand->value,4);
                script_random_state=script_random_state*0x41c64e6du+0x3039u;
                const float value=std::trunc(limit*float((script_random_state>>16)&0x7fffu)/32768.f);
                operand->flags=0;std::memcpy(&operand->value,&value,4);
            }
            if(expression.destination.flags==0x11 || expression.destination.flags==0x30 || expression.destination.flags==0x32) {
                apply_foit_opponent_expression(expression,state,script_defaults());continue;
            }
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

    static std::int32_t native_integer(float number) {
        // CVTTSS2SI, including the x86 indefinite result.
        if(!std::isfinite(number)||double(number)<-2147483648.0||double(number)>=2147483648.0)
            return std::numeric_limits<std::int32_t>::min();
        return std::int32_t(number);
    }
    void flush_capture_damage() {
        if(!captured_target)return;
        const auto hits=std::max(0,native_integer(value(0x73)));
        const auto damage=native_integer(value(0x74));
        if(hits||damage) {
            FoitDamageRequest request{};
            request.move=move;request.source=state;request.victim=target_state;request.descriptor=hit;
            request.native_capture=true;request.capture_hits=unsigned(hits);request.capture_damage=damage;
            throw_damage_requests.push_back(std::move(request));
            // The host drains hit-only and negative-damage callbacks too.
            throw_damage=1;
        }
        // FUN_004978c0 leaves these values intact. The next evaluator pass
        // clears them before any record scripts are evaluated.
        if(value(0x6f)<0){release_target=true;release_pose=value(0x6f);}
    }

    void queue_capture_damage(unsigned damage) {
        throw_damage_requests.push_back({damage,move,state,target_state,hit,nullptr});
        throw_damage+=damage;
    }

    bool animate_movement(const FoitMoveTable& table,unsigned first,unsigned end,
                          MotionEntry entry=MotionEntry::current) {
        if((move<first || move>=end) && !guard_motion(table, move)) {
            // Attack adapters retaining a frame over several ticks must
            // reapply its mask before evaluating this tick's overrides.
            state.variables[0x3d]=record_protection;
            return false;
        }
        if(!movement) {
            auto& playback=movement.emplace();playback.root=&table;playback.initialize(table);
            playback.authored_timeline=true;playback.initialize_before_links=true;
            playback.movement_first=first;playback.movement_end=end;
            // Landing records can inherit the preceding aerial descriptor.
            // The first clear_hit or replacement ends that installation.
            playback.hit=hit;
            playback.hit_resolved=hit_resolved;
            playback.preserve_world_velocity_on_turn=true;
        }
        auto& playback=*movement;
        // An expiring attack can return to Stand while down is held,
        // or Crouch after release. The next motion scans its own links
        // in the same update, before displaying an idle record.
        // 0049a7f0 runs the successor's setup record before 004985c0
        // scans the immediate links. Preserve the writes on that record
        // even when Uncrouching or a directional fall wins the same tick.
        const bool recovery = entry == MotionEntry::recovery || entry == MotionEntry::recovery_after_timers;
        playback.initialize_before_links = entry != MotionEntry::successor && entry != MotionEntry::successor_after_timers;
        playback.consume_immediate_ticks = recovery;
        // Guard recovery and air-dash startup use immediate records.
        // A zero lockout can take the dash link on this very update.
        const auto& name = table.names.at(move);
        // A post-block cross-up can enter WalkFwd on the old facing.
        // Its immediate marker still scans the TurnStanding link.
        const bool walking_away = (name == "WalkFwd" || name == "WalkBack") && value(0x17) != value(0x38);
        const bool takeoff_commands = table.entity_name == "Cerebella" && name.rfind("Jump_Start", 0) == 0;
        // The first airborne record can enter the original Normals
        // dispatcher before displaying an ordinary rise frame. Admit its
        // authored destinations for this handoff, retaining their order.
        playback.movement_end = end;
        if (takeoff_commands && end < table.transitions.size()) {
            playback.movement_end = end + 1;
            for (const auto& link : table.transitions[end])
                playback.movement_end = std::max(playback.movement_end, unsigned(link.target) + 1);
        }
        playback.rescan_immediate_links = recovery || walking_away || name == "TurnStanding" || guard_motion(table, move) ||
            name == "AirDash" || name == "AirBackdash" ||
            (table.entity_name == "Peacock" &&
             (name == "AirDash_Strict" || name.rfind("Jump_Start", 0) == 0)) ||
            // 00498ae0 scans the first airborne record on the takeoff tick.
            // A fresh normal on that tick must not disappear in Jump_N.
            takeoff_commands;
        // The movement rescan observes the same forbidden categories as
        // the first command scan. Otherwise a locked jump can start here.
        playback.check_command_locks=!state.locked.tags.empty();
        playback.state=state;playback.visual=std::move(visual);playback.inputs=inputs;
        // Host presentation and native slots represent the same latched
        // controls. Preserve externally set freeze/mode until a script writes
        // them, instead of replaying stale zero-valued adapter slots.
        playback.state.variables[0x47]=playback.visual.freeze;
        playback.state.variables[0x48]=playback.visual.super_mode;
        playback.move=move;playback.record=record;playback.ticks=ticks;
        playback.record_duration=record_duration;playback.pose=pose;playback.facing_right=facing_right;
        playback.x=value(0xa0);playback.y=value(0xa1);
        if(state.opponent_bits)playback.opponent.bits=*state.opponent_bits;
        if(state.opponent_variables)playback.opponent.variables=*state.opponent_variables;
        // The adapter already performed 0049cdf0 on entry. This is a
        // transfer of that same actor, not another move entry; restarting
        // here would replace slot 28 with the incoming move itself.
        // The common native evaluator reads this character's move/default
        // tables. The host integrates once after records and live variants.
        // Attack adapters own the post-record timer tick across a
        // recovery handoff. Each timer ticks only once.
        playback.advance_authored(state, false, 0.f, {}, nullptr, entry);
        state=playback.state;visual=std::move(playback.visual);move=playback.move;
        record=playback.record;ticks=playback.ticks;record_duration=playback.record_duration;
        pose=playback.pose;facing_right=playback.facing_right;hit=playback.hit;hit_resolved=playback.hit_resolved;
        age=std::min(age+1,unsigned(inputs.size()));
        return true;
    }

    void apply_tick_override(const FoitMoveTable& moves) {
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
    }

    // Finish loaded records before reading their successor. The bound also keeps
    // asset-authored immediate cycles from stalling a Training tick.
    void animate(const FoitMoveTable& moves, bool follow_successors = true) {
        bind_defaults(moves);
        if(follow_successors && animate_movement(moves,stand,normals))return;
        const FoitRecordTimerTick timer_tick{state};
        if (move == 558 && value(0xa9) <= 0) start(559);
        // Rush Punch writes speed on every tick of its sliding record.
        // The capture controller consumes throw markers separately.
        if (ticks && record && attacking() && !captured_target &&
            (!grab_successor() || move == 157 || move == 209)) {
            if (move == 229) apply(moves.scripts[move]);
            load_frame(moves.animations[move].at(record-1), true);
        }
        unsigned passes = 0;
        while (!ticks && passes++ < 32) {
            const auto& clip = moves.animations[move];
            if (record < clip.size()) {
                // The last Arm Skip marker restores horizontal speed
                // before its immediate rescan enters the recovery move.
                if (move == 229) apply(moves.scripts[move]);
                load_frame(clip[record++]);
                // The velocity override on j.HP also runs on its
                // immediate startup and recovery records.
                if (value(0x3a) != 0 && move < moves.names.size() &&
                    moves.names[move].compare(0, 2, "j.") == 0)
                    apply_tick_override(moves);
                // j.WP and both repeats arm the chain on an immediate
                // marker. Rescan the authored link before displaying the
                // next record, with the original sample and input buffer.
                if (follow_successors && value(0x3a) && (move == 113 || move == 115 || move == 116)) {
                    const auto next = transition(moves, move, [](unsigned id) {
                        return id == 115 || id == 116;
                    }, age ? age - 1 : 63);
                    if (next != move) start(next);
                }
                // 0049A7F0 rescans after the glide marker enables A8.
                // Releasing HP on that marker exits before its next pose.
                if (follow_successors && value(0x3a) && (move==127 || move==128)) {
                    const auto next=transition(moves,move,[](unsigned id){return id==128 || id==129;});
                    if(next!=move)start(next);
                }
                if (const auto next = meter_link(moves); next != move) start(next);
                // SpecialRun_End enables KaraShowtime on its immediate
                // stop marker. 00498AE0 rescans before the stop pose; the
                // two-button command must not be consumed as plain RunStop.
                if(follow_successors && value(0x3a) && move<moves.names.size() &&
                   moves.names[move]=="SpecialRun_End") {
                    const auto next=transition(moves,move,[&](unsigned id){
                        return id<moves.names.size() && moves.names[id]=="KaraShowtime";
                    });
                    if(next!=move)start(next);
                }
            } else if (follow_successors) {
                // The jump dispatch records are immediate. Select their directional link
                // before following the neutral successor in the same update.
                const auto target = transition(moves, move, [&](unsigned id) {
                    // Arm Skip decrements its loop count on the last
                    // immediate record before selecting recovery.
                    if (move == 229 && id == 230) return true;
                    if (move == 309 && id == 456) return true;
                    if ((move==127 && id==128) || (move==128 && id==129)) return true;
                    return (move == 55 || move == 57 || move == 60 || move == 94 || move == 95) &&
                        id >= 61 && id <= 93;
                });
                const auto successor = moves.successors[move];
                const auto entry = attacking() ? MotionEntry::recovery_after_timers : MotionEntry::successor_after_timers;
                start(target != move ? target : successor);
                if (animate_movement(moves, stand, normals, entry)) return;
            } else {
                return;
            }
        }
        if (ticks) --ticks;
        if (move != 229) apply(moves.scripts[move]);
        apply_tick_override(moves);
        state.variables[0x3a] = 0.0f;
        age = std::min(age + 1, static_cast<unsigned>(inputs.size()));
    }

    void integrate(float& x, float& height, float& velocity, float left, float right, float floor = 0.f,
                   bool collide_with_floor = true, std::array<float,2> pending = {}, bool horizontal_first = false) {
        const int mode = int(value(0x3b));
        const float horizontal = value(0x9e);
        float dx = pending[0] + (mode == 4 ? 0.f : facing_right ? horizontal : -horizontal);
        if(horizontal_first)dx=std::clamp(dx,left-x,right-x);
        const float dy = pending[1] + (mode == 4 ? 0.f : value(0x9f));
        const auto step = collide_with_floor ? foit_floor_step(height, dx, dy, value(0x8e), value(5) != 0, floor)
                                             : FoitFloorStep{dx, (height + floor + dy) - floor, false};
        x = horizontal_first ? x + step.horizontal : std::clamp(x + step.horizontal, left, right);
        height = step.height;
        state.variables[5] = step.contact ? 1.f : 0.f;
        contact_height = step.contact ? height : 0.f;
        velocity = value(0x9f);
        // Mode 4 suppresses displacement and gravity, but the script may
        // still have replaced the stored velocity (e.g. double jump).
        if (mode == 4) return;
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
