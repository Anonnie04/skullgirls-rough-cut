#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
struct SettingsAudioProbe final:skullgirls::AudioOutput {
 skullgirls::AudioPreferences preferences;skullgirls::StoryVoiceStatus voice;bool focused=true;unsigned opponent_side=9;
 void ui(const std::string&)override{} void music(const std::string&,const std::string&)override{} void stage_music(const std::string&,const std::string&)override{}
 void prepare_character(const std::string&)override{} void volumes(float,float,float)override{} void pause_combat(bool)override{} void stop_combat()override{} void tick()override{}
 skullgirls::AudioEventResult event(const std::string&,std::uint32_t,const skullgirls::FoitScriptState&,float,unsigned,const skullgirls::AudioEventNames&)override{return {};}
 void configure(const skullgirls::AudioPreferences& p)override{preferences=p;}
 void focus(bool value)override{focused=value;}
 void opponent_voices(const skullgirls::AudioPreferences&,unsigned side)override{opponent_side=side;}
 skullgirls::StoryVoiceStatus story_voice_status()override{return voice;}
};
void check(bool ok,const char* text){if(!ok)throw std::runtime_error(text);}
std::size_t row(Menu& menu,const char* key){const auto found=std::find_if(menu.original_settings_rows.begin(),menu.original_settings_rows.end(),[&](const auto& r){return r.keyword==key;});check(found!=menu.original_settings_rows.end(),"Native row exists");return found-menu.original_settings_rows.begin();}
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
  std::cout<<"Original settings tests passed\n";
 }catch(const std::exception& error){std::cerr<<error.what()<<'\n';result=1;}
 std::filesystem::remove(prefs);Gdiplus::GdiplusShutdown(token);return result;
}
