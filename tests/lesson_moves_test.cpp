#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
void check(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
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
        auto play=[&] {
            m.training_input(VK_RETURN,true,false);
            m.practice_load.get();m.training=Menu::TrainingView::practice;
            m.reset_practice();m.start_practice_intro();m.finish_practice_intro();
            for(int i=0;i<90;++i)m.practice_tick();
            auto& ui=m.tutor->lesson();
            check(!ui.rows.empty()&&!ui.finished,"Objectives loaded");
            Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);
            Gdiplus::Graphics dc(&canvas);m.paint_lessons(dc);
            if(ui.explaining)m.practice_input(VK_RETURN,false);
            for(int i=0;i<30;++i)m.practice_tick();
            m.practice_players[1].practice_x=m.practice_players[0].practice_x+100;
            m.practice_input('A',false);m.practice_tick();m.practice_key('A',false);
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
                check(ui.finished&&!m.lesson_save_failed,"Lesson completed and saved");
            } else check(!ui.rows.front().done,"Dropped combo resets credit");

            m.practice_input(VK_ESCAPE,false);
            check(!m.lesson_active&&m.training==Menu::TrainingView::lessons,"Leave lesson");
            m.training_input(VK_ESCAPE,false,true);
        };
        open("Tutorials");check(m.lessons.size()==44,"Tutorial catalog");
        check(m.completed_lessons.empty(),"Fresh profile");
        m.lesson_cursor=2;play();
        open("Tutorials");
        check(m.completed_lessons.count(m.lessons[2].script)==1,"Reopen saved progress");
        m.training_input(VK_ESCAPE,false,true);
        open("Trials");check(m.lessons.size()==72,"Trial catalog");
        play();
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
        m.training_input(VK_DOWN,false,false);
        m.training_input(VK_RETURN,true,false);
        check(m.training==Menu::TrainingView::team_size,"Choose challenge team");
        m.team_size[0]=1;m.training_input('A',true,false);
        m.fighter_cursor=int(std::find(roster.begin(),roster.end(),std::string_view("filia"))-roster.begin());
        m.training_input('A',true,false);m.practice_load.get();
        m.training=Menu::TrainingView::practice;m.reset_practice();
        check(m.original_time_limit()==80&&m.team_size[1]==3&&m.hud_stats[1].life==21450&&
            m.practice_players[1].tension==5,"Music challenge uses configured rules");
        m.leave_arcade();
        m.selected=3;activate("Marie300%");
        m.practice_load.get();m.training=Menu::TrainingView::practice;m.reset_practice();
        check(m.practice_players[0].squigly&&m.practice_players[1].bossmarie&&
            m.hud_stats[1].life==75000&&m.original_time_limit()==99&&m.story_cpu_difficulty()==3,
            "Extras uses the standard clock and the selected difficulty for Marie 300%");
        m.practice_presentation.phase=Menu::PracticePresentation::Phase::results;
        m.practice_presentation.tick=60;m.versus_match.match_over=true;m.versus_match.wins[0]=1;
        m.practice_input(VK_RETURN,false);
        check(m.challenge_match()&&m.hud_stats[1].life==75000&&!m.versus_match.match_over,"Challenge rematch");
        m.leave_arcade();activate("Credits");
        check(m.credits_open()&&m.credits_playback&&!m.story&&!m.credits_from_story,
              "Extras credits opens its recovered handler without creating a story session");
        std::cout<<"Live lessons, progress, trials, Quick Match, challenges and credits passed\n";

    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
