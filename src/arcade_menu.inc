// Included inside Menu. The installed STM/INI files remain the route authority.
void begin_arcade(skullgirls::ArcadeRun::Mode mode) {
    skullgirls::SpriteArchive core(game_data/"core.gfs");
    arcade.emplace().load([&](const auto& path){return core.read(path);},mode,
        std::uint32_t(Clock::now().time_since_epoch().count()));
    local_versus=network_mode=false;versus_match={};
    dummy_recording.reset();dummy_playing.reset();dummy_armed=false;
    start_character_select();
}
void leave_arcade() {
    arcade.reset();versus_match={};
    leave_local_versus(false);
}
void arcade_prepare_encounter() {
    story_release_combat_assets();
    const auto& encounter=arcade->current();
    fighters[1].clear();locked_colors[1].clear();
    if(encounter.random_team) {
        const auto count=arcade->random.weighted_team();
        for(unsigned i=0;i<count;++i) {
            int id;
            do {
                const auto& c=skullgirls::story_characters[arcade->random.index(unsigned(skullgirls::story_characters.size()))];
                id=int(std::find(roster.begin(),roster.end(),std::string_view(c.id))-roster.begin());
            }while(std::find(fighters[1].begin(),fighters[1].end(),id)!=fighters[1].end());
            fighters[1].push_back(id);
            locked_colors[1].push_back(arcade->random.index(unsigned(palettes[id].size())));
        }
    } else {
        const auto name=skullgirls::story_fold(encounter.fighter);
        const auto found=std::find(roster.begin(),roster.end(),name);
        if(found==roster.end())throw std::runtime_error("Unsupported Arcade fighter: "+encounter.fighter);
        const int id=int(found-roster.begin());fighters[1].push_back(id);
        const auto& colors=palettes[id];
        auto color=std::find_if(colors.begin(),colors.end(),[&](const auto& p){return p.number==(story_cpu_difficulty()==5&&encounter.fighter=="BossMarie"?2:encounter.palette);});
        locked_colors[1].push_back(color==colors.end()?0:std::size_t(color-colors.begin()));
    }
    team_size[1]=int(fighters[1].size());player=0;
    stage_selection.reset();
    if(encounter.world=="Random")stage_selection.resolved=random_stages.at(arcade->random.index(unsigned(random_stages.size())));
    else {
        const auto world=skullgirls::story_fold(encounter.world);
        const auto stage=std::find_if(stages.begin(),stages.end(),[&](const auto& s){return skullgirls::story_fold(s.id)==world;});
        if(stage==stages.end())throw std::runtime_error("Missing Arcade world: "+encounter.world);
        stage_selection.resolved=std::size_t(stage-stages.begin());
    }
    versus_match={};training=TrainingView::stage_confirmed;
}
unsigned arcade_maximum_life(unsigned side,unsigned slot) const {
    const unsigned base=practice_slot_is_bossmarie(side,slot)?25000:training_life();
    return unsigned(float(base)*(arcade&&side==1?arcade->current().health:1.0f));
}
void arcade_apply_health() {
    if(!arcade)return;
    for(unsigned side=0;side<2;++side) {
        for(unsigned slot=0;slot<fighters[side].size();++slot) {
            const auto maximum=arcade_maximum_life(side,slot);
            const float fraction=side==0&&arcade->mode==skullgirls::ArcadeRun::Mode::endless?arcade->health[slot]:1.0f;
            practice_teams[side].health[slot].reset_life(std::max(1u,unsigned(float(maximum)*fraction)));
        }
        static_cast<PracticeLife&>(hud_stats[side])=practice_teams[side].health[0];
        practice_players[side].set_meter(float(side?arcade->current().meter:1)*100);
    }
}
bool arcade_input(WPARAM key,bool repeated) {
    if(repeated)return false;
    if(practice_presentation.phase==PracticePresentation::Phase::results) {
        if(practice_presentation.tick<30)return false;
        if(key==VK_ESCAPE){leave_arcade();return true;}
        if(key!=VK_RETURN&&key!='R')return false;
        if(!versus_match.match_over) {
            reset_practice();start_practice_intro();return true;
        }
        if(versus_match.wins[0]>versus_match.wins[1]) {
            std::array<float,3> life{},maximum{{15500,15500,15500}};
            for(unsigned slot=0;slot<fighters[0].size();++slot) {
                life[slot]=float(slot==practice_teams[0].active_slot?hud_stats[0].life:practice_teams[0].health[slot].life);
                maximum[slot]=float(arcade_maximum_life(0,slot));
            }
            arcade->won(life,maximum,versus_match.remaining_ticks,VersusMatch::ticks_per_unit);
            if(arcade->complete) {
                const auto character=std::string(roster[fighters[0][0]]);
                arcade.reset();begin_story(character,true);return true;
            }
            arcade_prepare_encounter();start_practice();return true;
        }
        if(arcade->mode==skullgirls::ArcadeRun::Mode::endless) {
            // A defeated Survival run starts again; Arcade retries this encounter.
            arcade->encounter=0;arcade->wins=arcade->loops=0;arcade->health={{1,1,1}};
            arcade_prepare_encounter();start_practice();return true;
        }
        versus_match={};reset_practice();arcade_apply_health();start_practice_intro();return true;
    }
    if(practice_paused&&pause_page!=PauseOption::commands) {
        const bool accept=key==VK_RETURN||key=='A'||key=='Z';
        if(accept&&pause_cursor==2){begin_arcade(arcade->mode);return true;}
        if(accept&&pause_cursor==3){leave_arcade();return true;}
    }
    return versus_input(key,false);
}
