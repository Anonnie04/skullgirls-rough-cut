#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
struct SettingsAudioProbe final:skullgirls::AudioOutput {
 skullgirls::AudioPreferences preferences;skullgirls::StoryVoiceStatus voice;bool focused=true;unsigned opponent_side=9;
 std::string music_intro,music_loop;
 void ui(const std::string&)override{} void music(const std::string& intro,const std::string& loop)override{music_intro=intro;music_loop=loop;} void stage_music(const std::string&,const std::string&)override{}
 void prepare_character(const std::string&)override{} void volumes(float,float,float)override{} void pause_combat(bool)override{} void stop_combat()override{} void tick()override{}
 skullgirls::AudioEventResult event(const std::string&,std::uint32_t,const skullgirls::FoitScriptState&,float,unsigned,const skullgirls::AudioEventNames&)override{return {};}
 void configure(const skullgirls::AudioPreferences& p)override{preferences=p;}
 void focus(bool value)override{focused=value;}
 void opponent_voices(const skullgirls::AudioPreferences&,unsigned side)override{opponent_side=side;}
 skullgirls::StoryVoiceStatus story_voice_status()override{return voice;}
};
void check(bool ok,const char* text){if(!ok)throw std::runtime_error(text);}
std::size_t row(Menu& menu,const char* key){const auto& rows=menu.active_original_settings_rows();const auto found=std::find_if(rows.begin(),rows.end(),[&](const auto& r){return r.keyword==key;});check(found!=rows.end(),"Native row exists");return found-rows.begin();}
void choose(Menu& menu,const char* key,WPARAM keypress){menu.original_settings_cursor=row(menu,key);menu.original_settings_input(keypress,false);}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
 if(argc<2)return 2;
 Gdiplus::GdiplusStartupInput startup;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&startup,nullptr);
 int result=0;
 const auto out=std::filesystem::path("build/settings-check");std::filesystem::create_directories(out);
 const auto prefs=out/("preferences-"+std::to_string(std::chrono::steady_clock::now().time_since_epoch().count())+".ini");
 try{
  auto m=std::make_unique<Menu>();m->load(argv[1],prefs);m->title_visible=false;m->entering_menu=false;
  check(m->original_settings_rows.size()==16,"Native options.ini row count, commented entries excluded");
  check(m->original_voice_rows.size()==19,"Native voice page loaded");
  // Help's original movelists.ini route is available without starting a match.
  m->selected=7;m->submenu=true;
  const auto movelist=std::find_if(m->options[7].begin(),m->options[7].end(),[](const auto& r){return r.keyword=="Movelist";});
  check(movelist!=m->options[7].end(),"Help has the authored Movelist action");
  m->cursor=movelist-m->options[7].begin();const auto help_cursor=m->cursor;
  m->activate_menu_option();
  check(m->main_menu_commands_open&&!m->unavailable&&m->command_page==Menu::CommandPage::characters,
        "Help opens original character list directly");
  check(m->training==Menu::TrainingView::none&&!m->practice_load.valid(),"Movelist does not load a fight");
  m->main_menu_commands_input(VK_UP,false);
  check(m->command_character_cursor+1==m->command_lists.size(),"Main-menu character list wraps upward");
  m->main_menu_commands_input(VK_DOWN,false);
  for(std::size_t character=0;character<m->command_lists.size();++character){
   check(m->command_character_cursor==character,"Authored character ordering retained");
   m->main_menu_commands_input(VK_RETURN,false);
   check(m->command_page==Menu::CommandPage::moves&&m->command_list==character,"Every authored command page opens");
   m->main_menu_commands_input(VK_ESCAPE,true);
   check(m->command_page==Menu::CommandPage::moves,"Held back does not skip a page");
   m->main_menu_commands_input(VK_ESCAPE,false);
   check(m->main_menu_commands_open&&m->command_page==Menu::CommandPage::characters&&m->command_character_cursor==character,
         "Back retains the selected character");
   m->main_menu_commands_input(VK_DOWN,false);
  }
  m->main_menu_commands_input('S',false);
  check(!m->main_menu_commands_open&&m->submenu&&m->selected==7&&m->cursor==help_cursor,
        "Back returns to the same Help action");
  check(!m->main_menu_commands_input(VK_DOWN,false),"Closed movelist releases input to the main menu");
  m->selected=7;m->cursor=0;const auto settings=std::find_if(m->options[7].begin(),m->options[7].end(),[](const auto& r){return r.keyword=="Settings";});
  check(settings!=m->options[7].end(),"Main menu has Settings");m->cursor=settings-m->options[7].begin();m->activate_menu_option();
  check(m->original_settings_open&&!m->audio_settings,"Settings opens original root page");
  choose(*m,"ACT_RESTORE_DEFAULTS",VK_RETURN);
  for(const auto& setting:m->original_settings_rows)check(m->original_setting_supported(setting),"All native root settings have implementations");
  const auto probe=std::make_shared<SettingsAudioProbe>();m->audio=probe;
  choose(*m,"OPT_STR_FOCUS_MUTE",VK_RIGHT);m->set_audio_focus(false);
  check(!probe->focused&&skullgirls::audio_focus_muted(probe->preferences,false),"Focus loss reaches mute policy");m->set_audio_focus(true);
  check(probe->focused&&!skullgirls::audio_focus_muted(probe->preferences,true),"Focus restores the mixer");
  choose(*m,"OPT_INT_SCREEN_SIZE",VK_LEFT);check(m->screen_size_percent()==99,"Screen size reaches presentation");
  const auto normal=m->versus_win_bounds(0);choose(*m,"OPT_STR_TOURNEY_HUD",VK_RIGHT);
  const auto tournament=m->versus_win_bounds(0);check(tournament.Y-normal.Y>100,"Original tournament timeline moves match wins below life bars");
  choose(*m,"OPT_INT_GGPO_DELAY",VK_RIGHT);check(m->original_setting_int("OPT_INT_GGPO_DELAY",0)==3,"GGPO delay stores native integer");
  choose(*m,"OPT_INT_OFFLINE_FRAME_DELAY",VK_RIGHT);choose(*m,"OPT_INT_OFFLINE_FRAME_DELAY",VK_RIGHT);
  m->local_versus=true;m->practice_keys_held={2,1};m->sample_practice_keys();check(!m->practice_players[0].practice_right,"Offline delay pads first sample");
  m->sample_practice_keys();check(!m->practice_players[0].practice_right,"Offline delay pads second sample");
  m->sample_practice_keys();check(m->practice_players[0].practice_right&&m->practice_players[1].practice_left,"Both local inputs arrive after configured delay");
  m->release_practice_inputs();check(m->offline_input_delay.history.empty(),"Focus/pause releases buffered input");m->local_versus=false;
  choose(*m,"OPT_INT_OFFLINE_FRAME_DELAY",VK_LEFT);choose(*m,"OPT_INT_OFFLINE_FRAME_DELAY",VK_LEFT);

  check(m->original_setting_value("OPT_INT_MUSIC")=="100","Native default volume");
  check(m->audio_preferences.story_japanese,"Restore Defaults uses the native Japanese story-voice default");
  if(m->audio_japanese_characters.count("filia"))check(m->audio_preferences.character_japanese.at("filia"),"Restore Defaults uses available native character-voice defaults");
  choose(*m,"OPT_INT_MASTER_VOL",VK_LEFT);check(m->original_setting_value("OPT_INT_MASTER_VOL")=="99","One-percent native volume step");
  choose(*m,"OPT_INT_MUSIC",VK_LEFT);check(m->audio_preferences.music==.99f,"Music reaches audio preferences");
  choose(*m,"OPT_INT_NUM_ROUNDS",VK_RIGHT);check(m->original_setting_value("OPT_INT_NUM_ROUNDS")=="5","Best-of rounds follow native choice order");
  m->fighters[0]=m->fighters[1]={0};choose(*m,"OPT_STR_TIME_LIMIT",VK_RIGHT);check(m->original_time_limit()==0,"Infinity maps to untimed match");
  const auto saved=skullgirls::read_audio_preferences(prefs);check(saved.original_settings.at("OPT_INT_MASTER_VOL")=="99"&&saved.music==.99f,"Settings persist with audio preferences");
  choose(*m,"voiceSettings.ini",VK_RETURN);check(m->audio_settings,"Voice Settings submenu opens");
  const auto voices=m->audio_rows();
  for(const auto& voice:voices)check(voice.character!="unavailable","No unavailable voice switches");
  const auto select_voice=[&](const char* key){const auto found=std::find_if(voices.begin(),voices.end(),[&](const auto& r){return r.character==key;});check(found!=voices.end(),"Native voice switch exists");m->audio_cursor=found-voices.begin();};
  select_voice("OPT_STR_ONLINE_OPPONENT_VOICE_CHOICE");m->audio_input(VK_RIGHT,false);
  check(m->original_setting_value("OPT_STR_ONLINE_OPPONENT_VOICE_CHOICE")=="No","Opponent voice choice toggles and persists");
  skullgirls::AudioPreferences remote;m->set_opponent_voice_preferences(remote,1);check(probe->opponent_side==1,"Peer voice preferences reach audio routing");
  select_voice("OPT_STR_STORY_AUTOPLAY");m->audio_input(VK_RIGHT,false);check(!m->story_autoplay(),"Story autoplay switch reaches player");const auto filia=std::find_if(voices.begin(),voices.end(),[](const auto& r){return r.character=="filia";});check(filia!=voices.end(),"Native character voice key maps correctly");
  m->audio_cursor=filia-voices.begin();const auto previous_voice=m->audio_choice(*filia);m->audio_input(VK_RIGHT,false);check(m->audio_choice(*filia)==(previous_voice+1)%filia->choices.size(),"Character voice choices retain native wrapping");
#ifdef _WIN32
  CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
  const auto render=[&](const wchar_t* name){Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color(255,0,0,0));m->paint(dc);}check(image.Save((out/name).c_str(),&png)==Gdiplus::Ok,"Settings screenshot renders");};
  render(L"voices.png");
#endif
  m->audio_input(VK_ESCAPE,false);check(!m->audio_settings&&m->original_settings_open,"Voice back returns to settings");
  m->original_settings_cursor=0;
#ifdef _WIN32
  render(L"settings.png");m->original_settings_cursor=m->original_settings_rows.size();render(L"settings-bottom.png");
#endif
  choose(*m,"OPT_INT_MASTER_VOL",VK_RIGHT);choose(*m,"OPT_INT_MASTER_VOL",VK_RIGHT);check(m->original_setting_value("OPT_INT_MASTER_VOL")=="0","Native choice overflow wraps to zero");
  m->original_settings_cursor=0;m->original_settings_input(VK_UP,false);check(m->original_settings_cursor==m->original_settings_rows.size(),"Up wraps to Back");
  m->original_settings_input(VK_RETURN,false);check(!m->original_settings_open,"Back returns to main menu");

  // The original paused branch restores shared settings without resetting
  // the match's rules, language, voice selection or controls.
  m->practice_paused=true;m->pause_owner=1;m->open_pause_help();m->pause_help_cursor=2;
  m->pause_help_input(VK_RETURN,false);
  check(m->original_settings_open&&m->original_settings_ingame&&m->active_original_settings_rows().size()==8,"In-game Settings uses its original eight rows");
  check(std::none_of(m->active_original_settings_rows().begin(),m->active_original_settings_rows().end(),[](const auto& r){return r.keyword=="OPT_INT_NUM_ROUNDS"||r.keyword=="voiceSettings.ini";}),"Paused Settings excludes main-menu rules and voice pages");
  m->audio_preferences.original_settings["OPT_INT_NUM_ROUNDS"]="7";
  m->audio_preferences.original_settings["OPT_STR_TIME_LIMIT"]="Infinity";
  m->audio_preferences.original_settings["OPT_STR_GAME_LANGUAGE"]="Spanish";
  const auto preserved=m->audio_preferences;const auto controls=m->controls_profile.tables.keyboard;
  choose(*m,"OPT_INT_MUSIC",VK_LEFT);choose(*m,"OPT_INT_OFFLINE_FRAME_DELAY",VK_RIGHT);
  check(probe->preferences.music==m->audio_preferences.music&&m->original_setting_value("OPT_INT_OFFLINE_FRAME_DELAY")=="1","In-game changes reach existing audio and delay consumers");
  choose(*m,"ACT_RESTORE_DEFAULTS",VK_RETURN);
  check(m->audio_preferences.music==1&&probe->preferences.music==1&&m->original_setting_value("OPT_INT_OFFLINE_FRAME_DELAY")=="0","Paused native defaults apply to live consumers");
  check(m->original_setting_value("OPT_INT_NUM_ROUNDS")=="7"&&m->original_setting_value("OPT_STR_TIME_LIMIT")=="Infinity"&&m->original_setting_value("OPT_STR_GAME_LANGUAGE")=="Spanish","Paused restore preserves match rules and language");
  check(m->audio_preferences.story_japanese==preserved.story_japanese&&m->audio_preferences.character_japanese==preserved.character_japanese&&m->audio_preferences.announcer==preserved.announcer,"Paused restore preserves voice choices");
  for(unsigned side=0;side<2;++side)for(unsigned action=0;action<20;++action)
   check(m->controls_profile.tables.keyboard[side][action].code==controls[side][action].code&&m->controls_profile.tables.keyboard[side][action].gamepad==controls[side][action].gamepad,"Settings restore preserves Controls");
  const auto paused_saved=skullgirls::read_audio_preferences(prefs);
  check(paused_saved.original_settings.at("OPT_INT_NUM_ROUNDS")=="7"&&paused_saved.original_settings.at("OPT_INT_OFFLINE_FRAME_DELAY")=="0","Paused defaults persist without overwriting match rules");
  m->original_settings_input('S',false);
  for(unsigned tick=0;tick<6;++tick)m->pause_panel_frame();
  check(m->original_settings_open,"Settings retains the authored seven-frame outro");m->pause_panel_frame();
  check(!m->original_settings_open&&!m->original_settings_ingame&&m->practice_paused&&m->pause_help_cursor==2,"Settings returns to the same Help row without resuming combat");
  m->pause_help_input(VK_ESCAPE,false);for(unsigned tick=0;tick<7;++tick)m->pause_panel_frame();
  m->practice_paused=false;

  // Video edits are staged until Apply, and rejected modes preserve previous preferences.
  check(m->original_video_rows.size()==5,"Native video page loaded");
  m->configure_video_resolutions({{1024,768},{1280,720},{1600,900},{1920,1080}});
  check(std::find(m->original_video_rows[1].choices.begin(),m->original_video_rows[1].choices.end(),"1024x576")!=m->original_video_rows[1].choices.end(),"Original windowed modes derive integer 16:9 heights from display widths");
  m->open_video_settings();m->video_cursor=1;m->video_input(VK_RIGHT,false);
  check(m->applied_video_settings().window_width==1280&&m->applied_video_settings(true).window_width==1600,"Windowed resolution is staged");
  unsigned applied=0;m->apply_video_backend=[&](const auto& video){++applied;check(video.window_width==1600,"Backend receives chosen window size");};
  m->video_cursor=4;m->video_input(VK_RETURN,false);
  check(applied==1&&m->applied_video_settings().window_width==1600,"Apply updates backend and saves preferences");
  m->video_cursor=2;m->video_input(VK_RIGHT,false);m->apply_video_backend=[](const auto&){throw std::runtime_error("Unsupported test mode");};
  m->video_cursor=4;m->video_input(VK_RETURN,false);check(!m->video_error.empty()&&m->applied_video_settings().mode==0,"Rejected video mode does not overwrite working preference");
  m->apply_video_backend={};m->video_cursor=3;m->video_input(VK_RIGHT,false);m->video_cursor=4;m->video_input(VK_RETURN,false);
  check(m->applied_video_settings().flat_backgrounds,"2D background selection reaches stage loader");
#ifdef _WIN32
  render(L"video-settings.png");
#endif
  m->video_input(VK_ESCAPE,false);check(!m->video_settings_open,"Video Back returns to menu");
  m->original_settings_open=true;choose(*m,"ACT_RESTORE_DEFAULTS",VK_RETURN);
  check(m->applied_video_settings().window_width==1600&&m->applied_video_settings().flat_backgrounds,"Restore game defaults preserves separate applied video preferences");
  // Restart applies the selected installed localization to labels, stages and story dialogue.
  m->original_settings_open=true;choose(*m,"OPT_STR_GAME_LANGUAGE",VK_RIGHT);choose(*m,"OPT_STR_GAME_LANGUAGE",VK_RIGHT);choose(*m,"OPT_STR_GAME_LANGUAGE",VK_RIGHT);
  check(m->active_language=="en","Language waits for restart as declared by the native config");
  auto restarted=std::make_unique<Menu>();restarted->load(argv[1],prefs);
  check(restarted->active_language=="es","Saved Spanish choice selects the original Spanish asset");
  check(restarted->ui_localization.text("MasterVolume","")!="Master Volume","Stock UI strings are translated");
  check(restarted->ui_translations.at(L"Yes")==L"Sí","UI keys override identical dialogue strings");
#ifdef _WIN32
  restarted->title_visible=false;restarted->original_settings_open=true;
  {Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color(255,0,0,0));restarted->paint(dc);check(image.Save((out/L"settings-spanish.png").c_str(),&png)==Gdiplus::Ok,"Localized settings render");}
#endif
  restarted.reset();
  // Autoplay is gated by live speech completion, with the native language-specific pause.
  m->original_settings_open=false;m->audio_preferences.original_settings["OPT_STR_STORY_AUTOPLAY"]="Off";m->audio_preferences.story_japanese=false;
  m->begin_story("filia");for(unsigned tick=0;tick<2000&&m->story->text.empty();++tick)m->story_tick();
  check(!m->story->text.empty(),"Story reaches a dialogue line");const auto serial=m->story->line_serial;
  for(unsigned tick=0;tick<100;++tick)m->story_tick();check(m->story->line_serial==serial,"Autoplay Off holds dialogue");
  m->audio_preferences.original_settings["OPT_STR_STORY_AUTOPLAY"]="On";probe->voice={true,true,0,5};
  for(unsigned tick=0;tick<100;++tick)m->story_tick();check(m->story->line_serial==serial,"Autoplay waits for actual speech completion");
  probe->voice.playing=false;for(unsigned tick=0;tick<39;++tick)m->story_tick();check(m->story->line_serial==serial,"Native English post-speech pause is retained");
  for(unsigned tick=0;tick<120&&m->story->line_serial==serial;++tick)m->story_tick();check(m->story->line_serial!=serial||m->story->text.empty(),"Autoplay advances after speech and pause");m->leave_story();
  m->open_main_menu_commands();
#ifdef _WIN32
  render(L"help-movelist-characters.png");
#endif
  std::array<skullgirls::ControllerSample,2> pads{};pads[0].connected=true;
  const auto command_key=[&](WPARAM key){m->main_menu_commands_input(key,false);};
  m->controller_frame(pads,true,command_key);
  pads[0].buttons=1;m->controller_frame(pads,true,command_key);
  check(m->command_page==Menu::CommandPage::moves,"Controller opens a main-menu command page");
#ifdef _WIN32
  render(L"help-movelist-moves.png");
#endif
  pads[0].buttons=0;m->controller_frame(pads,true,command_key);
  pads[0].buttons=2;m->controller_frame(pads,true,command_key);
  check(m->main_menu_commands_open&&m->command_page==Menu::CommandPage::characters,"Controller Back returns to character list");
  pads[0].buttons=0;m->controller_frame(pads,true,command_key);
  pads[0].buttons=2;m->controller_frame(pads,true,command_key);
  check(!m->main_menu_commands_open,"Controller Back exits to Help");
  m->selected=3;m->submenu=true;
  for(const auto* action:{"Credits","Contributors"}) {
   const auto entry=std::find_if(m->options[3].begin(),m->options[3].end(),[&](const auto& row){return row.keyword==action;});
   check(entry!=m->options[3].end(),"Original Extras credits action exists");
   m->cursor=entry-m->options[3].begin();const auto cursor=m->cursor;m->activate_menu_option();
   if(!m->credits_error.empty())throw std::runtime_error(m->credits_error);
   check(m->credits_playback&&!m->story&&!m->practice_load.valid(),"Credits opens its own original handler without a story or fight");
   check(m->credits_playback->pages.size()==(std::string(action)=="Credits"?64:358),"Correct original catalog selected");
   check(probe->music_intro=="skull_end_InJustAMomentsTime"&&probe->music_loop=="sg_s3_extracredit","Original credits music route starts");
   for(unsigned tick=0;tick<30;++tick)m->credits_tick();
#ifdef _WIN32
   render(std::string(action)=="Credits"?L"credits-intro.png":L"contributors-intro.png");
#endif
   const auto before_controls=m->controls_profile;
   m->controls_profile.tables.keyboard[0][9]={false,'U'};
   m->credits_input('S',false);
   check(m->credits_open(),"Unmapped old MP cannot cancel credits");
   m->controls_key_event('S',false);m->credits_input('S',false,false);
   m->controls_profile.tables.keyboard[1][14]={false,'R'};
   m->credits_input('R',false);
   check(m->credits_playback->paused,"Rebound second keyboard Start pauses credits");
   m->credits_input('R',false,false);m->credits_input('R',false);
   check(!m->credits_playback->paused,"Rebound second keyboard Start resumes credits");
   m->controls_profile=before_controls;
   m->credits_input(VK_RETURN,false);const auto frame=m->credits_playback->frame;
   m->credits_tick();check(m->credits_playback->paused&&m->credits_playback->frame==frame,"Start pauses scrolling");
   m->credits_input(VK_ESCAPE,false);check(!m->credits_playback->paused,"Cancel resumes paused credits before exiting");m->credits_tick();
   m->credits_input('Z',false);m->credits_tick();check(m->credits_playback->frame==frame+10,"Held action uses the original one-based restart conversion");
   m->credits_input('7',false); // Unmapped key pressed while LK is still held.
   const auto before_empty_macro=m->controls_profile;
   m->controls_profile.macros.pad[0][0].clear();m->credits_input('V',false);
   m->credits_input('Z',false,false);m->credits_tick();check(!m->credits_playback->accelerated,"Key release clears acceleration");
   check(m->credits_keys.empty(),"Unmapped and empty-macro keys cannot latch Credits acceleration");
   m->controls_key_event('V',false);m->credits_input('V',false,false);m->controls_profile=before_empty_macro;
   m->controls_key_event('7',false);m->credits_input('7',false,false);
   pads={};pads[1].connected=true;m->controller_frame(pads,true,command_key);
   pads[1].buttons=1;m->controller_frame(pads,true,command_key);m->credits_tick();
   check(m->credits_playback->accelerated,"Second controller can accelerate credits");
   m->controller_frame(pads,false,command_key);m->credits_tick();check(!m->credits_playback->accelerated,"Focus loss clears held controller action");
   pads={};pads[0].connected=pads[1].connected=true;m->controller_frame(pads,true,command_key);
   pads[0].buttons=pads[1].buttons=(1u<<6)|1u;m->controller_frame(pads,true,command_key);m->credits_tick();
   check(m->credits_playback->paused,"Simultaneous Start edges toggle once and held attack cannot undo pause in the same update");
   pads[0].buttons=pads[1].buttons=0;m->controller_frame(pads,true,command_key);m->credits_tick();
   pads[0].buttons=pads[1].buttons=2;m->controller_frame(pads,true,command_key);m->credits_tick();
   check(m->credits_open()&&!m->credits_playback->paused,"Simultaneous cancel resumes once without also exiting");
   pads[0].buttons=pads[1].buttons=0;m->controller_frame(pads,true,command_key);m->credits_tick();
   bool captured_bulk=false;
   // Visit every prepared page and image, including the full contributor list.
   while(m->credits_playback->upcoming!=skullgirls::OriginalCreditsPlayback::absent) {
    m->credits_playback->frame=593;m->credits_tick();
    check(m->credits_error.empty()&&m->credits_nodes.size()<=2,"Page rotation loads authored images and retires old pages");
    const auto& current=m->credits_playback->pages.at(m->credits_playback->current);
    if(!captured_bulk&&std::any_of(current.rows.begin(),current.rows.end(),[](const auto& row){return row.text.find("{star}")!=std::string::npos;})) {
     captured_bulk=true;
#ifdef _WIN32
     render(L"contributors-bulk.png");
#endif
    }
   }
   if(std::string(action)=="Contributors")check(captured_bulk,"Contributor bulk rows are visited");
   m->credits_playback->frame=593;m->credits_tick();
   check(!m->credits_open()&&m->selected==3&&m->submenu&&m->cursor==cursor,"Natural completion returns to the same Extras action");
   check(probe->music_intro=="menu_intro"&&probe->music_loop=="menu_loop","Credits exit restores menu music");
  }
  m->begin_story("filia",true);
  check(m->credits_open()&&m->credits_from_story&&m->credits_playback->pages.size()==64,"Story credits use the recovered handler and catalog");
  // A route can have a post-credits scene. The handler consumes exactly one
  // route node, rather than ending the story or replaying the credits node.
  m->story->route.push_back({"Credits",""});
  m->credits_input(VK_ESCAPE,false);
  check(m->story&&m->story->route_index==1&&m->credits_open(),"Credits return resumes the enclosing route exactly once");
  m->credits_input(VK_ESCAPE,false);
  check(m->story&&m->story->phase==skullgirls::StoryPlayback::Phase::complete&&!m->credits_open(),"Final story credits complete the route");
  m->leave_story();
  std::cout<<"Original settings tests passed; "<<m->command_lists.size()<<" main-menu command lists checked\n";
 }catch(const std::exception& error){std::cerr<<error.what()<<'\n';result=1;}
 std::filesystem::remove(prefs);Gdiplus::GdiplusShutdown(token);return result;
}
