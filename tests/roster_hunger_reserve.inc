// Metadata-only control for the manager after it has already entered
// play. The held state isolates its point/bench predicate from tag timing.
namespace hunger_reserve {
#include "combat_fixture.inc"

void trace(Menu& m) {
    load_combat_data(m, "filia");
    load_combat_data(m, "umbrella");
    const auto& table = m.umbrella_assets;
    const auto hit = std::find(table.names.begin(), table.names.end(), "s.Hit");
    if (hit == table.names.end()) throw std::runtime_error("Missing Umbrella s.Hit");
    const unsigned move = unsigned(hit - table.names.begin());
    for (unsigned s = 0; s < 2; ++s) {
        m.fighters[s] = {character("umbrella"), character("filia")};
        m.locked_colors[s] = {0, 0};
    }
    m.practice_width = 3750;
    m.practice_height = 2000;
    m.practice_floor = 64;
    m.local_versus = true;
    m.training_options.clear();
    std::cout.precision(std::numeric_limits<float>::max_digits10);
    std::string id;
    unsigned side, right, gauge, teeth, count, point, reaction;
    while (std::cin >> id) {
        if (!(std::cin >> side >> right >> gauge >> teeth >> count >> point >> reaction) ||
            side > 1 || right > 1 || gauge > 1000 || teeth > 3 || count != 5 || point > 1 || reaction > 1)
            throw std::runtime_error("Invalid reserve manager probe " + id);
        const float x = right ? 1500.f : 2250.f;
        m.practice_starts[side] = x;
        m.practice_starts[1 - side] = x + (right ? 780.f : -780.f);
        m.practice_keys_held = m.practice_keys_previous = m.practice_attack_edges = {};
        m.practice_stage_tick = 0;
        m.next_effect_id = 1;
        m.reset_practice();
        m.practice_presentation = {};
        m.practice_tick();
        auto& source = m.practice_players[side];
        auto& owner = *source.umbrella;
        if (owner.value(0x68) != 3) throw std::runtime_error("Unexpected starting Hunger tier");
        if (reaction) {
            auto& target = *m.practice_players[1 - side].umbrella;
            target.start(move);
            target.state.variables[0x27] = float(move);
            target.state.move_categories = table.categories.at(move);
        }
        owner.state.variables[0x6a] = float(gauge);
        owner.state.variables[0x64] = float(teeth);
        if (!point) {
            m.retain_effect_owner(side, 0, source);
            m.practice_teams[side].active_slot = 1;
        }
        for (unsigned t = 0; t < count; ++t) {
            if (t == 2) {
                const auto saved = m.capture_netplay_state();
                m.advance_practice_effects(false);
                m.advance_practice_effects(false);
                m.load_netplay_state(saved);
            }
            m.advance_practice_effects(false);
            const auto& current = *m.practice_players[side].umbrella;
            const auto* state = point ? &current.state : m.reserve_effect_owner(side, 0);
            if (!state || state->variables.at(0x1b) != float(point))
                throw std::runtime_error("Lost isolated Hunger owner");
            unsigned found = 0;
            for (const auto& e : m.practice_effects) {
                if (!e.alive || e.side != side || e.palette_slot != 0 || e.table != &table.children.at(0))
                    continue;
                ++found;
                std::cout << id << ' ' << t << ' ' << current.move << ' ' << current.facing_right;
                for (unsigned slot : {0x6a, 0x68, 0x64, 0x65})
                    std::cout << ' ' << state->variables.at(slot).value();
                std::cout << ' ' << e.move << ' ' << int(e.record) - 1 << ' ' << e.ticks
                          << ' ' << e.value(0x80) << ' ' << e.value(0x81) << '\n';
            }
            if (found != 1) throw std::runtime_error("Expected a single initialized Hunger manager");
        }
    }
}
}

