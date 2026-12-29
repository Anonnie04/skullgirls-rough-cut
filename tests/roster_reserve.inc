// Additional reserve probes use the same grounded assist and Gregor cancel
// setups as the Filia controls. No expected animation is passed to the game.
void reserve_restore(Menu& m) {
    const bool observing=std::exchange(entry_enabled,false);
    const auto saved = std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(m.capture_netplay_state()));
    const auto before = Menu::online_state_checksum(*saved);
    for (unsigned i = 0; i != 3; ++i) {
        m.practice_keys_held = {i ? 2u : 18u, i ? 5u : 129u};
        m.practice_tick();
    }
    m.load_netplay_state(*saved);
    entry_enabled=observing;
    if (Menu::online_state_checksum(m.capture_netplay_state()) != before)
        throw std::runtime_error("reserve restore checksum");
}

void reserve_setup(Menu& m, const std::string& name, const std::string& other, unsigned side,
                   float point_x, float defender_x, bool sequel) {
    if (side > 1 || name == "filia" || (other != "filia" && other != name))
        throw std::runtime_error("invalid reserve opponent or slot");
    if (name == "marie") load_combat_data(m, "bigband");
    load_combat_data(m, name);
    m.fighters[side] = {character(sequel ? "filia" : name), character(name)};
    m.fighters[1-side] = {character(other)};
    m.locked_colors[side] = {0, 0};
    m.locked_colors[1-side] = {0};
    m.practice_starts[side] = point_x;
    m.practice_starts[1-side] = defender_x;
    m.practice_keys_held = m.practice_keys_previous = {};
    m.practice_attack_edges = {};
    m.practice_stage_tick = 0;
    m.next_effect_id = 1;
    m.lesson_active = false;
    m.reset_practice();
    m.practice_players[side].set_meter(500.f);
    if(!sequel)prepare_ready_reserves(m,side);
}

int trace_reserve_actions(Menu& m, AssistProbe probe, bool restore) {
    const bool punch = probe == AssistProbe::punch;
    const bool contact = !punch && probe != AssistProbe::action, strike = probe == AssistProbe::strike;
    m.lessons.resize(1);
    m.lesson_cursor = 0;
    for (std::string id; std::cin >> id;) {
        entry_enabled=false;
        bool right;
        std::string name, opponent, label;
        unsigned side;
        float gap, behind;
        int defense = -1;
        if (!(std::cin >> name >> opponent >> side >> right >> std::quoted(label) >> gap >> behind) ||
            (contact && !(std::cin >> defense)) || (strike && (defense < 0 || defense > 65535)))
            throw std::runtime_error("Malformed reserve request " + id);
        try {
            const float start = right ? 1500.f : 2250.f;
            reserve_setup(m, name, opponent, side, start + (right ? -behind : behind),
                          start + (right ? gap : -gap), false);
            auto& point = m.practice_players[side];
            auto& team = m.practice_teams[side];
            m.lessons[0].assists[side] = {"", label};
            m.lesson_active = true;
            point.pressed_punches = 1;
            point.pressed_kicks = 2;
            m.sample_practice_team_actions();
            m.lesson_active = false;
            point.pressed_punches = point.pressed_kicks = 0;
            if (!team.assist || team.assist->actor.slot != 1)
                throw std::runtime_error("missing reserve");
            auto& travel = team.assist->actor.travel;
            travel = {start, 0, right, Menu::PracticeTeamTravel::Motion::assist_in};
            travel.landing_ticks = skullgirls::team_animation_ticks(skullgirls::assist_landing);
            const int selected = team.assist->command.move;
            entry_menu=&m;entry_case=id;entry_enabled=reserve_entry_mode;
            const auto& target = m.practice_players[1-side];
            Observation victim;
            std::ostringstream rows;
            rows << std::setprecision(std::numeric_limits<float>::max_digits10);
            for (int tick = 0; tick < (contact ? (strike ? 120 : 360) : 480); ++tick) {
                entry_tick=unsigned(tick);
                // Reacquire optional reserve objects after restoring a snapshot.
                if (restore && tick == 2) reserve_restore(m);
                const float previous_x = target.practice_x;
                const auto first_new = m.next_effect_id;
                if (punch) {
                    // Neutral points and a live reserve. The isolated action
                    // clock has no recipient for a projectile's hit callback.
                    m.practice_tick();
                } else if (contact) {
                    m.practice_keys_held[side] = tick >= 60 && tick < 78 ? (right ? 1u : 2u) : 0u;
                    m.practice_keys_held[1-side] = strike ? unsigned(defense) : tick == defense ? 144u : 0u;
                    m.practice_tick();
                } else {
                    // The isolated action probe has no live collision pair.
                    // Strike and throw trials above use the full scene tick.
                    m.advance_practice_assists(0, m.practice_width, {}, false);
                }
                if (!team.assist) throw std::runtime_error("premature reserve departure");
                auto& assist = *team.assist;
                if (assist.phase == Menu::PracticeAssist::Phase::leaving) break;
                auto& f = assist.fighter;
                const auto* actor = f.scripted();
                if (!actor) throw std::runtime_error("missing reserve actor");
                rows << id << ' ' << tick << ' ';
                if (!contact) {
                    const auto& metadata = m.practice_metadata(f);
                    const bool eligible = actor->hit && !actor->hit_resolved && f.sprite() &&
                        f.sprite() <= metadata.size() && !metadata[f.sprite()-1].box_groups[0].empty();
                    const auto first = punch ? 0 : m.practice_effects.size();
                    const auto& table = m.practice_move_table(f);
                    // The standalone fixture begins after roster setup.
                    // Emit the reserve's pending records through the regular
                    // spawner without synthesizing round-start actors here.
                    if (!punch) m.spawn_practice_visuals(m.fighter_visuals(f), table, side, assist.actor.slot,
                        f.practice_x, f.jump_height, !f.mirror(m.practice_facing_right(side)), f.attack_instance);
                    unsigned children = 0;
                    float child_x = 0;
                    const skullgirls::FoitEffectPlayback* fist = nullptr;
                    for (auto i = first; i < m.practice_effects.size(); ++i) {
                        const auto& child = m.practice_effects[i];
                        if (child.root != &table) continue;
                        if (punch) {
                            if (child.side != side || child.palette_slot != assist.actor.slot) continue;
                            if (child.table && child.table->entity_name == "SPECIAL_GIGAN" &&
                                child.move != 17 && child.move != 18) {
                                if (fist) throw std::runtime_error("ambiguous punch");
                                fist = &child;
                            }
                            if (child.entity_id < first_new || child.spawner_id) continue;
                            // The complete tick has already moved the child.
                            // Its attachment origin retains the spawn position.
                            if (!child.attachment_position) throw std::runtime_error("missing birth position");
                            if (!children) child_x = std::trunc((*child.attachment_position)[0]) + child.offset_x;
                        } else if (!children) child_x = child.x;
                        ++children;
                    }
                    // Record only requests made by this actor, then run the
                    // scene's ordinary child clock. A returning child can
                    // signal the end of its owner's waiting record.
                    if (!punch) m.advance_practice_effects(false, {}, first_new);
                    rows << selected << ' ' << f.sprite() << ' ' << f.practice_x << ' ' << f.jump_height
                         << ' ' << actor->value(0x9e) * (actor->facing_right ? 1.f : -1.f)
                         << ' ' << f.jump_velocity << ' ' << actor->facing_right << ' ' << bool(actor->hit)
                         << ' ' << (actor->hit ? actor->hit->damage : 0) << ' ' << eligible
                         << ' ' << children << ' ' << child_x;
                    if (punch) {
                        const auto& stats = m.hud_stats[side];
                        rows << ' ' << actor->move << ' ' << actor->value(0xad)
                             << ' ' << stats.total_hits << ' ' << stats.total_blocks
                             << ' ' << m.hud_stats[1-side].life << ' ' << target.sprite() << ' ' << target.hit_stop
                             << ' ' << (fist ? fist->move : 0) << ' ' << (fist ? fist->pose : 0)
                             << ' ' << (fist ? fist->x : 0) << ' ' << (fist ? fist->y : 0)
                             << ' ' << (fist ? fist->hit_stop : 0);
                    }
                    rows << '\n';
                    continue;
                }
                if (point.throw_phase != Menu::PracticeFighter::ThrowPhase::none || point.throw_playback)
                    throw std::runtime_error("reserve throw transferred to point");
                const auto& stats = m.hud_stats[side];
                rows << f.sprite() << ' ' << f.practice_x << ' ' << f.jump_height << ' ' << !f.mirror(right) << ' ';
                if (strike) {
                    victim.sample(target, m.practice_move_table(target), previous_x, false);
                    rows << stats.total_hits << ' ' << stats.total_blocks << ' ' << f.hit_stop << ' ';
                } else {
                    const bool held = f.throw_playback ? f.throw_playback->captured_target : actor->captured_target;
                    rows << held << ' ' << stats.total_hits << ' ';
                }
                rows << m.hud_stats[1-side].life << ' ' << target.practice_x << ' ' << target.jump_height << ' '
                     << target.sprite() << ' ' << !target.mirror(m.practice_facing_right(1-side)) << ' ';
                if (strike) rows << target.hit_stop << ' ';
                rows << (target.hurt_group >= 0 || target.blockstun ? target.recoil_x :
                         strike ? victim.vx : target.jump_horizontal) << ' ' << target.jump_velocity << '\n';
                if (strike && (stats.total_hits || stats.total_blocks)) break;
            }
            if (rows.tellp() == std::streampos(0)) throw std::runtime_error("no acting frames");
            std::cout << rows.str();
            entry_enabled=false;
        } catch (const std::exception& e) {
            entry_enabled=false;
            std::cout << id << " failed " << e.what() << '\n';
        }
    }
    return 0;
}

int trace_reserve_sequels(Menu& m, bool restore, bool prepared = false) {
    for (std::string id; std::cin >> id;) {
        entry_enabled=false;
        std::string name;
        bool right;
        unsigned side, length;
        std::uint64_t flags = 0;
        if (!(std::cin >> name >> side >> right) || (prepared && !(std::cin >> flags)) ||
            !(std::cin >> length) || !length || length > 60)
            throw std::runtime_error("Malformed reserve sequel " + id);
        std::vector<unsigned> inputs(length);
        for (auto& keys : inputs)
            if (!(std::cin >> keys) || keys > 1023) throw std::runtime_error("Malformed sequel command");
        try {
            reserve_setup(m, name, "filia", side, right ? 1200.f : 2550.f, right ? 2500.f : 1250.f, true);
            auto& point = m.practice_players[side];
            const auto step = [&](unsigned keys = 0) {
                m.practice_keys_held[side] = keys;
                m.practice_tick();
                if(entry_enabled)++entry_tick;
            };
            const unsigned back = right ? 1 : 2;
            step(); step(4); step(4 | back); step(back | 384);
            for (int t = 0; t < 160 && (!m.fighter_visuals(point).super_mode || m.practice_super_frozen()); ++t)
                step();
            if (m.fighter_visuals(point).super_mode != 1 || m.practice_super_frozen() || point.exact_meter() != 400)
                throw std::runtime_error("no Gregor cancel window");
            float origin = 0;
            // Inject only the declared offscreen precondition. The same
            // selector handles the neutral control and the prepared run.
            if (prepared) m.practice_teams[side].reserve_commands[1] = flags;
            if(prepared && flags) {
                // Seed the declared precondition on the real retained body.
                // The caller records whether its bit has an authored producer;
                // Painwheel17 is used only by the inactive-body diagnostic.
                auto& team=m.practice_teams[side];
                for(unsigned bit=0;bit<64;++bit)if(flags&(1ull<<bit)) {
                    if(team.regular_departures[1])team.regular_departures[1]->playback.state.bits[bit]=true;
                    if(team.effect_owners[1])team.effect_owners[1]->bits[bit]=true;
                }
            }
            entry_menu=&m;entry_case=id;entry_tick=0;sequel_entry_side=side;
            sequel_entry_table=&m.ai_character_table(roster[m.fighters[side][1]]);
            entry_enabled=sequel_entry_mode;
            for (unsigned tick = 0; tick < inputs.size(); ++tick) {
                origin = point.practice_x;
                step(inputs[tick]);
                if (point.sequel_entry && tick + 1 != length) throw std::runtime_error("early handoff");
            }
            if (m.practice_teams[side].active_slot != 1 || !point.sequel_entry)
                throw std::runtime_error("missed handoff");
            std::ostringstream row;
            row << std::setprecision(std::numeric_limits<float>::max_digits10)
                << id << ' ' << origin << ' ' << point.exact_meter() << ' ' << m.sequel_super(*point.sequel_entry);
            unsigned t = 0;
            while (point.sequel_entry && ++t <= 48) {
                if (restore && t == 9) reserve_restore(m);
                const auto& entry = *point.sequel_entry;
                if (t == 5) row << ' ' << entry.value(0xf) << ' ' << entry.value(0x10);
                if (t >= 6 && t <= 26)
                    row << ' ' << entry.x << ' ' << entry.y << ' ' << entry.value(0x9e) << ' ' << entry.value(0x9f);
                step();
            }
            if (t != 28 || !point.scripted()) throw std::runtime_error("missing reserve super");
            row << ' ' << point.scripted()->move;
            // A startup record can earn meter before the first debit.
            for (int i = 0; i < 100 && point.exact_meter() >= 400; ++i) step();
            std::cout << row.str() << ' ' << point.exact_meter() << '\n';
        } catch (const std::exception& e) {
            std::cout << id << " failed " << e.what() << '\n';
        }
        entry_enabled=false;
    }
    return 0;
}
