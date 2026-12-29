// Training's fighter and input handling are internal to the Windows preview.
#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"

#include <cstring>
#include <initializer_list>
#include <iostream>
#include <numeric>

namespace {

using namespace skullgirls;
using Fighter = Menu::PracticeFighter;

void check(bool passed, const std::string& description)
{
    if (!passed) throw std::runtime_error(description);
}

void verify_timelines(const FoitAnimationAsset& asset)
{
    const auto records = [](const FoitMoveTable& table) {
        return std::accumulate(table.animations.begin(), table.animations.end(), std::size_t{0},
            [](std::size_t total, const auto& clip) { return total + clip.size(); });
    };
    check(asset.animations.size() == 529 && records(asset) == 2797, "Filia main move table");
    check(asset.children.size() == 13, "Filia child tables");
    std::size_t child_moves = 0, child_records = 0, links = 0;
    for (const auto& child : asset.children) {
        child_moves += child.animations.size();
        child_records += records(child);
    }
    for (const auto& transitions : asset.transitions) links += transitions.size();
    check(child_moves == 22 && child_records == 180, "Filia child move records");
    check(links == 10105, "Filia conditional transition count");

    const auto compare = [&](const auto& sequence, std::initializer_list<unsigned> source, std::size_t index = 0) {
        for (auto move : source) {
            for (const auto& frame : asset.animations.at(move)) {
                check(index < std::size(sequence) && sequence[index].sprite == frame.sprites[1] &&
                    sequence[index].ticks == frame.ticks, asset.names.at(move) + " sprite or duration");
                ++index;
            }
        }
        check(index == std::size(sequence) || !sequence[index].ticks, "Unexpected extra animation records");
    };
    for (unsigned normal = 0; normal < std::size(filia_foit_normals); ++normal)
        compare(filia_normals[normal], {filia_foit_normals[normal]});
    for (unsigned strength = 0; strength < 3; ++strength) {
        compare(filia_normals[updo_light + strength], {161 + strength, 164, 165, 166, 167, 168});
        compare(filia_normals[ground_hairball], {148 + strength, 154, 156});
        compare(filia_normals[air_hairball], {151 + strength, 155, 157});
    }
    const unsigned other_moves[] = {
        147, 146, 170, 191, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181,
        182, 183, 184, 185, 186, 187, 188, 189, 190, 196,
    };
    for (unsigned i = 0; i < std::size(other_moves); ++i) {
        if (ringlet_psych + i == fenrir_fall)
            compare(filia_normals[updo_light], {185, 167, 168}, fenrir_fall_start);
        else
            compare(filia_normals[ringlet_psych + i], {other_moves[i]});
    }
    check(asset.successors[185] == 167 && asset.successors[167] == 167 && asset.successors[168] == 20,
        "Fenrir whiff fall and landing successors");
}

void verify_movement_defaults(const std::filesystem::path& directory)
{
    const auto foit = SpriteArchive(directory / "characters-foits.gfs").read("characters/filia.foit");
    // FUN_004927d0 loads 177 initial slots after Filia's palette and metadata.
    constexpr std::size_t initial_slots = 0x55ce;
    const auto slot = [&](std::size_t index) {
        const auto offset = initial_slots + index * sizeof(float);
        check(foit.size() >= offset + sizeof(float), "Filia initial slot is present");
        float value;
        std::memcpy(&value, foit.data() + offset, sizeof(value));
        return value;
    };
    check(slot(0x36) == filia_gravity, "Filia gravity matches FOIT");
    check(slot(0x7c) == 0.0f && slot(0x7d) == 1.0f, "Filia has one air dash and zero air jumps");
    check(slot(0x80) == filia_air_dash_lockout, "Filia's takeoff dash lockout matches FOIT");
}

void verify_ringlet(const FoitAnimation& original)
{
    using Spin = Menu::RingletSpike::Spin;
    check(original.size() == std::size(ringlet_spike_frames), "Ringlet child record count");
    check(original.back().destroys_entity, "Ringlet ends with an immediate destroy record");
    for (std::size_t i = 0; i < original.size(); ++i) {
        check(original[i].sprites[1] == ringlet_spike_frames[i].sprite &&
            original[i].ticks == ringlet_spike_frames[i].ticks, "Ringlet child sprite and stored duration");
    }
    for (const auto spin : {Spin::none, Spin::standard, Spin::otg}) {
        const FoitInputHistory inputs{};
        FoitScriptState state;
        state.bits[1] = state.bits[2] = false;
        std::vector<unsigned> expected;
        for (unsigned i = 0; i < original.size(); ++i) {
            const auto& record = original[i];
            if (record.destroys_entity) break;
            if (i == ringlet_spike_clear_frame) {
                state.bits[1] = spin == Spin::otg;
                state.bits[2] = spin == Spin::standard;
            }
            state.variables[0x3a] = 0.0f;
            for (const auto& assignment : record.script) apply_foit_assignment(assignment, state);
            for (const auto& variant : record.variants) {
                if (!match_foit_condition(variant.condition, inputs, true, state)) continue;
                for (const auto& assignment : variant.script) apply_foit_assignment(assignment, state);
            }
            if (state.variables[0x3a] == 0.0f)
                expected.insert(expected.end(), record.ticks, record.sprites[1]);
        }

        Menu::RingletSpike child{0, true, 1, 0};
        child.spin = spin;
        std::vector<unsigned> actual;
        do {
            actual.push_back(child.sprite());
            check(child.locks_owner() == (child.sprite() < 1178), "Ringlet lock clears before the dissolve ends");
        } while (child.advance());
        check(actual == expected, "Ringlet playback follows the archived spin conditions");
    }
}

// Selected results from the independent x86 traces. Each replay starts
// with an empty input history and includes the reset-to-idle transition.
void verify_filia_contacts(Menu& menu, int filia)
{
    menu.practice_width = 3750;
    menu.practice_height = 2000;
    menu.practice_floor = 64;
    menu.local_versus = true;
    menu.training_options.clear();
    for (auto& team : menu.fighters) team = {filia};
    menu.locked_colors[0] = menu.locked_colors[1] = {0};
    for (bool right : {false, true}) {
        const float x = right ? 1500.f : 2250.f;
        const float sign = right ? 1.f : -1.f;
        const unsigned forward = right ? 2u : 1u;
        const auto reset = [&](int gap) {
            menu.practice_keys_held = {};
            menu.practice_starts = {x, x + sign * gap};
            menu.reset_practice();
        };
        const auto step = [&](unsigned attack, unsigned defender = 0) {
            menu.practice_keys_held[0] = attack;
            menu.practice_keys_held[1] = defender;
            menu.practice_tick();
        };
        const auto& p = menu.practice_players[0];
        const auto& q = menu.practice_players[1];
        reset(780);
        for (int t = 0; t <= 24; ++t) {
            step(t == 4 ? 512 : 0);
            if (t == 3) check(p.sprite() == 2, "First Stand record lasts four gameplay ticks");
            if (t == 24) check(p.practice_x == x + sign * 52 && p.script_state.variables[0x9e] == 24.f,
                               "Standing heavy kick carries its velocity into the second active tick");
        }
        reset(780);
        for (int t = 0; t <= 65; ++t) {
            step(t == 4 ? 4 : t == 5 ? 4 | forward : t == 6 ? forward | 16 : 0);
            check(p.ringlet_spikes.size() == unsigned(t >= 24 && t < 64),
                  "Light Ringlet spawns and expires on the installed child clock");
            if (!p.ringlet_spikes.empty())
                check(p.ringlet_spikes.front().x == x + sign * 170, "Light Ringlet spawn position");
        }
        reset(95);
        for (int t = 0; t <= 51; ++t) {
            step(t == 4 ? 16 : t == 9 ? forward : t == 10 ? 4 : t == 11 ? forward | 4 | 16 : 0);
            if (t == 9) check(q.hit_stop == 7 && q.sprite() == 694 && menu.hud_stats[1].life == 15200,
                              "Jab installs the first hurt pose on contact");
            if (t == 18) check(q.sprite() == 695, "Standing hurt loop starts after the remaining entry tick");
            if (t == 36) check(menu.hud_stats[0].hits == 2 && menu.hud_stats[1].life == 14400,
                               "Light Updo does not hit twice when the later descriptor is skipped");
        }
        reset(95);
        constexpr int impacts[] = {23, 29, 35, 41, 47, 53};
        constexpr int life[] = {15350, 15200, 15050, 14919, 14805, 14638};
        unsigned hits = 0;
        for (int t = 0; t <= 53; ++t) {
            const unsigned jump = t >= 4 && t < 8 ? 8 : 0;
            step(t == 12 ? 32 : jump, jump);
            if (hits < std::size(impacts) && t == impacts[hits]) {
                check(menu.hud_stats[1].life == life[hits] && q.hit_stop == (hits == 5 ? 9u : 4u),
                      "Jumping medium punch damage and hitstop");
                ++hits;
            }
            check(menu.hud_stats[0].hits == hits, "Jumping medium punch re-arms on the authored records");
        }
        reset(95);
        for (int t = 0; t <= 56; ++t) {
            step(t == 4 ? 516 : t == 16 ? 4 : t == 17 ? forward | 4 : t == 18 ? forward | 16 : 0);
            if (t == 56)
                check(q.sprite() == 739 && q.jump_velocity == 15.f && q.recoil_x == sign * 9.f &&
                      q.hit_stop == 55, "Ringlet after c.HK enters the face-down OTG reaction");
        }
        for (bool back : {false, true}) {
            reset(95);
            const unsigned buttons = 144u | (back ? (forward ^ 3u) : 0u);
            const int release = back ? 79 : 83;
            std::unique_ptr<Menu::NetplayState> capture;
            for (int t = 0; t <= release; ++t) {
                step(t == 4 ? buttons : 0);
                if (t == 11 && !back) capture.reset(new Menu::NetplayState(menu.capture_netplay_state()));
                if (t == 11)
                    check(p.sprite() == 408 && q.sprite() == 702 && q.practice_x - p.practice_x == sign * 242 &&
                          menu.hud_stats[0].total_hits == 1 && menu.hud_stats[1].life == 15500,
                          "Throw capture installs both poses and counts a hit before damage");
                if (t == 41 || t == 49 || t == 57 || t == 63) {
                    const unsigned impacts = t == 41 ? 1 : t == 49 ? 2 : t == 57 ? 3 : 4;
                    check(menu.hud_stats[1].life == 15500 - impacts * 212, "Ground throw damage clocks");
                }
            }
            const float launch = back ? -sign : sign;
            check(q.practice_x - p.practice_x == launch * 164 && q.jump_height == 75 &&
                  q.recoil_x == launch * 26 && q.jump_velocity == 8, "Ground throw release direction");
            if (capture) {
                const auto expected = Menu::online_state_checksum(menu.capture_netplay_state());
                menu.load_netplay_state(*capture);
                for (int t = 12; t <= release; ++t) step(0);
                check(Menu::online_state_checksum(menu.capture_netplay_state()) == expected,
                      "Rollback from the grab tick preserves pending motion and all damage markers");
            }
        }
        for (int tech : {24, 25}) {
            reset(95);
            for (int t = 0; t <= 25; ++t) step(t == 4 ? 144 : 0, t == tech ? 144 : 0);
            check(p.throw_playback && p.throw_playback->move == (tech == 24 ? 125 : 123),
                  "Last valid ground tech input and first late input");
        }
        reset(95);
        for (int t = 0; t <= 99; ++t) {
            const unsigned jump = t >= 4 && t < 8 ? 8 : 0;
            step(t == 12 ? 144 : jump, jump);
            if (t == 19)
                check(q.practice_x - p.practice_x == sign * 218 && q.jump_height == 332,
                      "Air throw uses the thrower's attachment point and victim's hip offset");
            if (t == 34)
                check(menu.hud_stats[1].life == 15200 && menu.hud_stats[0].total_hits == 1,
                      "Air throw damage marker is separate from its hit counter");
            if (t == 75)
                check(q.sprite() == 831 && q.jump_height == 354 && q.jump_velocity == -25 &&
                      q.recoil_x == sign * 15 && menu.hud_stats[1].life == 14200,
                      "Air throw attack and release happen on the same tick");
            if (t == 99) check(p.sprite() == 166, "Air throw returns to a normal fall");
        }
        reset(110);
        auto& defender = menu.practice_players[0];
        defender.hurt_group = skullgirls::stand_mid;
        defender.hurt_facing_right = right;
        defender.burst_available = true;
        menu.start_hit_reaction(defender, 0, "s.HitHigh1");
        defender.reaction_playback->state.variables[0x3d] = 4.f;
        for (int t = 0; t <= 20; ++t) {
            step(t == 0 ? 16 : 0);
            if (!t) check(p.sprite() == 920 && p.burst_ticks, "Burst preempts hitstun on its input tick");
            if (t == 10) check(p.sprite() == 924 && p.hit_stop == 9 && q.hit_stop == 9 &&
                q.sprite() == 729 && q.recoil_x == sign * 27 && q.jump_velocity == 25 &&
                p.jump_velocity == 0 && menu.hud_stats[1].life == 15500,
                "Burst launches the opponent without damaging them or moving Filia");
            if (t == 20) check(q.jump_height == 25 && p.jump_height == 0, "Burst motion after hitstop");
        }
    }
}

void verify_reserve_grabs(Menu& menu, int filia)
{
    using Phase = Fighter::ThrowPhase;
    menu.fighters[0] = {filia, filia};
    menu.locked_colors[0] = {0, 0};
    menu.lessons.resize(1);
    menu.lesson_cursor = 0;
    menu.lessons[0].assists[0] = {"", "Filia_Throw_Info"};
    for (bool right : {false, true}) {
        const float x = right ? 1500.f : 2250.f, sign = right ? 1.f : -1.f;
        for (bool escape : {false, true}) {
            menu.practice_keys_held = menu.practice_keys_previous = {};
            menu.practice_attack_edges = {};
            menu.practice_starts = {x - sign * 215, x + sign * 95};
            menu.reset_practice();
            auto& team = menu.practice_teams[0];
            auto& assist = team.assist.emplace();
            menu.lesson_active = true;
            assist.command = menu.practice_assist_move(0, 1);
            menu.lesson_active = false;
            assist.actor = {1, right, {x, 0, right, Menu::PracticeTeamTravel::Motion::assist_in}};
            assist.actor.travel.landing_ticks = team_animation_ticks(assist_landing);
            menu.bind_practice_palette(assist.fighter, 0, 1);
            for (int t = 0; t <= 7; ++t) {
                menu.practice_keys_held[1] = escape && t == 7 ? 144u : 0u;
                menu.practice_tick();
            }
            const auto& point = menu.practice_players[0];
            const auto& victim = menu.practice_players[1];
            check(team.assist && point.throw_phase == Phase::none && !point.throw_playback,
                  "Reserve grab leaves the friendly point in control");
            if (escape) {
                check(assist.fighter.throw_phase == Phase::tech && victim.throw_phase == Phase::tech,
                      "Simultaneous escape belongs to the reserve and victim");
                continue;
            }
            check(assist.fighter.throw_playback && victim.throw_phase == Phase::grabbed &&
                  menu.captured_visual_state(1) == &assist.fighter.throw_playback->capture_state,
                  "Reserve owns the victim's attachment and pose");
            auto captured = std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(menu.capture_netplay_state()));
            menu.interrupt_reserve_grab(0, assist.fighter);
            check(!assist.fighter.throw_playback && victim.throw_phase != Phase::grabbed &&
                  !menu.captured_visual_state(1), "Interrupted reserve unlinks the victim");
            const auto replay = [&] {
                menu.load_netplay_state(*captured);
                for (int t = 8; t <= 97; ++t) menu.practice_tick();
                check(team.assist && team.assist->phase == Menu::PracticeAssist::Phase::leaving &&
                      menu.hud_stats[1].life == 14652 && menu.hud_stats[0].total_hits == 5 &&
                      victim.throw_phase != Phase::grabbed, "Reserve releases and exits after four damage markers");
                return Menu::online_state_checksum(menu.capture_netplay_state());
            };
            const auto expected = replay();
            check(replay() == expected, "Reserve grab rollback preserves its contact and release timeline");
        }
    }
}

void verify_commands(const FoitMoveTable& asset, bool facing_right)
{
    const char* facing = facing_right ? " facing right" : " facing left";
    const auto ready = [&](bool airborne, unsigned meter = 5) {
        auto storage = std::make_unique<Fighter>();
        auto& fighter = *storage;
        fighter.practice_x = 640;
        fighter.jump_height = airborne ? 450.0f : 0.0f;
        fighter.jump_facing_right = facing_right;
        fighter.tension = meter;
        return storage;
    };
    const auto tick = [&](Fighter& fighter, unsigned direction = 8, unsigned buttons = 0) {
        constexpr unsigned mirror[] = {4, 3, 2, 1, 0, 7, 6, 5, 8};
        if (!facing_right) direction = mirror[direction];
        fighter.practice_left = direction >= 3 && direction <= 5;
        fighter.practice_right = direction == 0 || direction == 1 || direction == 7;
        fighter.practice_down = direction >= 1 && direction <= 3;
        fighter.practice_up = direction >= 5 && direction <= 7;
        fighter.pressed_punches = buttons & 7u;
        fighter.pressed_kicks = buttons >> 3;
        fighter.held_attack_buttons = buttons;
        fighter.tick(facing_right ? 1100.0f : 200.0f, 0, 1700, facing_right, 650, &asset);
    };
    const auto motion = [&](Fighter& fighter, std::initializer_list<unsigned> directions, unsigned buttons) {
        for (auto direction = directions.begin(); direction != directions.end(); ++direction)
            tick(fighter, *direction, direction + 1 == directions.end() ? buttons : 0);
    };
    const auto enter = [&](const Fighter& fighter, int expected, const std::string& move) {
        check(fighter.active_normal == expected && fighter.normal_facing_right == facing_right, move + facing);
    };
    const auto finish = [&](Fighter& fighter, const std::string& move) {
        for (unsigned i = 0; i < 400 && fighter.active_normal >= 0; ++i) tick(fighter);
        check(fighter.active_normal < 0, move + " recovery" + facing);
    };

    for (int stance = 0; stance < 3; ++stance) {
        for (int button = 0; button < 6; ++button) {
            auto storage = ready(stance == 2);
            auto& fighter = *storage;
            tick(fighter, stance == 1 ? 2 : 8, 1u << button);
            const int move = stance * 6 + button;
            const auto& name = asset.names.at(filia_foit_normals[move]);
            enter(fighter, move, name);
            finish(fighter, name);
        }
    }
    for (bool crouching : {false, true}) {
        auto storage = ready(false);
        auto& fighter = *storage;
        const unsigned direction = crouching ? 2 : 8;
        tick(fighter, direction, 1);
        for (unsigned i = 0; i < 70 && !fighter.script_state.bits[0].value_or(false); ++i)
            tick(fighter, direction);
        tick(fighter, direction, 1);
        enter(fighter, crouching ? rapid_crouch_lp : rapid_stand_lp, "Rapid-fire jab");
        finish(fighter, "Rapid-fire jab");
    }
    struct Throw { bool airborne; unsigned direction; bool forward; };
    const Throw throws[] = {{false, 8, true}, {false, 4, false}, {true, 8, false}};
    for (const auto& command : throws) {
        auto storage = ready(command.airborne);
        auto& fighter = *storage;
        tick(fighter, command.direction, 9);
        check(fighter.throw_phase == Fighter::ThrowPhase::start && fighter.aerial_throw == command.airborne &&
            fighter.forward_ground_throw == command.forward, std::string("Throw direction and stance") + facing);
        for (unsigned i = 0; i < 150 && fighter.throw_phase != Fighter::ThrowPhase::none; ++i) tick(fighter);
        check(fighter.throw_phase == Fighter::ThrowPhase::none, std::string("Throw whiff recovery") + facing);
    }
    for (unsigned strength = 0; strength < 3; ++strength) {
        const unsigned punch = 1u << strength, kick = 8u << strength;
        for (bool half_circle : {false, true}) {
            auto storage = ready(false);
            auto& fighter = *storage;
            if (half_circle) motion(fighter, {4, 3, 2, 1, 0}, punch);
            else motion(fighter, {2, 1, 0}, punch);
            enter(fighter, ringlet_spike, "Ringlet Spike");
            check(fighter.ringlet_strength == strength, std::string("Ringlet Spike distance") + facing);
            for (unsigned i = 0; i < 100 && fighter.ringlet_spikes.empty(); ++i) tick(fighter);
            check(!fighter.ringlet_spikes.empty(), std::string("Ringlet Spike spawns its child") + facing);
            finish(fighter, "Ringlet Spike");
        }
        auto storage = ready(false);
        auto& fighter = *storage;
        motion(fighter, {2, 1, 0}, kick);
        enter(fighter, ringlet_psych, "Ringlet Psych");
        finish(fighter, "Ringlet Psych");
        fighter = std::move(*ready(false));
        motion(fighter, {0, 2, 1}, punch);
        enter(fighter, updo_light + strength, "Updo");
        finish(fighter, "Updo");
        for (bool airborne : {false, true}) {
            fighter = std::move(*ready(airborne));
            motion(fighter, {2, 3, 4}, kick);
            enter(fighter, airborne ? air_hairball : ground_hairball, airborne ? "Airball" : "Hairball");
            finish(fighter, airborne ? "Airball" : "Hairball");
        }
    }
    const auto launch = [&](bool super) {
        auto storage = ready(false);
        auto& fighter = *storage;
        if (super) tick(fighter, 2);
        for (unsigned i = 0; i < 4; ++i) tick(fighter, 6);
        check(!fighter.jump_velocity && !fighter.jump_height && fighter.jump_start == 5 &&
            fighter.super_jump == super, std::string("Fourth startup tick is still grounded") + facing);
        return storage;
    };
    for (bool super : {false, true}) {
        auto storage = launch(super);
        auto& fighter = *storage;
        float height = 0, velocity = super ? 39.0f : 32.0f;
        for (unsigned i = 0; i < 80 && !fighter.landing; ++i) {
            height = std::max(0.0f, height + velocity);
            velocity -= filia_gravity;
            // A fresh Up after Down used to start a double jump during this trace.
            tick(fighter, i == 4 ? 2 : i == 5 ? 6 : 8);
            check(fighter.jump_height == height && fighter.jump_velocity == velocity,
                std::string("Jump trajectory and air-jump allowance") + facing);
        }
        check(fighter.landing && !fighter.jump_height && fighter.jump_velocity < 0,
              std::string("Floor contact precedes the velocity reset") + facing);
        tick(fighter);
        check(!fighter.jump_velocity && fighter.sprite() == 113, "JumpLand resets vertical velocity");
    }
    auto early_dash_storage = launch(false);
    auto& early_dash = *early_dash_storage;
    tick(early_dash, 8, 3);
    check(early_dash.pending_air_dash == 1 && !early_dash.air_dash_direction,
        std::string("Air dash queues during takeoff lockout") + facing);
    for (unsigned i = 1; i < filia_air_dash_lockout; ++i) tick(early_dash);
    check(!early_dash.air_dash_direction, "Queued air dash waits for the takeoff lockout");
    tick(early_dash);
    check(early_dash.air_dash_direction == 1 && early_dash.jump_height == 172.f &&
          early_dash.dash_velocity == 15.5f, "Queued air dash adds height and applies friction once");
    tick(early_dash);
    check(early_dash.jump_height == 172.f, "The next air dash tick keeps the initial height");

    const float sign = facing_right ? 1.f : -1.f;
    // Keep the extra full combat states off the Windows test stack.
    const auto ground_probe = [&] { return ready(false); };
    for (unsigned up : {5u, 6u, 7u}) {
        const int dir = int(up) - 6;
        const auto high_state = ground_probe();
        auto& high = *high_state;
        tick(high, 2);
        tick(high, up);
        for (int i = 0; i < 4; ++i) tick(high);
        check(high.super_jump && high.jump_height == 39.f && high.jump_velocity == 37.5f &&
              high.jump_horizontal == 10 * dir * sign, "Down into any upward direction super jumps");

        const auto dash_state = ground_probe();
        auto& dash = *dash_state;
        tick(dash, 0, 3);
        for (int i = 0; i < 6; ++i) tick(dash, 0);
        check(dash.practice_x == 640 + 108 * sign && dash.dash_velocity == 16.5f,
              "DashFwd restores the full speed after the opening records");
        tick(dash, up);
        for (int i = 0; i < 3; ++i) tick(dash);
        check(dash.dash_jump && dash.practice_x == 640 + 165 * sign && !dash.jump_velocity,
              "Dash jump startup carries speed with friction");
        tick(dash);
        check(dash.jump_horizontal == (dir > 0 ? 13.f : 7.f) * dir * sign &&
              dash.jump_height == 32.f && dash.jump_velocity == 30.5f,
              "Dash jump applies the authored launch velocity");

        const auto late_state = ground_probe();
        auto& late = *late_state;
        tick(late, 6);
        tick(late, up);
        for (int i = 0; i < 3; ++i) tick(late);
        check(late.jump_horizontal == 7 * dir * sign, "Startup accepts a late horizontal input");
    }
    for (unsigned down : {1u, 3u}) {
        for (unsigned up : {5u, 7u}) {
            const auto state = ground_probe();
            auto& fighter = *state;
            tick(fighter, down);
            tick(fighter, up);
            check(fighter.super_jump == (down + 4 == up), "Diagonal super jump crosses to the opposite side");
        }
    }
    const auto defending = ground_probe();
    auto& guard = *defending;
    guard.practice_left = facing_right;
    guard.practice_right = !facing_right;
    const auto guard_tick = [&](bool threat) {
        guard.tick(facing_right ? 760.f : 520.f, 0, 1700, facing_right, 650, &asset, 0.f, true, true, threat);
    };
    for (int i = 0; i < 2; ++i) {
        guard_tick(true);
        check(guard.sprite() == 862 && guard.practice_x == 640.f,
              "Preblock suppresses walking before the incoming strike");
    }
    guard.begin_guard_stun(false, false, 3, facing_right, 4);
    guard.hit_stop = 7;
    guard.blockstun = 19;
    guard.recoil_x = -sign * 8.f;
    for (int i = 0; i < 7; ++i) {
        guard_tick(true);
        check(guard.sprite() == 889 && guard.practice_x == 640.f && guard.recoil_x == -sign * 8.f,
              "Standing high block holds its first pose and recoil through hitstop");
    }
    for (int i = 0; i < 18; ++i) {
        guard_tick(i < 8);
        check(guard.sprite() == unsigned(889 + (i / 3) % 3), "Blockstun skips immediate loop records");
    }
    for (int i = 0; i < 4; ++i) {
        guard_tick(false);
        check(guard.sprite() == unsigned(871 + i / 2) && guard.practice_x == 640.f - sign * 25.5f,
              "Postblock completes before walk input can resume");
    }
    guard_tick(false);
    check(guard.sprite() == 71 && guard.practice_x == 640.f - sign * 30.f, "Walking resumes after PostBlock");

    const auto cross_state = ground_probe();
    auto& crossed = *cross_state;
    crossed.jump_height = 300.f;
    crossed.tick(640.f + sign * 40.f, 0, 1700, facing_right, 650, &asset, 0.f, true, true, true);
    for (int i = 0; i < 4; ++i) {
        crossed.tick(640.f - sign * 40.f, 0, 1700, facing_right, 650, &asset);
        check(crossed.sprite() == unsigned(887 + i / 2) && crossed.jump_facing_right == facing_right,
              "Air guard keeps its original facing through the final PostBlock pose");
    }
    crossed.tick(640.f - sign * 40.f, 0, 1700, facing_right, 650, &asset);
    check(crossed.jump_facing_right != facing_right && crossed.sprite() == 166,
          "Block_To_Air updates facing and enters the fall after a cross-up");
    crossed.jump_height = 3.f;
    crossed.jump_velocity = -5.f;
    tick(crossed);
    check(crossed.landing_lockout == 2 && crossed.jump_facing_right != facing_right,
          "Floor contact retains airborne facing until the landing record");
    tick(crossed);
    check(crossed.sprite() == 113 && crossed.jump_facing_right == facing_right,
          "JumpLand restores current facing before the recovery poses");

    const auto walk_state = ground_probe();
    auto& walk = *walk_state;
    tick(walk, 0);
    for (int i = 0; i < 3; ++i) tick(walk);
    check(walk.practice_x == 640 + 15 * sign && !walk.dash_velocity, "Walk release decelerates to a stop");
    for (bool forward : {false, true}) {
        const auto dash_state = ground_probe();
        auto& dash = *dash_state;
        tick(dash, 8, 1);
        tick(dash, forward ? 0 : 4, 6);
        check(dash.active_normal < 0 && dash.dash_direction == (forward ? 1 : -1),
              "An early two-punch edge cancels the jab into a dash");
    }

    for (bool airborne : {false, true}) {
        for (bool forward : {false, true}) {
            auto storage = ready(airborne);
            auto& fighter = *storage;
            const unsigned direction = forward ? 0 : 4;
            motion(fighter, {direction, 8, direction}, 0);
            const int dash = airborne ? fighter.air_dash_direction : fighter.dash_direction;
            check(dash == (forward ? 1 : -1), std::string("Directional dash") + facing);
        }
    }
    for (int button = 0; button < 6; ++button) {
        for (bool back : {false, true}) {
            auto state = ground_probe();
            auto& fighter = *state;
            for (int i = 0; i < 4; ++i) tick(fighter, 6);
            for (int i = 0; i < 4; ++i) tick(fighter);
            tick(fighter, 8, 1u << button);
            for (int i = 0; i < 8; ++i) tick(fighter);
            tick(fighter, back ? 4 : 0, 3);
            check(fighter.active_normal < 0 && fighter.air_dash_direction == (back ? -1 : 1) &&
                  fighter.air_dash_used, std::string("Air normal cancels to a dash on whiff") + facing +
                  " button=" + std::to_string(button) + " back=" + std::to_string(back) +
                  " active=" + std::to_string(fighter.active_normal) +
                  " dash=" + std::to_string(fighter.air_dash_direction));
        }
    }
    for (const unsigned button : {1u, 8u}) {
        auto state = ground_probe();
        auto& fighter = *state;
        for (int i = 0; i < 4; ++i) tick(fighter, 6);
        for (int i = 0; i < 4; ++i) tick(fighter);
        tick(fighter, 8, button);
        for (int i = 0; i < 7; ++i) tick(fighter);
        fighter.record_contact(false);
        fighter.hit_stop = 3;
        tick(fighter, 8, 3);
        check(fighter.pending_air_dash == 1 && fighter.queued_followup < 0,
              "Two punches during hitstop buffer a dash ahead of medium punch");
        for (unsigned i = 0; i < 3; ++i) tick(fighter);
        check(fighter.air_dash_direction == 1 && fighter.active_normal < 0,
              "Hitstop releases the queued air dash");
    }
    for (bool double_tap : {false, true}) {
        for (unsigned contacts : {0u, 1u, 2u}) {
            auto storage = ready(true);
            auto& fighter = *storage;
            motion(fighter, {2, 3, 4}, 8);
            for (unsigned i = 0; i < 120 && fighter.active_normal == air_hairball &&
                 fighter.normal_frame < hairball_end_frame; ++i) tick(fighter);
            fighter.airball_hits = contacts == 1;
            fighter.airball_blocks = contacts == 2;
            if (double_tap) motion(fighter, {0, 8, 0}, 0);
            else tick(fighter, 8, 3);
            check(fighter.airball_dash_cancelled && fighter.air_dash_direction == 1,
                std::string(double_tap ? "Airball double-tap cancel" : "Airball two-punch cancel") + facing);
            check(fighter.script_state.bits[64] == (contacts != 0), "Airball cancel contact flag");
        }
    }
    auto spent_dash_storage = ready(true);
    auto& spent_dash = *spent_dash_storage;
    motion(spent_dash, {2, 3, 4}, 8);
    for (unsigned i = 0; i < 120 && spent_dash.active_normal == air_hairball &&
         spent_dash.normal_frame < hairball_end_frame; ++i) tick(spent_dash);
    spent_dash.air_dash_used = true;
    tick(spent_dash, 8, 3);
    check(!spent_dash.airball_dash_cancelled && spent_dash.active_normal == air_hairball,
        std::string("Airball cancel needs a remaining air dash") + facing);
    auto low_airball_storage = ready(true);
    auto& low_airball = *low_airball_storage;
    low_airball.jump_height = 25.0f;
    motion(low_airball, {2, 3, 4}, 32);
    enter(low_airball, air_hairball, "Low heavy Airball");
    bool saw_landed_airball = false, saw_airball_ending = false;
    for (unsigned i = 0; i < 140 && low_airball.active_normal >= 0; ++i) {
        tick(low_airball);
        saw_landed_airball |= low_airball.active_normal == air_hairball && !low_airball.jump_height;
        saw_airball_ending |= low_airball.sprite() == 506;
        check(low_airball.active_normal != ground_hairball, "Airball keeps its aerial sequence on floor contact");
    }
    check(saw_landed_airball && saw_airball_ending && low_airball.landing,
        std::string("Low Airball completes its ending before landing recovery") + facing);

    struct Blockbuster {
        std::initializer_list<unsigned> directions;
        unsigned buttons, cost;
        bool airborne;
        int move;
        const char* name;
    };
    const Blockbuster blockbusters[] = {
        {{0, 2, 1}, 3, 1, false, fenrir_start, "Fenrir Drive"},
        {{2, 3, 4}, 24, 1, false, gregor_start, "Gregor Samson"},
        {{2, 3, 4}, 24, 1, true, gregor_air_start, "Aerial Gregor Samson"},
        {{2, 3, 4}, 3, 3, false, tricobezoar, "Tricobezoar"},
    };
    for (const auto& command : blockbusters) {
        auto storage = ready(command.airborne, command.cost - 1);
        auto& fighter = *storage;
        motion(fighter, command.directions, command.buttons);
        check(fighter.active_normal != command.move && fighter.tension == command.cost - 1,
            std::string(command.name) + " meter gate" + facing);
        fighter = std::move(*ready(command.airborne, command.cost));
        motion(fighter, command.directions, command.buttons);
        enter(fighter, command.move, command.name);
        for(unsigned i=0;i<60&&fighter.tension==command.cost;++i)tick(fighter);
        check(fighter.tension == 0, std::string(command.name) + " meter spend" + facing);
        if (command.move != fenrir_start) {
            finish(fighter, command.name);
            continue;
        }

        std::vector<unsigned> expect_landing, landing;
        for (const auto& frame : asset.animations.at(168)) {
            if (frame.sprites[1]) expect_landing.insert(expect_landing.end(), frame.ticks, frame.sprites[1]);
        }
        for (unsigned i = 0; i < 400 && fighter.active_normal >= 0; ++i) {
            tick(fighter);
            // The live evaluator presents the last fall pose on floor contact;
            // compare the complete authored landing once its link has executed.
            if (fighter.striking_normal == fenrir_fall && !fighter.jump_height &&
                (!fighter.blockbuster_playback || fighter.blockbuster_playback->move==168))
                landing.push_back(fighter.sprite());
        }
        check(landing == expect_landing && fighter.active_normal < 0 && !fighter.landing,
            std::string("Fenrir whiff plays the original landing recovery") + facing);

        // Starting high enough keeps the fall loop visible before ground contact.
        fighter = std::move(*ready(true, 0));
        fighter.enter_blockbuster_phase(fenrir_fall);
        std::vector<unsigned> expect_loop, descent;
        for (const auto& frame : asset.animations.at(167)) {
            if (frame.sprites[1]) expect_loop.insert(expect_loop.end(), frame.ticks, frame.sprites[1]);
        }
        for (unsigned i = 0; i < 35 && fighter.jump_height > 0; ++i) {
            tick(fighter);
            if (fighter.sprite() >= 527 && fighter.sprite() <= 530) descent.push_back(fighter.sprite());
        }
        check(descent.size() >= expect_loop.size() && std::equal(expect_loop.begin(), expect_loop.end(), descent.begin()),
            std::string("Fenrir whiff plays the original fall loop") + facing);
    }

    auto storage = ready(false);
    auto& fighter = *storage;
    tick(fighter, 8, 1); tick(fighter, 8, 2); tick(fighter, 0);
    tick(fighter, 8, 16); tick(fighter); tick(fighter, 8, 16);
    enter(fighter, filia_taunt, "Born With It");
    finish(fighter, "Born With It");
    for (unsigned buttons : {18u, 36u}) {
        fighter = std::move(*ready(false, 1));
        motion(fighter, {2, 1, 0}, buttons);
        enter(fighter, filia_snapback, "Snapback");
        for(unsigned i=0;i<60&&fighter.tension==1;++i)tick(fighter);
        check(fighter.snapback_reserve == (buttons == 36) && fighter.tension == 0,
            std::string("Snapback reserve and meter") + facing);
        finish(fighter, "Snapback");
        fighter = std::move(*ready(false, 1));
        motion(fighter, {2, 1, 0}, buttons & 56u);
        enter(fighter, ringlet_psych, "Kara snapback starts with Psych");
        tick(fighter, 8, buttons & 7u);
        enter(fighter, filia_snapback, "Second button cancels Psych into snapback");
        check(fighter.snapback_reserve == (buttons == 36), "Kara snapback selects the correct reserve");
    }
}

void verify_fenrir_contact(Menu& menu)
{
    menu.training_options.push_back({L"Block", {}, 0, "OPT_STR_BLOCKING"});
    for (const bool block : {false, true}) {
        menu.training_options.front().choice = block ? 2 : 0;
        menu.reset_practice();
        menu.practice_key(VK_RIGHT, true);
        menu.practice_tick();
        menu.practice_key(VK_RIGHT, false);
        menu.practice_key(VK_DOWN, true);
        menu.practice_tick();
        for (const WPARAM key : {WPARAM(VK_RIGHT), WPARAM('A'), WPARAM('S')}) menu.practice_key(key, true);
        menu.practice_tick();
        for (const WPARAM key : {WPARAM(VK_RIGHT), WPARAM(VK_DOWN), WPARAM('A'), WPARAM('S')})
            menu.practice_key(key, false);
        bool captured = false, guarded = false, whiff_recovery = false;
        for (unsigned i = 0; i < 250; ++i) {
            menu.practice_tick();
            const auto& attacker = menu.practice_players[0];
            const auto& defender = menu.practice_players[1];
            captured |= defender.fenrir_captured;
            guarded |= defender.blockstun != 0;
            whiff_recovery |= attacker.striking_normal == fenrir_fall && attacker.sprite() == 542;
        }
        check(captured == !block && guarded == block && whiff_recovery == block,
            block ? "Blocked Fenrir uses the whiff recovery" : "Connecting Fenrir uses the capture and release");
        check(!menu.practice_players[1].fenrir_captured, "Fenrir releases the defender");
    }
    menu.training_options.pop_back();
}

void verify_stunt_double(Menu& menu, int filia)
{
    menu.fighters[0] = {filia, filia, filia};
    for (const bool falling : {false, true}) {
        menu.reset_practice();
        // Newly created reserves execute the original 15-tick offscreen
        // startup before they may select AlphaCounter.
        for (unsigned i = 0; i < 20; ++i) menu.practice_tick();
        auto& fighter = menu.practice_players[0];
        fighter.blockstun = 20;
        fighter.guard_phase = Menu::PracticeFighter::GuardPhase::stun;
        fighter.guard_stance = falling ? Menu::PracticeFighter::GuardStance::airborne :
            Menu::PracticeFighter::GuardStance::standing;
        fighter.hurt_facing_right = menu.practice_facing_right(0);
        fighter.jump_height = falling ? 240.0f : 0.0f;
        const auto meter = fighter.tension;
        const std::array<WPARAM, 3> keys{VK_RIGHT, WPARAM(falling ? 'D' : 'S'), WPARAM(falling ? 'C' : 'X')};
        for (auto key : keys) menu.practice_key(key, true);
        menu.practice_tick();
        for (auto key : keys) menu.practice_key(key, false);
        const auto& team = menu.practice_teams[0];
        const std::size_t expected_slot = falling ? 2 : 1;
        check(team.tag && team.tag->kind == Menu::PracticeTag::Kind::guard && team.tag->incoming.slot == expected_slot,
            "Stunt Double cancels blockstun and selects the requested teammate");
        const auto assist = menu.practice_assist_move(0, expected_slot);
        for (unsigned i = 0; i < 120 && team.tag; ++i) menu.practice_tick();
        check(team.active_slot == expected_slot && fighter.tension == meter - 1 && fighter.active_normal == assist.move,
            "Stunt Double spends one bar and starts the teammate's assist");
    }
    menu.reset_practice();
    auto& fighter = menu.practice_players[0];
    for (unsigned i = 0; i < 20; ++i) menu.practice_tick();
    fighter.blockstun = 20;
    fighter.guard_phase = Menu::PracticeFighter::GuardPhase::stun;
    fighter.tension = 0;
    for (const WPARAM key : {WPARAM(VK_RIGHT), WPARAM('S'), WPARAM('X')}) menu.practice_key(key, true);
    menu.practice_tick();
    check(!menu.practice_teams[0].tag && fighter.blockstun, "Stunt Double cannot tag without meter");
    // Original AlphaCounter links require point 3C != 0 and 35 > 0.
    // Burst_ForReal and Burst_Fall author 3C = 0, so neither permits it.
    for(bool falling:{false,true}) {
        menu.practice_keys_held={};menu.reset_practice();
        for(unsigned i=0;i<20;++i)menu.practice_tick();
        fighter.burst_ticks=falling?0:Fighter::burst_clip.duration();
        fighter.burst_fall_tick=falling?1:0;
        fighter.jump_height=falling?240.f:0.f;
        menu.practice_keys_held[0]=2|32|256;
        menu.practice_tick();
        check(!menu.practice_teams[0].tag,"Burst cannot satisfy the original AlphaCounter guard prerequisite");
    }
}

}

#ifdef _WIN32
int wmain(int argc, wchar_t** argv)
#else
int main(int argc, char** argv)
#endif
{
    if (argc != 2) return 2;
    try {
        const std::filesystem::path directory = argv[1];
        const auto asset = CharacterAssets(directory, "filia").read_animations(true);
        verify_movement_defaults(directory);
        verify_timelines(asset);
        verify_ringlet(asset.children.at(0).animations.at(0));
        verify_commands(asset, true);
        verify_commands(asset, false);
        auto menu_storage = std::make_unique<Menu>(); auto& menu = *menu_storage;
        menu.game_data = directory;
        menu.load_movement_frames();
        const auto filia = std::find(roster.begin(), roster.end(), std::string_view("filia"));
        for (auto& team : menu.fighters) team = {static_cast<int>(filia - roster.begin())};
        menu.practice_width = 1700;
        menu.practice_height = 850;
        menu.practice_floor = 145;
        menu.practice_starts = {700, 850};
        verify_fenrir_contact(menu);
        verify_stunt_double(menu, menu.fighters[0].front());
        verify_filia_contacts(menu, static_cast<int>(filia - roster.begin()));
        verify_reserve_grabs(menu, static_cast<int>(filia - roster.begin()));
        std::cout << "Filia move data, commands, Ringlet playback, Fenrir recovery, and Stunt Double passed\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
