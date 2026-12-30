#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
#include "combat_fixture.inc"

void check(bool value,const std::string& message){if(!value)throw std::runtime_error(message);}
#ifdef _MSC_VER
__declspec(noinline)
#else
__attribute__((noinline))
#endif
std::uint32_t replay_state_hash(const Menu& m) {
    auto state=m.capture_netplay_state();
    // Physical input waiting outside simulation differs during replay. Applied
    // previous input, fighter commands, HUD history and all simulation fields
    // remain in the existing logical checksum.
    state.held={};state.edges={};
    return Menu::online_state_checksum(state);
}
void roster_roundtrips(Menu& m,bool cpu=false) {
    constexpr const char* names[]={"filia","cerebella","peacock","parasoul","msfortune","painwheel",
        "valentine","double","squigly","bigband","fukua","eliza","beowulf","robofortune","annie","umbrella","blackdahlia","marie"};
    for(const auto* name:names)if(std::string_view(name)!="filia")load_combat_data(m,name);
    std::uint64_t total_frames=0;unsigned matches=0;
    for(unsigned lead=0;lead<18;++lead)for(unsigned members=1;members<=3;++members) {
        m.replay_stop();m.local_versus=true;m.cpu_quick_match=cpu;m.versus_match={};
        m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges=m.controller_held={};
        for(unsigned side=0;side<2;++side) {
            m.fighters[side].clear();m.locked_colors[side].clear();m.team_size[side]=int(members);
            for(unsigned slot=0;slot<members;++slot){m.fighters[side].push_back(character(names[(lead+side*9+slot*5)%18]));m.locked_colors[side].push_back(0);}
        }
        m.training_rng_state=321+lead*17+members;m.training_random.seed(765+lead*19+members);
        m.intro_loading_keys={16,64};m.reset_practice();m.start_practice_intro();
        check(m.replay_record.has_value(),"Roster recording starts");
        std::vector<std::uint32_t> hashes;unsigned ticks=0,combat=0,writes=0;
        while(m.replay_record&&ticks++<30000) {
            m.practice_keys_held={};m.practice_attack_edges={};
            if(m.practice_presentation.phase==Menu::PracticePresentation::Phase::none) {
                for(unsigned side=0;side<2;++side) {
                    // Approach, attack, call each reserve and tag. These are
                    // ordinary inputs, not direct mutation of fighter state.
                    const unsigned phase=combat%300;
                    m.practice_keys_held[side]=phase<40?(side?1:2):0;
                    if(phase==70&&members>1)m.practice_keys_held[side]=16|256;
                    else if(phase==140&&members>2)m.practice_keys_held[side]=32|128;
                    else if(phase==210&&members>1)m.practice_keys_held[side]=32|256;
                    else if(combat%43==side*11)m.practice_attack_edges[side]=16u<<((combat/43+side)%6);
                }
                ++combat;
            }
            m.practice_tick();hashes.push_back(replay_state_hash(m));
            if(cpu&&m.original_cpu)writes+=unsigned(m.original_cpu->writes().size());
        }
        check(ticks<30000&&m.replay_save_error.empty(),"Roster round settles and saves: "+m.replay_save_error);
        const auto saved=skullgirls::read_replay_file(m.replay_directory(),m.replay_last_saved);
        check(hashes.size()==saved.round.frames.size(),"Roster recording contains every simulation frame");
        m.replay_install(saved);m.reset_practice();m.start_practice_intro();
        for(unsigned frame=0;frame<hashes.size();++frame) {
            m.practice_tick();check(replay_state_hash(m)==hashes[frame],"Roster playback diverged: "+std::string(names[lead])+" team "+std::to_string(members)+" frame "+std::to_string(frame));
        }
        check(m.replay_finished,"Roster replay reaches its recorded end");
        m.replay_controls.checkpoint_action=3;m.replay_apply_actions();
        while(!m.replay_finished){const auto frame=m.replay_simulation_frame-1;m.practice_tick();check(replay_state_hash(m)==hashes.at(frame),"Roster checkpoint rewind diverged");}
        total_frames+=hashes.size();++matches;
        std::cout<<(cpu?"REPLAY_CPU ":"REPLAY_ROSTER ")<<names[lead]<<' '<<members<<" PASS "<<hashes.size();
        if(cpu)std::cout<<" writes="<<writes;
        std::cout<<'\n'<<std::flush;
    }
    std::cout<<(cpu?"Replay CPU roster: ":"Replay roster: ")<<matches<<" completed record/playback/rewind rounds, "<<total_frames<<" recorded frames\n";
    m.replay_stop();
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc!=2&&!(argc==3&&(std::filesystem::path(argv[2])=="--roster"||std::filesystem::path(argv[2])=="--cpu")))return 2;
    Gdiplus::GdiplusStartupInput init;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&init,nullptr);int result=0;
    try {
        const auto directory=std::filesystem::absolute("replay-test")/std::to_string(Menu::Clock::now().time_since_epoch().count());
        std::filesystem::create_directories(directory);auto menu=std::make_unique<Menu>();auto& m=*menu;
        m.load(argv[1],directory/"preferences.ini");m.load_movement_frames();m.load_robofortune();m.load_practice_effects();
        check(!m.replay_record_enabled,"Ordinary fixtures do not automatically write into the user's data directory");
        m.enable_replay_recording();m.begin_local_versus();m.training=Menu::TrainingView::practice;
        const auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
        m.fighters[0]={id("filia")};m.fighters[1]={id("robofortune")};m.locked_colors[0]=m.locked_colors[1]={0};
        m.stage_selection.resolved=0;m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={400,1250};
        m.audio_preferences.original_settings["OPT_INT_OFFLINE_FRAME_DELAY"]="2";
        m.training_rng_state=1234567;m.training_random.seed(7654321);m.practice_intro_cycle=7;m.practice_win_cycle=3;
        m.reset_practice();m.start_practice_intro();
        check(m.replay_record.has_value(),"Starting a versus round starts recording: "+m.replay_save_error);
        const auto version=m.replay_record->metadata.version;
        check(skullgirls::compare_replay_version(version,m.replay_identity.version())==skullgirls::ReplayCompatibility::same,
            "Offline recording identifies this source build and installed data");
        const auto seeds=m.replay_record->metadata.random;
        std::vector<std::uint32_t> recorded_hashes;
        const auto tick=[&]{const bool recording=m.replay_record.has_value()&&!m.practice_paused;m.practice_tick();if(recording)recorded_hashes.push_back(replay_state_hash(m));};
        unsigned ticks=0;while(m.practice_presentation.phase!=Menu::PracticePresentation::Phase::none&&ticks++<5000)tick();
        check(ticks&&ticks<5000&&m.replay_record->round.frames.size()>0,"Intro frames are recorded before ordinary input sampling");
        m.practice_keys_held[0]=3;m.practice_attack_edges[0]=16;tick();
        m.practice_keys_held={};m.practice_attack_edges={};for(unsigned i=0;i<4;++i)tick();
        check(std::any_of(m.replay_record_host.frames.begin(),m.replay_record_host.frames.end(),[](const auto& frame){return frame.inputs[0].held==3&&frame.inputs[0].edges==16;}),"Applied delayed input preserves opposite directions and released queued edges");
        const auto count=m.replay_record->round.frames.size();m.practice_paused=true;
        for(unsigned i=0;i<3;++i)tick();check(m.replay_record->round.frames.size()==count,"Pause does not add simulation frames");m.practice_paused=false;
        // Force an actual filesystem failure at the next settled-round save.
        std::ofstream(m.replay_directory())<<"fixture obstruction";
        unsigned combat_ticks=0;
        while(m.replay_record&&ticks++<30000) {
            // Exercise applied movement and attacks in the saved timeline,
            // including recovery, hitstop and input history at checkpoints.
            for(unsigned side=0;side<2;++side) {
                m.practice_keys_held[side]=combat_ticks<80?(side?1:2):0;
                m.practice_attack_edges[side]=combat_ticks%83==side*17?(16u<<(combat_ticks/83%6)):0;
            }
            ++combat_ticks;tick();
        }
        check(ticks<30000&&m.versus_match.round_awarded,"Recorded ordinary round reaches settled timeout/KO");
        check(m.replay_pending.size()==1&&!m.replay_save_error.empty()&&!m.replay_last_saved,"Failed save retains the completed round");
        std::filesystem::remove(m.replay_directory());m.replay_retry_saves();
        check(m.replay_pending.empty()&&m.replay_save_error.empty()&&m.replay_last_saved==1,"Retained recording saves after the obstruction is removed");
        const auto saved=skullgirls::read_replay_file(m.replay_directory(),1);const auto host=skullgirls::read_replay_host(saved.round.trailer,saved.round.frames.size());
        check(saved.metadata.version==version,"Failed save and retry preserve the recording identity");
        check(host&&host->initial.intro_cycle==7&&host->initial.win_cycle==3&&saved.metadata.random==seeds,"Saved round retains pre-intro state and RNGs");
        check(saved.metadata.fight.teams[0][0].name=="filia"&&saved.metadata.fight.teams[1][0].name=="robofortune","Saved setup describes the actual fighters");
        std::cout<<"Recorded "<<saved.round.frames.size()<<" simulation frames, including intro and settled result; retry preserved "<<saved.round.trailer.size()<<" trailer bytes\n";
        check(recorded_hashes.size()==saved.round.frames.size(),"Every recorded frame has a simulation observation");
        m.replay_install(saved);m.reset_practice();m.start_practice_intro();
        for(std::size_t frame=0;frame<recorded_hashes.size();++frame) {
            m.practice_tick();const auto actual=replay_state_hash(m);
            check(actual==recorded_hashes[frame],"Record/playback diverged at frame "+std::to_string(frame)+": "+std::to_string(recorded_hashes[frame])+" vs "+std::to_string(actual));
        }
        check(m.replay_finished&&!m.replay_record&&skullgirls::list_replays(m.replay_directory()).size()==1,"Replay finishes without recording itself");
        const auto end_hash=replay_state_hash(m);m.practice_tick();check(replay_state_hash(m)==end_hash,"Completed host replay holds its final state");
        m.replay_controls.checkpoint_action=3;m.replay_apply_actions();
        check(!m.replay_finished&&m.replay_cursor<int(recorded_hashes.size()),"Rewind restores a live simulation checkpoint");
        while(!m.replay_finished){const auto frame=m.replay_simulation_frame-1;m.practice_tick();check(replay_state_hash(m)==recorded_hashes.at(frame),"Replayed checkpoint diverged at frame "+std::to_string(frame));}
        std::cout<<"Playback and checkpoint rewind match recorded logical state on every frame\n";
        m.replay_install(saved);m.reset_practice();m.start_practice_intro();
        while(m.practice_presentation.phase!=Menu::PracticePresentation::Phase::none)m.practice_tick();
        for(unsigned i=0;i<50;++i)m.practice_tick();
        const auto branch_frame=m.replay_simulation_frame,branch_hash=replay_state_hash(m);
        m.replay_controls.takeover_side=true;m.replay_controls.takeover_action=1;m.replay_apply_actions();
        for(unsigned i=0;i<71;++i){m.practice_keys_held={};m.practice_attack_edges={};m.practice_tick();check(m.replay_simulation_frame==branch_frame&&replay_state_hash(m)==branch_hash,"Takeover lead-in freezes simulation");}
        m.practice_keys_held={0,1};m.practice_attack_edges={0,16};m.practice_tick();
        check(m.replay_simulation_frame==branch_frame+1&&m.practice_keys_previous[1]==1&&
            m.practice_keys_previous[0]==host->frames.at(branch_frame-1).inputs[0].held,"Takeover replaces only the selected side's recorded input");
        m.replay_controls.takeover_action=1;m.replay_apply_actions();
        check(m.replay_simulation_frame==branch_frame&&replay_state_hash(m)==branch_hash&&m.replay_controls.takeover_ticks==2232,"Takeover restart restores its branch point and timer");
        m.replay_controls.takeover_action=2;m.replay_apply_actions();
        check(!m.replay_controls.has_takeover&&replay_state_hash(m)==branch_hash,"Clearing takeover restores recorded simulation");
        for(unsigned i=0;i<150;++i){const auto frame=m.replay_simulation_frame-1;m.practice_tick();check(replay_state_hash(m)==recorded_hashes.at(frame),"Playback after takeover clear matches recorded state");}
        std::cout<<"Takeover lead-in, selected-side input, restart and clear pass\n";
        auto native=saved;native.round.trailer.clear();native.metadata.transitions[0][0]=0;
        m.replay_install(native);check(m.configured_assist(0,0)&&m.configured_assist(0,0)->move==m.filia_move_table.assists.at(0).move,"Native replay binds assist-header ordinal to installed move");
        native.metadata.invalid_transitions[0][0]=true;m.replay_install(native);
        check(m.configured_assist(0,0)->move==0&&m.practice_assist_move(0,0).move==-1,"Invalid Filia replay assist does not become an Updo");
        const auto rejected_setup=[&](auto bad){bool rejected=false;try{m.replay_install(std::move(bad));}catch(const std::runtime_error&){rejected=true;}check(rejected,"Invalid setup is rejected before replacing the replay");};
        auto bad=saved;bad.metadata.fight.teams[0].push_back(bad.metadata.fight.teams[0][0]);rejected_setup(bad);
        bad=saved;bad.metadata.fight.teams[0][0].name="bossmarie";rejected_setup(bad);
        bad=saved;bad.metadata.fight.teams[0][0].color=65535;rejected_setup(bad);
        bad=saved;bad.metadata.fight.world="uninstalled-stage";rejected_setup(bad);
        bad=saved;bad.round.frames.clear();rejected_setup(bad);
        std::cout<<"Installed assists and invalid team, palette, stage and empty-round rejection pass\n";
        m.replay_stop();
        m.reset_practice();m.start_practice_intro();m.practice_tick();m.leave_local_versus(false);
        check(!m.replay_record&&skullgirls::list_replays(m.replay_directory())==std::vector<unsigned>{1},"Abandoning a round does not publish an incomplete replay");
        m.local_versus=true;m.replay_playing=true;m.reset_practice();m.start_practice_intro();
        check(!m.replay_record,"Replay playback cannot recursively record itself");
        if(argc==3)roster_roundtrips(m,std::filesystem::path(argv[2])=="--cpu");
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
