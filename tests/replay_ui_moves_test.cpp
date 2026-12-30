#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include "loading_audio_probe.hpp"
#include <iostream>

void check(bool value,const std::string& message){if(!value)throw std::runtime_error(message);}
#ifdef _MSC_VER
__declspec(noinline)
#else
__attribute__((noinline))
#endif
std::uint32_t state_hash(const Menu& m){auto s=m.capture_netplay_state();s.held={};s.edges={};return Menu::online_state_checksum(s);}
void capture(Menu& m,const char* name) {
#ifdef _WIN32
    std::filesystem::create_directories("replay-preview");
    const CLSID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
    Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&image);m.paint(dc);}
    if(std::string_view(name)=="paused"){
        std::set<unsigned> colors;
        // Sample the playfield below the pause notice and above the hints.
        for(int y=240;y<620;y+=24)for(int x=48;x<1240;x+=24){
            Gdiplus::Color pixel;
            check(image.GetPixel(x,y,&pixel)==Gdiplus::Ok,"Read paused playfield");
            colors.insert(pixel.GetValue());
        }
        check(colors.size()>=32,"Paused replay retains the stage after the opening flash");
    }
    check(image.Save((std::filesystem::path("replay-preview")/(std::string(name)+".png")).c_str(),&png,nullptr)==Gdiplus::Ok,"Capture replay presentation");
#endif
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc!=2)return 2;
    Gdiplus::GdiplusStartupInput init;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&init,nullptr);int result=0;
    try {
        const auto directory=std::filesystem::absolute("replay-ui-test")/std::to_string(Menu::Clock::now().time_since_epoch().count());
        std::filesystem::create_directories(directory);auto menu=std::make_unique<Menu>();auto& m=*menu;m.load(argv[1],directory/"preferences.ini");
        m.enable_replay_recording();
        m.title_visible=false;m.entering_menu=false;m.selected=3;m.submenu=true;
        const auto action=std::find_if(m.options[3].begin(),m.options[3].end(),[](const auto& r){return r.keyword=="Replay Theater";});
        check(action!=m.options[3].end(),"Installed Extras replay action");m.cursor=std::size_t(action-m.options[3].begin());m.activate_menu_option();
        check(m.replay_menu_open&&m.replay_numbers.empty()&&m.replay_menu_error.empty(),"Empty replay browser is reachable");capture(m,"empty");
        m.replay_input(VK_ESCAPE,false);m.replay_control_frame(0);check(!m.replay_menu_open&&m.selected==3,"Cancel returns to Extras");
        skullgirls::ReplayFile seed;seed.metadata.version="different-original-version";seed.metadata.fight.world=m.stages.at(0).id;seed.metadata.fight.rounds=3;seed.metadata.fight.seconds=99;
        for(unsigned side=0;side<2;++side){const std::string name=side?"robofortune":"filia";const auto id=std::find(roster.begin(),roster.end(),name)-roster.begin();seed.metadata.fight.teams[side].push_back({name,m.palettes.at(id).at(0).number});}
        seed.metadata.random={12345,6789};seed.round.frames.resize(1);skullgirls::ReplayHostData host;host.frames.resize(1);seed.round.trailer=skullgirls::write_replay_host(host);
        check(skullgirls::save_replay_file(m.replay_directory(),seed)==1,"Seed original-version pair saved");
        m.activate_menu_option();check(m.replay_preview&&m.replay_preview->version==seed.metadata.version&&m.replay_version_warning(),"Different version warns and remains selectable");capture(m,"version-warning");
        auto audio=std::make_shared<LoadingAudioProbe>();m.audio=audio;
        m.replay_control_frame(16);check(m.practice_load.valid()&&m.replay_ui_active&&!m.replay_menu_open,"Accept begins asynchronous replay loading");
        check(m.stage_selection.resolved==0,"Replay stage survives start_practice confirmation");
        m.replay_input(VK_RETURN,false);m.replay_control_frame(0);
        check(!m.replay_enter,"Enter during loading cannot pause the first frame");
        m.replay_input(VK_ESCAPE,false);m.replay_control_frame(0);check(m.replay_exit_after_load,"Cancel waits for the asset worker");
        m.practice_load.wait();check(m.tick_host_frontend(nullptr)&&m.replay_menu_open&&!m.replay_playing,
                                     "Loading cancellation safely returns to browser");
        check(audio->announcements.empty()&&audio->tracks==std::vector<std::string>{"menu_intro"},
              "Loading cancellation does not start stage audio or an intro");
        m.replay_load_selected();m.practice_load.wait();m.finish_practice(nullptr);
        check(m.replay_playing&&m.training==Menu::TrainingView::practice,"Replay loads actual stage and fighter resources");
        check(audio->announcements==std::vector<std::string>{"MatchIntro"}&&audio->tracks.size()==2&&
              audio->tracks.back()!="menu_intro","The next replay starts its intro exactly once");
        m.audio.reset();
        // Record a new round in the real loaded geometry, then reload it through
        // the same Extras/asset-loading path and compare every simulated frame.
        m.replay_stop();m.versus_match={};m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};
        m.reset_practice();m.start_practice_intro();std::vector<std::uint32_t> hashes;unsigned ticks=0;
        while(m.replay_record&&ticks++<30000){m.practice_tick();hashes.push_back(state_hash(m));}
        check(ticks<30000&&m.replay_last_saved==2&&m.replay_save_error.empty(),"Actual-stage round is saved");
        m.replay_return_to_browser();m.replay_selection=1;m.replay_refresh_preview();capture(m,"saved-round");
        check(m.replay_preview&&!m.replay_version_warning(),"A local recording has a verified matching identity");
        m.replay_load_selected();m.practice_load.wait();m.finish_practice(nullptr);
        for(unsigned frame=0;frame<hashes.size();++frame){m.practice_tick();check(state_hash(m)==hashes[frame],"Menu-loaded round diverged at frame "+std::to_string(frame));}
        check(m.replay_finished&&skullgirls::list_replays(m.replay_directory()).size()==2,"Menu playback completes without recording itself");capture(m,"complete");
        std::array<skullgirls::ControllerSample,2> pads{};
        const auto pulse=[&](WPARAM code){
            check(m.accept_key_down(code,false)&&m.replay_input(code,false),"Replay receives mapped keyboard press");
            m.controls_key_event(code,false);m.replay_input(code,false,false);
        };
        const auto poll=[&](){m.controller_frame(pads,true,[](WPARAM){});m.tick_frontend();};
        const auto tap=[&](WPARAM code){pulse(code);poll();};
        tap('A');check(m.replay_controls.hitbox_display,"A tap between polls toggles hitboxes");
        tap('A');check(!m.replay_controls.hitbox_display,"A second short tap on the next poll toggles back");
        tap('S');check(m.replay_controls.hide_hud,"Short MP toggles the HUD");tap('S');
        const auto key=[&](unsigned action,unsigned side=0){const auto code=m.controls_profile.tables.keyboard[m.controls_profile.keyboard_slots[side]][action].code;
            m.controls_key_event(code,true);m.replay_input(code,false);m.controller_frame(pads,true,[](WPARAM){});
            m.controls_key_event(code,false);m.replay_input(code,false,false);m.controller_frame(pads,true,[](WPARAM){});};
        key(8);check(m.replay_controls.hitbox_display&&m.training_value("OPT_STR_HITBOXES")==1,"Configured LP controls hitboxes");
        key(11,1);check(m.replay_controls.input_display&&m.training_value("OPT_STR_INPUT_DISPLAY")==3,"Second player's configured LK controls input display");
        key(9);check(m.replay_controls.hide_hud,"Configured MP hides HUD");
        key(12);check(m.practice_speed()==25,"Configured MK selects quarter speed");
        key(10);check(!m.replay_finished&&m.replay_simulation_frame<hashes.size(),"Configured HP rewinds the completed round");
        capture(m,"controls");
        const auto frame=m.replay_simulation_frame;m.replay_controls.speed=3;m.replay_presentation_tick();
        check(m.replay_simulation_frame>frame&&m.replay_simulation_frame<=frame+5&&state_hash(m)==hashes.at(m.replay_simulation_frame-2),"Fast-forward consumes original skipped presentations without changing state");
        m.replay_controls.speed=0;
        while(!m.replay_finished)m.practice_tick();
        m.replay_control_frame(1024);check(!m.replay_finished&&m.replay_simulation_frame==1,"Start restarts a completed replay");m.replay_control_frame(0);
        while(m.practice_presentation.phase!=Menu::PracticePresentation::Phase::none)m.practice_tick();
        // The first active tick still carries frame zero of the Showtime
        // animation. Check that pause holds this frame, then let it finish.
        m.replay_control_frame(1024);m.replay_control_frame(0);
        check(m.practice_paused,"Configured Start pauses playback");capture(m,"paused-at-start");
        const auto opening_frame=m.replay_simulation_frame,opening_hash=state_hash(m);
        for(unsigned i=0;i<8;++i)m.replay_presentation_tick();
        check(m.replay_simulation_frame==opening_frame&&state_hash(m)==opening_hash,"Paused opening stays frozen");
        m.replay_control_frame(1024);m.replay_control_frame(0);
        for(unsigned i=0;i<600&&m.combat_presentation.match_start.visible();++i)m.practice_tick();
        check(!m.combat_presentation.match_start.visible()&&!m.replay_finished,"Showtime clears during playback");
        m.replay_control_frame(1024);m.replay_control_frame(0);
        check(m.practice_paused,"Pause during active gameplay");capture(m,"paused");
        const auto paused_frame=m.replay_simulation_frame;
        const auto paused_hash=state_hash(m);
        for(unsigned i=0;i<60;++i)m.replay_presentation_tick();
        check(m.replay_simulation_frame==paused_frame&&state_hash(m)==paused_hash,"Paused replay does not advance");
        m.replay_control_frame(1024);m.replay_control_frame(0);check(!m.practice_paused,"Configured Start resumes playback");
        key(12);check(m.practice_speed()==25,"Takeover starts at quarter speed");
        const auto branch=m.replay_simulation_frame,hash=state_hash(m);
        m.replay_control_frame(2050);check(m.replay_controls.has_takeover&&m.replay_controls.takeover_side,"Right+Select starts P2 takeover");
        m.replay_control_frame(2);for(unsigned i=0;i<72;++i)m.practice_tick();
        check(m.replay_simulation_frame==branch+1&&m.practice_keys_previous[1]==2,"First player's physical controls drive selected P2 during takeover");
        for(unsigned i=0;i<60;++i)m.practice_tick();capture(m,"takeover");
        // At 25%, four host input polls can occur before the next simulation tick.
        key(8);key(9);tap('D');m.replay_presentation_tick();
        check(!m.replay_applied_inputs[1].held&&m.replay_applied_inputs[1].attack_edges==(16u|32u|64u),
            "Takeover keeps queued LP and MP and an HP tapped between polls without holding them");
        m.replay_presentation_tick();
        check(!m.replay_applied_inputs[1].attack_edges,"Each takeover tap is consumed exactly once");
        key(8);m.replay_control_frame(1024);m.replay_control_frame(0);key(9);
        m.replay_control_frame(1024);m.replay_control_frame(0);m.replay_presentation_tick();
        check(!m.replay_applied_inputs[1].attack_edges,"Pausing clears pending taps and ignores taps during pause");
        m.replay_control_frame(2048);for(unsigned i=0;i<54;++i)m.replay_control_frame(2048);
        check(!m.replay_controls.has_takeover&&m.replay_simulation_frame==branch&&state_hash(m)==hash,"Holding Select restores the recorded branch");
        m.replay_input(VK_ESCAPE,false);m.replay_control_frame(0);check(m.replay_menu_open&&!m.replay_playing,"Playback exit restores chooser");
        check(skullgirls::save_replay_file(m.replay_directory(),seed)==3,"Independent damaged-pair fixture reserved");
        std::ofstream(m.replay_directory()/"round_0003.rnd",std::ios::binary)<<"bad";
        m.open_replays();m.replay_selection=2;m.replay_refresh_preview();
        const auto damaged=std::make_shared<LoadingAudioProbe>();m.audio=damaged;
        m.replay_input(VK_RETURN,false);m.replay_control_frame(0);m.replay_input(VK_RETURN,false,false);
        check(m.replay_menu_open&&!m.replay_menu_error.empty()&&!m.practice_load.valid(),"Damaged replay remains in an actionable error state");capture(m,"damaged");
        check(damaged->tracks.empty()&&!damaged->stops,"A rejected file cannot stop combat audio or restart the menu track");
        m.audio.reset();
        m.replay_control_frame(1);check(m.replay_menu_open&&!m.practice_load.valid()&&m.replay_selection==1&&m.replay_menu_error.empty(),
            "Enter on a damaged pair cannot automatically load the next selection");m.replay_control_frame(0);
        m.replay_control_frame(2);m.replay_control_frame(16);m.replay_control_frame(17);
        check(m.replay_menu_open&&!m.practice_load.valid()&&m.replay_selection==1&&m.replay_menu_error.empty(),
            "Holding LP after a failed load cannot activate a new selection");m.replay_control_frame(0);
        m.replay_control_frame(2);check(m.replay_selection==2,"Fresh direction advances chooser");
        m.replay_control_frame(1);check(m.replay_selection==2,"Opposite direction without neutral waits for original repeat");
        for(unsigned i=0;i<27;++i)m.replay_control_frame(1);
        check(m.replay_selection==1,"Original held-direction repeat advances chooser");m.replay_control_frame(0);
        m.replay_control_frame(32);check(!m.replay_menu_open&&m.selected==3,"Configured cancel returns to Extras");
        // Hold an earlier number open until the next trip to Replay Theater.
        const auto reserved=m.replay_directory()/"round_0004.pending";
        check(std::filesystem::create_directory(reserved),"Reserve an earlier replay number");
        // The original chooser warns about mismatches without blocking playback.
        auto changed=m.replay_identity.version();changed.back()=changed.back()=='0'?'1':'0';
        for(const auto& version:{std::string("rough-cut-replay-1"),changed}) {
            seed.metadata.version=version;
            const auto number=skullgirls::save_replay_file(m.replay_directory(),seed);
            m.open_replays();m.replay_selection=m.replay_numbers.size()-1;m.replay_refresh_preview();
            check(m.replay_numbers.back()==number&&m.replay_preview&&m.replay_version_warning(),
                "Legacy and changed-data replays show a nonblocking warning");
            m.replay_control_frame(16);check(m.practice_load.valid(),"Warning allows loading");
            m.practice_load.wait();m.finish_practice(nullptr);m.practice_tick();
            check(m.replay_playing&&m.replay_finished&&m.replay_source->metadata.version==version,
                "An older or changed-data recording still plays and retains its original version");
            m.replay_return_to_browser();
        }
        const auto selected=m.replay_numbers.at(m.replay_selection);
        m.replay_control_frame(32);check(!m.replay_menu_open,"Exit after selecting a sparse recording");
        check(std::filesystem::remove(reserved),"Release the earlier number");
        seed.metadata.version="pending";m.replay_pending.push_back(seed);m.open_replays();
        check(m.replay_last_saved==4&&m.replay_pending.empty()&&m.replay_numbers.at(m.replay_selection)==selected&&
              m.replay_preview&&m.replay_preview->version==changed,
              "A successful save retry in an earlier gap preserves the selected round and its preview");
        // The normal team picker permits repeated fighters with different palettes.
        // Validate the old external boundary and the local slot identities separately.
        auto same=seed;
        const auto first=same.metadata.fight.teams[0].front();
        same.metadata.fight.teams[0].push_back(first);
        const auto rejected=[&](const skullgirls::ReplayFile& file){
            try{m.replay_install(file);}catch(const std::runtime_error&){return !m.replay_playing;}
            return false;
        };
        check(rejected(same),"An identical fighter and palette is still invalid");
        same.metadata.fight.teams[0][1].color=m.palettes.at(std::find(roster.begin(),roster.end(),first.name)-roster.begin()).at(1).number;
        auto external=same;external.round.trailer.clear();
        check(rejected(external),"Keep duplicate checks for files without a local trailer");
        const auto number=skullgirls::save_replay_file(m.replay_directory(),same);
        m.open_replays();tap(VK_RIGHT);
        check(m.replay_numbers.at(m.replay_selection)==number,"Short Right reaches the next recording");
        tap(VK_LEFT);check(m.replay_numbers.at(m.replay_selection)==selected,"Short Left moves back immediately");
        tap(VK_RIGHT);
        m.controls_profile.tables.keyboard[0][8]={false,'Q'};
        pulse('Q');m.release_practice_inputs();poll();
        check(!m.practice_load.valid()&&m.replay_menu_open,"Focus loss discards an unconsumed keyboard tap");
        tap('Q');check(m.practice_load.valid()&&m.replay_ui_active,"Remapped short accept starts playback");
        m.practice_load.wait();m.finish_practice(nullptr);
        check(m.fighters[0].size()==2&&m.fighters[0][0]==m.fighters[0][1]&&m.locked_colors[0][0]!=m.locked_colors[0][1],
              "Replay restores both repeated fighter slots and their own palettes");
        m.practice_tick();check(m.replay_finished,"Repeated-fighter recording completes");
        tap(VK_ESCAPE);tap('S');
        check(!m.replay_menu_open&&m.selected==3&&m.submenu,"Short cancel returns to Extras");
        std::cout<<"Replay Theater menu, async cancellation, actual-stage round trip ("<<hashes.size()<<" frames), configured controls, speed, takeover, version warning and damaged-pair recovery pass\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
