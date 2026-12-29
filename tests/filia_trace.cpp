#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/foit_script.hpp"
void trace_move_entry(const skullgirls::FoitScriptState&,unsigned);
#define SKULLGIRLS_FOIT_MOVE_OBSERVER trace_move_entry
#include "../src/main_menu.cpp"
#include <iomanip>
#include <iostream>
#include <sstream>
namespace {
Menu* entry_menu=nullptr;
bool entry_enabled=false,entry_mode=false;
bool team_entry_mode=false;
bool reserve_entry_mode=false;
bool sequel_entry_mode=false;
const skullgirls::FoitMoveTable* sequel_entry_table=nullptr;
unsigned sequel_entry_side=0;
bool engine_state_mode=false;
std::string entry_case;
unsigned entry_tick=0;
}
void trace_move_entry(const skullgirls::FoitScriptState& state,unsigned move) {
    if(!entry_enabled || !entry_menu)return;
    for(unsigned side=0;side<2;++side) {
        const auto& fighter=entry_menu->practice_players[side];
        const auto* actor=fighter.scripted();
        const auto matches=[&](const auto& playback){return playback && &playback->state==&state;};
        if((actor && (&actor->state==&state || matches(actor->movement))) ||
           matches(fighter.reaction_playback) || matches(fighter.throw_playback) ||
           matches(fighter.special_playback) || matches(fighter.blockbuster_playback) ||
           matches(fighter.sequel_entry)) {
            if(sequel_entry_mode)
                std::cerr<<"DHCENTRY "<<entry_case<<' '<<entry_tick<<' '<<side<<' '<<move<<'\n';
            else if(team_entry_mode)
                std::cerr<<"TEAM_POINT "<<entry_case<<' '<<entry_tick<<' '<<side<<' '
                         <<entry_menu->practice_teams[side].active_slot<<' '<<move<<'\n';
            else std::cerr<<"ENTRY "<<entry_case<<' '<<entry_tick<<' '<<side<<' '<<move<<'\n';
            if(engine_state_mode) {
                std::cerr<<std::setprecision(9)<<"ENTRYSTATE "<<entry_case<<' '<<entry_tick<<' '<<side<<' '<<move;
                for(const auto& value:state.variables)std::cerr<<' '<<value.value_or(0.f);
                std::cerr<<' ';
                for(const auto& bit:state.bits)std::cerr<<(bit.value_or(false)?'1':'0');
                std::cerr<<'\n';
            }
            return;
        }
        if(team_entry_mode)for(unsigned slot=0;slot<3;++slot) {
            const auto& reserve=entry_menu->practice_teams[side].regular_departures[slot];
            if(reserve && &reserve->playback.state==&state) {
                std::cerr<<"RESERVE "<<entry_case<<' '<<entry_tick<<' '<<side<<' '<<slot<<' '<<move<<'\n';
                return;
            }
        }
        if(reserve_entry_mode) {
            const auto& assist=entry_menu->practice_teams[side].assist;
            if(!assist)continue;
            const auto& reserve=assist->fighter;
            const auto* playback=reserve.scripted();
            if((playback && (&playback->state==&state || matches(playback->movement))) ||
               matches(reserve.throw_playback) || matches(reserve.reaction_playback)) {
                std::cerr<<"ASSIST "<<entry_case<<' '<<entry_tick<<' '<<side<<' '
                         <<assist->actor.slot<<' '<<move<<'\n';
                return;
            }
        }
    }
    // start_practice_sequel constructs the incoming actor locally, then
    // transfers it to the point slot. Observe its actual start() too.
    if(sequel_entry_mode && sequel_entry_table &&
       state.category_definitions==&sequel_entry_table->categories && state.variables[0x1b]==0.f)
        std::cerr<<"DHCENTRY "<<entry_case<<' '<<entry_tick<<' '<<sequel_entry_side<<' '<<move<<'\n';
}
namespace {
#include "combat_fixture.inc"

// One process for the entire input batch. Keep the installed data resident,
// and let the normal two-player practice tick handle every input and contact.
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
    std::optional<Cursor> capture_cursor;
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
        const auto prior_cursor = std::exchange(capture_cursor, std::nullopt);
        // A zero-selector unlink can also return the captor to Stand and
        // destroy its controller in this update. The victim still displays
        // its last Throw_Stun record until its independent exit scan.
        if (!source && pending && prior_cursor) {
            auto released = *prior_cursor;
            // A signed final attachment can choose a different record
            // before the captor returns to Stand. Its published 6F retains
            // that selector; only a zero unlink keeps the preceding one.
            const auto* owner = m.practice_players[1 - side].scripted();
            if (owner && owner->value(0x6f) < 0)
                released.record = std::abs(int(owner->value(0x6f))) - 1;
            const auto& table = m.practice_move_table(victim);
            if (released.move >= 0 && unsigned(released.move) < table.animations.size() &&
                released.record >= 0 && unsigned(released.record) < table.animations[released.move].size() &&
                table.animations[released.move][released.record].sprites[1] == victim.sprite())
                capture_cursor = cursor = released;
            else if (released.move >= 0 && unsigned(released.move) < table.animations.size()) {
                const auto& records = table.animations[released.move];
                const auto shown = std::find_if(records.begin(), records.end(), [&](const auto& record) {
                    return record.sprites[1] == victim.sprite();
                });
                if (shown != records.end())
                    capture_cursor = cursor = {released.move, int(shown-records.begin()), 0};
            }
            const auto& state = victim.reaction_playback->state;
            vx = state.variables[0x9e].value_or(0.f) * state.variables[0x38].value_or(1.f);
            return;
        }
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
            capture_cursor = cursor = {int(stun), record, 0};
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

void write_actor(const Menu& m, unsigned side, const Observation& obs) {
    const auto& f = m.practice_players[side];
    const auto& stats = m.hud_stats[side];
    const bool captured=f.throw_phase==Menu::PracticeFighter::ThrowPhase::grabbed || f.fenrir_captured;
    // Attachment displacement is not the captured actor's script velocity.
    // This also covers the unpaired Filia runner, which has no capture cursor
    // sampling pass. Read the same live bank used to render the held victim.
    const auto* held = captured ? m.captured_visual_state(side) : nullptr;
    const float vx = held ? held->variables[0x9e].value_or(0.f) * held->variables[0x38].value_or(1.f) :
        !captured && (f.hurt_group >= 0 || f.blockstun) ? f.recoil_x : obs.vx;
    std::cout << '\t' << obs.cursor.move << '\t' << obs.cursor.record << '\t' << obs.cursor.left
        << '\t' << f.sprite() << '\t' << f.practice_x << '\t' << f.jump_height
        << '\t' << vx << '\t' << f.jump_velocity << '\t' << !f.mirror(m.practice_facing_right(side))
        << '\t' << obs.active << '\t' << obs.damage << '\t' << obs.eligible
        << '\t' << f.hit_stop << '\t' << f.blockstun << '\t' << f.hurt_hold << '\t' << f.hurt_group
        << '\t' << stats.life << '\t' << f.exact_meter() << '\t' << stats.total_hits << '\t' << stats.total_blocks
        << '\t' << stats.hits << '\t' << stats.blocked_hits
        << '\t' << f.attack_instance << '\t' << f.ringlet_spikes.size()
        << '\t' << (f.ringlet_spikes.empty() ? 0.f : f.ringlet_spikes.front().x)
        << '\t' << (f.tricobezoar ? f.tricobezoar->x : 0.f) << '\t' << (f.tricobezoar ? f.tricobezoar->y : 0.f);
}

// Seed only the source of a recovery command, before record zero runs.
// Inputs and the full subsequent movement still go through practice_tick().
void setup_recovery(Menu& m, unsigned side, unsigned source) {
    auto& f = m.practice_players.at(side);
    const auto& table = m.practice_move_table(f);
    const std::string_view name = table.names.at(source);
    const bool right = m.practice_facing_right(side);
    f.hurt_facing_right = f.jump_facing_right = right;
    f.ground_facing = right ? 1 : -1;
    f.jump_velocity = f.jump_horizontal = f.recoil_x = 0;
    if (name == "j.PreBlock") {
        if (f.scripted()) throw std::runtime_error("Air guard setup is only implemented for Filia");
        f.jump_height = 300.f;
        f.guard_phase = Menu::PracticeFighter::GuardPhase::entering;
        f.guard_stance = Menu::PracticeFighter::GuardStance::airborne;
        f.guard_tick = 0;
        f.air_dash_used = false;
        f.air_dash_lockout = unsigned(table.initial_variables[0x80]);
        f.script_state.variables[0x7d] = 1.f;
        return;
    }
    const bool early = name == "OTG_Hit_Back_Land" || name == "OTG_Hit_Front_Land";
    const bool assist = name == "OnFloor_Back_Bounce_TechCheck" || name == "OnFloor_Front_Bounce_TechCheck";
    f.burst_available = name == "s.HitHigh1" || name == "SnappedOut_Start";
    if (!f.burst_available && !early && !assist && name != "OnFloor_Back_LieThere" &&
        name != "OnFloor_Front_LieThere" && name != "OnFloor_Back_Revive_TechCheck" &&
        name != "OnFloor_Front_Revive_TechCheck")
        throw std::runtime_error("Unknown recovery source");
    f.jump_height = 0;
    f.hurt_group = skullgirls::stand_mid;
    // Use the hit dispatcher to initialize start_victim_reaction with the
    // ordinary facing, gravity and immediate-record rules. No impact tick
    // is consumed here, so the roll still requires the player's command.
    // This entry bypasses the first ordinary animation tick. Bind the
    // installed defaults before copying the actor into the hurt record.
    if (auto* actor = f.scripted()) actor->bind_defaults(table);
    m.start_hit_reaction(f, 0, table.names.at(source).c_str());
    if (!f.reaction_playback || f.reaction_playback->move != source)
        throw std::runtime_error("Failed to enter the requested recovery source");
    auto& reaction = *f.reaction_playback;
    reaction.rescan_immediate_links = true;
    if (f.burst_available) {
        reaction.state.variables[0x16] = 1.f;
        reaction.state.variables[0x3d] = 4.f;
    }
    if (early) reaction.state.bits[1] = true;
    if (assist) reaction.state.variables[0x5e] = 1.f;
}

void replay(Menu& m, std::istream& input, const std::string& id, bool paired, bool restore, bool resources) {
    int right, gap, count, meter1, meter2;
    std::string first = "filia", opponent;
    if (paired && !(input >> first)) throw std::runtime_error("Missing P1 for " + id);
    if (!(input >> right >> gap >> opponent >> count >> meter1 >> meter2) ||
        (right != 0 && right != 1) || gap < 1 || gap > 1400 || count < 1 || count > 36000 ||
        meter1 < 0 || meter1 > 500 || meter2 < 0 || meter2 > 500)
        throw std::runtime_error("Bad setup for " + id);
    if (first == "marie" || opponent == "marie") load_combat_data(m, "bigband");
    if (first != "filia") load_combat_data(m, first);
    if (opponent != "filia") load_combat_data(m, opponent);
    const float origin = gap == 1300 ? 1200.f : 1500.f;
    float x = right ? origin : m.practice_width - origin;
    input >> std::ws;
    if (input.peek() == '@') {
        input.get();
        if (!(input >> x) || !(x >= 0 && x <= m.practice_width &&
            x + (right ? gap : -gap) >= 0 && x + (right ? gap : -gap) <= m.practice_width))
            throw std::runtime_error("Off-stage starting position for " + id);
    }
    m.fighters[0] = {character(first)};
    m.fighters[1] = {character(opponent)};
    m.practice_starts = {x, x + (right ? gap : -gap)};
    m.practice_keys_held = {};
    m.practice_stage_tick = 0;
    m.next_effect_id = 1;
    if (paired) {
        // The historical child fixtures explicitly seed DAT_00C5EFE4
        // with one (roster_projectiles / roster_spawn_scene). Valentine's
        // point-only tool-choice fixture uses the original reset value.
        m.training_rng_state = first == "valentine" || opponent == "valentine" ? 0u : 1u;
        m.training_random.seed(1);
        m.versus_match = {};
    }
    m.reset_practice();
    m.practice_players[0].set_meter(float(meter1));
    m.practice_players[1].set_meter(float(meter2));
    input >> std::ws;
    if (input.peek() == 'S') {
        input.get();
        if (!(input >> m.training_rng_state)) throw std::runtime_error("Bad scene seed for " + id);
        input >> std::ws;
    }
    if (input.peek() == 'R') {
        input.get();
        // Filia's original protocol is R<move>. Paired streams must
        // identify the recovering player explicitly, even in a mirror.
        unsigned player = 1;
        char separator;
        if (paired && (!(input >> player >> separator) || separator != ':' || player < 1 || player > 2))
            throw std::runtime_error("Bad recovery player for " + id);
        unsigned source;
        if (!(input >> source)) throw std::runtime_error("Bad recovery setup for " + id);
        setup_recovery(m, player - 1, source);
    }
    // Explicit diagnostic entry for authored bodies with no live producer.
    // This protocol must never be credited as a from-neutral destination.
    input >> std::ws;
    if(input.peek()=='P') {
        input.get();
        unsigned source;float height;char separator;
        if(!(input>>source>>separator>>height) || separator!=':' || height<0 || height>1000)
            throw std::runtime_error("Bad prepared body entry for "+id);
        auto& fighter=m.practice_players[0];
        auto* actor=fighter.scripted();
        const auto& table=m.practice_move_table(fighter);
        if(!actor || source>=table.animations.size())
            throw std::runtime_error("Unsupported prepared body entry for "+id);
        actor->bind_defaults(table);
        actor->facing_right=fighter.jump_facing_right=m.practice_facing_right(0);
        fighter.ground_facing=actor->facing_right?1:-1;
        fighter.jump_height=height;
        fighter.jump_velocity=fighter.jump_horizontal=0;
        actor->start(source);
    }
    unsigned lock_begin=unsigned(count);
    input >> std::ws;
    if(input.peek()=='L') {
        input.get();
        if(!(input>>lock_begin) || lock_begin>=unsigned(count))
            throw std::runtime_error("Bad prepared stage lock for "+id);
    }
    std::array<Observation,2> observations{};
    for (int tick = 0; tick < count; ++tick) {
        m.practice_presentation.buttons_locked=unsigned(tick)>=lock_begin;
        if (restore && tick == count / 3) {
            // Advance a divergent prediction, then restore both simulation and
            // input history. The caller compares every subsequent checksum
            // and displayed frame with a separate uninterrupted batch.
            const auto saved = m.capture_netplay_state();
            for (unsigned i = 0; i < 6; ++i) {
                m.practice_keys_held = {i ? 2u : 18u, i ? 5u : 129u};
                m.practice_tick();
            }
            m.load_netplay_state(saved);
        }
        std::array<float,2> x_before{};
        std::array<bool,2> frozen{};
        std::array<bool,2> resolved{};
        std::array<unsigned,2> actor_contacts{}, point_results{};
        std::array<unsigned,2> contacts{};
        std::array<bool,2> burst_connected{};
        for (unsigned side = 0; side < 2; ++side) {
            unsigned bits;
            if (!(input >> bits) || bits > 65535) throw std::runtime_error("Bad input for " + id);
            m.practice_keys_held[side] = bits;
            x_before[side] = m.practice_players[side].practice_x;
            auto& f = m.practice_players[side];
            // A resolved descriptor can be cleared between hits. An
            // immediate self-link may reset the move's hit counters before
            // a new descriptor connects during that same update.
            resolved[side] = f.scripted() && f.scripted()->hit && f.scripted()->hit_resolved;
            if (f.scripted()) actor_contacts[side] = unsigned(f.scripted()->value(3));
            point_results[side] = m.hud_stats[side].total_hits + m.hud_stats[side].total_blocks;
            contacts[side] = f.normal_contact;
            burst_connected[side] = f.burst_connected;
            frozen[side] = f.hit_stop || (m.practice_super_frozen() && !m.fighter_visuals(f).freeze);
        }
        entry_menu=&m;entry_case=id;entry_tick=unsigned(tick);entry_enabled=entry_mode;
        m.practice_tick();
        entry_enabled=false;
        if(engine_state_mode)for(unsigned side=0;side<2;++side) {
            const auto& state=m.native_fighter_state(m.practice_players[side]);
            std::cerr<<std::setprecision(std::numeric_limits<float>::max_digits10)
                     <<"STATE "<<id<<' '<<tick<<' '<<side;
            for(const auto& value:state.variables)
                std::cerr<<' '<<value.value_or(std::numeric_limits<float>::quiet_NaN());
            std::cerr<<' ';
            for(const auto& bit:state.bits)std::cerr<<(bit?(*bit?'1':'0'):'?');
            std::cerr<<'\n';
            for(const auto& child:m.practice_effects) {
                if(!child.alive || child.side!=side || !child.table)continue;
                std::cerr<<"CHILD "<<id<<' '<<tick<<' '<<side<<' '<<child.entity_id<<' '
                         <<child.table->entity_name<<' '<<child.move<<' '<<child.record<<' '<<child.ticks
                         <<' '<<child.x<<' '<<child.y;
                for(unsigned slot:{0x36u,0x37u,0x3bu,0x7au,0x7cu,0x7du,0x7eu,0x9eu,0x9fu,0xadu})
                    std::cerr<<' '<<child.value(slot);
                std::cerr<<'\n';
            }
            if(const auto& actor=m.practice_players[side].beowulf) {
                std::cerr<<"WINDOW "<<id<<' '<<tick<<' '<<side<<' '<<actor->age;
                for(const auto& link:m.beowulf_assets.transitions[actor->move])
                    if(actor->matches(link.condition))
                        std::cerr<<' '<<link.target<<':'<<actor->matches(link.condition,actor->age?actor->age-1:63)
                                 <<':'<<actor->state.permits(m.beowulf_assets,link.target);
                std::cerr<<'\n';
            }
        }
        std::cout << id << '\t' << tick;
        for (unsigned side = 0; side < 2; ++side) {
            auto& obs = observations[side];
            const auto& f = m.practice_players[side];
            const bool installed = obs.active;
            obs.sample(f, m.filia_move_table, x_before[side], frozen[side]);
            if (paired) obs.sample_capture(m, side);
            // A jump cancel retains the previous visual record (and the
            // descriptor it installed) but no longer polls it for strikes.
            if (installed && obs.cursor.move >= 41 && obs.cursor.move <= 85 && !f.scripted()) {
                if (const auto* hit = m.current_practice_hit(f)) {
                    obs.active = true;
                    obs.damage = hit->damage;
                }
            }
            if (!frozen[side] && obs.active && f.sprite() && f.sprite() <= m.practice_metadata(f).size()) {
                // A fresh descriptor may connect on the same tick that it
                // replaces an already resolved hit in a multi-hit action.
                // A capture can immediately replace the attempt's pose
                // while carrying its spent descriptor. Its old hit cannot
                // poll the new record's boxes on this stage tick.
                const auto& grab = f.throw_playback;
                const bool carried = grab && grab->captured_target && f.throw_tick == 1 &&
                    grab->hit && grab->hit_resolved && f.scripted() && f.scripted()->hit == grab->hit;
                // A burst running on the reaction player has its own hit
                // latch. The previous move's descriptor cannot rearm it.
                const bool burst_record = f.reaction_playback && f.burst_ticks;
                const bool armed = (f.scripted() && !burst_record && !carried &&
                    (!f.scripted()->hit_resolved || !resolved[side] ||
                    f.scripted()->value(3) > actor_contacts[side] ||
                    // A self-link can finish with exactly the same count
                    // as before when its new descriptor lands on entry.
                    (actor_contacts[side] != 0 && f.scripted()->value(3) == 1 && f.scripted()->age == 1 &&
                     m.hud_stats[side].total_hits + m.hud_stats[side].total_blocks > point_results[side]))) ||
                    f.throw_active() || f.burst_can_hit() || f.normal_contact > contacts[side] ||
                    (!burst_connected[side] && f.burst_connected) ||
                    (f.normal_hit && f.normal_hit != f.last_contact) ||
                    (f.blockbuster_playback && !f.blockbuster_playback->hit_resolved);
                obs.eligible = armed && !m.practice_metadata(f)[f.sprite()-1].box_groups[0].empty();
            }
            write_actor(m, side, obs);
        }
        if (resources) for (std::size_t side = 0; side < 2; ++side) {
            const auto& actor = m.practice_players[side].parasoul;
            const auto bit = [&](unsigned i) { return actor && actor->state.bits[i].value_or(false); };
            std::cout << '\t' << (actor ? actor->value(0x63) : 0) << '\t' << (actor ? actor->value(0x64) : 0)
                      << '\t' << bit(22) << '\t' << bit(24);
            unsigned count = 0;
            for (const auto& child : m.practice_effects) {
                if (!actor || !child.alive || child.side != side || child.root != &m.parasoul_assets ||
                    child.table != &m.parasoul_assets.children.at(34)) continue;
                if (++count > 4) throw std::runtime_error("Too many simultaneous tear bodies");
                std::cout << '\t' << child.move << '\t' << child.record << '\t' << child.value(0x7c)
                          << '\t' << child.value(0x86) << '\t' << child.value(0xae)
                          << '\t' << child.x << '\t' << child.y;
            }
            while (count++ < 4) std::cout << "\t-1\t0\t0\t0\t0\t0\t0";
        }
        auto [left,right_edge] = m.practice_horizontal_limits();
        std::cout << '\t' << left << '\t' << right_edge << '\t' << m.practice_camera_center
            << '\t' << m.practice_camera_zoom << '\t' << m.practice_effects.size();
        if (paired) {
            for (const auto& point : m.practice_players)
                std::cout << '\t' << ((point.scripted() && point.scripted()->captured_target) ||
                    (point.throw_playback && point.throw_playback->captured_target));
            std::cout << '\t' << Menu::online_state_checksum(m.capture_netplay_state());
        }
        std::cout << '\n';
    }
}

// Compare the first accepted team action without substituting the
// desired move or reserve. The player starts with two healthy partners.
void reserve_restore(Menu& m);

void prepare_ready_reserves(Menu& m,unsigned side) {
    // Match the original isolated fixtures' already-ready reserve context.
    // Live newly spawned actors retain their authored 15-tick startup.
    auto& team=m.practice_teams[side];
    m.advance_regular_departure(side);
    for(auto& reserve:team.regular_departures)if(reserve) {
        auto& p=reserve->playback;
        p.start(m.named_record(*p.root,"Offscreen_Idle_Loop"));
        p.state.variables[0x81]=0.f;p.state.variables[0x96]=1.f;
        p.state.variables[0x1c]=p.state.variables[0x22]=1.f;
        if(team.effect_owners[reserve->slot])*team.effect_owners[reserve->slot]=p.state;
    }
    auto& state=m.native_fighter_state(m.practice_players[side]);
    state.variables[0x1c]=state.variables[0x22]=1.f;
}

int trace_team(Menu& m, bool roster_probe = false, bool restore = false) {
    for (std::string id; std::cin >> id;) {
        std::string name = "filia";
        unsigned side = 0;
        if (roster_probe) {
            if (!(std::cin >> name >> side) || side > 1)
                throw std::runtime_error("Invalid team actor for " + id);
            if (name == "marie") load_combat_data(m, "bigband");
            if (name != "filia") load_combat_data(m, name);
        }
        const int fighter = character(name);
        m.fighters[side] = {fighter, fighter, fighter};
        m.fighters[1 - side] = {fighter};
        m.locked_colors[side] = {0, 0, 0};
        m.locked_colors[1 - side] = {0};
        bool right, blocked;
        unsigned count;
        if (!(std::cin >> right >> blocked >> count) || !count || count > 90)
            throw std::runtime_error("Invalid team probe for " + id);
        // The roster selector uses a stationary mirror opponent outside jab
        // range. The Filia fixture retains its close tag-start placement.
        const float gap = roster_probe ? 780.f : 95.f;
        m.practice_starts[side] = right ? 1500.f : 2250.f;
        m.practice_starts[1 - side] = m.practice_starts[side] + (right ? gap : -gap);
        m.practice_keys_held = m.practice_keys_previous = {};
        m.practice_attack_edges = {};
        m.reset_practice();
        auto& point = m.practice_players[side];
        auto& team = m.practice_teams[side];
        point.set_meter(500.f);
        if (blocked) {
            point.begin_guard_stun(false, false, 3, right);
            point.blockstun = 20;
        }
        // Match TeamActions.configure's prepared, ready offscreen actors.
        // A real newly spawned reserve has definition timer81=15 and is
        // deliberately unavailable until those startup ticks have elapsed.
        prepare_ready_reserves(m,side);
        entry_menu=&m;entry_case=id;entry_enabled=team_entry_mode;
        bool accepted = false;
        std::cout << id;
        for (unsigned t = 0; t < count; ++t) {
            entry_tick=t;
            if (restore && t == count / 2) {
                entry_enabled=false;reserve_restore(m);entry_enabled=team_entry_mode;
            }
            unsigned mask;
            if (!(std::cin >> mask) || mask > 1023) throw std::runtime_error("Bad team input for " + id);
            m.practice_keys_held[side] = mask;
            m.practice_tick();
            if (!accepted && (team.tag || team.assist || team.active_slot!=0)) {
                const char* action = team.assist ? "assist" :
                    team.tag && team.tag->kind == Menu::PracticeTag::Kind::guard ? "stunt" : "tag";
                const auto slot = team.assist ? team.assist->actor.slot : team.tag ? team.tag->incoming.slot : team.active_slot;
                std::cout << ' ' << t << ' ' << action << ' ' << slot << ' ' << point.exact_meter();
                accepted = true;
            }
            if (team.tag && team.tag->kind == Menu::PracticeTag::Kind::regular)
                std::cout << ' ' << point.sprite() << ' ' << point.practice_x;
        }
        if (!accepted) std::cout << " -1 none 0 " << point.exact_meter();
        entry_enabled=false;
        std::cout << '\n';
    }
    return 0;
}

#include "roster_team.inc"
#include "roster_regular_followup.inc"

enum class AssistProbe { action, grab, strike, punch };
#include "roster_reserve.inc"

int trace_stunts(Menu& m, bool restore, bool live = false, bool visible = false, bool regular = false) {
    for (std::string id; std::cin >> id;) {
        bool right;
        std::string name, opponent;
        unsigned side, count;
        float meter;
        if (!(std::cin >> name >> opponent >> side >> right >> meter >> count) ||
            side > 1 || count > 96 || !count)
            throw std::runtime_error("Invalid Stunt Double request " + id);
        std::vector<unsigned> keys(count), enemy_keys(count);
        for (unsigned tick = 0; tick < count; ++tick) {
            if (!(std::cin >> keys[tick]) || keys[tick] > 1023 ||
                (live && (!(std::cin >> enemy_keys[tick]) || enemy_keys[tick] > 1023)))
                throw std::runtime_error("Invalid Stunt Double mask");
        }
        try {
            if (name == "filia" || (opponent != name && opponent != "filia"))
                throw std::runtime_error("Invalid Stunt Double opponent");
            if (name == "marie") load_combat_data(m, "bigband");
            load_combat_data(m, name);
            const auto fighter = character(name);
            m.fighters[side] = {fighter, fighter, fighter};
            m.fighters[1 - side] = {character(opponent)};
            m.locked_colors[side] = {0, 0, 0};
            m.locked_colors[1 - side] = {0};
            m.practice_keys_held = m.practice_keys_previous = {};
            m.practice_attack_edges = {};
            m.next_effect_id = 1;
            m.practice_stage_tick = 0;
            // The offline two-player fixture uses the match rules data
            // for an explicit first and second assist. No session is opened.
            m.online_competitive = true;
            m.online_rules.emplace().teams[side].assists = {0, 0, 1};
            m.practice_starts[side] = right ? 1500.f : 2250.f;
            const float gap = live ? 95.f : 780.f;
            m.practice_starts[1-side] = m.practice_starts[side] + (right ? gap : -gap);
            m.reset_practice();
            auto& point = m.practice_players[side];
            const auto& team = m.practice_teams[side];
            point.set_meter(meter);
            if (!live) {
                point.begin_guard_stun(false, false, 3, right);
                point.blockstun = 20;
            }
            std::ostringstream out;
            out << std::setprecision(std::numeric_limits<float>::max_digits10);
            for (unsigned tick = 0; tick < count; ++tick) {
                if (restore && (tick == 3 || tick == 10 || tick == 32 || (live && tick == 50)))
                    reserve_restore(m);
                m.practice_keys_held[side] = keys[tick];
                if (live) m.practice_keys_held[1-side] = enemy_keys[tick];
                m.practice_tick();
                if (team.assist || (team.tag && team.tag->kind != Menu::PracticeTag::Kind::guard &&
                    !(regular && team.tag->kind == Menu::PracticeTag::Kind::regular)))
                    throw std::runtime_error("Unexpected non-guard team action");
                const auto pending = team.tag ? team.tag->incoming.slot : team.active_slot;
                out << id << ' ' << tick << ' ' << pending << ' ' << team.active_slot
                    << ' ' << point.exact_meter();
                if (point.sequel_entry) {
                    const auto& e = *point.sequel_entry;
                    out << ' ' << e.move << ' ' << e.pose << ' ' << e.x << ' ' << e.y
                        << ' ' << e.value(0x9e) << ' ' << e.value(0x9f) << ' ' << e.facing_right
                        << ' ' << e.value(0x0f) << ' ' << e.value(0x10);
                } else if (team.active_slot && point.scripted()) {
                    const auto& f = *point.scripted();
                    out << ' ' << f.move << ' ' << point.sprite() << ' ' << point.practice_x
                        << ' ' << point.jump_height << ' ' << f.value(0x9e) << ' ' << point.jump_velocity
                        << ' ' << f.facing_right;
                }
                if (live) {
                    // These observations come from an actual paired strike.
                    // The fixture neither assigns blockstun nor chooses the
                    // incoming reserve from the requested input masks.
                    out << " live " << point.blockstun << ' ' << point.hit_stop
                        << ' ' << m.hud_stats[side].life << ' ' << m.hud_stats[1-side].total_blocks;
                    if (visible) {
                        // During the handoff the entry player owns the
                        // displayed clip; the resident actor is still Stand.
                        out << ' ' << (point.sequel_entry ? int(point.sequel_entry->move) :
                                      point.scripted() ? int(point.scripted()->move) : -1)
                            << ' ' << (point.sequel_entry ? point.sequel_entry->pose : point.sprite());
                    }
                    if (regular) {
                        // This separate protocol distinguishes a rejected
                        // counter followed by TagOut from a guard switch.
                        out << ' ' << (!team.tag ? 0 :
                            team.tag->kind == Menu::PracticeTag::Kind::guard ? 1 :
                            team.tag->kind == Menu::PracticeTag::Kind::regular ? 2 : 3);
                    }
                }
                out << '\n';
                if (team.active_slot && !point.sequel_entry) break;
            }
            std::cout << out.str();
        } catch (const std::exception& e) {
            std::cout << id << " failed " << e.what() << '\n';
        }
    }
    return 0;
}


int trace_named_assists(Menu& m, AssistProbe probe) {
    const bool contact = probe != AssistProbe::action;
    // Start at the last landing record. The configured label goes
    // through the same lookup and entry path used by lessons.
    const int filia = character("filia");
    m.fighters[0] = {filia, filia};
    m.fighters[1] = {filia};
    m.locked_colors[0] = {0, 0};
    m.lessons.resize(1);
    m.lesson_cursor = 0;
    for (std::string id; std::cin >> id;) {
        bool right;
        std::string label;
        if (!(std::cin >> right >> label)) throw std::runtime_error("Bad named assist request");
        int defense = -1;
        if (contact && !(std::cin >> defense)) throw std::runtime_error("Missing defensive input");
        m.lesson_active = false;
        const float start = right ? 1500.f : 2250.f;
        const bool long_range = label.find("Filia_Hairball") == 0 || label.find("Filia_RingletSpike") == 0;
        const float gap = contact ? 95.f : long_range ? 1300.f : 780.f;
        // Keep the point outside both the back throw landing and the escape
        // path without pinning the other fighter to the far camera edge.
        const float point_gap = !contact ? 0.f : label == "Filia_Throw_Back_Info" ? 725.f : 215.f;
        m.practice_starts = {start + (right ? -point_gap : point_gap), start + (right ? gap : -gap)};
        m.practice_keys_held = m.practice_keys_previous = {};
        m.practice_attack_edges = {};
        m.reset_practice();
        m.lesson_active = true;
        m.lessons[0].assists[0] = {"", label};
        auto& team = m.practice_teams[0];
        auto& assist = team.assist.emplace();
        assist.command = m.practice_assist_move(0, 1);
        m.lesson_active = false;
        const int source = assist.command.assist_source;
        if (source < 0) throw std::runtime_error("No assigned action for " + label);
        assist.actor = {1, right, {start, 0, right, Menu::PracticeTeamTravel::Motion::assist_in}};
        assist.actor.travel.landing_ticks = skullgirls::team_animation_ticks(skullgirls::assist_landing);
        auto& f = assist.fighter;
        f.palette_slot = 1;
        f.attack_instance = std::uint64_t{1} << 63;
        m.bind_practice_palette(f, 0, 1);
        if (contact) {
            // The two point fighters simulate normally. Only the reserve
            // starts at the last landing record. Do not push the reserve
            // against the victim as if it were the friendly point.
            const auto& q = m.practice_players[1];
            const bool strike = probe == AssistProbe::strike;
            Observation victim;
            for (int tick = 0; tick < 120; ++tick) {
                const float previous_x = q.practice_x;
                // Clear the landing zone before the defender reaches it.
                m.practice_keys_held[0] = tick >= 60 && tick < 78 ? (right ? 1u : 2u) : 0u;
                m.practice_keys_held[1] = strike ? unsigned(defense) : tick == defense ? 144u : 0u;
                m.practice_tick();
                if (!team.assist) throw std::runtime_error("Lost reserve during contact check");
                if (assist.phase == Menu::PracticeAssist::Phase::leaving) break;
                const auto& point = m.practice_players[0];
                if (point.throw_phase != Menu::PracticeFighter::ThrowPhase::none || point.throw_playback)
                    throw std::runtime_error("Reserve throw transferred to point");
                const auto& stats = m.hud_stats[0];
                std::cout << id << ' ' << tick << ' ' << f.sprite() << ' ' << f.practice_x << ' '
                          << f.jump_height << ' ' << !f.mirror(right) << ' ';
                if (strike) {
                    victim.sample(q, m.filia_move_table, previous_x, false);
                    std::cout << stats.total_hits << ' ' << stats.total_blocks << ' ' << f.hit_stop << ' ';
                } else {
                    const bool holding = f.throw_playback && f.throw_playback->captured_target;
                    std::cout << holding << ' ' << stats.total_hits << ' ';
                }
                std::cout << m.hud_stats[1].life << ' '
                          << q.practice_x << ' ' << q.jump_height << ' ' << q.sprite() << ' '
                          << !q.mirror(m.practice_facing_right(1)) << ' ';
                if (strike) std::cout << q.hit_stop << ' ';
                std::cout << (q.hurt_group >= 0 || q.blockstun ? q.recoil_x : strike ? victim.vx : q.jump_horizontal)
                          << ' ' << q.jump_velocity << '\n';
                if (strike && (stats.total_hits || stats.total_blocks)) break;
            }
            continue;
        }
        Observation obs;
        for (int tick = 0; tick < 240; ++tick) {
            const float previous_x = f.practice_x;
            m.advance_practice_assists(0, m.practice_width);
            if (!team.assist) throw std::runtime_error("Reserve exited before its action");
            if (f.sprite() < 22 && f.active_normal < 0 && !f.dash_direction &&
                f.throw_phase == Menu::PracticeFighter::ThrowPhase::none) break;
            obs.sample(f, m.filia_move_table, previous_x, false);
            const bool eligible = obs.active && f.sprite() && f.sprite() <= m.combat_metadata.size() &&
                !m.combat_metadata[f.sprite()-1].box_groups[0].empty();
            const auto& spikes = f.ringlet_spikes;
            std::cout << id << ' ' << tick << ' ' << source << ' ' << f.sprite() << ' '
                      << f.practice_x << ' ' << f.jump_height << ' ' << obs.vx << ' '
                      << f.jump_velocity << ' ' << !f.mirror(right) << ' ' << obs.active << ' '
                      << obs.damage << ' ' << eligible << ' ' << spikes.size() << ' '
                      << (spikes.empty() ? 0 : spikes.front().x) << '\n';
            if (assist.phase == Menu::PracticeAssist::Phase::leaving) break;
        }
    }
    return 0;
}

int trace_sequels(Menu& m) {
    const int filia = character("filia");
    m.fighters[0] = {filia, filia};
    m.fighters[1] = {filia};
    m.locked_colors[0] = {0, 0};
    for (std::string id; std::cin >> id;) {
        bool right;
        unsigned length;
        if (!(std::cin >> right >> length) || !length || length > 60)
            throw std::runtime_error("Invalid sequel input length");
        m.practice_starts = right ? std::array<float, 2>{1200, 2500} : std::array<float, 2>{2550, 1250};
        m.practice_keys_held = m.practice_keys_previous = {};
        m.practice_attack_edges = {};
        m.reset_practice();
        auto& point = m.practice_players[0];
        point.set_meter(500.f);
        const auto step = [&](unsigned buttons = 0) {
            m.practice_keys_held[0] = buttons;
            m.practice_tick();
        };
        const unsigned back = right ? 1 : 2;
        step(); step(4); step(4 | back); step(back | 384);
        for (int t = 0; t < 160 && (!m.fighter_visuals(point).super_mode || m.practice_super_frozen()); ++t)
            step();
        if (m.fighter_visuals(point).super_mode != 1 || m.practice_super_frozen() || point.exact_meter() != 400)
            throw std::runtime_error("Failed to reach Gregor's cancel window for " + id);
        float origin = 0;
        for (unsigned tick = 0; tick < length; ++tick) {
            unsigned keys;
            if (!(std::cin >> keys) || keys > 1023) throw std::runtime_error("Bad sequel input");
            origin = point.practice_x;
            step(keys);
            if (point.sequel_entry && tick + 1 != length)
                throw std::runtime_error("Early handoff for " + id);
        }
        if (m.practice_teams[0].active_slot != 1 || !point.sequel_entry)
            throw std::runtime_error("Missed handoff for " + id);
        std::cout << id << ' ' << origin << ' ' << point.exact_meter() << ' ' << m.sequel_super(*point.sequel_entry);
        unsigned t = 0;
        while (point.sequel_entry && ++t <= 48) {
            const auto& entry = *point.sequel_entry;
            if (t == 5) std::cout << ' ' << entry.value(0xf) << ' ' << entry.value(0x10);
            if (t >= 6 && t <= 26)
                std::cout << ' ' << entry.x << ' ' << entry.y << ' ' << entry.value(0x9e) << ' ' << entry.value(0x9f);
            step();
        }
        if (t != 28 || !point.blockbuster_playback) throw std::runtime_error("Missing reserve super for " + id);
        std::cout << ' ' << point.blockbuster_playback->move;
        for (int i = 0; i < 100 && point.exact_meter() == 400; ++i) step();
        std::cout << ' ' << point.exact_meter() << '\n';
    }
    return 0;
}
}

int main(int argc, char** argv) try {
    if (argc != 2 && argc != 3) throw std::runtime_error("Usage: filia-trace DATA_DIR [--roster | --restore | --team | --roster-team | --roster-assist-names | --roster-assists | --named-assists | --assist-throws | --assist-strikes | --sequels | --roster-named-assists | --roster-assist-punch | --roster-assist-throws | --roster-assist-strikes | --roster-sequels]");
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    auto m = std::make_unique<Menu>();
    m->game_data = argv[1];
    load_combat_data(*m, "filia");
    m->practice_width = 3750;
    m->practice_height = 2000;
    m->practice_floor = 64;
    m->local_versus = true;
    m->training_options.clear();
    m->fighters[0] = {character("filia")};
    m->locked_colors[0] = m->locked_colors[1] = {0};
    std::cout << std::setprecision(std::numeric_limits<float>::max_digits10);
    const std::string option = argc == 3 ? argv[2] : "";
    const bool resources = option == "--roster-resources" || option == "--roster-resources-restore";
    engine_state_mode=option=="--roster-engine-state";
    entry_mode = engine_state_mode || option == "--roster-destinations" || option == "--roster-destinations-restore";
    const bool paired = entry_mode || resources || option == "--roster" || option == "--restore";
    if (argc == 3 && !paired) {
        const bool rollback = option.size() >= 8 && option.compare(option.size()-8, 8, "-restore") == 0;
        const auto mode = rollback ? option.substr(0, option.size()-8) : option;
        if (mode == "--roster-named-assists") return trace_reserve_actions(*m, AssistProbe::action, rollback);
        if (mode == "--roster-assist-destinations") {reserve_entry_mode=true;return trace_reserve_actions(*m, AssistProbe::action, rollback);}
        if (mode == "--roster-assist-punch") return trace_reserve_actions(*m, AssistProbe::punch, rollback);
        if (mode == "--roster-assist-throws") return trace_reserve_actions(*m, AssistProbe::grab, rollback);
        if (mode == "--roster-assist-strikes") return trace_reserve_actions(*m, AssistProbe::strike, rollback);
        if (mode == "--roster-stunts") return trace_stunts(*m, rollback);
        if (mode == "--roster-live-stunts") return trace_stunts(*m, rollback, true);
        if (mode == "--roster-live-stunts-visible") return trace_stunts(*m, rollback, true, true);
        if (mode == "--roster-live-team-visible") return trace_stunts(*m, rollback, true, true, true);
        if (mode == "--roster-sequel-destinations") {sequel_entry_mode=true;return trace_reserve_sequels(*m, rollback);}
        if (mode == "--roster-sequel-destinations-prepared") {sequel_entry_mode=true;return trace_reserve_sequels(*m, rollback, true);}
        if (mode == "--roster-sequels") return trace_reserve_sequels(*m, rollback);
        if (mode == "--roster-sequels-prepared") return trace_reserve_sequels(*m, rollback, true);
        if (option == "--team") return trace_team(*m);
        if (mode == "--roster-team") return trace_team(*m, true, rollback);
        if (mode == "--roster-team-destinations") {team_entry_mode=true;return trace_team(*m, true, rollback);}
        if (mode == "--roster-regular-followups") return trace_regular_followups(*m, rollback);
        if (option == "--roster-assist-names") return trace_roster_assist_names(*m);
        if (option == "--roster-assists") return trace_roster_assists(*m);
        if (option == "--named-assists") return trace_named_assists(*m, AssistProbe::action);
        if (option == "--assist-throws") return trace_named_assists(*m, AssistProbe::grab);
        if (option == "--assist-strikes") return trace_named_assists(*m, AssistProbe::strike);
        if (option == "--sequels") return trace_sequels(*m);
        throw std::runtime_error("Unknown trace option");
    }
    std::cout << "id\ttick";
    for (const auto prefix : {"", "p2_"}) {
        for (const auto name : {"move","record","ticks_left","pose","x","y","vx","vy","facing","active","damage","eligible",
                                "stop","blockstun","hurt_hold","reaction","life","meter","hits","blocked","combo_hits",
                                "guard_hits","attack",
                                "spikes","spike_x","ball_x","ball_y"})
            std::cout << '\t' << prefix << name;
    }
    if (resources) for (const auto prefix : {"", "p2_"}) {
        for (const auto name : {"tear_count", "tear_slot", "shot_lock", "egret_lock"})
            std::cout << '\t' << prefix << name;
        for (int i = 0; i < 4; ++i) for (const auto name : {"move", "record", "limit", "slot", "timer", "x", "y"})
            std::cout << '\t' << prefix << "tear_" << i << '_' << name;
    }
    std::cout << "\tleft\tright\tcamera\tzoom\teffects" << (paired ? "\tholding\tp2_holding\tchecksum\n" : "\n");
    const bool restore = option == "--restore" || option == "--roster-resources-restore" || option == "--roster-destinations-restore";
    for (std::string id; std::cin >> id;) replay(*m, std::cin, id, paired, restore, resources);
    return 0;
} catch (const std::exception& e) {
    std::cerr << e.what() << '\n';
    return 1;
}
