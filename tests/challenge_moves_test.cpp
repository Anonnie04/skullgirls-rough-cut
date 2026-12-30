#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
#include "loading_audio_probe.hpp"
#include <sstream>
#include <fstream>

namespace {
void require(bool condition,const std::string& message) {
    if(!condition)throw std::runtime_error(message);
}

#include "challenge_playthrough.inc"

void selector(Menu& m) {
    using Phase=Menu::ChallengePhase;
    auto& p=*m.challenge_panel;
    const auto advance=[&](unsigned ticks){while(ticks--)m.challenge_tick();};
    const auto label=[&](const std::string& key){return m.ui_localization.text(key,key);};
    const auto key=[&](WPARAM k){m.training_input(k,k==VK_RETURN,k==VK_ESCAPE);};
    require(p.scene.animations.at("Challenges_In").frames==55&&p.phase==Phase::enter,"Authored challenge intro");
    advance(54);key(VK_RIGHT);require(m.challenge_cursor==0,"Intro guards input");advance(1);
    require(p.phase==Phase::idle&&p.labels.at("Challenge_Number_TXT")=="1/26"&&
            p.pose=="Andy_Status_Neutral_SET","Initial challenge and new status");
    key(VK_LEFT);require(m.challenge_cursor==25,"Left wraps to last challenge");
    advance(19);require(p.labels.at("Challenge_Number_TXT")=="1/26","Retain outgoing data for 20 frames");
    advance(1);require(p.labels.at("Challenge_Number_TXT")=="26/26"&&p.phase==Phase::slide_in,"Incoming challenge data");
    advance(20);key(VK_RIGHT);advance(40);
    require(m.challenge_cursor==0&&p.phase==Phase::idle,"Right wraps to first challenge");
    key(VK_UP);key(VK_UP);advance(10);
    require(m.challenge_cursor==24&&p.labels.at("Challenge_Number_TXT")=="25/26"&&p.phase==Phase::idle,
            "Second page turn interrupts the transition");
    key(VK_DOWN);advance(40);key(VK_DOWN);advance(40);
    require(m.challenge_cursor==0,"Previous vertical aliases remain available");
    for(unsigned i=0;i<26;++i) {
        require(p.labels.at("Challenge_Name_TXT")==label(m.challenge_list.at(i).challenge),"Installed challenge name");
        for(const auto* side:{"_Column_01","_Column_02"})for(const auto* row:{"Health","Meter","Drama","Locked","Damage"})
            require(!p.labels.at(std::string(row)+side).empty(),"Both sets of challenge conditions are bound");
        if(i==6)require(p.labels.at("Locked_Column_01").find(label("Locked_AssistCalled"))!=std::string::npos&&
                        p.labels.at("Locked_Column_01").find(label("Locked_AlphaCounter"))==std::string::npos&&
                        m.challenge_list[i].sides[0].locked.contains("AlphaCounter")&&
                        p.labels.at("Meter_Column_02")==label("Meter_Infinite"),"Display-only AlphaCounter filter and held meter");
        if(i==15)require(p.labels.at("Locked_Column_01")==label("Locked_Jump")&&
                         p.labels.at("Damage_Column_01")==label("AllowedDmg_ComboOver20")&&
                         p.labels.at("Health_Column_01")==label("Health_300")&&p.labels.at("Health_Column_02")==label("Health_10")&&
                         p.labels.at("Damage_Column_02")==label("AllowedDmg_All"),"Challenge 16 shows both teams' conditions");
        key(VK_RIGHT);advance(40);
    }
    std::array<skullgirls::ControllerSample,2> pads{};
    pads[1].connected=true;m.challenge_frame(pads,true);
    pads[1].axes[0]=24000;m.challenge_frame(pads,true);
    require(m.challenge_cursor==1,"P2 right moves once");
    for(unsigned tick=0;tick<34;++tick)m.challenge_frame(pads,true);
    require(m.challenge_cursor==1,"No early controller repeat");
    m.challenge_frame(pads,true);require(m.challenge_cursor==2,"First repeat at held tick 35");
    for(unsigned tick=0;tick<5;++tick)m.challenge_frame(pads,true);
    require(m.challenge_cursor==3,"Following repeat every five ticks");
    pads[1]={};m.challenge_frame(pads,true);advance(40);
    key(VK_ESCAPE);advance(25);require(m.training==Menu::TrainingView::challenges,"Outro guards return");
    advance(1);require(m.training==Menu::TrainingView::none&&!m.practice_load.valid(),"Cancel returns after 26 frames");
    m.open_challenges();advance(55);
}

void keyboard_challenge(const std::filesystem::path& data,const std::filesystem::path& dir,unsigned number) {
    using Phase=Menu::PracticePresentation::Phase;
    using Cues=std::vector<std::string>;
    const bool survival=number==7;
    const auto id="Challenge"+std::to_string(number);
    const std::set<std::string> expected{id};
    auto menu=std::make_unique<Menu>();
    auto& m=*menu;
    std::filesystem::create_directories(dir);
    m.load(data,dir/"preferences.ini");
    auto audio=std::make_shared<LoadingAudioProbe>();
    m.audio=audio;
    m.open_challenges();
    const auto ready=[&] {
        for(unsigned i=0;i<100&&m.challenge_panel->phase!=Menu::ChallengePhase::idle;++i)m.challenge_tick();
        require(m.training==Menu::TrainingView::challenges&&m.challenge_panel->phase==Menu::ChallengePhase::idle,
                id+" selector failed to settle");
    };
    require(m.challenge_panel&&m.challenge_cursor==0&&m.cleared_challenges.empty(),id+" fresh selector");
    ready();
    for(unsigned i=1;i<number;++i){m.training_input(VK_RIGHT,false,false);ready();}
    m.training_input('A',true,false);
    for(unsigned i=0;i<100&&m.training==Menu::TrainingView::challenges;++i)m.challenge_tick();
    require(m.catalog_challenge()&&m.arcade->current().challenge==id&&m.training==Menu::TrainingView::team_size,
            id+" keyboard launch");
    m.training_input(VK_RIGHT,false,false);
    m.training_input(VK_RIGHT,false,false);
    m.training_input('A',true,false);
    for(unsigned slot=0;slot<3;++slot) {
        require(m.training==Menu::TrainingView::fighters&&std::string_view(roster[m.fighter_cursor])=="filia",
                id+" default Filia selection");
        m.training_input('A',true,false);
    }
    require(m.practice_load.valid(),id+" load");
    m.finish_practice(nullptr);
    Cues tracks{"select_intro",survival?"skull04_1":"skull03_1"},calls;
    const auto tap=[&](WPARAM key) {
        m.controls_key_event(key,true);
        require(m.practice_input(key,false),id+" results key");
        m.practice_key(key,false);
    };
    for(unsigned attempt=0;attempt<(survival?2u:1u);++attempt) {
        if(attempt)tap(VK_RETURN);
        auto& s=m.practice_presentation;
        auto& v=m.versus_match;
        const auto initial=m.original_time_limit()*Menu::VersusMatch::ticks_per_unit-1;
        require(s.phase==Phase::intro&&v.remaining_ticks==initial,id+" fresh fight");
        unsigned held=0,action=0;
        for(unsigned tick=0;tick<initial*2+1000&&!(s.phase==Phase::results&&s.tick>=45);++tick) {
            unsigned next=0;
            if(s.phase==Phase::none) {
                const unsigned toward=m.practice_players[0].practice_x<=m.practice_players[1].practice_x?2:1;
                // Stay down-back for survival, then jump back in the losing retry.
                // For the KO, walk eight ticks, sweep once, then crouch for four.
                const auto frame=action++%13;
                next=survival?((3-toward)|(attempt?8:4)):(toward|(frame>=8?4:0)|(frame==8?16:0));
            }
            constexpr WPARAM keys[]{VK_LEFT,VK_RIGHT,VK_DOWN,VK_UP,'C'};
            for(unsigned i=0;i<std::size(keys);++i)if((held^next)&(1u<<i)) {
                if(next&(1u<<i)) {
                    m.controls_key_event(keys[i],true);
                    m.practice_input(keys[i],false);
                } else m.practice_key(keys[i],false);
            }
            held=next;
            const auto before=v.remaining_ticks;
            m.practice_tick();
            require(!m.practice_paused&&v.remaining_ticks<=before&&before-v.remaining_ticks<=1,id+" fight clock");
        }
        require(action&&s.phase==Phase::results&&s.tick>=45&&v.match_over&&v.round_awarded&&v.wins[attempt]==1,
                id+" keyboard result");
        require(v.timeout==(survival&&!attempt)&&(!v.timeout||v.remaining_ticks==0),id+" finish type");
        require(m.original_cpu&&m.original_cpu->error().empty()&&m.original_cpu->diagnostic().empty(),id+" live CPU");
        calls.insert(calls.end(),{"MatchIntro","MatchStart",v.timeout?"CutTimeOut":"CutNormal",
                                  attempt?"VictoryP2Generic":"VictoryP1Generic"});
        require(audio->tracks==tracks&&audio->announcements==calls,id+" stage and announcer requests");
        require(!m.challenge_save_failed&&m.cleared_challenges==expected&&skullgirls::read_progress(m.challenge_file())==expected,
                id+" winning progress must persist through a loss");
    }
    tap('S');
    ready();
    tracks.push_back("menu_intro");
    require(audio->tracks==tracks&&audio->announcements==calls,id+" one menu cue without repeated voice");
    require(m.challenge_cursor==number-1&&m.challenge_panel->pose=="Andy_Status_Thumbsup_SET"&&
            skullgirls::read_progress(m.challenge_file())==expected,id+" saved clear badge");
}

void challenge(Menu& m,unsigned number) {
    const auto& config=m.challenge_list.at(number-1);
    const auto id="Challenge"+std::to_string(number);
    require(config.challenge==id,"Installed challenge order");
    std::cout<<id<<std::endl;
    const auto audio=std::make_shared<LoadingAudioProbe>();
    auto previous=std::exchange(m.audio,audio);
    m.begin_challenge(config);
    const bool selects=config.sides[0].team.empty();
    require(selects?audio->tracks==std::vector<std::string>{"select_intro"}:audio->tracks.empty(),
            id+" plays selection music only when the player selects a team");
    if(config.sides[0].team.empty()) {
        require(m.training==Menu::TrainingView::team_size,"Challenge should allow selection");
        m.team_size[0]=1;m.training_input('A',true,false);
        m.fighter_cursor=int(std::find(roster.begin(),roster.end(),std::string_view("filia"))-roster.begin());
        m.training_input('A',true,false);
    }
    require(m.practice_load.valid(),"Fight setup");
    m.finish_practice(nullptr);
    require(audio->tracks.size()==1u+selects&&audio->tracks.back()!="select_intro"&&
            audio->tracks.back()!="menu_intro","Exactly one stage track per Challenge launch");
    m.finish_practice_intro();
    require(m.original_time_limit()==config.seconds&&m.current_stage().id==config.world&&m.rounds_to_win()==1,
            "Challenge stage, timer and single round");
    std::ostringstream row;
    row<<"START challenge "<<number<<' '<<id<<' '<<m.versus_match.remaining_ticks;
    for(unsigned side=0;side<2;++side) {
        const auto& rules=config.sides[side];
        const auto& selected=m.fighters[side];
        row<<' '<<m.practice_players[side].exact_meter()<<' '<<selected.size();
        for(unsigned slot=0;slot<selected.size();++slot) {
            const auto& life=m.practice_teams[side].health[slot];
            const unsigned base=m.practice_slot_is_bossmarie(side,slot)?25000:14300;
            const auto expected=unsigned(std::lround(base*(side?config.health:config.player_health)));
            require(life.life==expected&&life.recoverable_life==expected&&
                    m.match_maximum_life(side,slot)==std::max(base,expected),"Challenge starting life");
            if(slot==0)require(life.life==m.hud_stats[side].life,"Challenge point health");
            row<<' '<<base<<' '<<life.life<<' '<<life.recoverable_life<<' '<<m.match_maximum_life(side,slot);
        }
        require(m.practice_players[side].exact_meter()==100*(side?config.meter:config.player_meter),
                "Challenge starting meter");
        if(!rules.team.empty())require(selected.size()==rules.team.size(),"Fixed team size");
        for(std::size_t slot=0;slot<rules.team.size();++slot) {
            require(skullgirls::story_fold(rules.team[slot])==roster[selected[slot]],"Fixed challenge character");
            if(slot<rules.colors.size())
                require(m.palettes[selected[slot]][m.locked_colors[side][slot]].number==rules.colors[slot],"Per-slot palette");
            if(slot<rules.assists.size()) {
                const auto* assist=m.configured_assist(side,slot);
                require(assist&&assist->name==rules.assists[slot],"Assist command "+rules.assists[slot]);
            }
        }
    }
    std::cout<<row.str()<<std::endl;
    if(number==1) {
        m.hud_stats[1].reset_life(1000);
        m.practice_teams[1].health[1].reset_life(1000);
        m.practice_teams[1].health[2].reset_life(0);
        m.practice_players[1].hurt_hold=10;
        m.advance_challenge_resources();
        require(m.hud_stats[1].life==1000&&m.practice_teams[1].health[1].life==1004&&
                m.practice_teams[1].health[2].life==0,"Regeneration respects stun and KO, and heals reserves");
        m.reset_practice();
    } else if(number==4) {
        require(m.fighters[1][0]==m.fighters[1][2]&&m.locked_colors[1][0]!=m.locked_colors[1][2],
                "Triple Double keeps distinct colors");
    } else if(number==5||number==6||number==7) {
        m.practice_input(VK_UP,false);m.practice_input('A',false);m.practice_tick();
        m.practice_key(VK_UP,false);m.practice_key('A',false);
        const auto& p=m.practice_players[0];
        if(number==5)require(!p.practice_up&&p.script_state.locked.contains("Super"),"Jump and super lock");
        if(number==6) {
            require(p.active_normal<0,"Normal attacks are locked");
            m.practice_players[0].set_meter(0);m.advance_challenge_resources();
            require(m.practice_players[0].exact_meter()==500,"Held meter");
        }
        if(number==7)require(!(m.practice_keys_previous[0]&0x3f0)&&m.hud_stats[0].life<10010,
                             "Survival challenge disables attacks and drains health");
    } else if(number==10) {
        skullgirls::FoitScriptState attack;
        const auto before=m.hud_stats[1].life;
        const auto hit=[&](const char* tag) {
            attack.move_categories=std::vector<std::uint32_t>{skullgirls::category_hash(tag)};
            m.record_practice_damage_result(0,100,-1,0,nullptr,true,&attack);
        };
        // The same restrictions apply when a strike touches the assist.
        // Keep the separate hurt reaction and the existing point combo.
        const auto& moves=m.squigly_assets;
        const auto& frames=moves.animations.at(m.named_record(moves,"s.HP"));
        const auto frame=std::find_if(frames.begin(),frames.end(),[](const auto& f){return f.hit && f.hit->damage>0;});
        require(frame!=frames.end(),"Squigly standing HP hit descriptor");
        const auto assist_hit=[&](const char* tag,bool allowed) {
            auto& team=m.practice_teams[1];
            auto& assist=team.assist.emplace();
            assist.actor.slot=1;assist.phase=Menu::PracticeAssist::Phase::acting;
            m.initialize_practice_slot(assist.fighter,1,1);
            m.native_fighter_state(assist.fighter).variables[0x1b]=0.f;
            auto& owner=m.practice_players[0];
            auto source=m.effect_parent_state(owner,true);
            source.move_categories=std::vector<std::uint32_t>{skullgirls::category_hash(tag)};
            const auto life=team.health[1].life,hits=m.hud_stats[0].hits;
            m.hit_active_assist(0,assist,owner,*frame->hit,source,moves,m.point_entity_id(0),Gdiplus::PointF(0,0),true);
            require((allowed?team.health[1].life<life:team.health[1].life==life) &&
                    m.hud_stats[0].hits==hits && m.hud_stats[1].life==before &&
                    assist.fighter.hit_stop && assist.fighter.hurt_hold,
                    std::string("Challenge assist category and combo filter for ")+tag);
            team.assist.reset();
        };
        assist_hit("Normal",false);
        hit("Normal");hit("Normal");
        assist_hit("Special",false);
        assist_hit("Normal",true);
        hit("Special");
        require(m.hud_stats[0].hits==3&&m.hud_stats[1].life==before,"Hit threshold and move category both gate damage");
        hit("Super");require(m.hud_stats[1].life==before-100,"Allowed category deals damage after threshold");
    } else if(number==16) {
        const auto before=m.hud_stats[1].life;
        for(unsigned hit=1;hit<=20;++hit) {
            m.record_practice_damage_result(0,100);
            require(m.hud_stats[1].life==before-(hit==20?100:0),"ComboOver20 boundary");
        }
    } else if(number==18) {
        require(m.fighters[0].size()==3&&m.configured_assist(0,2),"Fixed player team and assists");
    } else if(number==19) {
        m.practice_players[0].set_meter(250);m.advance_challenge_resources();
        require(std::abs(m.practice_players[0].exact_meter()-250.1f)<0.001f,"Meter regeneration");
    } else if(number==20) {
        // Peacock's heavy Bang has the Special tag on the firing move.
        // The bullet itself carries Attack and Projectile, without Special.
        const auto& root=m.peacock_assets;
        const auto firing=m.named_record(root,"s.BangBullet");
        const auto& bullet=root.animations.at(firing).at(10).spawns.at(0);
        auto context=m.effect_parent_state(m.practice_players[0],true);
        context.enter_category_move(firing);
        skullgirls::FoitVisualState visual;
        visual.pending.push_back({0,&bullet,0,0,1,false,context});
        const auto previous=m.practice_effects.size();
        m.spawn_practice_visuals(visual,root,0,0,700,0,true,0);
        require(m.practice_effects.size()>previous,"Heavy Bang spawns a bullet");
        auto& shot=m.practice_effects[previous];
        shot.state.move_categories=root.children.at(bullet.child).categories.at(0);
        shot.state.variables[0x90]=1.f;
        require(shot.challenge_origin==firing && !m.challenge_damage_allowed(0,&shot.state,true,-1) &&
                m.challenge_damage_allowed(0,&shot.state,true,-1,&shot),
                "Challenge projectile keeps the firing move's category");
        shot.state.variables[0x90]=0.f;
        require(!m.challenge_damage_allowed(0,&shot.state,true,-1,&shot),
                "An inactive projectile cannot use inherited categories");
        m.practice_effects.resize(previous);
    } else if(number==25) {
        require(m.practice_players[0].bossmarie&&m.hud_stats[1].life==42900,"Player-controlled boss fights triple-health opponents");
    }
    for(unsigned tick=0;tick<60;++tick)m.practice_tick();
    require(m.original_cpu&&m.original_cpu->error().empty(),"Challenge opponent AI");
    // Simulate an unavailable profile at the moment the timer awards a win.
    // This test always runs in its own newly-created profile.
    if(number==7)require(std::filesystem::create_directory(m.challenge_file()),"Block the save path");
    m.versus_match.remaining_ticks=1;
    for(unsigned tick=0;tick<300&&!m.versus_match.timeout;++tick)m.practice_tick();
    require(m.versus_match.timeout&&m.practice_presentation.defeated[0]==(number!=7)&&
            m.practice_presentation.defeated[1]==(number==7),"Timeout must follow the challenge win condition");
    for(unsigned tick=0;tick<240;++tick)m.practice_tick();
    require(m.versus_match.match_over&&!m.cleared_challenges.count(id),"No phantom clears");
    if(number==7) {
        require(m.challenge_save_failed&&std::filesystem::is_directory(m.challenge_file()),"Challenge save failure visible");
        m.save_challenge_win();
        require(m.challenge_save_failed&&std::filesystem::remove(m.challenge_file()),"Release blocked save path");
        m.practice_input('S',false);
        require(!m.arcade&&m.training==Menu::TrainingView::challenges&&m.challenge_cursor==6&&
                m.challenge_panel->pose=="Andy_Status_Thumbsup_SET","Return to cleared challenge with its status");
        require(!m.challenge_save_failed&&skullgirls::read_progress(m.challenge_file())==std::set<std::string>{id},
                "Returning to the selector retries the failed winning result without a second win");
    } else m.leave_arcade();
    require(audio->tracks.size()==2u+selects&&audio->tracks.back()=="menu_intro","One menu cue on return");
    m.audio=previous;
}
void cross_mode_retry(Menu& m,const std::filesystem::path& dir){
    namespace fs=std::filesystem;
    fs::create_directories(dir);m.audio_preferences_file=dir/"preferences.ini";
    const auto story=m.progression_file(),challenges=m.challenge_file(),lessons=m.lesson_file();
    m.load_progression();m.sync_challenge_progress(true);m.sync_lesson_progress(true);
    for(const auto& path:{story,challenges,lessons})require(fs::create_directory(path),"Block private progress file");
    m.challenge_progress.pending.insert("Challenge7");m.sync_challenge_progress();
    m.training=Menu::TrainingView::none;m.submenu=true;m.selected=4;m.unavailable=false;
    require(m.challenge_save_failed&&std::wstring(m.front_menu_caption()).find(L"could not be saved")!=std::wstring::npos,
            "An unsaved challenge remains visible after leaving its results");
    m.progression_pending["StoryFilia"]="C";m.persist_progression();
    m.lesson_progress.pending.insert("LessonA");m.sync_lesson_progress();
    require(m.progression_save_failed&&m.lesson_save_failed,"Retain independently pending mode records");
    require(fs::remove(challenges)&&skullgirls::save_progress(challenges,"StoryFilia"),"Restore only the Challenge file");
    const auto& rows=m.options[4];
    m.cursor=std::find_if(rows.begin(),rows.end(),[](const auto& row){return row.keyword=="CPUQuickMatch";})-rows.begin();
    require(m.cursor<rows.size(),"Quick Match row");
    m.front_menu_input('A');
    require(m.cpu_quick_match&&m.challenge_progress.pending.empty()&&!m.challenge_save_failed&&
            skullgirls::read_progress(challenges)==std::set<std::string>{"Challenge7","StoryFilia"}&&
            m.lesson_save_failed&&m.progression_save_failed,"One unavailable file cannot delay a different award");
    require(fs::remove(story)&&fs::remove(lessons)&&skullgirls::save_progress(lessons,"Challenge7"),"Restore remaining files");
    skullgirls::merge_progress_records(story,{{"Challenge7","preserve"}});
    m.training_input(VK_ESCAPE,false,true);
    require(!m.local_versus&&!m.progression_save_failed&&!m.lesson_save_failed&&
            m.progression_pending.empty()&&m.lesson_progress.pending.empty()&&
            skullgirls::read_progress_records(story)==skullgirls::ProgressRecords{{"Challenge7","preserve"},{"StoryFilia","C"}}&&
            skullgirls::read_progress(lessons)==std::set<std::string>{"Challenge7","LessonA"},
            "Quick Match return retries unfinished records without inventing its own award");
}
}

#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc<2)return 2;
    Gdiplus::GdiplusStartupInput gi;ULONG_PTR token;
    Gdiplus::GdiplusStartup(&token,&gi,nullptr);
    int result=0;
    try {
        if(argc>2) {
            const std::filesystem::path option=argv[2];
            if(option=="--playthrough"||option=="--reload-progress") {
                challenge_run::run(argv[1],option=="--reload-progress");
                Gdiplus::GdiplusShutdown(token);
                return 0;
            }
        }
        const auto dir=std::filesystem::path("build/challenge-test")/
            std::to_string(std::chrono::steady_clock::now().time_since_epoch().count());
        std::filesystem::create_directories(dir);
        if(argc>2&&std::filesystem::path(argv[2])=="--keyboard") {
            keyboard_challenge(argv[1],dir/"ko",5);
            keyboard_challenge(argv[1],dir/"survival",7);
            std::cout<<"Challenge keyboard wins, losing rematch, progress and cues passed\n";
            Gdiplus::GdiplusShutdown(token);
            return 0;
        }
        auto m=std::make_unique<Menu>();m->load(argv[1],dir/"preferences.ini");m->open_challenges();
        require(m->challenge_list.size()==26,"All installed challenges");
        require(m->challenge_panel!=nullptr,"Load Main.gbs Challenges view");
        selector(*m);
        for(unsigned i=1;i<=26;++i)challenge(*m,i);
        m->cleared_challenges.clear();m->open_challenges();
        require(m->cleared_challenges==std::set<std::string>{"Challenge7"},"Progress reload");
        require(m->challenge_panel->pose=="Andy_Status_Thumbsdown_SET","Session loss offers retry without a saved win");
        std::ifstream file(m->challenge_file());std::string line;
        require(std::getline(file,line)&&line=="Challenge7"&&!std::getline(file,line),"One entry per cleared challenge");
#ifdef _WIN32
        if(argc>2&&std::filesystem::path(argv[2])=="--preview") {
            CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
            const auto preview=std::filesystem::path("build/challenge-test/preview");
            std::filesystem::create_directories(preview);
            m->challenge_panel->comments.state=42;m->challenge_panel->comment=0;
            m->refresh_challenge_panel();
            for(unsigned tick=0;tick<55;++tick)m->challenge_tick();
            for(unsigned number:{7,16,26}) {
                while(m->challenge_cursor+1!=number) {
                    m->training_input(VK_RIGHT,false,false);
                    for(unsigned tick=0;tick<40;++tick)m->challenge_tick();
                }
                Gdiplus::Bitmap bitmap(1280,720,PixelFormat32bppPARGB);
                {Gdiplus::Graphics dc(&bitmap);m->paint_challenges(dc);}
                const auto path=preview/("challenge-"+std::to_string(number)+".png");
                require(bitmap.Save(path.c_str(),&png)==Gdiplus::Ok,"Save challenge list preview");
            }
        }
#endif
        cross_mode_retry(*m,dir/"cross-mode");
        std::cout<<"All 26 challenge starts, opponent scripts, resource checks and timeouts passed\n";
    } catch(const std::exception& e) {std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);
    return result;
}
