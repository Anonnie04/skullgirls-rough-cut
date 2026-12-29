struct Cursor {
    int move = -1, record = -1, left = -1;
};

// The Filia adapter stores elapsed ticks in separate animation clocks.
// Recover the displayed record, not the following tick's pending record.
// An absent mapping is explicit (-1) and must never count as a match.
Cursor clock_record(const skullgirls::FoitMoveTable& table, int move, unsigned elapsed,
                    std::uint32_t immediate) {
    const auto& frames = table.animations.at(move);
    for (unsigned i = 0; i < frames.size(); ++i) {
        if (i < 32 && (immediate & (1u << i))) continue;
        if (elapsed < frames[i].ticks)
            return {move, int(i), int(frames[i].ticks - elapsed - 1)};
        elapsed -= frames[i].ticks;
    }
    return {move};
}

int remaining_ticks(const Menu::PracticeFighter& fighter, const skullgirls::CerebellaPlayback& actor) {
    // Beowulf's attack evaluator decrements at the next update before
    // choosing a record. Shared movement, throw and reaction players
    // already consumed the display tick. A new reaction with no visible
    // record still shows the prior attack on the impact tick.
    const bool attack_clock = fighter.beowulf && !actor.movement && !fighter.throw_playback &&
        (!fighter.reaction_playback || !fighter.reaction_playback->record) &&
        actor.move >= skullgirls::BeowulfPlayback::first_attack &&
        actor.move <= skullgirls::BeowulfPlayback::last_attack;
    if (fighter.valentine && !actor.ticks && !actor.movement && !fighter.throw_playback && !fighter.reaction_playback)
        return fighter.valentine->record_overrun;
    return int(actor.ticks) - int(attack_clock && actor.ticks);
}

struct Observation {
    Cursor cursor;
    std::optional<std::uint64_t> capture_helper;
    unsigned held = 0, previous_pose = 0, dash_elapsed = 0, guard_elapsed = 0;
    float vx = 0;
    bool active = false;
    bool eligible = false;
    unsigned damage = 0;

    // A projectile grab leaves the point's own action clock running.
    // Only the helper that actually owns this victim supplies 6F. On
    // release the signed selector still describes the last displayed
    // record until the victim enters its first independent reaction.
    void sample_capture(const Menu& m, unsigned side) {
        const auto& victim = m.practice_players[side];
        const auto& grab = m.practice_players[1 - side].throw_playback;
        const auto* source = grab ? &*grab : nullptr;
        const bool pending = victim.reaction_playback && !victim.reaction_playback->record;
        const auto previous = std::exchange(capture_helper, std::nullopt);
        if (!source && !previous && victim.throw_phase != Menu::PracticeFighter::ThrowPhase::grabbed) return;
        if (!source || !source->captured_target) {
            const auto* captured = m.captured_visual_state(side);
            for (const auto& effect : m.practice_effects) {
                if (effect.side != 1 - side) continue;
                const bool held = effect.captured_target && captured == &effect.capture_state;
                const bool released = !effect.captured_target && pending && previous == effect.entity_id &&
                    effect.capture_release_pose < 0;
                if (!held && !released) continue;
                source = &effect;
                if (held) capture_helper = effect.entity_id;
                break;
            }
        }
        if (!source || (!source->captured_target && !pending)) return;
        const auto& table = m.practice_move_table(victim);
        const auto stun = m.named_record(table, "Throw_Stun");
        const auto selector = source->captured_target ? source->value(0x6f) : source->capture_release_pose;
        const int record = std::abs(int(selector)) - 1;
        if (stun < table.animations.size() && record >= 0 &&
            unsigned(record) < table.animations[stun].size() &&
            table.animations[stun][record].sprites[1] == victim.sprite())
            cursor = {int(stun), record, 0};
        vx = source->capture_state.variables[0x9e].value_or(0.f) * (victim.throw_facing_right ? 1.f : -1.f);
    }

    void sample(const Menu::PracticeFighter& f, const skullgirls::FoitMoveTable& table,
                float previous_x, bool frozen) {
        // A second projectile can enter a new reaction while the victim's
        // ordinary clock is frozen. Read the displayed cursor without
        // advancing that clock or polling the attack descriptor again.
        eligible = false;
        if (frozen) {
            if (f.reaction_playback && f.reaction_playback->record) {
                const auto& p = *f.reaction_playback;
                cursor = {int(p.move), int(p.record) - 1, int(p.ticks)};
            }
            return;
        }
        active = f.normal_hit || f.throw_active();
        damage = f.normal_hit && f.striking_normal >= 0 && f.striking_normal <= skullgirls::filia_snapback
            ? f.strike_damage(f.normal_hit) : 0;
        const auto pose = f.sprite();
        held = previous_pose == pose ? held + 1 : 0;
        previous_pose = pose;
        vx = f.practice_x - previous_x;
        const auto at = [&](int move, unsigned tick, unsigned skip = 1) {
            return clock_record(table, move, tick, skip);
        };
        const auto previous_move = cursor.move;
        cursor = {};
        if (const auto* actor = f.scripted()) {
            cursor = {int(actor->move), int(actor->record) - 1, remaining_ticks(f, *actor)};
            active = actor->hit != nullptr;
            damage = active ? actor->hit->damage : 0;
            vx = actor->value(0x9e) * (actor->facing_right ? 1.f : -1.f);
            // The reaction player takes over on its first displayed record.
            // Until then the impact frame still shows the previous move.
            if (f.reaction_playback && f.reaction_playback->record) {
                const auto& p = *f.reaction_playback;
                cursor = {int(p.move), int(p.record) - 1, int(p.ticks)};
                active = p.hit != nullptr;
                damage = active ? p.hit->damage : 0;
                vx = p.value(0x9e) * (p.facing_right ? 1.f : -1.f);
            }
            // The pose ranges below are specific to Filia. Other fighters
            // reuse the same sprite numbers for unrelated movement.
            return;
        } else if (f.reaction_playback) {
            const auto& p = *f.reaction_playback;
            cursor = {int(p.move), int(p.record) - 1, int(p.ticks)};
            if (f.burst_ticks || f.burst_fall_tick) {
                active = p.hit != nullptr;
                damage = p.hit ? p.hit->damage : 0;
                vx = p.value(0x9e) * (p.facing_right ? 1.f : -1.f);
            }
        } else if (pose >= 862 && pose <= 919) {
            // Enter/leave switch phase at the end of the displayed tick,
            // so use the pose to disambiguate the boundary. Hitstop above
            // suspends these clocks just as it suspends the guard player.
            if (pose < 889) {
                int move = pose < 868 ? 360 : pose < 871 ? 361 : pose < 873 ? 363 :
                    pose < 876 ? 365 : pose < 879 ? 366 : pose < 882 ? 368 :
                    pose < 884 ? 369 : pose < 887 ? 370 : 372;
                if ((move == 361 || move == 366 || move == 370) &&
                    ((previous_move >= 373 && !(move != 370 && (previous_move == 392 || previous_move == 393))) ||
                     previous_move == move + 1)) ++move;
                guard_elapsed = previous_move == move ? guard_elapsed + 1 : 0;
                cursor = at(move, guard_elapsed);
                if (cursor.record < 0) cursor = at(move, guard_elapsed = 0);
            } else if (pose >= 914 || (pose >= 904 && pose <= 908) || (pose >= 895 && pose <= 899)) {
                cursor = at(pose >= 914 ? 395 : pose >= 904 ? 389 : 380, f.guard_tick - 1);
            } else if (pose >= 909) {
                cursor = f.guard_tick < 6 ? at(392, f.guard_tick) : at(393, (f.guard_tick - 6) % 9);
            } else {
                const int move = pose < 892 ? 375 : pose < 895 ? 377 : pose < 902 ? 384 : 386;
                cursor = f.guard_tick ? at(move + 1, (f.guard_tick - 1) % (move < 380 ? 9 : 6)) : at(move, 0);
            }
        } else if (f.throw_playback) {
            const auto& p = *f.throw_playback;
            cursor = {int(p.move), int(p.record) - 1, int(p.ticks)};
            vx = (p.facing_right ? 1.f : -1.f) * p.value(0x9e);
        } else if (f.throw_phase == Menu::PracticeFighter::ThrowPhase::grabbed) {
            vx = f.jump_horizontal;
        } else if (f.throw_phase == Menu::PracticeFighter::ThrowPhase::start) {
            vx = f.aerial_throw ? f.jump_horizontal : f.dash_facing_right ? f.dash_velocity : -f.dash_velocity;
            cursor = at(f.throw_source, f.throw_tick - 1,
                        f.aerial_throw ? 0x49 : 0x51);
        } else if (f.throw_phase == Menu::PracticeFighter::ThrowPhase::whiff) {
            vx = f.aerial_throw ? f.jump_horizontal : f.dash_facing_right ? f.dash_velocity : -f.dash_velocity;
            cursor = at(f.aerial_throw ? 132 : 121, f.throw_tick - 1);
        } else if (f.blockbuster_playback) {
            const auto& p = *f.blockbuster_playback;
            cursor = {int(p.move), int(p.record) - 1, int(p.ticks)};
            vx = (p.facing_right ? 1.f : -1.f) * p.value(0x9e);
            active = p.hit != nullptr;
            damage = p.hit ? p.hit->damage : 0;
        } else if (f.special_playback && f.striking_normal >= skullgirls::updo_light) {
            const auto& p = *f.special_playback;
            cursor = {int(p.move), int(p.record) - 1, int(p.ticks)};
            vx = (p.facing_right ? 1.f : -1.f) * p.value(0x9e);
        } else if (f.striking_normal >= 0) {
            const auto attack = f.striking_normal;
            if (attack <= skullgirls::rapid_crouch_lp && f.next_script_record) {
                const auto move = skullgirls::filia_foit_normals[attack];
                const unsigned record = f.next_script_record - 1;
                const auto duration = skullgirls::filia_normals[attack][record].ticks;
                cursor = {int(move), int(record), f.normal_tick ? int(duration - f.normal_tick) : 0};
                vx = attack >= 12 && attack < 18 ? f.jump_horizontal :
                    (f.normal_facing_right ? 1.f : -1.f) * f.script_state.variables[0x9e].value_or(0);
            } else if (f.visual.source >= 0 && f.visual.next_record) {
                cursor = {f.visual.source, int(f.visual.next_record - 1)};
                if (cursor.record < int(table.animations.at(cursor.move).size())) {
                    const auto ticks = table.animations[cursor.move][cursor.record].ticks;
                    cursor.left = f.normal_tick ? int(ticks) - int(f.normal_tick) : 0;
                }
            }
        } else if (!f.movement_sprite) {
            vx = f.ground_facing * f.dash_velocity;
            cursor = at(20, f.idle_tick);
        } else if (pose >= 22 && pose <= 39) {
            vx = f.ground_facing * f.dash_velocity;
            cursor = at(21, f.stance_tick - 1 - unsigned(skullgirls::crouch_enter.size()));
        } else if (pose >= 40 && pose <= 44) {
            vx = f.ground_facing * f.dash_velocity;
            cursor = at(22, f.stance_tick - 1, 5);
        } else if (pose >= 45 && pose <= 49) {
            vx = f.ground_facing * f.dash_velocity;
            cursor = at(23, f.stance_tick - 1);
        } else if (pose >= 50 && pose <= 58) {
            cursor = at(pose < 54 ? 24 : 25, f.ground_transition_tick - 1);
            vx = f.ground_facing * f.dash_velocity;
        } else if (pose >= 59 && pose <= 70) {
            vx = f.ground_facing * f.dash_velocity;
            cursor = at(27, f.walk_tick - 1, 1 | (1 << 9) | (1 << 12));
        } else if (pose >= 71 && pose <= 72) {
            vx = f.ground_facing * f.dash_velocity;
            cursor = f.walk_direction < 0 ? at(29, f.walk_tick - 1) : at(31, f.ground_transition_tick - 1);
        } else if (pose >= 73 && pose <= 92) {
            vx = f.ground_facing * f.dash_velocity;
            cursor = at(30, f.walk_tick - 7, 1 | (1 << 6) | (1 << 17));
        } else if (pose >= 93 && pose <= 112) {
            const auto move = pose >= 107 ? 40 : pose == 98 ? 37 : pose >= 99 ? 38 :
                f.forward_dash == Menu::PracticeFighter::ForwardDash::stop ? 39 : 36;
            dash_elapsed = previous_move == move ? dash_elapsed + 1 : 0;
            cursor = at(move, dash_elapsed, move == 36 ? 0x1004 : move == 40 ? 4 : move == 38 ? 0x42 : 1);
            if (move == 38 && cursor.record < 0) cursor = at(38, dash_elapsed = 0, 0x42);
            vx = (f.dash_facing_right ? 1.f : -1.f) * f.dash_velocity;
        } else if (pose >= 113 && pose <= 118) {
            vx = f.jump_horizontal;
            const auto elapsed = f.landing ? f.landing - 1 : unsigned(skullgirls::jump_landing.size());
            cursor = elapsed < 2 ? at(f.attack_landing ? 42 : 41,elapsed) : at(43,elapsed - 2);
        } else if (pose >= 119 && pose <= 124) {
            vx = (f.jump_facing_right ? 1.f : -1.f) * f.dash_velocity;
            cursor = at(f.super_jump ? 55 : f.dash_jump ? 53 : 52,
                        f.jump_start ? f.jump_start - 2 : 3);
        } else if (pose >= 130 && pose < 142) {
            if (f.pending_air_dash) {
                // The queued dash waits in 86/89, which reuse the rise poses.
                const auto move = f.pending_air_dash == Menu::PracticeFighter::strict_air_dash ? 87 :
                    f.pending_air_dash > 0 ? 86 : 89;
                cursor = at(move, skullgirls::filia_air_dash_lockout - f.air_dash_lockout - 1);
            } else {
                cursor = at(59 + int(pose - 130), pose % 2 ? 0 : f.air_ticks - 1, pose % 2 ? 0 : 1);
            }
        } else if (pose >= 142 && pose < 166) {
            cursor = at(71 + int(pose - 142) / 4, f.fall_tick - 1, 0);
        } else if (pose >= 166 && pose < 181) {
            const int base = 77 + 2 * ((int(pose) - 166) / 5);
            const unsigned tick = f.fall_tick - (f.air_dash_fall || f.air_hurt_fall ? 0 : 10);
            cursor = (pose - 166) % 5 == 4 ? at(base + 1, held % 30) : at(base, tick - 1);
        } else if (pose >= 181 && pose <= 189) {
            cursor = at(83 + int(pose - 181) / 3, f.fall_tick - (f.air_hurt_fall ? 1 : 11));
        } else if (pose >= 190 && pose <= 197) {
            vx = (f.jump_facing_right ? 1.f : -1.f) * f.dash_velocity;
            cursor = at(pose < 194 ? 88 : 90, f.air_dash_tick - 1, 0);
        }
        if (pose >= 130 && pose < 190 && !f.blockbuster_playback) vx = f.jump_horizontal;
        if (pose >= 862 && pose <= 919) vx = f.guard_stance == Menu::PracticeFighter::GuardStance::airborne ? f.jump_horizontal :
            (f.dash_facing_right ? 1.f : -1.f) * f.dash_velocity;
    }
};
