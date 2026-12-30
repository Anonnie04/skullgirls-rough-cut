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
skullgirls::ProgressQueue challenge_progress;
bool challenge_save_failed=false;
bool challenge_match()const{return arcade&&arcade->mode==skullgirls::ArcadeRun::Mode::challenge;}
bool catalog_challenge() const {
    return challenge_match()&&arcade->current().goal!=skullgirls::ArcadeEncounter::Goal::health;
}
std::filesystem::path challenge_file() const {
    return audio_preferences_file.parent_path()/"rough-cut-challenges.txt";
}
void sync_challenge_progress(bool reload=false) {
    challenge_save_failed=!challenge_progress.sync(challenge_file(),cleared_challenges,reload||challenge_save_failed);
}
void save_challenge_win() {
    const auto& key=arcade->current().challenge;
    if(!cleared_challenges.count(key))challenge_progress.pending.insert(key);
    sync_challenge_progress();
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
    sync_challenge_progress();
    local_versus=network_mode=false;versus_match={};
    dummy_recording.reset();dummy_playing.reset();dummy_armed=false;
    arcade.emplace();arcade->mode=skullgirls::ArcadeRun::Mode::challenge;
    arcade->active=true;arcade->route.push_back(encounter);
    if(encounter.sides[0].team.empty()){start_character_select();return;}
    // A fixed team goes straight to the stage. Loading its assets can
    // otherwise make a few seconds of the character-select track audible.
    reset_team_selection();
    set_challenge_team(0,encounter.sides[0]);
    arcade_prepare_encounter();start_practice();
}
#include "challenge_menu.inc"
void leave_arcade() {
    if(training==TrainingView::practice)menu_handoff=true;
    if(catalog_challenge())sync_challenge_progress();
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
                              bool count_hit,int move,const skullgirls::FoitEffectPlayback* projectile=nullptr) const {
    const auto& rules=arcade->current().sides[side];
    const auto& stats=hud_stats[side];
    const unsigned hit=(stats.combo?stats.hits:0u)+unsigned(count_hit);
    const auto& player=practice_players[side];
    const auto& state=source?*source:player.blockbuster_playback?player.blockbuster_playback->state:
        player.scripted()?player.scripted()->state:player.script_state;
    const bool super=state.variables[0x48].value_or(0)!=0||bool(player.blockbuster_playback);
    // 005a9900 tests a projectile's original move categories as well
    // as the child's own tags. Both paths still require the combo minimum.
    if(projectile && projectile->value(0x90)!=0.f && projectile->challenge_origin &&
       projectile->root && *projectile->challenge_origin<projectile->root->categories.size() &&
       rules.allows_damage(hit,projectile->root->categories[*projectile->challenge_origin]))return true;
    if((source||player.blockbuster_playback)&&state.move_categories)
        return rules.allows_damage(hit,*state.move_categories,super);
    const auto& table=practice_move_table(player);
    const int active=player.scripted()?int(player.scripted()->move):player.visual.source;
    if(move==skullgirls::ringlet_spike&&!player.scripted())return rules.allows_damage(hit,{skullgirls::category_hash("Special")});
    if(active>=0&&std::size_t(active)<table.categories.size())
        return rules.allows_damage(hit,table.categories[active],super);
    return rules.allows_damage(hit,{},super);
}
// 00596540 opens StoryLossRestart on a lost Arcade match. 0067B6D0
// selects EndMatchOptions and 0066FBB0 opens EndStory for Give Up.
struct ArcadePanel {
    skullgirls::ControlsScene layout;
    std::map<unsigned,std::unique_ptr<Texture>> textures;
    std::map<std::pair<unsigned,unsigned>,std::unique_ptr<Texture>> fonts;
    ArcadePanel(const skullgirls::SpriteBytes& bytes,const char* name):layout(bytes,name){}
};
struct ArcadeContinue {
    ArcadePanel service,options,dialog;
    std::vector<skullgirls::OriginalSetting> actions;
    skullgirls::OriginalSetting confirm;
    explicit ArcadeContinue(const skullgirls::SpriteBytes& bytes)
        :service(bytes,"Continue Service"),options(bytes,"EndMatchOptions"),dialog(bytes,"DialogBox"){}
};
std::unique_ptr<ArcadeContinue> arcade_continue;
struct ArcadeConfirmation {
    unsigned opened;
    bool yes=false;
    std::optional<unsigned> switched;
};
std::optional<ArcadeConfirmation> arcade_confirmation;
bool arcade_loss() const {
    return arcade && arcade->mode==skullgirls::ArcadeRun::Mode::arcade &&
        practice_presentation.phase==PracticePresentation::Phase::results &&
        versus_match.match_over && versus_match.wins[0]<versus_match.wins[1];
}
void load_arcade_continue(skullgirls::SpriteArchive& ui) {
    if(arcade_continue)return;
    skullgirls::SpriteArchive win(game_data/"ui-win.gfs");
    auto menu=std::make_unique<ArcadeContinue>(win.read("ui/Win/InGame.gbs"));
    const auto rows=[&](const char* name) {
        const auto bytes=ui.read(std::string("ui/config/Options/")+name);
        return skullgirls::read_original_settings(std::string(bytes.begin(),bytes.end()));
    };
    menu->actions=rows("endgamestory.ini");
    const auto confirmation=rows("endstory.ini");
    if(menu->actions.size()!=2 || menu->actions[0].keyword!="ACT_AGAIN" ||
       menu->actions[1].keyword!="ACT_TOMAIN_CONFIRM" || confirmation.size()!=1 ||
       confirmation[0].keyword!="OPT_STR_ENDSTORY_NO_SAVE" ||
       confirmation[0].choices!=std::vector<std::string>{"Yes","No"})
        throw std::runtime_error("Invalid Arcade results configuration");
    menu->confirm=confirmation.front();
    for(auto* panel:{&menu->service,&menu->options,&menu->dialog})
        load_authored_ui_assets(panel->layout.scene,win,panel->textures,panel->fonts);
    arcade_continue=std::move(menu);
}
void restart_arcade_round(bool new_match) {
    if(new_match)versus_match={};
    reset_practice();start_practice_intro();
    menu_handoff=true;
}
bool arcade_continue_input(WPARAM key) {
    const bool accept=key==VK_RETURN||key=='A'||key=='Z';
    const bool cancel=key==VK_ESCAPE||key=='S'||key=='X';
    // Give Up opens on No. Let the player see the prompt before
    // another device can change its selection and confirm it.
    if(accept||cancel)menu_handoff=true;
    if(arcade_confirmation) {
        if(cancel)arcade_confirmation.reset();
        else if(key==VK_LEFT||key==VK_RIGHT) {
            arcade_confirmation->yes=!arcade_confirmation->yes;
            arcade_confirmation->switched=practice_presentation.tick;
        }
        else if(accept) {
            const bool leave=arcade_confirmation->yes;
            arcade_confirmation.reset();
            if(leave)leave_arcade();
        }
        return true;
    }
    if(key==VK_DOWN||key==VK_UP)result_cursor=1-result_cursor;
    else if(cancel||(accept&&result_cursor==1)) {
        result_cursor=1;
        arcade_confirmation=ArcadeConfirmation{practice_presentation.tick};
    } else if(accept||key=='R') {
        // Reuse the selected encounter. Rolling another stage or team here
        // would also advance the run's random stream.
        restart_arcade_round(true);
    }
    return true;
}
void paint_arcade_continue(Gdiplus::Graphics& dc) const {
    if(!arcade_loss()||practice_presentation.tick<30||!arcade_continue)return;
    using Scene=skullgirls::OriginalCreditsScene;
    const auto& menu=*arcade_continue;
    const auto paint=[&](const ArcadePanel& panel,const auto& node) {
        paint_authored_controls_node(dc,node,panel.layout.scene,panel.textures,panel.fonts);
    };
    const unsigned tick=practice_presentation.tick-30;
    const auto& service=menu.service.layout;
    const auto frame=std::min(tick,service.scene.animations.at("OnActivate").frames-1);
    for(auto node:service.scene.nodes) {
        service.animate(node,"OnActivate",float(frame));paint(menu.service,node);
    }
    const auto& options=menu.options.layout;
    auto pane=options.pane(0,tick,false);
    Scene::label(pane,"Player1Label",ui_localization.text("Player 1","Player 1"));
    paint(menu.options,pane);
    std::array<float,2> position{};
    for(unsigned i=0;i<menu.actions.size();++i) {
        if(!Scene::position(pane,"P1Slot"+std::to_string(i+1),0,0,position))continue;
        auto item=options.row(true,i==result_cursor,
            ui_localization.text(menu.actions[i].text,i?"Give Up":"Try Again"),"");
        item.transform.x=position[0];item.transform.y=position[1];paint(menu.options,item);
    }
    if(!arcade_confirmation)return;
    const auto& dialog=menu.dialog.layout;
    const auto elapsed=std::min(practice_presentation.tick-arcade_confirmation->opened,
                                dialog.scene.animations.at("P1MenuIntro").frames-1);
    auto fade=*dialog.scene.find("BGFade");
    dialog.animate(fade,"P1MenuIntro",float(elapsed));paint(menu.dialog,fade);
    auto warning=dialog.pane(0,elapsed,false);
    Scene::label(warning,"Header_Text",ui_localization.text("Player 1","Player 1"));
    Scene::label(warning,"P1TitleTxt",ui_localization.text("Warningtitle","Warning"));
    Scene::label(warning,"ConfirmTxt",ui_localization.text(menu.confirm.text,"Give up and return to the main menu?"));
    paint(menu.dialog,warning);
    if(!Scene::position(warning,"P1Slot1",0,0,position))return;
    auto choices=*dialog.scene.find("ConfirmGRP");
    dialog.animate(choices,"ConfirmSetup");
    dialog.animate(choices,"P1MenuIntro",float(elapsed));
    // 0066C500 uses the outer slots in a two-choice confirmation.
    Scene::label(choices,"ChoiceTxt2","");
    for(unsigned i:{0u,1u}) {
        const auto suffix=std::to_string(1+i*2);
        const auto& key=menu.confirm.choices[i];
        Scene::label(choices,"ChoiceTxt"+suffix,ui_localization.text(key,key));
        // ConfirmSetup starts both slots dim. Deselect frame zero still
        // shows the old selection, which fades over the next two frames.
        if(arcade_confirmation->yes==(i==0))dialog.animate(choices,"ConfirmSelect"+suffix);
        else if(arcade_confirmation->switched)
            dialog.animate(choices,"ConfirmDeselect"+suffix,
                           float(practice_presentation.tick-*arcade_confirmation->switched));
    }
    choices.transform.x=position[0];choices.transform.y=position[1];paint(menu.dialog,choices);
}
bool arcade_input(WPARAM key,bool repeated) {
    if(repeated)return false;
    if(practice_presentation.phase==PracticePresentation::Phase::results) {
        if(practice_presentation.tick<30)return false;
        if(arcade_loss())return arcade_continue_input(key);
        if(key==VK_ESCAPE){leave_arcade();return true;}
        if(key=='S'&&catalog_challenge()) {
            const auto& id=arcade->current().challenge;
            const auto row=std::find_if(challenge_list.begin(),challenge_list.end(),[&](const auto& e){return e.challenge==id;});
            if(row!=challenge_list.end())challenge_cursor=std::size_t(row-challenge_list.begin());
            leave_arcade();enter_challenge_panel();
            return true;
        }
        if(key!=VK_RETURN&&key!='R')return false;
        if(!versus_match.match_over) {
            restart_arcade_round(false);return true;
        }
        if(challenge_match()){
            if(catalog_challenge())sync_challenge_progress();
            restart_arcade_round(true);return true;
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
                arcade.reset();begin_story(character,true);
                // Credits accept both pads. A remapped keyboard Start also
                // enters here through the controller alias path.
                menu_handoff=true;
                for(auto& mapper:controller_mappers)mapper.inhibit();
                return true;
            }
            arcade_prepare_encounter();start_practice();return true;
        }
        if(arcade->mode==skullgirls::ArcadeRun::Mode::endless) {
            // A defeated Survival run starts again; Arcade retries this encounter.
            arcade->encounter=0;arcade->wins=arcade->loops=0;arcade->health={{1,1,1}};
            arcade_prepare_encounter();start_practice();return true;
        }
        restart_arcade_round(true);return true;
    }
    if(practice_paused&&!pause_page) {
        const bool accept=key==VK_RETURN||key=='A'||key=='Z';
        if(accept&&pause_cursor==2){
            // reset_team_selection stops combat. Clear the old pause before
            // tick_audio can announce it again on the roster or loading screen.
            practice_paused=false;menu_handoff=true;
            if(challenge_match())begin_challenge(arcade->current());else begin_arcade(arcade->mode);
            return true;
        }
        if(accept&&pause_cursor==3){leave_arcade();return true;}
    }
    return versus_input(key,false);
}
