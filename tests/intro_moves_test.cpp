#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
#include <stdexcept>

#include "roster_intro_trace.inc"
#include "roster_intro_choice.inc"
namespace {
using Phase = Menu::PracticePresentation::Phase;
void check(bool ok, const std::string& message) {
    if (!ok) throw std::runtime_error(message);
}
int character(std::string_view name) {
    const auto found = std::find(roster.begin(), roster.end(), name);
    check(found != roster.end(), "Unknown test character");
    return int(found - roster.begin());
}
void select(Menu& menu, std::string_view name, unsigned cycle) {
    menu.fighters[0] = menu.fighters[1] = {character(name)};
    menu.locked_colors[0] = menu.locked_colors[1] = {0};
    menu.reset_practice();
    menu.practice_intro_cycle = cycle;
    menu.start_practice_intro();
    check(menu.practice_presentation.phase == Phase::intro, "Intro starts: " + std::string(name));
}
const skullgirls::FoitEffectPlayback* child(const Menu& menu, std::size_t side, const skullgirls::FoitMoveTable& table) {
    for (const auto& effect : menu.practice_effects)
        if (effect.side == side && effect.table == &table && effect.alive) return &effect;
    return nullptr;
}
void ready(Menu& menu, std::string_view name) {
    for (unsigned side = 0; side < 2; ++side) {
        const auto& fighter = menu.practice_players[side];
        if (const auto* actor = fighter.scripted()) {
            const bool creates_objects = name == "msfortune" || name == "painwheel" || name == "squigly" ||
                name == "fukua" || name == "double" || name == "bigband" || name == "eliza" || name == "beowulf" ||
                name == "annie" || name == "umbrella" || name == "marie" || name == "blackdahlia" || name == "robofortune";
            check((name=="fukua" && actor->move==22) || actor->move == (creates_objects ? 21u : 20u),
                "Returns to playable idle: " + std::string(name) + " side=" + std::to_string(side) + " move=" + std::to_string(actor->move));
            check(actor->visual.freeze == 0, "Intro leaves no freeze");
        }
        if (fighter.msfortune) {
            check(fighter.msfortune->value(0x8b) == 0, "Ms. Fortune starts headed on both sides");
            check(child(menu, side, menu.msfortune_assets.children[0]), "Combat creates the persistent attached head");
        }
    }
    for (const auto& effect : menu.practice_effects)
        check(!effect.authored_timeline, "Intro proxy does not survive the round handoff");
}
void variants_and_skips(Menu& menu, std::initializer_list<const char*> names = {"filia", "peacock", "msfortune", "cerebella", "parasoul"}) {
    for (auto name : names) {
        const unsigned variants = (std::string_view(name) == "peacock" || std::string_view(name) == "fukua" || std::string_view(name) == "bigband" || std::string_view(name) == "marie") ? 4 : 3;
        for (unsigned cycle = 0; cycle < variants; ++cycle) {
            select(menu, name, cycle);
            unsigned ticks = 0;
            while (menu.practice_presentation.phase == Phase::intro && ticks++ < (std::string_view(name)=="blackdahlia"?900u:600u)) menu.practice_tick();
            check(menu.practice_presentation.phase == Phase::none, "Native done signals complete: " + std::string(name));
            ready(menu, name);
            // These checkpoints include the hidden body, the proxy handoff,
            // and Ms. Fortune's partial reassembly, for every variant/side.
            for (unsigned skip : {0u, 20u, 60u, 110u, 170u}) {
                select(menu, name, cycle);
                for (unsigned i = 0; i < skip && menu.practice_presentation.phase == Phase::intro; ++i) menu.practice_tick();
                for (unsigned side = 0; side < 2; ++side) menu.practice_attack_edges[side] = 1;
                menu.practice_tick();
                check(menu.practice_presentation.phase == Phase::none, "Attack skips the intro");
                ready(menu, name);
                for (unsigned i = 0; i < 40; ++i) menu.practice_tick();
                ready(menu, name);
            }
        }
    }
}
void umbrella_entrances(Menu& menu) {
    const auto& pieces=menu.umbrella_assets.children;
    // The two sides cycle through Snack, Wave Hi and Float Down one entry apart.
    for (unsigned cycle=0;cycle<3;++cycle) {
        select(menu,"umbrella",cycle);
        unsigned idle_frames[2]{};
        for (unsigned t=0;t<=184;++t) {
            menu.practice_tick();
            check(menu.practice_presentation.phase==Phase::intro,"Umbrella entrance still playing");
            for (unsigned side=0;side<2;++side) {
                const auto& actor=menu.practice_presentation.actors[side];
                const auto* held=child(menu,side,pieces.at(1));
                check(held!=nullptr,"The intro creates the persistent Hungern attachment");
                if (actor.variant==0) {
                    // Conditional durations differ between players. Each pair
                    // of body poses must still select the same prop frame.
                    if (t>=139) {
                        const auto& order=menu.practice_effect_draw_order();
                        check(actor.intro->move==600 && actor.pose>=2 && actor.pose<=13,
                              "Snack reaches its first extra idle loop");
                        const unsigned frame=(actor.pose-2)/2;
                        check(held->pose==1159+frame && held->value(0xa6)>0 &&
                              std::find(order.behind.begin(),order.behind.end(),held)!=order.behind.end(),
                              "Hungern follows the extra idle frame behind Umbrella after Snack");
                        idle_frames[side]|=1u<<frame;
                    }
                } else if (actor.variant==1) {
                    const auto* walk=child(menu,side,pieces.at(22));
                    const auto* canopy=child(menu,side,pieces.at(23));
                    if (t<153) {
                        check(walk && canopy && walk->entity_id==canopy->spawner_id &&
                              actor.intro->value(0xa4)==0 && held->value(0xa6)==0,
                              "Only the walking pair is visible during the entrance");
                        const auto order=menu.practice_effect_draw_order();
                        const auto a=std::find(order.front.begin(),order.front.end(),canopy);
                        const auto b=std::find(order.front.begin(),order.front.end(),walk);
                        check(canopy->draw_layer==15 && a<b && b!=order.front.end() &&
                              canopy->x==walk->x && canopy->y==walk->y,
                              "The canopy draws behind its walking spawner at the same position");
                    } else {
                        check(!walk && !canopy && actor.intro->value(0xa4)==1,
                              "The temporary canopy exits on the same tick as its walking spawner");
                        if (t<160)
                            check(held->pose==(t<157?1243u:1244u),"Closing frames use the body's authored cursor");
                        else
                            check(held->value(0xa6)==0 && held->pose==1,"The wave has no second umbrella");
                    }
                } else if (t==0 || t==174) {
                    const auto* floating=child(menu,side,pieces.at(21));
                    check(floating && actor.intro->value(0xa4)==0,"Float Down replaces the hidden actor");
                    const float offset=(floating->x-menu.practice_players[side].practice_x)*(side?-1.f:1.f);
                    const auto view=menu.practice_viewport();
                    if (t==0)
                        check(offset < -840 && offset > -850 &&
                              floating->value(0x11)==view.bottom+view.height-menu.practice_floor,
                              "Float Down enters from the outside of each side of the camera");
                    else
                        check(std::abs(offset)<4 && std::abs(floating->y)<8,
                              "Float Down lands at the fighter's start position");
                }
            }
        }
        for (unsigned side=0;side<2;++side)
            if ((cycle+side)%3==0) check(idle_frames[side]==0x3f,"All six idle prop frames appeared");
    }
}
void filia_choices(Menu& menu) {
    menu.controls_profile.migrate_preview_layout(); // Preserve the fixture's explicit P2 B-key choice.
    menu.intro_loading_key('A', true);
    menu.intro_loading_key('A', false);
    select(menu, "filia", 0);
    check(menu.practice_presentation.actors[0].intro->move == 524,
          "Released loading key keeps the default cycle");

    menu.intro_loading_key('A', true); // Trip on team one.
    menu.intro_loading_key('B', true); // Bow on team two.
    select(menu, "filia", 0);
    auto& scene = menu.practice_presentation;
    check(scene.actors[0].intro->move == 516 && scene.actors[1].intro->move == 516,
          "Held buttons enter the original intro selector");
    for (unsigned t = 0; t <= 40; ++t) {
        menu.practice_tick();
        check(scene.phase == Phase::intro, "A held choice does not skip the presentation");
        const auto& first = *scene.actors[0].intro;
        const auto& second = *scene.actors[1].intro;
        if (t == 7) check(first.move == 525 && second.move == 527, "Both authored entry links fire");
        if (t == 10) check(first.move == 526 && second.move == 527 &&
                           child(menu, 0, menu.filia_move_table.children[10]), "Trip proxy on team one");
        if (t == 40) check(second.move == 528, "Team two waits until its intro cue");
    }
    menu.practice_attack_edges[0] = 16;
    menu.practice_tick();
    check(scene.phase == Phase::none, "A new attack still skips an input-selected intro");
    ready(menu, "filia");
    menu.practice_tick();
    check(!menu.practice_keys_held[0] && !menu.practice_keys_held[1] &&
          !menu.practice_players[0].held_attack_buttons && !menu.practice_players[1].held_attack_buttons,
          "Loading input stays out of gameplay");

    skullgirls::ControllerSample pad;
    pad.connected = true;
    menu.intro_loading_pads[0].update(pad, true, menu.controls_profile, 0);
    pad.buttons = 1u << 3; // MP selects Bow.
    menu.intro_loading_pads[0].update(pad, true, menu.controls_profile, 0);
    select(menu, "filia", 0);
    for (unsigned t = 0; t <= 7; ++t) menu.practice_tick();
    check(scene.actors[0].intro->move == 527, "Controller button selects the same intro as keyboard");
    menu.intro_loading_pads[0].update(pad, true, menu.controls_profile, 0);
    pad.buttons = 0;
    menu.intro_loading_pads[0].update(pad, true, menu.controls_profile, 0);
    select(menu, "filia", 0);
    check(scene.actors[0].intro->move == 524, "Controller release clears the pending choice");
}

void authored_events(Menu& menu, std::string_view name) {
    if (name == "umbrella") umbrella_entrances(menu);
    if (name == "filia") {
        filia_choices(menu);
        // Filia's falling/tripping intro uses an invisible body and child 10.
        // A flat sprite timeline cannot reproduce this overlap.
        select(menu, "filia", 1);
        menu.practice_tick();
        check(menu.practice_presentation.actors[0].intro->value(0xa4) == 0, "Filia's trip hides the body");
        check(child(menu, 0, menu.filia_move_table.children[10]), "Filia's trip spawns its original proxy");
        for (unsigned i = 1; i < 50; ++i) menu.practice_tick();
        check(menu.practice_presentation.actors[0].intro->value(0xa4) == 1, "Filia becomes visible after the proxy handoff");
        select(menu, "filia", 2);
        bool hat = false;
        for (unsigned i = 0; i < 140; ++i) {
            menu.practice_tick();
            hat |= child(menu, 0, menu.filia_move_table.children[11]) != nullptr;
        }
        check(hat, "Filia's bow spawns the authored hat child");

    }
    if (name == "peacock") {
        select(menu, "peacock", 3);
        menu.practice_tick();
        check(menu.practice_presentation.actors[0].intro->value(0xa4) == 0, "Peacock's car hides the body");
        check(child(menu, 0, menu.peacock_assets.children[65]), "Peacock's car proxy survives outside an attack");
        for (unsigned i = 1; i < 207; ++i) menu.practice_tick();
        check(menu.practice_presentation.phase == Phase::intro, "Peacock waits for her authored car sequence");

    }
    if (name == "msfortune") {
        // The spawn script executes on the child (timer 105), while 0x91
        // addresses its spawner (timer 88). Check both, before reassembly.
        select(menu, "msfortune", 1);
        menu.practice_tick();
        auto& pieces = *menu.practice_presentation.actors[0].intro;
        const auto* proxy = child(menu, 0, menu.msfortune_assets.children[40]);
        // Both timers have already had their 0049b931 decrement at
        // the end of the birth tick. The owner advances first.
        check(proxy && proxy->value(0x81) == 104 && pieces.value(0x81) == 87, "Pieces proxy and body have distinct native timers");
        check(pieces.value(0x8b) == 1, "Pieces intro begins headless");
        for (unsigned i = 1; i < 200; ++i) {
            menu.practice_tick();
            if (i == 86 || i == 87 || i == 88) {
                const auto* part = child(menu, 0, menu.msfortune_assets.children[40]);
                check(part && part->value(0x81) == 104 - i && pieces.value(0x81) == (i == 86 ? 1 : 0),
                      "Pieces timers advance independently through the owner's expiry");
                // Playback points one past the displayed native record.
                check(int(pieces.record) - 1 == (i == 88 ? 2 : 1) && pieces.pose == (i == 88 ? 992 : 998),
                      "Pieces advances one tick after its timer expires");
            }
        }
        check(menu.practice_presentation.phase == Phase::intro, "Pieces reassembles before the other intro finishes");
        check(pieces.value(0x8b) == 0 && pieces.value(0xa4) == 1, "The script restores the head and visibility before gameplay");

        select(menu, "msfortune", 2);
        for (unsigned i = 0; i < 25; ++i) menu.practice_tick();
        check(menu.practice_presentation.actors[0].intro->value(0xa4) == 0 &&
            child(menu, 0, menu.msfortune_assets.children[39]), "Nyawn hides the body while its proxy animates");
        for (unsigned i = 25; i < 120; ++i) menu.practice_tick();
        check(menu.practice_presentation.actors[0].intro->value(0xa4) == 1, "Move changes restore visible idle after Nyawn");

        // Save/restore must preserve the live wait and stable spawn references.
        select(menu, "msfortune", 1);
        for (unsigned i = 0; i < 35; ++i) menu.practice_tick();
        const auto timer = menu.practice_presentation.actors[0].intro->value(0x81);
        menu.save_or_restore_practice(false);
        for (unsigned i = 0; i < 35; ++i) menu.practice_tick();
        menu.save_or_restore_practice(true);
        check(menu.practice_presentation.actors[0].intro->value(0x81) == timer, "Practice save restores the live intro clock");
        for (unsigned i = 0; i < 500 && menu.practice_presentation.phase == Phase::intro; ++i) menu.practice_tick();
        ready(menu, "msfortune");
    }
}
}

#ifdef _WIN32
int wmain(int argc, wchar_t** argv)
#else
int main(int argc, char** argv)
#endif
{
    if (argc != 2 && argc != 3) return 2;
    try {
        if (argc == 3) {
            if (std::filesystem::path(argv[2]) == "--roster-choice") {
                roster_intro::choice(argv[1]);
                return 0;
            }
            if (std::filesystem::path(argv[2]) != "--roster-intro") return 2;
            roster_intro::run(argv[1]);
            return 0;
        }
        // Keep only one fighter's extra assets resident at a time. This also
        // lets the Linux suite run alongside a desktop on machines with 8 GB RAM.
        for (const auto* name : {"filia", "peacock", "msfortune", "cerebella", "parasoul", "painwheel", "valentine", "squigly", "fukua", "double", "bigband", "eliza", "beowulf", "annie", "umbrella", "marie", "blackdahlia", "robofortune"}) {
            auto menu_storage = std::make_unique<Menu>(); auto& menu = *menu_storage;
            menu.game_data = argv[1];
            menu.load_movement_frames();
            if (std::string_view(name) == "peacock") menu.load_peacock();
            if (std::string_view(name) == "msfortune") menu.load_msfortune();
            if (std::string_view(name) == "cerebella") menu.load_cerebella();
            if (std::string_view(name) == "parasoul") menu.load_parasoul();
            if (std::string_view(name) == "painwheel") menu.load_painwheel();
            if (std::string_view(name) == "valentine") menu.load_valentine();
            if (std::string_view(name) == "squigly") menu.load_squigly();
            if (std::string_view(name) == "fukua") menu.load_fukua();
            if (std::string_view(name) == "double") menu.load_double_actor();
            if (std::string_view(name) == "bigband" || std::string_view(name) == "marie") menu.load_bigband();
            if (std::string_view(name) == "eliza") menu.load_eliza();
            if (std::string_view(name) == "beowulf") menu.load_beowulf();
            if (std::string_view(name) == "annie") menu.load_annie();
            if (std::string_view(name) == "umbrella") menu.load_umbrella();
            if (std::string_view(name) == "marie") menu.load_marie();
            if (std::string_view(name) == "blackdahlia") menu.load_blackdahlia();
            if (std::string_view(name) == "robofortune") menu.load_robofortune();
            menu.practice_width = 1700; menu.practice_height = 900; menu.practice_floor = 145;
            menu.practice_starts = {700, 1000};
            authored_events(menu, name);
            variants_and_skips(menu, {name});
        }
        std::cout << "All 18 characters' intro variants, child events, visibility, head restoration, skips, and saves passed\n";
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
    return 0;
}
