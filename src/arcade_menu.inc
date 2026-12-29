// Included inside Menu. The installed STM/INI files remain the route authority.
void begin_arcade(skullgirls::ArcadeRun::Mode mode) {
    skullgirls::SpriteArchive core(game_data/"core.gfs");
    arcade.emplace().load([&](const auto& path){return core.read(path);},mode,
        std::uint32_t(Clock::now().time_since_epoch().count()));
    local_versus=network_mode=false;versus_match={};
    dummy_recording.reset();dummy_playing.reset();dummy_armed=false;
    start_character_select();
}
std::vector<skullgirls::ArcadeEncounter> challenge_list;
std::size_t challenge_cursor=0;
std::set<std::string> cleared_challenges;
bool challenge_save_failed=false;
bool challenge_match()const{return arcade&&arcade->mode==skullgirls::ArcadeRun::Mode::challenge;}
bool catalog_challenge() const {
    return challenge_match()&&arcade->current().goal!=skullgirls::ArcadeEncounter::Goal::health;
}
std::filesystem::path challenge_file() const {
    return audio_preferences_file.parent_path()/"rough-cut-challenges.txt";
}
void save_challenge_win() {
    const auto& key=arcade->current().challenge;
    if(cleared_challenges.count(key))return;
    challenge_save_failed=!skullgirls::save_progress(challenge_file(),key);
    if(!challenge_save_failed)cleared_challenges.insert(key);
}
void add_encounter_member(unsigned side,const std::string& name,unsigned number) {
    const auto found=std::find(roster.begin(),roster.end(),skullgirls::story_fold(name));
    if(found==roster.end())throw std::runtime_error("Missing encounter fighter: "+name);
    const int id=int(found-roster.begin());
    const auto& options=palettes[id];
    const auto palette=std::find_if(options.begin(),options.end(),[&](const auto& p){return p.number==number;});
    if(palette==options.end())throw std::runtime_error("Missing encounter color "+std::to_string(number)+" for "+name);
    fighters[side].push_back(id);
    locked_colors[side].push_back(std::size_t(palette-options.begin()));
}
void set_challenge_team(unsigned side,const skullgirls::ChallengeSide& rules) {
    fighters[side].clear();locked_colors[side].clear();
    for(std::size_t slot=0;slot<rules.team.size();++slot)
        add_encounter_member(side,rules.team[slot],slot<rules.colors.size()?rules.colors[slot]:1);
    team_size[side]=int(fighters[side].size());
}
void begin_challenge(skullgirls::ArcadeEncounter encounter) {
    challenge_save_failed=false;
    local_versus=network_mode=false;versus_match={};
    dummy_recording.reset();dummy_playing.reset();dummy_armed=false;
    arcade.emplace();arcade->mode=skullgirls::ArcadeRun::Mode::challenge;
    arcade->active=true;arcade->route.push_back(encounter);
    start_character_select();
    if(encounter.sides[0].team.empty())return;
    set_challenge_team(0,encounter.sides[0]);
    arcade_prepare_encounter();start_practice();
}
void open_challenges() {
    skullgirls::SpriteArchive ui(game_data/"ui.gfs");
    challenge_list=skullgirls::ArcadeRun::challenges(ui.read("ui/config/MainMenu/challenges.ini"));
    if(challenge_list.empty()){unavailable=true;return;}
    challenge_save_failed=!skullgirls::load_progress(challenge_file(),cleared_challenges);
    challenge_cursor=0;training=TrainingView::challenges;
}
std::wstring challenge_rules(const skullgirls::ArcadeEncounter& e) const {
    const auto& p=e.sides[0];
    auto text=lesson_text(e.goal==skullgirls::ArcadeEncounter::Goal::survive?"TIME":"KO");
    const auto tags=[&](const skullgirls::MoveCategories& filter,const std::string& prefix) {
        for(const auto* tag:{"Jump","Normal","Special","Super","Throw","AssistCalled","AlphaCounter"})
            if(filter.contains(tag))text+=L"   "+lesson_text(prefix+tag);
    };
    if(!p.locked.tags.empty()) {
        text+=L"      /      "+lesson_text("Locked");
        tags(p.locked,"Locked_");
    }
    if(!p.damage.tags.empty()||p.minimum_hits) {
        text+=L"      /      "+lesson_text("AllowedDmg");
        tags(p.damage,"AllowedDmg_");
        if(p.minimum_hits)text+=L"   "+lesson_text("AllowedDmg_ComboOver"+std::to_string(p.minimum_hits));
    }
    return text;
}
void paint_challenges(Gdiplus::Graphics& dc)const {
    dc.DrawImage(background.get(),0,0,1280,720);
    Gdiplus::SolidBrush panel(Gdiplus::Color(235,16,14,24)),highlight(Gdiplus::Color(235,105,49,44));
    dc.FillRectangle(&panel,200.f,65.f,880.f,590.f);
    const auto heading=lesson_text("Chal_Header")+L"    "+std::to_wstring(challenge_cursor+1)+L" / "+std::to_wstring(challenge_list.size());
    draw_text(dc,heading.c_str(),{220,94,840,56},36,Gdiplus::StringAlignmentCenter);
    constexpr std::size_t visible=5;
    const auto first=challenge_cursor/visible*visible;
    for(std::size_t i=first;i<std::min(first+visible,challenge_list.size());++i){
        const auto& e=challenge_list[i];const float y=156+float(i-first)*70;
        if(i==challenge_cursor)dc.FillRectangle(&highlight,228.f,y,824.f,66.f);
        const auto name=std::to_wstring(i+1)+L".  "+lesson_text(e.challenge);
        draw_text(dc,name.c_str(),{250,y+3,750,32},23,Gdiplus::StringAlignmentNear);
        if(cleared_challenges.count(e.challenge))
            draw_text(dc,L"★",{984,y+3,48,32},24,Gdiplus::StringAlignmentCenter);
        auto detail=e.sides[0].team.empty()?std::string("Choose team"):std::string();
        for(const auto& member:e.sides[0].team)detail+="  "+member;
        detail+="   vs";
        for(const auto& member:e.sides[1].team)detail+="  "+member;
        detail+="   /   "+std::to_string(e.seconds)+"s";
        draw_text(dc,story_wide(detail).c_str(),{250,y+33,780,30},18,Gdiplus::StringAlignmentNear);
    }
    const auto& selected=challenge_list.at(challenge_cursor);
    draw_text(dc,challenge_rules(selected).c_str(),{235,519,810,58},19,Gdiplus::StringAlignmentCenter);
    if(challenge_save_failed)draw_text(dc,L"Progress unavailable. Check your save folder.",{220,577,840,30},18,Gdiplus::StringAlignmentCenter);
    draw_text(dc,L"Up / Down   Choose      Enter   Start      Esc   Back",{220,607,840,40},21,Gdiplus::StringAlignmentCenter);
}
void leave_arcade() {
    persist_progression();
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
    } else if(challenge_match()) {
        set_challenge_team(1,encounter.sides[1]);
    } else {
        add_encounter_member(1,encounter.fighter,story_cpu_difficulty()==5&&encounter.fighter=="BossMarie"?2:encounter.palette);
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
unsigned encounter_starting_life(unsigned side,unsigned slot) const {
    const auto& table=ai_character_table(roster[fighters[side].at(slot)]);
    const auto ratio=story_fight()?story->encounter.teams[side].at(slot).health:
        side?arcade->current().health:arcade->current().player_health;
    return std::max(1u,unsigned(std::lround(table.initial_variables[0x40]*ratio)));
}
unsigned match_maximum_life(unsigned side,unsigned slot) const {
    if(story_fight()||challenge_match()) {
        // FUN_0058a190 raises the maximum for enhanced fighters but a
        // half-life reserve still has a full-size bar and can heal.
        const auto& table=ai_character_table(roster[fighters[side].at(slot)]);
        return std::max(unsigned(table.initial_variables[0x40]),encounter_starting_life(side,slot));
    }
    const unsigned base=practice_slot_is_bossmarie(side,slot)?25000:training_life();
    if(!arcade)return base;
    return unsigned(std::lround(float(base)*(side==1?arcade->current().health:arcade->current().player_health)));
}
void apply_encounter_resources() {
    if(!arcade&&!story_fight())return;
    for(unsigned side=0;side<2;++side) {
        for(unsigned slot=0;slot<fighters[side].size();++slot) {
            auto& health=practice_teams[side].health[slot];
            if(story_fight()||challenge_match())health.reset_life(encounter_starting_life(side,slot));
            else {
                const auto maximum=match_maximum_life(side,slot);
                const float fraction=side==0&&arcade->mode==skullgirls::ArcadeRun::Mode::endless?arcade->health[slot]:1.0f;
                health.reset_life(std::max(1u,unsigned(float(maximum)*fraction)));
            }
        }
        static_cast<PracticeLife&>(hud_stats[side])=practice_teams[side].health[0];
        practice_players[side].set_meter(story_fight()?story->encounter.meter[side]:
            float(side?arcade->current().meter:arcade->current().player_meter)*100);
    }
}
// FUN_005a9fe0 updates the active meter, drains the point and heals
// eligible living members, including reserves. Keep the fractional carry
// with the life slot so tagging cannot move it to another fighter.
void advance_challenge_resources() {
    using Rule=skullgirls::ResourceRule;
    const auto& encounter=arcade->current();
    for(unsigned side=0;side<2;++side) {
        auto& player=practice_players[side];
        const auto& rules=encounter.sides[side];
        const auto& state=native_fighter_state(player);
        if(state.variables[0x48].value_or(0)!=0||(!side&&state.variables[0x47].value_or(0)!=0))continue;
        const float meter=player.exact_meter();
        if(rules.meter==Rule::hold)player.set_meter(float(side?encounter.meter:encounter.player_meter)*100);
        else if(rules.meter==Rule::regen)player.set_meter(meter+0.1f);
        else if(rules.meter==Rule::drain)player.set_meter(meter-0.25f);
        if(rules.health==Rule::normal)continue;
        auto& team=practice_teams[side];
        for(unsigned slot=0;slot<fighters[side].size();++slot) {
            const bool point=slot==team.active_slot;
            auto& health=point?static_cast<PracticeLife&>(hud_stats[side]):team.health[slot];
            if(!health.life)continue;
            const auto* actor=point?&player:team.assist&&team.assist->actor.slot==slot?&team.assist->fighter:nullptr;
            float value=float(health.life)+health.challenge_fraction;
            if(rules.health==Rule::regen) {
                if(actor&&(actor->hurt_hold||actor->hit_stop||actor->throw_phase==PracticeFighter::ThrowPhase::grabbed))continue;
                value=std::min(float(match_maximum_life(side,slot)),value+3.2f);
            } else if(point&&rules.health==Rule::drain) {
                value=std::max(player.bossmarie?1.f:0.f,value-3.2f);
            } else continue;
            health.life=unsigned(std::ceil(value));
            health.challenge_fraction=value-float(health.life);
            health.recoverable_life=value;
        }
    }
}

bool challenge_damage_allowed(std::size_t side,const skullgirls::FoitScriptState* source,
                              bool count_hit,int move) const {
    const auto& rules=arcade->current().sides[side];
    const auto& stats=hud_stats[side];
    const unsigned hit=(stats.combo?stats.hits:0u)+unsigned(count_hit);
    const auto& player=practice_players[side];
    const auto& state=source?*source:player.blockbuster_playback?player.blockbuster_playback->state:
        player.scripted()?player.scripted()->state:player.script_state;
    const bool super=state.variables[0x48].value_or(0)!=0||bool(player.blockbuster_playback);
    if((source||player.blockbuster_playback)&&state.move_categories)
        return rules.allows_damage(hit,*state.move_categories,super);
    const auto& table=practice_move_table(player);
    const int active=player.scripted()?int(player.scripted()->move):player.visual.source;
    if(move==skullgirls::ringlet_spike&&!player.scripted())return rules.allows_damage(hit,{skullgirls::category_hash("Special")});
    if(active>=0&&std::size_t(active)<table.categories.size())
        return rules.allows_damage(hit,table.categories[active],super);
    return rules.allows_damage(hit,{},super);
}
bool arcade_input(WPARAM key,bool repeated) {
    if(repeated)return false;
    if(practice_presentation.phase==PracticePresentation::Phase::results) {
        if(practice_presentation.tick<30)return false;
        if(key==VK_ESCAPE){leave_arcade();return true;}
        if(key=='S'&&catalog_challenge()) {
            leave_arcade();training=TrainingView::challenges;
            return true;
        }
        if(key!=VK_RETURN&&key!='R')return false;
        if(!versus_match.match_over) {
            reset_practice();start_practice_intro();return true;
        }
        if(challenge_match()){
            versus_match={};reset_practice();start_practice_intro();return true;
        }
        if(versus_match.wins[0]>versus_match.wins[1]) {
            record_single_player_win();
            std::array<float,3> life{},maximum{{15500,15500,15500}};
            for(unsigned slot=0;slot<fighters[0].size();++slot) {
                life[slot]=float(slot==practice_teams[0].active_slot?hud_stats[0].life:practice_teams[0].health[slot].life);
                maximum[slot]=float(match_maximum_life(0,slot));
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
        versus_match={};reset_practice();start_practice_intro();return true;
    }
    if(practice_paused&&!pause_page) {
        const bool accept=key==VK_RETURN||key=='A'||key=='Z';
        if(accept&&pause_cursor==2){
            if(challenge_match())begin_challenge(arcade->current());else begin_arcade(arcade->mode);
            return true;
        }
        if(accept&&pause_cursor==3){leave_arcade();return true;}
    }
    return versus_input(key,false);
}
