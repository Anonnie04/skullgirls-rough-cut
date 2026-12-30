#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include "loading_audio_probe.hpp"
#include <iostream>

namespace {
void check(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
int character(std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());}
void boss_hit_voice(Menu& m) {
    // HitWeak1 links back to HitWeak on a new hit. Remaining stun alone
    // must never retrigger that voice, even on immediate record rescans.
    for(unsigned side=0;side<2;++side) {
        auto fighter=std::make_unique<Menu::PracticeFighter>();
        auto& f=*fighter;
        auto& actor=f.bossmarie.emplace();
        f.practice_x=side?2100.f:1700.f;
        actor.facing_right=!side;
        actor.initialize(m.bossmarie_assets);
        skullgirls::NormalHit strike{};
        strike.height_mask=1;strike.stop=3;strike.stun=17;
        const auto tick=[&](unsigned expected) {
            m.tick_bossmarie(f,1900.f,0.f,3800.f,!side);
            unsigned count=0;
            for(const auto& sound:actor.visual.pending_sounds)
                count+=sound.first==0x165a0a8du;
            check(count==expected,"Boss hit voice occurs once after hitstop and only on a fresh hit");
            actor.visual.pending_sounds.clear();
        };
        for(unsigned hit=0;hit<2;++hit) {
            f.take_hit(strike,!side,-1);
            for(unsigned t=0;t<strike.stop;++t)tick(0);
            tick(1);
            check(actor.move==57&&actor.value(6)==0.f&&actor.value(0x35)==17.f,
                  "Boss weak reaction consumes the hit flag and retains stun");
            for(unsigned t=0;t<(hit?16u:6u);++t)tick(0);
            check(hit?f.hurt_group<0:f.hurt_group>=0,"Boss recovers after the last stun tick");
        }
        tick(0);
    }
}
void finish_load(Menu& m) {
    if(m.practice_load.valid())m.practice_load.get();
    else m.load_practice();
    m.training=Menu::TrainingView::practice;m.practice_paused=false;
    m.reset_practice();m.start_practice_intro();m.finish_practice_intro();
}
void results(Menu& m,bool win) {
    // The normal knockout path also clears the full-screen intro overlay.
    m.combat_presentation.match_start={};
    m.practice_presentation.phase=Menu::PracticePresentation::Phase::results;
    m.practice_presentation.tick=40;m.versus_match.match_over=true;
    m.versus_match.wins=win?std::array<unsigned,2>{{1,0}}:std::array<unsigned,2>{{0,1}};
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc<2)return 2;
    Gdiplus::GdiplusStartupInput init;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&init,nullptr);
    int result=0;
    try {
        const auto saves=std::filesystem::absolute("build/arcade-check")/std::to_string(Menu::Clock::now().time_since_epoch().count());
        std::filesystem::create_directories(saves);
        auto menu=std::make_unique<Menu>();auto& m=*menu;m.load(argv[1],saves/"audio.ini");
        const auto enter=[&](const std::string& label){
            m.selected=4;const auto& entries=m.options[4];
            const auto found=std::find_if(entries.begin(),entries.end(),[&](const auto& e){return e.keyword==label;});
            check(found!=entries.end(),"Original single-player menu contains "+label);
            m.cursor=std::size_t(found-entries.begin());m.activate_menu_option();
            check(m.arcade.has_value(),"Native menu starts "+label);
        };
        enter("Arcade Mode");check(m.arcade->route.size()==9,"Arcade menu loads the original route");m.leave_arcade();
        enter("Survival");m.arcade->random.state=12345;
        m.fighters[0]={character("filia"),character("cerebella"),character("peacock")};
        m.locked_colors[0]={0,0,0};m.team_size[0]=3;
        m.arcade_prepare_encounter();
        check(m.fighters[1].size()>=1&&m.fighters[1].size()<=3,"Native weighted team size");
        check(std::set<int>(m.fighters[1].begin(),m.fighters[1].end()).size()==m.fighters[1].size(),"No duplicate CPU teammates");
        finish_load(m);
        m.practice_input(VK_RETURN,false);check(m.practice_paused,"Arcade/Endless can pause");
        for(unsigned row=0;row<4;++row)m.practice_input(VK_DOWN,false);
        m.practice_input(VK_RETURN,false);
        check(m.pause_page==Menu::PauseOption::help,"Survival pause reaches Help");
        m.practice_input(VK_DOWN,false);m.practice_input(VK_RETURN,false);
        check(m.controls_open&&m.controls_scene&&m.controls_error.empty()&&m.controls_context.panes==1&&m.controls_context.first_player==0,
              "Actual Survival encounter opens owner-only Controls");
        const auto encounter=m.arcade->encounter;const auto health=m.hud_stats[0].life;
        m.practice_input(VK_ESCAPE,false);
        std::array<skullgirls::ControllerSample,2> no_pads{};
        for(unsigned tick=0;tick<7;++tick){m.controls_frame(no_pads,true);m.practice_tick();}
        check(!m.controls_open&&m.practice_paused&&m.arcade->encounter==encounter&&m.hud_stats[0].life==health,
              "Controls cancel leaves the Survival encounter paused and unchanged");
        m.practice_input(VK_UP,false);m.practice_input(VK_RETURN,false);
        check(m.help_screen.active&&m.help_screen_scene,"Survival reaches the original Help screen");
        m.controller_frame(no_pads,true,[](WPARAM){});m.practice_input(VK_ESCAPE,false);
        for(unsigned tick=0;tick<5;++tick){m.controller_frame(no_pads,true,[](WPARAM){});m.practice_tick();}
        check(!m.help_screen.active&&m.practice_paused&&m.arcade->encounter==encounter&&m.hud_stats[0].life==health,
              "How to Play preserves the Survival encounter");
        m.practice_input(VK_DOWN,false);m.practice_input(VK_DOWN,false);m.practice_input(VK_RETURN,false);
        check(m.original_settings_open&&m.original_settings_ingame&&m.active_original_settings_rows().size()==8,"Survival opens the original paused Settings subset");
        m.original_settings_input(VK_ESCAPE,false);
        for(unsigned tick=0;tick<7;++tick){m.pause_panel_frame();m.practice_tick();}
        check(!m.original_settings_open&&m.practice_paused&&m.arcade->encounter==encounter&&m.hud_stats[0].life==health,
              "Settings preserves the Survival encounter");
        m.practice_input(VK_ESCAPE,false);
        for(unsigned tick=0;tick<7;++tick)m.pause_panel_frame();
        m.practice_input(VK_ESCAPE,false);check(!m.practice_paused,"Arcade/Endless can resume");
        m.practice_input('R',false);check(m.practice_presentation.phase==Menu::PracticePresentation::Phase::none,"Training reset shortcut is disabled in modes");
        m.hud_stats[0].reset_life(7750);m.practice_teams[0].health[1].reset_life(0);m.practice_teams[0].health[2].reset_life(15500);
        m.versus_match.remaining_ticks=0;results(m,true);
        m.practice_input(VK_RETURN,false);
        check(m.arcade->wins==1&&m.arcade->encounter==1,"Win advances Survival route exactly once");
        finish_load(m);
        check(m.hud_stats[0].life==8525,"Point health carries over with native 5 percent recovery");
        check(m.practice_teams[0].health[1].life==775,"KO teammate revives through native recovery");
        check(m.practice_teams[0].health[2].life==15500,"Survival health is capped");
        m.arcade->encounter=9;m.arcade_prepare_encounter();finish_load(m);
        check(m.hud_stats[1].life==23250&&m.practice_players[1].tension==5,"Tenth Survival fight applies 150 percent health and five stocks");
        const auto bars=m.practice_hud_state();check(bars.second[1].life_bars[0][0]==375,"Enhanced enemy HUD starts full");
        m.hud_stats[1].life=20000;m.hud_stats[1].recoverable_life=21000;
        m.practice_tick();
        check(m.hud_stats[1].damage_trail==23133.75f && m.practice_hud_state().second[1].life_bars[0][1]==373,
              "Enhanced enemy red layer loses 0.5 percent of its 23250 maximum on the first tick");
        // Load the actual boss world, art, portrait, root and 66 child tables.
        m.arcade->encounter=17;m.arcade->wins=17;m.arcade_prepare_encounter();finish_load(m);
        check(m.practice_players[1].bossmarie&&m.bossmarie_assets.names.size()==88,"Original boss, not playable Marie");
        check(m.hud_stats[1].life==25000&&m.practice_hud_state().second[1].life_bars[0][0]==375,"Boss health and HUD maximum");
        m.start_practice_intro();
        unsigned intro_ticks=0;
        while(m.practice_presentation.phase==Menu::PracticePresentation::Phase::intro&&intro_ticks++<1200)m.practice_tick();
        check(m.practice_presentation.phase==Menu::PracticePresentation::Phase::none,"Original boss intro reaches combat");
        unsigned attacks=0;std::set<unsigned> moves;
        for(unsigned n=0;n<900;++n) {
            m.practice_tick();moves.insert(m.practice_players[1].bossmarie->move);
            attacks+=bool(m.practice_keys_previous[1]&0x3f0);
            if(m.practice_presentation.phase!=Menu::PracticePresentation::Phase::none)break;
        }
        check(m.original_cpu&&m.original_cpu->error().empty(),"Original BossMarie Lua runs: "+(m.original_cpu?m.original_cpu->error():"not initialized"));
        std::cout<<"Boss inputs="<<attacks<<" move count="<<moves.size()<<" current="<<m.practice_players[1].bossmarie->move<<" diagnostic="<<m.original_cpu->diagnostic()<<std::endl;
        check(attacks&&moves.size()>1,"Boss Lua controls original root attacks");
        boss_hit_voice(m);
        auto& boss=*m.practice_players[1].bossmarie;
        std::cout<<"Boss AI attacks="<<attacks<<" moves="<<moves.size()<<" children="<<m.practice_effects.size()<<" damage="<<m.hud_stats[1].damage<<'\n';
        // Run the original phase helper against decreasing native health.
        m.practice_presentation={};m.practice_keys_held={};m.hud_stats[0].reset_life(15500);
        m.original_cpu.reset();
        bool phase2=false,phase3=false;
        for(const unsigned hp:{14000u,4000u}) {
            m.hud_stats[1].reset_life(hp);
            for(unsigned n=0;n<700;++n) {
                m.practice_tick();phase2|=boss.state.bits[23].value_or(false);phase3|=boss.state.bits[25].value_or(false);
                if((hp==14000&&phase2&&boss.move==4)||(hp==4000&&phase3&&boss.move==6))break;
            }
        }
        std::cout<<"Boss phase2="<<phase2<<" phase3="<<phase3<<" move="<<boss.move<<" clock="<<m.versus_match.remaining_ticks<<" presentation="<<int(m.practice_presentation.phase)<<" flags=";
        for(unsigned i=21;i<=25;++i)std::cout<<boss.state.bits[i].value_or(false);
        for(const auto& effect:m.practice_effects)if(effect.root==&m.bossmarie_assets&&effect.table==&m.bossmarie_assets.children[1])std::cout<<" helper thresholds="<<effect.value(0xa8)<<','<<effect.value(0xa9)<<','<<effect.value(0xaa)<<" alive="<<effect.alive;
        std::cout<<std::endl;
        check(phase2&&phase3,"Native boss helper advances both phase transitions");
#ifdef _WIN32
        {
            const auto output=std::filesystem::path("output/arcade-audit");std::filesystem::create_directories(output);
            CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
            Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);
            {Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color(255,0,0,0));m.paint_practice(dc);}
            check(canvas.Save((output/"endless-boss-phase3.png").c_str(),&png)==Gdiplus::Ok,"Render original boss phase 3");
        }
#endif
        m.hud_stats[1].life=0;m.practice_tick();
        for(unsigned n=0;n<300&&m.practice_presentation.phase!=Menu::PracticePresentation::Phase::results;++n)m.practice_tick();
        check(m.practice_presentation.phase==Menu::PracticePresentation::Phase::results&&m.versus_match.match_over&&m.versus_match.wins[0]==1,"Actual boss KO reaches a single-round win result");
        // Defeating Boss Marie loops Survival, preserving the total win count.
        m.arcade->wins=17;m.versus_match.remaining_ticks=0;results(m,true);m.practice_input(VK_RETURN,false);
        check(m.arcade&&m.arcade->encounter==0&&m.arcade->wins==18&&m.arcade->loops==1,"Boss victory loops Endless");
        const auto records=skullgirls::read_progress_records(m.progression_file());
        check(records==skullgirls::ProgressRecords{{"ArcadeFilia","C"},{"ArcadeCerebella","C"},{"ArcadePeacock","C"}},
              "Marked Survival boss win saves Arcade completion for all three selected members");
        check(m.practice_load.valid(),"Survival loop loads the following fight");
        finish_load(m);
        const auto audio=std::make_shared<LoadingAudioProbe>();m.audio=audio;
        std::array<skullgirls::ControllerSample,2> pads{};pads[0].connected=pads[1].connected=true;
        const auto pad=[&](unsigned side,unsigned mask) {
            pads[side].buttons=mask;
            m.controller_frame(pads,true,[&](WPARAM key){
                if(!m.accept_key_down(key,false))return;
                if(m.training==Menu::TrainingView::practice)m.practice_input(key,false);
                else m.dispatch_menu_input(m.selection_key(key));
            });
        };
        pad(0,0);m.practice_input(VK_RETURN,false);m.tick_frontend();
        check(m.practice_paused&&audio->paused,"Survival pause reaches combat audio");
        m.practice_input(VK_DOWN,false);m.practice_input(VK_DOWN,false);m.practice_input(VK_RETURN,false);
        pad(0,2);m.tick_frontend();pad(0,2);m.tick_frontend();
        check(m.training==Menu::TrainingView::team_size&&m.arcade&&!m.practice_paused&&!audio->paused&&
              audio->tracks==std::vector<std::string>{"select_intro"},
              "Character Select clears combat pause and ignores a simultaneous cancel");
        pad(0,0);m.leave_arcade();
        // Arcade retry must retain its opponent, stage and encounter number.
        m.set_submenu(true);enter("Arcade Mode");const auto arcade_row=m.cursor;
        m.arcade->random.state=12345;
        m.fighters[0]={character("filia")};m.locked_colors[0]={0};m.team_size[0]=1;
        m.arcade_prepare_encounter();finish_load(m);
        const auto enemy=m.fighters[1];const auto stage=m.stage_selection.resolved;
        const auto colors=m.locked_colors;const auto rng=m.arcade->random.state;
        const auto capture=[&](const char* name) {
            std::vector<unsigned> pixels;
#ifdef _WIN32
            const auto output=argc>2?std::filesystem::path(argv[2]):std::filesystem::path("output/arcade-audit");
            std::filesystem::create_directories(output);
            CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
            Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);
            {Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color(255,0,0,0));m.paint_practice(dc);}
            check(canvas.Save((output/name).c_str(),&png)==Gdiplus::Ok,"Render Arcade loss options");
            for(int y=230;y<520;y+=4)for(int x=200;x<1050;x+=4) {
                Gdiplus::Color color;
                check(canvas.GetPixel(x,y,&color)==Gdiplus::Ok,"Read Arcade panel pixels");
                pixels.push_back(color.GetValue());
            }
            check(std::set<unsigned>(pixels.begin(),pixels.end()).size()>32,"Arcade panel is visible");
#endif
            return pixels;
        };
        results(m,false);m.practice_presentation.tick=29;m.practice_input(VK_RETURN,false);
        check(m.arcade_loss()&&m.arcade_continue&&m.result_cursor==0,"Early confirm cannot skip the Arcade loss menu");
        m.practice_presentation.tick=120;capture("retry.png");
        pad(0,0);pad(1,1u<<12);pad(1,0);check(!m.result_cursor,"CPU-side controller cannot abandon the run");
        pad(0,1u<<12);pad(0,0);
        check(m.result_cursor==1,"P1 highlights Give Up");
        pad(0,1);m.tick_frontend();pad(0,0);
        check(m.arcade_confirmation&&!m.arcade_confirmation->yes,"Give Up asks for confirmation with No selected");
        m.practice_presentation.tick+=10;const auto no=capture("give-up-no.png");
        pad(0,1u<<13);pad(0,0);check(m.arcade_confirmation->yes,"D-pad reaches Yes");
        m.practice_presentation.tick+=2;
        const auto yes=capture("give-up-yes.png");
        check(no.empty()||yes!=no,"The highlighted choice changes visibly");
        m.practice_input(VK_ESCAPE,false);m.tick_frontend();
        check(m.arcade_loss()&&!m.arcade_confirmation&&m.result_cursor==1,"Cancel returns to Give Up");
        auto& lp=m.controls_profile.tables.keyboard[m.controls_profile.keyboard_slots[0]][8];
        const auto previous=lp;lp={false,'Q'};
        m.practice_input('A',false);m.practice_input('Q',true);
        check(!m.arcade_confirmation,"Former LP and auto-repeat do not trigger Give Up");
        m.practice_input('Q',false);m.tick_frontend();
        check(m.arcade_confirmation&&!m.arcade_confirmation->yes,"Configured LP opens confirmation");
        lp=previous;m.practice_input(VK_RETURN,false);m.tick_frontend();
        check(m.arcade_loss()&&!m.arcade_confirmation,"No keeps the current Arcade result");
        m.practice_input(VK_UP,false);m.hud_stats[0].life=0;
        for(const unsigned button:{1u,64u}) {
            if(button==64)results(m,false);
            const auto before=audio->announcements.size();
            check(m.accept_key_down(VK_RETURN,false)&&m.practice_input(VK_RETURN,false),"Arcade keyboard retry");
            m.controls_key_event(VK_RETURN,false);
            check(!m.accept_key_down(VK_RETURN,false),"Only the first retry command is consumed");
            for(unsigned i=0;i<2;++i){pad(0,button);m.tick_frontend();m.practice_tick();}
            check(!m.practice_paused&&!audio->paused&&m.practice_presentation.phase==Menu::PracticePresentation::Phase::intro&&
                  audio->announcements.size()==before+1&&audio->announcements.back()=="MatchIntro",
                  "Overlapping confirm or Start cannot skip or pause a new entrance");
            pad(0,0);pad(0,button);m.tick_frontend();m.practice_tick();
            if(button==1)check(audio->announcements.size()==before+2&&audio->announcements.back()=="MatchStart",
                               "A fresh confirm skips the entrance once");
            else {
                check(m.practice_paused&&audio->paused,"A fresh Start still pauses the entrance");
                pad(0,0);pad(0,button);m.tick_frontend();
                check(!m.practice_paused&&!audio->paused,"A fresh Start resumes the entrance");
            }
            pad(0,0);
        }
        check(!m.versus_match.match_over&&!m.versus_match.wins[1]&&m.hud_stats[0].life>0&&
              m.practice_presentation.phase!=Menu::PracticePresentation::Phase::results,"Retry actually starts another fight");
        check(m.locked_colors==colors&&m.arcade->random.state==rng,"Retry keeps the original palette choices and random stream");
        check(m.arcade->encounter==0&&m.fighters[1]==enemy&&m.stage_selection.resolved==stage,"Arcade retry retains original encounter");
        m.arcade->encounter=8;results(m,true);pad(0,0);pad(1,0);
        auto& start=m.controls_profile.tables.keyboard[m.controls_profile.keyboard_slots[0]][14];
        const auto original_start=start;start={false,'Q'};
        check(m.accept_key_down('Q',false)&&m.practice_input('Q',false),"Remapped Start accepts final result");
        m.controls_key_event('Q',false);start=original_start;
        check(!m.arcade&&m.story&&m.story->phase==skullgirls::StoryPlayback::Phase::credits,"Arcade boss victory enters original credits");
        check(skullgirls::read_progress_records(m.progression_file())==records,"Arcade merges idempotently and credits do not grant Story completion");
        check(m.window_caption()==L"Skullgirls - Credits","Arcade reaches the shared credits window");
        check(!m.accept_key_down(VK_ESCAPE,false),"A second key cannot skip fresh credits");
        pad(1,2);m.tick_frontend();pad(1,2);m.tick_frontend();
        check(m.credits_open()&&m.credits_playback&&!m.credits_playback->paused,
              "Final result and simultaneous P2 cancel must leave the credits running");
        pad(1,0);m.tick_frontend();pad(1,2);m.tick_frontend();
        check(!m.story&&!m.credits_open()&&m.submenu&&m.selected==4&&m.cursor==arcade_row&&
              m.window_caption()==L"Skullgirls: Rough Cut","Arcade credits return directly to the same menu row");
        m.begin_arcade(skullgirls::ArcadeRun::Mode::arcade);
        m.training=Menu::TrainingView::practice;results(m,false);
        pad(0,0);pad(1,0);m.tick_frontend();
        const auto tracks=audio->tracks.size();
        m.practice_input(VK_ESCAPE,false);
        for(unsigned i=0;i<2;++i){pad(0,(1u<<13)|1u);m.tick_frontend();}
        check(m.arcade_loss()&&m.arcade_confirmation&&!m.arcade_confirmation->yes&&audio->tracks.size()==tracks,
              "Overlapping direction and confirm cannot abandon Arcade before Give Up appears");
        pad(0,0);pad(0,1u<<13);m.tick_frontend();pad(0,0);
        check(m.arcade_confirmation&&m.arcade_confirmation->yes,"Fresh navigation selects Yes");
        m.practice_input(VK_RETURN,false);pad(0,1);m.tick_frontend();
        check(!m.arcade&&!m.arcade_confirmation&&m.training==Menu::TrainingView::none&&
              audio->tracks.size()==tracks+1&&audio->tracks.back()=="menu_intro",
              "Confirmed Give Up returns to the menu once without restarting Arcade");
        check(skullgirls::read_progress_records(m.progression_file())==records,"Leaving a loss grants no completion");
        std::cout<<"Arcade/Endless health, AI, boss phases, modifiers, retries, looping and credits passed\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
