#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
void check(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
#include "loading_audio_probe.hpp"
#include "lesson_resources.inc"
#include "lesson_objectives.inc"
// Optional slow path. Exercise the real encounter loader and teaching
// coroutine for every entry. No player attacks or fabricated completion.
void audit_lesson_starts(Menu& m,bool trials) {
    const unsigned count=trials?72:44;
    const std::string kind=trials?"Trial":"Tutorial";
    check(m.lessons.size()==count&&m.lesson_trials==trials&&m.lesson_cursor==0,kind+" catalog");
    check(m.completed_lessons.empty()&&!m.lesson_save_failed,kind+" isolated progress");
    Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);
    Gdiplus::Graphics dc(&canvas);
    unsigned explanations=0,restarts=0;
    for(unsigned index=0;index<count;++index) {
        const auto& entry=m.lessons.at(index);
        const auto id=kind+" "+std::to_string(index+1)+" "+entry.script;
        std::cout<<"Loading "<<id<<std::endl;
        check(m.lesson_cursor==index&&!entry.title.empty(),id+" selection");
        if(index%8==0)m.paint_lessons(dc);
        m.training_input(VK_RETURN,true,false);
        const auto start=[&] {
            check(m.practice_load.valid()&&m.lesson_active&&m.tutor,id+" starts loading");
            m.finish_practice(nullptr);
            check(m.training==Menu::TrainingView::practice&&!m.practice_paused&&
                  skullgirls::story_fold(m.current_stage().id)==skullgirls::story_fold(entry.world),id+" stage");
            for(unsigned side=0;side<2;++side) {
                check(m.fighters[side].size()==entry.teams[side].size(),id+" team size");
                for(unsigned slot=0;slot<m.fighters[side].size();++slot)
                    check(roster[m.fighters[side][slot]]==skullgirls::story_fold(entry.teams[side][slot]),id+" fighter");
            }
            bool objectives=false;
            for(unsigned tick=0;tick<120;++tick) {
                m.practice_tick();
                const auto& ui=m.tutor->lesson();
                check(m.tutor->error().empty()&&m.tutor->diagnostic().empty(),id+" "+m.tutor->error()+m.tutor->diagnostic());
                check(!ui.finished,id+" unexpected completion without input");
                if(ui.explaining) {
                    m.paint_lessons(dc);
                    m.practice_input(VK_RETURN,false);
                    check(!ui.explaining,id+" explanation did not close");
                    ++explanations;
                }
                if(!objectives&&!ui.rows.empty()) {
                    m.paint_lessons(dc);
                    objectives=true;
                }
            }
            check(objectives,id+" no objective rows after 120 ticks");
        };
        start();
        // Restart the first and last entry of each catalog. Every other entry
        // is entered once through the selector, including page boundaries.
        if(index==0||index+1==count) {
            std::weak_ptr<skullgirls::OriginalAi> previous=m.tutor;
            m.practice_input('R',false);
            check(previous.expired()&&m.lesson_cursor==index&&m.lesson_states.empty()&&!m.lesson_checkpoint,id+" retry");
            start();++restarts;
        }
        m.practice_input(VK_ESCAPE,false);
        check(m.training==Menu::TrainingView::lessons&&!m.lesson_active&&!m.tutor&&
              m.lesson_states.empty()&&!m.lesson_checkpoint&&m.lesson_cursor==index,id+" return to list");
        check(m.completed_lessons.empty()&&!m.lesson_save_failed&&!std::filesystem::exists(m.lesson_file()),
              id+" incomplete lesson saved progress");
        std::cout<<"START "<<id<<" ticks=120"<<std::endl;
        m.training_input(VK_DOWN,false,false);
    }
    check(m.lesson_cursor==0,kind+" list wraps to first entry");
    m.training_input(VK_ESCAPE,false,true);
    check(m.training==Menu::TrainingView::none&&m.selected==6,kind+" return to Training");
    const auto saved=skullgirls::read_audio_preferences(m.audio_preferences_file);
    check(saved.original_settings.at("OPT_STR_SPDIFFICULTY")=="Hard"&&
          m.audio_preferences.original_settings==saved.original_settings,kind+" retained settings");
    std::cout<<kind<<" starts="<<count<<" restarts="<<restarts<<" explanations="<<explanations<<std::endl;
}
void check_objective_scroll(Menu& m) {
    check(bool(m.lesson_hud),"Objective list loaded");
    auto& h=m.lesson_hud->state;
    const auto saved=h;
    h={};
    skullgirls::LessonProgress list{};
    list.rows={{"Filia_sLP_Button",0,0,true},{"Filia_sLK_Button",0,0,true},
               {"Filia_sMP_Button"},{"Filia_cMK_Button"}};
    list.max_rows=3;
    for(int i=0;i<120;++i)m.update_lesson_hud(list);
    for(int direction:{1,-1}) {
        list.first=direction>0?1:0;
        if(direction<0)list.rows.back().done=h.done.back()=true;
#ifdef _WIN32
        std::vector<Gdiplus::ARGB> mark;
        unsigned last_light=0;
#endif
        for(int tick=0;tick<7;++tick) {
            m.update_lesson_hud(list);
            check(h.first==(tick>=5?list.first:1-list.first) && h.direction==(tick>=6?0:direction),
                  "Shift one row in five ticks followed by a one-tick reset");
#ifdef _WIN32
            if(tick>=5)continue;
            Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);
            {
                Gdiplus::Graphics dc(&image);
                dc.Clear(Gdiplus::Color(0xff202020));
                m.paint_lesson_hud(dc,list);
            }
            // Sample the stripe beyond the label, so the fading letters
            // cannot affect this comparison.
            const auto stripe=[&](int y) {
                std::vector<Gdiplus::ARGB> pixels;
                for(int x=980;x<1150;x+=2) {
                    Gdiplus::Color color;
                    image.GetPixel(x,y,&color);pixels.push_back(color.GetValue());
                }
                return pixels;
            };
            const auto current=stripe(direction>0?214:290);
            if(!tick) {
                mark=current;
                check(std::any_of(mark.begin(),mark.end(),[](auto pixel){return ((pixel>>16)&255)>100;}),
                      "Completed row must draw the red strike");
            }
            check(current==mark,"The outgoing label fades independently of its strike");
            if(direction<0)check(stripe(174)==mark,"The arriving strike is visible throughout the shift");
            else {
                unsigned light=0;
                for(int y=312;y<337;y+=2)for(int x=770;x<925;x+=2) {
                    Gdiplus::Color color;
                    image.GetPixel(x,y,&color);
                    if(color.GetRed()>32)light+=color.GetRed()-32;
                }
                check(!tick?light==0:light>last_light,"The next objective fades in below the list");
                last_light=light;
            }
#endif
        }
    }
    list.first=1;m.update_lesson_hud(list);m.update_lesson_hud(list);
    list.first=0;++list.list_generation;
    for(auto& row:list.rows)row.done=false;
    m.update_lesson_hud(list);
    check(!h.first&&!h.direction&&!h.striking,"A same-size replacement cannot inherit a shift or a strike");
    h=saved;
}
void check_lesson_details(Menu& m) {
    check(bool(m.lesson_hud),"Lesson instruction panel loaded");
    auto& hud=*m.lesson_hud;
    auto saved=std::exchange(hud.state,{});
    skullgirls::LessonProgress page;
    page.details="BDahliaTut_SuperReloadDemo1_Cmd";
    for(int i=0;i<60;++i)m.update_lesson_hud(page);
    auto group=m.lesson_details_group(hud);
    auto& label=*skullgirls::OriginalCreditsScene::find(group,"DetailsLabel");
    const auto& font=hud.layout.scene.fonts.at(m.active_language=="jp"?38u:label.font);
    const auto text=skullgirls::original_credits_text(label.text);
    const auto visible=skullgirls::original_ui_glyphs(label,font,text).size();
    label.transform.height=100000.f;
    check(label.text!=page.details&&visible&&visible==skullgirls::original_ui_glyphs(label,font,text).size(),
          "The Super Reload instructions include the final command");
    const auto fitted=hud.state.details_scale;
    page.details.clear();m.update_lesson_hud(page);
    check(!hud.state.details_visible&&hud.state.details_scale==fitted,"Retain the fitted label through HideDetails");
    page.details="Movement Details";m.update_lesson_hud(page);
    check(hud.state.details_visible&&hud.state.details_scale==1.f,"Short instructions use the authored size");
    hud.state=std::move(saved);
}
void check_lesson_explanation_controls(Menu& m) {
    auto& ui=m.tutor->lesson();
    const bool explaining=ui.explaining;
    auto& keys=m.controls_profile.tables.keyboard[0];
    keys[8]={false,'Q'};keys[11]={false,'W'};
    // Exercise the modal overlay without advancing the teaching script.
    for(const auto key:{'Q','W'}) {
        ui.explaining=true;
        m.practice_input(key=='Q'?'A':'Z',false);
        check(ui.explaining,"Unmapped old accept key cannot dismiss a lesson explanation");
        m.practice_input(key,true);
        check(ui.explaining,"A held accept key cannot dismiss a new explanation");
        m.practice_input(key,false);
        check(!ui.explaining&&!m.practice_attack_edges[0],"Configured LP/LK dismisses only the explanation");
    }
    std::array<skullgirls::ControllerSample,2> pads{};
    const auto emit=[&](WPARAM key){m.practice_input(key,false);};
    ui.explaining=true;
    pads[0].connected=true;m.controller_frame(pads,true,emit);
    pads[0].buttons=1;m.controller_frame(pads,true,emit);
    check(!ui.explaining&&!m.practice_attack_edges[0],"Controller confirm dismisses the lesson without attacking");
    m.controller_frame(pads,true,emit);
    check(!m.controller_held[0]&&!m.practice_attack_edges[0],"Held controller confirm stays out of combat");
    pads[0]={};m.controller_frame(pads,true,emit);
    keys[8]={false,'R'};ui.explaining=true;
    check(m.lesson_retry_key()==VK_F6&&m.lesson_prompt(false).find(L"R")!=std::wstring::npos,
          "A bound R moves the lesson shortcut to F6");
    m.controls_key_event('R',true);m.practice_input('R',false);
    check(!ui.explaining&&!m.practice_load.valid(),"R assigned to LP confirms instead of restarting");
    m.practice_key(VK_LEFT,true);
    check(!m.practice_attack_edges[0]&&!(m.practice_keys_held[0]&0x3f0u),"Held confirm stays out of the next keyboard chord");
    m.practice_key('R',false);m.practice_key(VK_LEFT,false);keys[8]={false,'Q'};
    ui.explaining=explaining;
}
void check_lesson_catalog_controls(Menu& m) {
    if(!m.lesson_trials) {
        const auto lang=std::exchange(m.active_language,"jp");
        auto entry=m.lessons.front();entry.title="line1\nline2\nline3";
        check(m.lesson_title(entry)==L"line1line2line3","Single-line lesson names keep every line");
        m.active_language=lang;
        Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);Gdiplus::Graphics dc(&canvas);
        const std::wstring badge=L"ABGESCHLOSSEN!";
        const auto size=m.lesson_caption_size(dc,badge,20,156);
        check(m.settings_text_width(dc,badge.c_str(),size)<=156&&m.lesson_caption_size(dc,L"OK",20,156)==20,
              "Long completion labels fit the badge and short labels keep their size");
    }
    const bool prior=std::exchange(m.submenu,true);
    std::array<skullgirls::ControllerSample,2> pads{};pads[0].connected=true;
    const auto tap=[&](WPARAM key){
        if(m.accept_key_down(key,false))m.dispatch_menu_input(m.selection_key(key));
        m.controls_key_event(key,false);
    };
    const auto poll=[&](unsigned buttons){
        pads[0].buttons=buttons;m.controller_frame(pads,true,tap);m.tick_frontend();
    };
    poll(0);tap(VK_ESCAPE);poll(1);
    check(m.training==Menu::TrainingView::none,"Cancel plus pad A cannot reopen the catalog");
    poll(0);tap('A');poll(1);
    check(m.training==Menu::TrainingView::lessons&&!m.practice_load.valid(),
          "Keyboard and controller accept open the catalog without starting the first lesson");
    poll(0);tap(VK_DOWN);poll(0);
    check(m.lesson_cursor==1,"A fresh direction reaches the visible list");
    tap(VK_UP);poll(0);
    pads[0]={};poll(0);m.submenu=prior;
}
void check_lesson_completion(Menu& m) {
    const auto file=m.lesson_file();
    const auto id=m.lessons.at(m.lesson_cursor).script;
    check(m.lesson_save_failed&&m.lesson_progress.pending.count(id)&&!m.completed_lessons.count(id),
          "A failed completion write stays pending");
    const auto original=m.controls_profile;
    auto& p1=m.controls_profile.tables.keyboard[0];
    p1[8]={false,'Q'};p1[9]={false,'E'};p1[1]=p1[5]={false,'T'};
    m.controls_profile.tables.keyboard[1][14]={false,'J'};
    m.practice_input('A',false);m.practice_input('J',false);m.practice_input('Q',true);
    m.practice_input(VK_DOWN,false);m.practice_input('T',true);
    check(!m.practice_load.valid()&&m.lesson_active&&!m.lesson_end_cursor,
          "Unmapped, P2 and repeating keys cannot advance the lesson");
    m.practice_input('T',false);check(m.lesson_end_cursor==1,"Configured direction selects Play Again");
    m.practice_input(VK_UP,false);m.practice_input(VK_UP,false);
    check(m.lesson_end_cursor==3,"Lesson result selection wraps backwards");
    m.practice_input('T',false);check(!m.lesson_end_cursor,"Lesson result selection wraps forwards");
    const auto saved=m.completed_lessons;
    for(const auto& entry:m.lessons)m.completed_lessons.insert(entry.script);
    check(m.next_unfinished_lesson()==m.lessons.size(),"A complete catalog returns to the list");
    m.completed_lessons.erase(m.lessons[0].script);
    check(!m.next_unfinished_lesson(),"Next unfinished wraps to an earlier lesson");
    m.completed_lessons=saved;
    const auto next=m.lesson_cursor+2;
    m.completed_lessons.insert(m.lessons[next-1].script);
    m.practice_input('Q',false);
    check(m.practice_load.valid()&&m.lesson_cursor==next&&m.lesson_active&&m.lesson_save_failed,
          "Next skips completed entries and retains an unsaved result");
    m.finish_practice(nullptr);
    check(std::filesystem::remove(file)&&skullgirls::save_progress(file,"other-catalog-entry"),
          "Restore the isolated progress path with an unrelated record");
    m.tutor->lesson().explaining=true;
    m.practice_input('E',true);check(m.lesson_active,"Repeated cancel cannot leave a new explanation");
    m.practice_input('E',false);
    const auto records=skullgirls::read_progress(file);
    check(!m.lesson_active&&!m.lesson_save_failed&&m.lesson_progress.pending.empty()&&records.size()==2&&
          records.count(id)&&records.count("other-catalog-entry"),"Cancel retries the completion and preserves other progress");
    m.controls_profile=original;
}
#ifdef _WIN32
void route_snapshot(Menu& menu,const std::wstring& name,bool fight=false) {
    const auto directory=std::filesystem::path("gallery-routes-preview");std::filesystem::create_directories(directory);
    CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
    Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);
    {Gdiplus::Graphics dc(&image);if(fight)menu.paint_practice(dc);else menu.paint_story(dc);}
    check(image.Save((directory/name).c_str(),&png)==Gdiplus::Ok,"Save route preview");
}
#endif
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
        auto menu=std::make_unique<Menu>();auto& m=*menu;
        const auto directory=std::filesystem::absolute(argv[0]).parent_path()/"lesson-test"/
            std::to_string(std::chrono::steady_clock::now().time_since_epoch().count());
        std::filesystem::create_directories(directory);
        m.load(argv[1],directory/"preferences.ini");
        m.selected=6;
        auto open=[&](std::string name) {
            auto& entries=m.options[6];
            auto it=std::find_if(entries.begin(),entries.end(),[&](auto& entry){return entry.keyword==name;});
            check(it!=entries.end(),"Missing menu option "+name);
            m.cursor=std::size_t(it-entries.begin());m.activate_menu_option();
            check(m.training==Menu::TrainingView::lessons,"Open "+name);
            for(const auto& entry:m.lessons){
                check(std::any_of(m.stages.begin(),m.stages.end(),[&](const auto& stage){
                    return skullgirls::story_fold(stage.id)==skullgirls::story_fold(entry.world);
                }),"Stage for "+entry.script);
                for(const auto& team:entry.teams)for(const auto& fighter:team)
                    check(std::find(roster.begin(),roster.end(),skullgirls::story_fold(fighter))!=roster.end(),
                        "Fighter for "+entry.script);
            }
        };
        if(argc>2&&std::filesystem::path(argv[2])=="--objectives") {
            check_lesson_objectives(m);
        } else if(argc>2&&std::filesystem::path(argv[2])=="--all-starts") {
            m.audio_preferences.original_settings["OPT_STR_SPDIFFICULTY"]="Hard";
            m.save_original_settings();check(!m.audio_save_failed,"Seed isolated settings");
            open("Tutorials");audit_lesson_starts(m,false);
            open("Trials");audit_lesson_starts(m,true);
            std::cout<<"All 116 lesson starts checked, objective completion not exercised\n";
        } else {
        auto play=[&] {
            m.training_input(VK_RETURN,true,false);
            m.practice_load.get();m.training=Menu::TrainingView::practice;
            m.reset_practice();m.start_practice_intro();m.finish_practice_intro();
            for(int i=0;i<90;++i)m.practice_tick();
            auto& ui=m.tutor->lesson();
            check(!ui.rows.empty()&&!ui.finished,"Objectives loaded");
            if(m.lesson_trials)check_objective_scroll(m);
            else check_lesson_details(m);
            Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);
            Gdiplus::Graphics dc(&canvas);m.paint_lessons(dc);
            const auto original_keys=m.controls_profile.tables.keyboard[0];
            if(!m.lesson_trials)check_lesson_explanation_controls(m);
            if(ui.explaining)m.practice_input(VK_RETURN,false);
            for(int i=0;i<30;++i)m.practice_tick();
            m.practice_players[1].practice_x=m.practice_players[0].practice_x+100;
            // The very same binding must still reach combat once the prompt closes.
            const auto attack=m.lesson_trials?'A':'Q';
            m.practice_input(attack,false);m.practice_tick();m.practice_key(attack,false);
            m.controls_profile.tables.keyboard[0]=original_keys;
            bool credited=false;
            for(int i=0;i<90;++i){
                m.practice_tick();
                credited|=!ui.rows.empty()&&ui.rows.front().done;
            }
            std::cout<<"credited="<<credited<<" ";
            std::cout<<ui.rows.front().text<<" done="<<ui.rows.front().done<<" error="<<m.tutor->error()<<m.tutor->diagnostic()<<std::endl;
            check(credited,"Live attack earns credit");
            if(!m.lesson_trials) {
                for(unsigned step=1;step<=2;++step) {
                    auto tick=[&](unsigned count){while(count--)m.practice_tick();};
                    tick(100);
                    if(ui.explaining)m.practice_input(VK_RETURN,false);
                    tick(65);
                    auto& actor=m.practice_players[0];
                    m.practice_players[1].practice_x=actor.practice_x+85;
                    m.practice_input(step==1?VK_UP:VK_DOWN,false);
                    tick(10);
                    if(step==1){
                        m.practice_key(VK_UP,false);
                        check(actor.jump_height>0,"Jump start");
                        for(int i=0;i<90&&(actor.jump_velocity>=0||actor.jump_height>300);++i)tick(1);
                    }
                    m.practice_input('A',false);tick(1);m.practice_key('A',false);
                    tick(25);m.practice_key(VK_DOWN,false);tick(160);
                    check(ui.rows.at(step).done,"Live stance objective "+std::to_string(step));
                }
                check(ui.finished,"Basic Attacks reached the real completion event");
                m.paint_lessons(dc);
                check_lesson_completion(m);
            } else {
                check(!ui.rows.front().done,"Dropped combo resets credit");
                m.practice_input(VK_ESCAPE,false);
            }
            m.dispatch_menu_input('A');
            check(!m.lesson_active&&!m.practice_load.valid()&&m.training==Menu::TrainingView::lessons,
                  "A simultaneous accept cannot restart the lesson on exit");
            m.tick_frontend();
            m.training_input(VK_ESCAPE,false,true);
        };
        open("Tutorials");check(m.lessons.size()==44,"Tutorial catalog");
        check_lesson_catalog_controls(m);
        check(m.completed_lessons.empty(),"Fresh profile");
        check(std::filesystem::create_directory(m.lesson_file()),"Block only this fixture's lesson save path");
        m.lesson_cursor=2;play();
        open("Tutorials");
        check(m.completed_lessons.count(m.lessons[2].script)==1,"Reopen saved progress");
        m.training_input(VK_ESCAPE,false,true);
        open("Trials");check(m.lessons.size()==72,"Trial catalog");
        check(m.lesson_title(m.lessons[39])==m.lesson_text("BigBandTrials")+L"  /  "+m.lesson_text("Trial4"),
              "Trial titles combine both authored localization keys");
        check_lesson_catalog_controls(m);
        play();
        check_lesson_resources(m);
        check_lesson_transitions(m);
        m.selected=4;
        auto& options=m.options[4];
        auto find=[&](std::string name){
            auto it=std::find_if(options.begin(),options.end(),[&](auto& o){return o.keyword==name;});
            check(it!=options.end(),name);
            return std::size_t(it-options.begin());
        };
        auto& difficulty=options[find("Difficulty")];
        difficulty.choice=1;m.sync_difficulty(difficulty,true);
        check(m.story_cpu_difficulty()==3,"Hard difficulty reaches CPU");
        difficulty.choice=0;m.sync_difficulty(difficulty,false);
        check(difficulty.choice==1,"Single Player difficulty restored");
        const auto prefs=skullgirls::read_audio_preferences(directory/"preferences.ini");
        check(prefs.original_settings.at("OPT_STR_SPDIFFICULTY")=="Hard","Saved difficulty");
        m.cursor=find("CPUQuickMatch");m.activate_menu_option();
        check(m.cpu_quick_match&&m.local_versus,"CPU Quick Match selected");
        for(const auto name:{"filia","parasoul"}) {
            m.team_size[m.player]=1;
            m.training_input('A',true,false);
            m.fighter_cursor=int(std::find(roster.begin(),roster.end(),std::string_view(name))-roster.begin());
            m.training_input('A',true,false);
        }
        check(m.training==Menu::TrainingView::stage_select,"One player selects both teams");
        m.training_input(VK_RETURN,true,false);m.practice_load.get();
        m.training=Menu::TrainingView::practice;
        m.reset_practice();m.start_practice_intro();m.finish_practice_intro();
        bool active=false;
        for(int i=0;i<300;++i){m.practice_tick();active|=m.practice_keys_previous[1]!=0;}
        check(active&&m.original_cpu&&m.original_cpu->error().empty(),"Selected CPU takes action");
        m.practice_presentation.phase=Menu::PracticePresentation::Phase::results;
        m.practice_presentation.tick=60;m.versus_match.match_over=true;
        m.practice_input(VK_RETURN,false);
        check(m.cpu_quick_match&&!m.versus_match.match_over,"CPU rematch");
        m.leave_local_versus(false);
        check(!m.cpu_quick_match&&!m.original_cpu,"Exit clears CPU control");
        m.selected=6;
        auto activate=[&](const std::string& name){
            const auto& list=m.options[m.selected];
            const auto it=std::find_if(list.begin(),list.end(),[&](auto& o){return o.keyword==name;});
            check(it!=list.end(),name);
            m.cursor=std::size_t(it-list.begin());m.activate_menu_option();
        };
        activate("Challenges");
        check(m.challenge_list.size()==26&&m.training==Menu::TrainingView::challenges,"Challenge catalog");
        for(auto& choice:m.challenge_list) {
            check(std::any_of(m.stages.begin(),m.stages.end(),[&](auto& stage){return stage.id==choice.world;}),
                "Challenge stage "+choice.world);
        }
        for(unsigned tick=0;tick<55;++tick)m.challenge_tick();
        m.training_input(VK_DOWN,false,false);
        m.training_input(VK_RETURN,true,false);
        for(unsigned tick=0;tick<25;++tick)m.challenge_tick();
        check(m.training==Menu::TrainingView::challenges,"Challenge launch waits for its outro");
        m.challenge_tick();
        check(m.training==Menu::TrainingView::team_size,"Choose challenge team");
        m.team_size[0]=1;m.training_input('A',true,false);
        m.fighter_cursor=int(std::find(roster.begin(),roster.end(),std::string_view("filia"))-roster.begin());
        m.training_input('A',true,false);m.practice_load.get();
        m.training=Menu::TrainingView::practice;m.reset_practice();
        check(m.original_time_limit()==80&&m.team_size[1]==3&&m.hud_stats[1].life==21450&&
            m.practice_players[1].tension==5,"Music challenge uses configured rules");
        m.leave_arcade();
        m.selected=3;activate("Marie300%");
        check(m.story&&m.story->source==skullgirls::StoryPlayback::Source::extras&&
            m.story->phase==skullgirls::StoryPlayback::Phase::scene&&m.story->route.size()==4&&!m.arcade,
            "Marie 300% enters the original Extras intro route");
        check(m.story->route[1].file=="core/arcade/story/SquiglyvsTrollMarie.ini"&&
            m.story->route[1].progression_unlock=="StoryTroll","Extras TOC selects the marked Story fight");
        for(unsigned tick=0;m.story->text.empty()&&tick<300;++tick)m.story_tick();
#ifdef _WIN32
        route_snapshot(m,L"marie-intro.png");
#endif
        m.story_input(VK_RETURN,false);m.story_tick();
        check(m.story_error.empty()&&m.practice_load.valid(),"Intro reaches the authored boss encounter");
        m.finish_practice(nullptr);m.finish_practice_intro();
        check(m.practice_players[0].squigly&&m.practice_players[1].bossmarie&&
            m.hud_stats[1].life==75000&&m.original_time_limit()==99&&m.story_cpu_difficulty()==5&&
            m.story->encounter.teams[0][0].assist.empty(),
            "Marie 300% uses the original Nightmare override, standard clock and no loose-file assist");
        const auto settle=[&](unsigned loser) {
            m.hud_stats[loser].life=0;
            for(unsigned tick=0;tick<350;++tick) {
                m.practice_tick();
                if(m.practice_presentation.phase==Menu::PracticePresentation::Phase::results&&m.practice_presentation.tick>30)return;
            }
            throw std::runtime_error("Extras boss KO did not settle");
        };
        settle(0);m.story_tick();
        check(m.story->route_index==1&&!m.story_won()&&!std::filesystem::exists(m.progression_file()),
            "Losing cannot advance the Extras route or award the Gallery");
        m.practice_input(VK_RETURN,false);
        check(m.story_fight()&&m.hud_stats[1].life==75000&&!m.versus_match.match_over,"Extras defeat retries its same fight");
        m.finish_practice_intro();
        for(unsigned tick=0;tick<60;++tick)m.practice_tick();
        check(m.original_cpu&&m.original_cpu->error().empty(),"Marie 300% initializes the original boss AI");
#ifdef _WIN32
        route_snapshot(m,L"marie-fight.png",true);
#endif
        settle(1);m.story_tick();
        check(m.story->route_index==2&&m.story->phase==skullgirls::StoryPlayback::Phase::scene,
            "Boss victory reaches the original Extras ending");
        for(unsigned tick=0;m.story->text.empty()&&tick<300;++tick)m.story_tick();
        check(m.story->text_key=="Squigly Troll Ending 100","Original ending begins its first line over black");
        m.story_continue();
        for(unsigned tick=0;m.story->text.empty()&&tick<300;++tick)m.story_tick();
        check(m.story->text_key=="Squigly Troll Ending 200","Ending continues into its authored artwork");
#ifdef _WIN32
        route_snapshot(m,L"marie-ending.png");
#endif
        const auto records=skullgirls::read_progress_records(m.progression_file());
        check(records.size()==38&&records.at("StoryTroll")=="C"&&records.at("GalleryTroll")=="C"&&
            records.at("GalleryMarie_Story")=="C"&&!records.count("StorySquigly")&&!records.count("ArcadeSquigly"),
            "Marked victory persists Troll completion and all eighteen Gallery records without fabricated wins");
        m.story_input(VK_RETURN,false);
        check(m.credits_open()&&m.credits_from_story,"Extras ending reaches original credits");
        m.close_credits();m.story_tick();
        check(!m.story&&!m.arcade&&m.training==Menu::TrainingView::none&&m.selected==3,
            "Completing Extras credits returns to Extras");
        m.load_progression();m.persist_progression();
        check(skullgirls::read_progress_records(m.progression_file())==records&&m.progression_pending.empty(),"Unlock persists and is idempotent on reload");
        m.begin_story("filia",false,skullgirls::StoryPlayback::Source::gallery,"arcade/story/hatworks.ini");
        for(unsigned tick=0;tick<45;++tick)m.story_tick();
        check(m.story&&m.story->local_script_patches==1&&m.story->animation=="Parallax_00_01_02",
            "Gallery movie uses the installed script's scoped fallback animation");
#ifdef _WIN32
        route_snapshot(m,L"hatworks-fallback.png");
#endif
        for(unsigned tick=0;m.story&&tick<120;++tick)m.story_tick();
        check(!m.story&&skullgirls::read_progress_records(m.progression_file())==records,
            "A single Gallery movie returns without starting a fight or awarding completion");
        m.begin_story("filia",false,skullgirls::StoryPlayback::Source::gallery,"arcade/story/Filia_Legacy_Intro.ini");
        m.story_input(VK_ESCAPE,false);
        check(!m.story&&skullgirls::read_progress_records(m.progression_file())==records,"Cancelling a Gallery movie preserves progression");
        activate("Credits");
        check(m.credits_open()&&m.credits_playback&&!m.story&&!m.credits_from_story,
              "Extras credits opens its recovered handler without creating a story session");
        std::cout<<"Live lessons, progress, trials, Quick Match, challenges and credits passed\n";

        }
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
