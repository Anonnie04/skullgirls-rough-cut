#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>

void check(bool value,const std::string& message){if(!value)throw std::runtime_error(message);}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc!=2)return 2;
    Gdiplus::GdiplusStartupInput init;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&init,nullptr);int result=0;
    try {
        const auto directory=std::filesystem::absolute("replay-test")/std::to_string(Menu::Clock::now().time_since_epoch().count());
        std::filesystem::create_directories(directory);auto menu=std::make_unique<Menu>();auto& m=*menu;
        m.load(argv[1],directory/"preferences.ini");m.load_movement_frames();m.load_robofortune();m.load_practice_effects();
        check(!m.replay_record_enabled,"Ordinary fixtures do not automatically write into the user's data directory");
        m.replay_record_enabled=true;m.begin_local_versus();m.training=Menu::TrainingView::practice;
        const auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
        m.fighters[0]={id("filia")};m.fighters[1]={id("robofortune")};m.locked_colors[0]=m.locked_colors[1]={0};
        m.stage_selection.resolved=0;m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={400,1250};
        m.audio_preferences.original_settings["OPT_INT_OFFLINE_FRAME_DELAY"]="2";
        m.training_rng_state=1234567;m.training_random.seed(7654321);m.practice_intro_cycle=7;m.practice_win_cycle=3;
        m.reset_practice();m.start_practice_intro();
        check(m.replay_record.has_value(),"Starting a versus round starts recording: "+m.replay_save_error);
        const auto seeds=m.replay_record->metadata.random;
        unsigned ticks=0;while(m.practice_presentation.phase!=Menu::PracticePresentation::Phase::none&&ticks++<5000)m.practice_tick();
        check(ticks&&ticks<5000&&m.replay_record->round.frames.size()>0,"Intro frames are recorded before ordinary input sampling");
        m.practice_keys_held[0]=3;m.practice_attack_edges[0]=16;m.practice_tick();
        m.practice_keys_held={};m.practice_attack_edges={};for(unsigned i=0;i<4;++i)m.practice_tick();
        check(std::any_of(m.replay_record_host.frames.begin(),m.replay_record_host.frames.end(),[](const auto& frame){return frame.inputs[0].held==3&&frame.inputs[0].edges==16;}),"Applied delayed input preserves opposite directions and released queued edges");
        const auto count=m.replay_record->round.frames.size();m.practice_paused=true;
        for(unsigned i=0;i<3;++i)m.practice_tick();check(m.replay_record->round.frames.size()==count,"Pause does not add simulation frames");m.practice_paused=false;
        // Force an actual filesystem failure at the next settled-round save.
        std::ofstream(m.replay_directory())<<"fixture obstruction";
        while(m.replay_record&&ticks++<30000)m.practice_tick();
        check(ticks<30000&&m.versus_match.round_awarded,"Recorded ordinary round reaches settled timeout/KO");
        check(m.replay_pending.size()==1&&!m.replay_save_error.empty()&&!m.replay_last_saved,"Failed save retains the completed round");
        std::filesystem::remove(m.replay_directory());m.replay_retry_saves();
        check(m.replay_pending.empty()&&m.replay_save_error.empty()&&m.replay_last_saved==1,"Retained recording saves after the obstruction is removed");
        const auto saved=skullgirls::read_replay_file(m.replay_directory(),1);const auto host=skullgirls::read_replay_host(saved.round.trailer,saved.round.frames.size());
        check(host&&host->initial.intro_cycle==7&&host->initial.win_cycle==3&&saved.metadata.random==seeds,"Saved round retains pre-intro state and RNGs");
        check(saved.metadata.fight.teams[0][0].name=="filia"&&saved.metadata.fight.teams[1][0].name=="robofortune","Saved setup describes the actual fighters");
        std::cout<<"Recorded "<<saved.round.frames.size()<<" simulation frames, including intro and settled result; retry preserved "<<saved.round.trailer.size()<<" trailer bytes\n";
        m.reset_practice();m.start_practice_intro();m.practice_tick();m.leave_local_versus(false);
        check(!m.replay_record&&skullgirls::list_replays(m.replay_directory())==std::vector<unsigned>{1},"Abandoning a round does not publish an incomplete replay");
        m.local_versus=true;m.replay_playing=true;m.reset_practice();m.start_practice_intro();
        check(!m.replay_record,"Replay playback cannot recursively record itself");
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
