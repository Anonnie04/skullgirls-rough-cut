#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
#include <stdexcept>

namespace {
void check(bool ok, const char* message) { if (!ok) throw std::runtime_error(message); }
int character(std::string_view name) { return int(std::find(roster.begin(), roster.end(), name) - roster.begin()); }
skullgirls::FoitOperand literal(float number) {
    std::uint32_t bits; std::memcpy(&bits, &number, 4); return {0, bits};
}
skullgirls::FoitExpression query(float palette, unsigned destination, unsigned flags = 1) {
    return {0x32, false, {std::uint8_t(flags), 0x27}, literal(palette), {1, destination}};
}
void verify(Menu& menu) {
    using namespace skullgirls;
    const int filia = character("filia"), bella = character("cerebella");
    SpriteArchive sprites(menu.game_data / "sprites.gfs");
    for (const auto& item : {std::pair<int, unsigned>{filia, 1}, {filia, 3}, {bella, 5}}) {
        const auto name = "sprites/" + std::string(roster[item.first]) + "_" + std::to_string(item.second) + "p.dds";
        menu.palettes[item.first].push_back({item.second, read_dds_palette(sprites.read(name))});
    }
    menu.fighters[0] = {filia, bella}; menu.fighters[1] = {bella};
    menu.locked_colors[0] = {1, 0}; menu.locked_colors[1] = {0};
    menu.practice_width = 1700; menu.practice_height = 900; menu.practice_floor = 145;
    menu.practice_starts = {500, 1200}; menu.reset_practice();
    const auto p1 = menu.practice_script_palette(0, 0), reserve = menu.practice_script_palette(0, 1);
    check(p1 && p1->number == 3 && reserve && reserve->number == 5,
          "Script palettes use selected native numbers, including gaps in the loaded list");
    check(menu.practice_players[0].script_state.palette == p1 &&
          menu.practice_players[1].cerebella->state.palette == reserve,
          "Reset binds both direct and shared character adapters");
    auto context = menu.effect_parent_state(menu.practice_players[0]);
    context.variables[0x7f] = 0.0f;
    apply_foit_assignment({0x1b, false, literal(20), literal(0), {1, 0x7f}}, context);
    check(context.variables[0x7f] == float(p1->colors.at(20 * 4 + 2)),
          "Character RGB queries use the selected original DDS palette bytes");

    menu.start_practice_intro();
    check(menu.practice_presentation.actors[0].intro->state.palette == p1 &&
          menu.practice_presentation.actors[1].intro->state.palette == reserve,
          "Intro character proxies bind each side's selected palette");
    auto& intro = *menu.practice_presentation.actors[0].intro;
    intro.apply({query(3, 0xa8)}, {});
    check(intro.value(0xa8) == 1, "Intro scripts can query their own palette");
    menu.finish_practice_intro();
    check(menu.practice_players[0].script_state.palette == p1 &&
          menu.practice_players[1].cerebella->state.palette == reserve,
          "Skipping or completing intros preserves character palette context");

    FoitSpawn spawn{}; spawn.child = 10;
    spawn.script = {query(3, 0xa8, 9), query(0, 0xa9)};
    FoitVisualState visual;
    auto parent = menu.effect_parent_state(menu.practice_players[0]);
    visual.pending.push_back({0, &spawn, 0, 0, 1, false, parent});
    menu.spawn_practice_visuals(visual, menu.filia_move_table, 0, 0, 500, 0, true, 1);
    check(!menu.practice_effects.empty(), "Character child is spawned");
    const auto& effect = menu.practice_effects.back();
    check(effect.value(0xa8) == 1 && effect.value(0xa9) == 1 && effect.state.palette->number == 0,
          "Child spawn scripts distinguish their non-character palette from the owner's selected palette");

    menu.practice_effects.clear();
    const auto command = menu.practice_assist_move(0, 1);
    menu.cerebella_assets.animations.at(command.move).front().script.push_back(query(5, 0xa9));
    menu.practice_players[0].pressed_punches = 1; menu.practice_players[0].pressed_kicks = 2;
    menu.sample_practice_team_actions();
    check(menu.practice_teams[0].assist && menu.practice_teams[0].assist->fighter.cerebella->state.palette == reserve,
          "New assist actors bind their reserve palette before entering");
    for (unsigned tick = 0; tick < 150 && menu.practice_teams[0].assist->phase == Menu::PracticeAssist::Phase::entering; ++tick)
        menu.advance_practice_assists(95, 1600);
    check(menu.practice_teams[0].assist->fighter.cerebella->value(0xa9) == 1,
          "The assist's first authored frame observes its own palette");
    auto snapshot = menu.capture_practice_state();
    menu.practice_teams[0].assist->fighter.cerebella->state.palette.reset();
    menu.load_practice_state(snapshot);
    check(menu.practice_teams[0].assist->fighter.cerebella->state.palette == reserve,
          "Rollback snapshots retain immutable reserve palette context");
    menu.practice_teams[0].assist.reset();
    menu.cerebella_assets.animations.at(40).front().script.push_back(query(5, 0xa8));
    menu.tag_practice_fighter(0, 1, Menu::PracticeTag::Kind::knockout);
    check(menu.practice_players[0].cerebella->state.palette == reserve &&
          menu.practice_players[0].cerebella->value(0xa8) == 1,
          "Tag entry binds the incoming palette before the first authored record");
    check(menu.effect_parent_state(menu.practice_players[0]).palette == reserve,
          "Tagged fighter's child effects receive the incoming palette context");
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
        auto storage = std::make_unique<Menu>(); auto& menu = *storage;
        menu.game_data = argv[1]; menu.load_movement_frames(); menu.load_cerebella();
        verify(menu);
        std::cout << "Palette queries, intro/spawn/assist/tag contexts and snapshots passed\n";
        return 0;
    } catch (const std::exception& error) { std::cerr << error.what() << '\n'; return 1; }
}
