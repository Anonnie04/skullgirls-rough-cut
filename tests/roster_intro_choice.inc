// Exercise the actual Menu loading-button route through the first
// active entrance marker. This observer shares the intro test fixture.
namespace roster_intro {

void choice(const std::filesystem::path& data) {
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
        unsigned side, right, held, seed, count;
        int restore;
        if (!(std::cin >> side >> right >> held >> seed >> count >> restore) || side > 1 || right > 1 ||
            (held & ~0x3f0u) || !count || count > 80 || restore < -1 || restore >= int(count))
            throw std::runtime_error("Bad entrance command " + id);
        const float x = right ? 1500.f : 2250.f;
        m.practice_starts[side] = x;
        m.practice_starts[1 - side] = x + (right ? 780.f : -780.f);
        m.practice_keys_held = m.practice_keys_previous = m.practice_attack_edges = {};
        m.practice_stage_tick = 0;
        m.next_effect_id = 1;
        m.training_rng_state = seed;
        m.training_random.seed(seed);
        m.reset_practice();
        m.intro_loading_keys = {};
        m.intro_loading_keys[side] = held;
        m.practice_intro_cycle = 0;
        m.start_practice_intro();
        for (unsigned tick = 0; tick < count; ++tick) {
            if (int(tick) == restore) {
                const auto save = m.capture_netplay_state();
                for (unsigned i = 0; i < 6; ++i) m.practice_tick();
                m.load_netplay_state(save);
            }
            m.practice_tick();
            const auto& intro = m.practice_presentation.actors[side].intro;
            if (!intro) throw std::runtime_error("Early end of entrance " + id);
            const auto& b = *intro;
            std::cout << id << ' ' << tick << ' ' << b.move << ' ' << int(b.record) - 1 << ' ' << b.ticks
                      << ' ' << b.pose << ' ' << b.x << ' ' << b.y << ' ' << b.facing_right << ' ' << b.value(0xa4)
                      << ' ' << b.value(0xa8) << ' ' << b.value(0xa9) << ' ' << b.value(0x87) << '\n';
        }
        if (m.intro_loading_keys[side] || m.practice_keys_held[side] || m.practice_attack_edges[side])
            throw std::runtime_error("Entrance command leaked into play");
    }
}
}
