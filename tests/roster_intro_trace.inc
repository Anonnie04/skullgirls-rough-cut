// Included by intro_moves_test.cpp. Read the installed simulation tables
// without loading the textures used by the separate presentation checks.
namespace roster_intro {
#include "combat_fixture.inc"

void sample(const skullgirls::FoitEffectPlayback& actor) {
    std::cout << ' ' << actor.move << ' ' << int(actor.record) - 1 << ' ' << actor.ticks
              << ' ' << actor.pose << ' ' << actor.x << ' ' << actor.y << ' ' << actor.facing_right;
    for (unsigned slot : {0xa4u, 0xa5u, 0xa6u, 0x87u, 0x8bu, 0x9eu, 0x9fu})
        std::cout << ' ' << actor.value(slot);
}

void run(const std::filesystem::path& data) {
    std::string name;
    if (!(std::cin >> name) || name == "filia" || character(name) >= int(roster.size()))
        throw std::runtime_error("Expected a scripted fighter");
    auto storage = std::make_unique<Menu>();
    auto& m = *storage;
    m.game_data = data;
    load_combat_data(m, "filia");
    if (name == "marie") load_combat_data(m, "bigband");
    load_combat_data(m, name);
    m.fighters[0] = m.fighters[1] = {character(name)};
    m.locked_colors[0] = m.locked_colors[1] = {0};
    m.practice_width = 3750;
    m.practice_height = 2000;
    m.practice_floor = 64;
    m.local_versus = true;
    m.training_options.clear();
    std::cout.precision(std::numeric_limits<float>::max_digits10);
    std::string id;
    while (std::cin >> id) {
        unsigned side, right, cycle, count;
        int restore;
        if (!(std::cin >> side >> right >> cycle >> count >> restore) || side > 1 || right > 1 ||
            cycle > 63 || !count || count > 2000 || restore < -1 || restore >= int(count))
            throw std::runtime_error("Bad intro trial " + id);
        const float x = right ? 1500.f : 2250.f;
        m.practice_starts[side] = x;
        m.practice_starts[1-side] = x + (right ? 780.f : -780.f);
        m.practice_keys_held = m.practice_keys_previous = m.practice_attack_edges = {};
        m.practice_stage_tick = 0;
        m.next_effect_id = 1;
        m.training_rng_state = 1;
        m.training_random.seed(1);
        m.reset_practice();
        m.practice_intro_cycle = cycle;
        m.start_practice_intro();
        const auto& table = m.practice_move_table(m.practice_players[side]);
        const auto& actor = m.practice_presentation.actors[side];
        if (!actor.intro || actor.facing_right != bool(right))
            throw std::runtime_error("Missing or misoriented intro " + id);
        const unsigned variant = actor.variant;
        for (unsigned tick = 0; tick < count; ++tick) {
            if (int(tick) == restore) {
                const auto state = m.capture_netplay_state();
                for (unsigned n = 0; n < 6; ++n) m.practice_tick();
                m.load_netplay_state(state);
            }
            m.practice_tick();
            std::cout << id << ' ' << tick << ' ' << variant;
            if (!actor.intro) {
                std::cout << " end\n";
                break;
            }
            sample(*actor.intro);
            for (const auto& effect : m.practice_effects) {
                if (effect.side != side || !effect.alive || effect.root != &table) continue;
                for (unsigned i = 0; i < table.children.size(); ++i) {
                    if (effect.table != &table.children[i]) continue;
                    std::cout << ' ' << i << ' ' << effect.entity_id << ' ' << effect.spawner_id;
                    sample(effect);
                    break;
                }
            }
            std::cout << '\n';
        }
    }
}
}

