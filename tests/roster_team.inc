// Export static header names in file order. Action targets are selected
// independently by the x86 dispatcher and by the lesson configuration.
int trace_roster_assist_names(Menu& m) {
    for (std::string name; std::cin >> name;) {
        load_combat_data(m, name);
        const auto& table = m.ai_character_table(name);
        unsigned ordinal = 0;
        for (const auto& entry : table.assists)
            std::cout << name << ' ' << ordinal++ << ' ' << std::quoted(entry.name) << '\n';
    }
    return 0;
}

// Drive a regular assist call, advancing from the last landing tick. The
// selected name is the only attack information passed to the practice host.
int trace_roster_assists(Menu& m) {
    m.lessons.resize(1);
    m.lesson_cursor = 0;
    for (std::string id; std::cin >> id;) {
        std::string name, label;
        unsigned side;
        bool right;
        if (!(std::cin >> name >> side >> right >> std::quoted(label)) || side > 1 || name == "filia")
            throw std::runtime_error("Invalid roster assist " + id);
        if (name == "marie") load_combat_data(m, "bigband");
        load_combat_data(m, name);
        const int fighter = character(name);
        m.fighters[side] = {fighter, fighter};
        m.fighters[1 - side] = {fighter};
        m.locked_colors[side] = {0, 0};
        m.locked_colors[1 - side] = {0};
        const float x = right ? 1500.f : 2250.f;
        m.practice_starts[side] = x;
        m.practice_starts[1 - side] = x + (right ? 780.f : -780.f);
        m.practice_keys_held = m.practice_keys_previous = {};
        m.practice_attack_edges = {};
        m.practice_stage_tick = 0;
        m.next_effect_id = 1;
        m.lesson_active = false;
        m.reset_practice();
        auto& point = m.practice_players[side];
        auto& team = m.practice_teams[side];
        point.set_meter(500.f);
        prepare_ready_reserves(m,side);
        m.lessons[0].assists[side] = {"", label};
        m.lesson_active = true;
        point.pressed_punches = 1;
        point.pressed_kicks = 2;
        m.sample_practice_team_actions();
        m.lesson_active = false;
        if (!team.assist || team.assist->actor.slot != 1)
            throw std::runtime_error("Reserve selection failed for " + id);
        auto& assist = *team.assist;
        auto& travel = assist.actor.travel;
        travel = {x, 0, right, Menu::PracticeTeamTravel::Motion::assist_in};
        travel.landing_ticks = skullgirls::team_animation_ticks(skullgirls::assist_landing);
        const int selected = assist.command.move;
        m.advance_practice_assists(0, m.practice_width);
        if (!team.assist || !assist.fighter.scripted())
            throw std::runtime_error("No acting reserve for " + id);
        auto& reserve = assist.fighter;
        const auto& actor = *reserve.scripted();
        std::cout << id << ' ' << selected << ' ' << actor.move << ' ' << int(actor.record)-1
                  << ' ' << remaining_ticks(reserve, actor) << ' ' << reserve.sprite() << ' ' << reserve.practice_x
                  << ' ' << reserve.jump_height << ' ' << actor.value(0x9e) * (actor.facing_right ? 1.f : -1.f)
                  << ' ' << reserve.jump_velocity << ' ' << actor.facing_right << ' ' << bool(actor.hit)
                  << ' ' << (actor.hit ? actor.hit->damage : 0);
        // Collect the assist's actual spawn requests. Stop before child
        // animation, movement or collision on the next scene update.
        const auto first = m.practice_effects.size();
        const auto& root = m.practice_move_table(reserve);
        m.collect_practice_visuals(reserve, side, assist.actor.slot);
        for (auto i = first; i < m.practice_effects.size(); ++i) {
            const auto& child = m.practice_effects[i];
            if (child.root != &root) continue;
            const auto tag = [&](unsigned index) {
                const float value = child.value(index);
                std::uint32_t bits;
                std::memcpy(&bits, &value, sizeof(bits));
                return bits;
            };
            const auto index = std::find_if(root.children.begin(), root.children.end(),
                [&](const auto& table) { return &table == child.table; });
            if (index == root.children.end())
                throw std::runtime_error("Unknown spawned child for " + id);
            std::cout << ' ' << std::distance(root.children.begin(), index)
                      << ' ' << child.x << ' ' << child.y << ' ' << child.facing_right
                      << ' ' << child.value(0x39) << ' ' << child.value(0xa4)
                      << ' ' << tag(0xa8) << ' ' << tag(0xa9)
                      << ' ' << actor.state.bits[24].value_or(false);
        }
        std::cout << '\n';
    }
    return 0;
}
