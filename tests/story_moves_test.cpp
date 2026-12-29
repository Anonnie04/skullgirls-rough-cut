#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
void check(bool v,const std::string& s){if(!v)throw std::runtime_error(s);}
struct StoryAudioSpy final:skullgirls::AudioOutput {
 std::vector<std::string> voices,messages,sounds,announcements,tracks,ui_cues;unsigned stops=0,configured=0;
 std::vector<bool> pause_states;
 void ui(const std::string& cue)override{ui_cues.push_back(cue);} void music(const std::string& intro,const std::string&)override{tracks.push_back(intro);}
 void stage_music(const std::string&,const std::string&)override{} void prepare_character(const std::string&)override{}
 skullgirls::AudioEventResult event(const std::string&,std::uint32_t,const skullgirls::FoitScriptState&,float,unsigned,const skullgirls::AudioEventNames&)override{return {};}
 void volumes(float,float,float)override{} void pause_combat(bool paused)override{pause_states.push_back(paused);} void stop_combat()override{} void tick()override{}
 void configure(const skullgirls::AudioPreferences&)override{++configured;}
 void story_voice(const std::string& s)override{voices.push_back(s);} void story_music(const std::string& s)override{messages.push_back(s);}
 void story_sound(const std::string& s,float)override{sounds.push_back(s);} void stop_story()override{++stops;}
 void announce(const std::string& s)override{announcements.push_back(s);}
};

void check_local_announcements(Menu& menu, StoryAudioSpy& audio, bool versus) {
    using Phase = Menu::PracticePresentation::Phase;
    if (versus) menu.begin_local_versus();
    else menu.start_character_select();
    menu.team_size = {1, 1};
    menu.training_input('A', true, false);
    menu.training_input(VK_RETURN, false, false);
    check(audio.ui_cues.back() == "charconfirm.filia.p1.wav", "P1 fighter selection requests the callout before palette confirmation");
    const auto p1_calls=std::count(audio.ui_cues.begin(),audio.ui_cues.end(),"charconfirm.filia.p1.wav");
    menu.training_input('A', true, false);
    check(std::count(audio.ui_cues.begin(),audio.ui_cues.end(),"charconfirm.filia.p1.wav")==p1_calls,"Palette confirmation does not repeat the character callout");
    menu.training_input(versus ? 'F' : 'Z', !versus, false);
    menu.training_input(versus ? 'F' : 'Z', !versus, false);
    check(menu.training == Menu::TrainingView::stage_select && audio.ui_cues.back() == "charconfirm.filia.p2.wav",
          "P2 character confirmation requests the P2 announcer cue");

    const auto stages = menu.random_stages;
    menu.random_stages = {menu.stage_groups.front().front()};
    menu.training_input(VK_RETURN, false, false);
    menu.random_stages = stages;
    check(menu.practice_load.valid(), "Stage confirmation loads the selected teams");
    const auto initial_cues = audio.announcements.size();
    menu.finish_practice(nullptr);
    check(audio.announcements.size() == initial_cues + 1 && audio.announcements.back() == "MatchIntro",
          versus ? "Local Versus requests MatchIntro" : "Training requests MatchIntro");

    if (versus) menu.practice_input('A', false);
    for (unsigned tick = 0; tick < 1200 && menu.practice_presentation.phase == Phase::intro; ++tick)
        menu.practice_tick();
    menu.practice_key('A', false);
    check(menu.practice_presentation.phase == Phase::none && audio.announcements.size() == initial_cues + 2 &&
          audio.announcements.back() == "MatchStart", "Natural or skipped intro requests MatchStart once");

    const auto initial_pause_states = audio.pause_states.size();
    menu.practice_input(VK_RETURN, false);
    menu.tick_audio();
    check(audio.pause_states.size() == initial_pause_states + 1 && audio.pause_states.back(), "Pausing forwards the paused flag to audio");
    menu.practice_input(VK_RETURN, false);
    menu.tick_audio();
    check(audio.pause_states.size() == initial_pause_states + 2 && !audio.pause_states.back(), "Resuming clears the paused audio flag");

    if (versus) {
        menu.leave_local_versus(false);
    } else {
        menu.practice_input('R', false);
        check(audio.announcements.size() == initial_cues + 2, "Training quick reset stays quiet");
        const auto option = std::find_if(menu.training_options.begin(), menu.training_options.end(),
            [](const auto& setting) { return setting.keyword == "PRACTICE_FILIA_INTRO"; });
        check(option != menu.training_options.end(), "Training has a skip-intro option");
        const auto previous = option->choice;
        option->choice = 4;
        menu.practice_input('R', false, true);
        option->choice = previous;
        check(menu.practice_presentation.phase == Phase::none && audio.announcements.size() == initial_cues + 3 &&
              audio.announcements.back() == "MatchStart", "An encounter with intros disabled requests MatchStart immediately");
    }
}

#ifdef _WIN32
void snapshot(Menu& m,const std::wstring& name) {
 const auto dir=std::filesystem::path("build/story-check/preview");std::filesystem::create_directories(dir);
 CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
 Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&image);m.paint(dc);}
 check(image.Save((dir/name).c_str(),&png)==Gdiplus::Ok,"Save story preview");
}
#endif
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2)return 2;Gdiplus::GdiplusStartupInput gi;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&gi,nullptr);int result=0;
 try{const auto saves=std::filesystem::absolute("build/story-check")/std::to_string(Menu::Clock::now().time_since_epoch().count());
 std::filesystem::create_directories(saves);
 auto m=std::make_unique<Menu>();m->load(argv[1],saves/"audio.ini");m->title_visible=m->entering_menu=false;
 auto audio=std::make_shared<StoryAudioSpy>();m->audio=audio;
 m->audio_preferences_file=saves/"settings-test.ini";
 std::filesystem::create_directories(m->audio_preferences_file.parent_path());
 m->selected=7;for(unsigned i=0;i<m->options[7].size();++i)if(m->options[7][i].keyword=="Settings")m->cursor=i;
 m->activate_menu_option();check(m->original_settings_open,"Options opens original settings");
 for(unsigned i=0;i<m->original_settings_rows.size();++i)if(m->original_settings_rows[i].keyword=="voiceSettings.ini")m->original_settings_cursor=i;
 m->original_settings_input(VK_RETURN,false);check(m->audio_settings,"Voice submenu opens");
 const auto voice_rows=m->audio_rows();
 const auto audio_row=[&](const char* key){const auto found=std::find_if(voice_rows.begin(),voice_rows.end(),[&](const auto& r){return r.character==key;});check(found!=voice_rows.end(),"Voice row exists");return found-voice_rows.begin();};
 m->audio_cursor=audio_row("story");const auto old_jp=m->audio_preferences.story_japanese;m->audio_input(VK_RIGHT,false);
 check(m->audio_preferences.story_japanese!=old_jp&&audio->configured==1,"Story language configures audio");
 check(skullgirls::read_audio_preferences(m->audio_preferences_file).story_japanese==!old_jp,"Voice settings saved separately");
 m->audio_cursor=audio_row("announcer");m->audio_input(VK_RIGHT,false);check(audio->announcements.back()=="MatchStart","Announcer selector previews original event");
 const auto settings = m->audio_preferences_file;
 m->audio_preferences_file = settings.parent_path();
 m->audio_cursor=audio_row("story");
 check(m->audio_input(VK_RIGHT, false) && m->audio_save_failed && m->audio_preferences.story_japanese == old_jp,
       "A failed settings save keeps the live choices usable");
 check(skullgirls::read_audio_preferences(settings).story_japanese == !old_jp, "A failed save preserves the previous settings file");
 m->audio_preferences_file = settings;
 m->audio_input(VK_RIGHT, false);
 check(!m->audio_save_failed, "A successful retry clears the save error");
#ifdef _WIN32
 snapshot(*m,L"audio-settings.png");
#endif
 m->audio_input(VK_ESCAPE,false);check(!m->audio_settings,"Exit audio settings");m->original_settings_input(VK_ESCAPE,false);std::filesystem::remove(m->audio_preferences_file);

 m->begin_local_versus();
 m->training_input(VK_ESCAPE, false, true);
 check(!m->local_versus && audio->tracks.back() == "menu_intro", "Canceling Versus team selection restores menu music");
 m->start_character_select();
 m->training_input(VK_ESCAPE, false, true);
 check(m->training == Menu::TrainingView::options && audio->tracks.back() == "menu_intro", "Canceling Training team selection restores menu music");
 check_local_announcements(*m, *audio, false);
 check_local_announcements(*m, *audio, true);

 const auto installed_data = m->game_data;
 m->begin_story_select();
 m->game_data /= "missing-story-assets";
 check(m->story_input('Z', false) && !m->story && !m->story_error.empty(), "Missing story assets show a recoverable error");
#ifdef _WIN32
 Gdiplus::Bitmap error_screen(1280, 720, PixelFormat32bppPARGB);
 m->paint(error_screen);
#endif
 m->game_data = installed_data;
 check(m->story_input(VK_ESCAPE, false) && m->story_error.empty(), "Escape returns from a failed Story start");

 m->selected=4;m->cursor=0;m->activate_menu_option();check(m->story_select&&!m->story&&m->training==Menu::TrainingView::fighters,"Story Mode opens single-character select before playback");
#ifdef _WIN32
 snapshot(*m,L"story-character-select.png");
#endif
 m->story_input(VK_LEFT,false);check(std::string_view(roster[m->fighter_cursor])!="filia","Story roster navigation works");
 m->story_input('Z',false);check(m->story&&m->story->character_id=="cerebella","Cerebella selects her own native story");
 check(audio->ui_cues.back()=="charconfirm.cerebella.p1.wav","Story character confirmation requests the P1 announcer cue");
 m->story_input(VK_ESCAPE,false);m->begin_story_select();m->story_input(VK_ESCAPE,false);check(!m->story_select&&m->training==Menu::TrainingView::none,"Back cancels selection");
 m->begin_story_select();m->story_input(VK_RETURN,false);check(bool(m->story)&&!m->story_select,"Confirm Filia starts her native story");
 for(unsigned i=0;m->story->text.empty()&&i<2000;++i){m->story->tick();m->story_audio_update();}
 check(!audio->messages.empty(),"Opening emits native music cues");
 check(!audio->voices.empty()&&audio->voices.back()=="Filia Intro 100","Dialogue requests original voice key");
 const auto voice_count=audio->voices.size();for(unsigned i=0;i<100;++i){m->story->tick();m->story_audio_update();}
 check(audio->voices.size()==voice_count,"Waiting on dialogue does not restart its voice");
 const auto stop_count=audio->stops;
 const auto initial_node=m->story->route_index;m->story_input(VK_RETURN,true);check(m->story->route_index==initial_node,"Held confirm does not also skip opening");
 m->story_input(VK_RETURN,false);check(m->story->phase==skullgirls::FiliaStory::Phase::fight&&m->story->route_index==1,"Start skips opening to first encounter");
 check(audio->stops>stop_count&&m->story_voice_serial==0,"Scene skip stops its voices and sound effects");
 m->story->route_index=9;m->story->enter();m->story_update_assets();m->story_input(VK_RETURN,false);
 check(m->story->route_index==10&&m->story->phase==skullgirls::FiliaStory::Phase::scene,"Skip advances one scene, retaining the next native cutscene");
 m->story->route_index=14;m->story->enter();m->story_update_assets();m->story_input(VK_RETURN,false);
 check(m->story->phase==skullgirls::FiliaStory::Phase::credits,"Skipping ending reaches credits");
 check(audio->messages.back()=="MUSIC_CREDITS","Credits start their native song pair");
 m->story_input(VK_ESCAPE,false);m->begin_story_select();m->story_input('Z',false);
 unsigned captured=0;
 for(unsigned tick=0;tick<100000&&m->story->phase!=skullgirls::FiliaStory::Phase::complete;++tick){
  if(m->story->phase==skullgirls::FiliaStory::Phase::fight){m->story_continue();continue;}
  m->story->tick();m->story_update_assets();
#ifdef _WIN32
  if(m->story->animation=="Filia_postmiddle_flashback"&&m->story->frame==180)snapshot(*m,L"flashback-animation.png");
  if(m->story->animation=="Catacomb01"&&m->story->frame==500)snapshot(*m,L"catacomb-animation.png");
#endif
#ifdef _WIN32
  const auto& key=m->story->text_key;
  if(!key.empty()&&(key=="Filia Intro 100"||key=="Filia Intro 700"||key=="Filia Post-Middle 700"||key=="Filia Pre-Endboss 400"||key=="Filia Ending A 100"||key=="Filia Ending A 1000")){snapshot(*m,Menu::story_wide(key)+L".png");++captured;}
  if(m->story->phase==skullgirls::FiliaStory::Phase::credits&&m->story->credit_page==0)snapshot(*m,L"credits.png");
#endif
  if(!m->story->text.empty()||m->story->phase==skullgirls::FiliaStory::Phase::credits)m->story_continue();
 }
 check(m->story->phase==skullgirls::FiliaStory::Phase::complete,"Complete narrative traversal from menu");
 check(!std::filesystem::exists(m->progression_file()),"Skipping narrative/fight fixtures and credits does not award Story completion");
#ifdef _WIN32
 check(captured==6,"Rendered opening, dialogue, flashback return, boss dialogue, ending and last line");snapshot(*m,L"complete.png");
#endif
 m->story->route_index=1;m->story->enter();m->story_fight_started=false;m->story_tick();
 check(m->practice_load.valid(),"First native encounter loads combat");
 const auto story_cues = audio->announcements.size();
 m->finish_practice(nullptr);check(m->training==Menu::TrainingView::practice,"Story fight starts");
 check(audio->announcements.size() == story_cues + 1 && audio->announcements.back() == "MatchIntro", "Story fight requests MatchIntro");
 m->practice_input('A', false);
 m->practice_tick();
 m->practice_key('A', false);
 check(audio->announcements.size() == story_cues + 2 && audio->announcements.back() == "MatchStart", "Story fight requests MatchStart");
 m->practice_keys_held[1]=0x3ff;m->practice_attack_edges[1]=0x3f0;
 std::array<skullgirls::ControllerSample, 2> pads{};
 pads[1].connected = true;
 const auto emit = [&](WPARAM key) { if(!m->story_input(key,false))m->practice_input(key,false); };
 m->controller_frame(pads, true, emit);
 pads[1].buttons = 1u << 6;
 m->controller_frame(pads, true, emit);
 check(m->story->route_index == 1 && m->training == Menu::TrainingView::practice, "P2 Start cannot skip P1's Story encounter");
 unsigned cpu_active=0;
 for(unsigned i=0;i<360;++i){m->practice_tick();if(m->practice_keys_previous[1])++cpu_active;}
 check(m->original_cpu&&m->original_cpu->error().empty(),"Story opponent runs the original Lua AI");
 check(cpu_active>0,"Story opponent produces original CPU inputs");
#ifdef _WIN32
 snapshot(*m,L"cpu-encounter.png");
#endif
 emit(VK_RETURN);
 check(m->practice_paused&&m->story->route_index==1,"Start pauses a fight without skipping it");
 for(unsigned row=0;row<4;++row)emit(VK_DOWN);
 emit(VK_RETURN);check(m->pause_page==Menu::PauseOption::help,"Story pause reaches Help");
 emit(VK_DOWN);emit(VK_RETURN);
 check(m->controls_open&&m->controls_scene&&m->controls_error.empty()&&m->controls_context.panes==1&&m->controls_context.first_player==0,
       "Actual Story encounter opens owner-only Controls");
 const auto story_health=m->hud_stats[0].life;
 emit(VK_ESCAPE);
 std::array<skullgirls::ControllerSample,2> no_pads{};
 for(unsigned tick=0;tick<7;++tick){m->controls_frame(no_pads,true);m->practice_tick();}
 check(!m->controls_open&&m->practice_paused&&m->story->route_index==1&&m->hud_stats[0].life==story_health,
       "Controls cancel cannot retry or advance the Story encounter");
 emit(VK_UP);emit(VK_RETURN);
 check(m->help_screen.active&&m->help_screen_scene,"Story How to Play reaches the original Help screen");
 m->controller_frame(no_pads,true,emit);emit(VK_ESCAPE);
 for(unsigned tick=0;tick<5;++tick){m->controller_frame(no_pads,true,emit);m->practice_tick();}
 check(!m->help_screen.active&&m->practice_paused&&m->story->route_index==1&&m->hud_stats[0].life==story_health,
       "How to Play returns without advancing Story");
 emit(VK_DOWN);emit(VK_DOWN);emit(VK_RETURN);
 check(m->original_settings_open&&m->original_settings_ingame&&m->active_original_settings_rows().size()==8,"Story opens the original paused Settings subset");
 m->original_settings_input(VK_ESCAPE,false);
 for(unsigned tick=0;tick<7;++tick){m->pause_panel_frame();m->practice_tick();}
 check(!m->original_settings_open&&m->practice_paused&&m->story->route_index==1&&m->hud_stats[0].life==story_health,
       "Settings returns to paused Story without retry or damage");
 emit(VK_ESCAPE);for(unsigned tick=0;tick<7;++tick)m->pause_panel_frame();m->pause_cursor=0;
 emit(VK_RETURN);
 check(!m->practice_paused,"Start resumes Story combat");
 const auto settle=[&](bool p1_loses,bool p2_loses){
  if(p1_loses)m->hud_stats[0].life=0;
  if(p2_loses)m->hud_stats[1].life=0;
  for(unsigned i=0;i<350;++i){
   m->practice_tick();
   if(m->practice_presentation.phase==Menu::PracticePresentation::Phase::results&&m->practice_presentation.tick>30)return;
  }
  throw std::runtime_error("Story did not settle a KO");
 };
 settle(true,false);
 m->story_tick();
 check(m->story->route_index==1&&!m->story_won(),"Defeat retains the current encounter");
 emit(VK_RETURN);
 check(!m->versus_match.match_over&&m->hud_stats[0].life==14300&&!m->original_cpu,"Retry restores health and discards AI state");
 m->finish_practice_intro();
 settle(true,true);m->story_tick();
 check(m->story->route_index==1&&!m->story_won(),"A draw cannot advance Story");
 emit(VK_RETURN);m->finish_practice_intro();
 settle(false,true);m->story_tick();
 check(m->story->route_index==2&&!m->story_fight_started,"Victory reaches exactly the next encounter");
 emit(VK_RETURN);
 check(m->story->route_index==2,"Confirm before loading cannot skip the next encounter");
 for(const auto node:{2u,4u,6u,8u}) {
  m->story->route_index=node;m->story->enter();m->story_fight_started=false;m->story_tick();
  check(m->story_error.empty()&&m->practice_load.valid(),"Every regular encounter loads its native stage/team");m->finish_practice(nullptr);
  check(m->fighters[1].size()==(node==8?2u:1u),"Native Double/Valentine team retained");
  check(m->current_stage().id==m->story->encounter.world,"Native encounter stage retained");
  m->practice_presentation={};m->practice_keys_held[1]=0x3ff;m->practice_attack_edges[1]=0x3f0;
  for(unsigned i=0;i<60;++i)m->practice_tick();check(m->original_cpu&&m->original_cpu->error().empty(),"Every regular story encounter initializes native character AI");
  m->story_continue();
 }
 m->story->route_index=13;m->story->enter();m->story_fight_started=false;m->story_tick();
 check(m->practice_load.valid()&&m->story_error.empty(),"Original boss loads for the Story finale");
 m->finish_practice(nullptr);m->finish_practice_intro();
 check(m->practice_players[1].bossmarie&&m->hud_stats[1].life==25000&&m->rounds_to_win()==1,
       "BossMarie has her own playback, life and one-round rules");
 bool attacks=false;
 for(int i=0;i<600;++i){m->practice_tick();attacks|=(m->practice_keys_previous[1]&0x3f0)!=0;}
 check(m->original_cpu&&m->original_cpu->error().empty()&&attacks,"Story runs the original boss AI");
#ifdef _WIN32
 snapshot(*m,L"boss-encounter.png");
#endif
 check(!std::filesystem::exists(m->progression_file()),"Unmarked wins, defeat and draw do not unlock the Gallery");
 const auto progression=m->progression_file();std::filesystem::create_directory(progression);
 settle(false,true);
 check(m->progression_save_failed&&m->progression_pending==skullgirls::ProgressRecords{{"StoryFilia","C"}},
       "A marked fight grants live completion and retains pending progress when its save fails");
 m->story_tick();
 check(m->story->route_index==14&&m->story->phase==skullgirls::StoryPlayback::Phase::scene,
       "Defeating the original boss reaches the ending");
 std::filesystem::remove(progression);m->persist_progression();
 check(!m->progression_save_failed&&m->progression_pending.empty()&&
       skullgirls::read_progress_records(progression)==skullgirls::ProgressRecords{{"StoryFilia","C"}},
       "Pending Story completion saves on retry before the ending or credits complete");
 m->story_input(VK_ESCAPE,false);check(!m->story&&m->training==Menu::TrainingView::none,"Escape returns to main menu");
 m->begin_story();
 m->practice_load = std::async(std::launch::async, [] { throw std::runtime_error("Encounter asset load failed"); });
 try {
  m->finish_practice(nullptr);
 } catch (const std::exception& error) {
  m->report_practice_load_error(nullptr, error);
 }
 check(!m->practice_load.valid() && m->story_error == "Encounter asset load failed", "Story reports an asynchronous encounter load failure");
 check(m->story_input(VK_ESCAPE, false) && !m->story && m->story_error.empty(), "Escape returns from a failed encounter load");
 check(!audio->sounds.empty(),"Full narrative emits native timed sound effects");
 std::cout<<"Story menu, narrative rendering, original CPU combat, retry, victory and boss handoff passed\n";
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}Gdiplus::GdiplusShutdown(token);return result;}
