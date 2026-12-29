// Observe complete incoming regular-tag clocks using real point/reserve bodies.
// No move, timer, resource, position or flag is patched after reset.
int trace_regular_followups(Menu& m, bool restore) {
    m.practice_width=3750; m.practice_height=2000; m.practice_floor=64;
    m.local_versus=true;
    for (std::string id; std::cin>>id;) {
        std::string first,second; unsigned side,count; bool right; float gap;
        if (!(std::cin>>first>>second>>side>>right>>gap>>count) || side>1 || !count || count>2000)
            throw std::runtime_error("Invalid regular follow-up request");
        load_combat_data(m,"filia"); load_combat_data(m,first); load_combat_data(m,second);
        m.fighters[side]={character(first),character(second)};
        m.fighters[1-side]={character("filia")};
        m.locked_colors[side]={0,0}; m.locked_colors[1-side]={0}; m.training_options.clear();
        m.practice_starts[side]=right?1200.f:2550.f;
        m.practice_starts[1-side]=m.practice_starts[side]+(right?gap:-gap);
        m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};
        m.practice_stage_tick=0; m.next_effect_id=1;
        entry_enabled=false; m.reset_practice(); m.practice_presentation={};
        m.practice_players[side].set_meter(300.f);
        entry_menu=&m;entry_case=id;team_entry_mode=true;
        for (unsigned tick=0;tick<count;++tick) {
            unsigned key,enemy;
            if (!(std::cin>>key>>enemy) || key>1023 || enemy>1023)
                throw std::runtime_error("Invalid regular follow-up input");
            entry_enabled=false;
            if (restore && (tick==31 || tick==50 || tick==80 || tick==count/2)) reserve_restore(m);
            entry_tick=tick;entry_enabled=true;
            m.practice_keys_held[side]=key;m.practice_keys_held[1-side]=enemy;m.practice_tick();
            entry_enabled=false;
            const auto& team=m.practice_teams[side];const auto& point=m.practice_players[side];
            if(team.active_slot!=1)continue;
            const auto* p=point.sequel_entry?&*point.sequel_entry:nullptr;
            const auto* actor=point.scripted();
            if(!p && !actor)throw std::runtime_error("Incoming actor has no authored clock");
            const auto& state=p?p->state:actor->state;
            const auto value=[&](unsigned slot){return state.variables[slot].value_or(0.f);};
            std::cout<<id<<' '<<tick<<' '<<team.active_slot<<' '<<(p?p->move:actor->move)
                <<' '<<point.sprite()<<' '<<int(p?p->record:actor->record)-1
                <<' '<<(p?p->ticks+1:remaining_ticks(point,*actor)+1)
                <<' '<<value(0x1b)<<' '<<value(0x1a)<<' '<<point.exact_meter()
                <<' '<<point.practice_x<<' '<<point.jump_height<<' '<<value(0x9e)<<' '<<value(0x9f)
                <<' '<<(p?p->facing_right:actor->facing_right)<<'\n';
        }
        std::cout<<"CHECKSUM "<<id<<' '<<Menu::online_state_checksum(m.capture_netplay_state())<<'\n';
    }
    team_entry_mode=false;entry_enabled=false;
    return 0;
}
