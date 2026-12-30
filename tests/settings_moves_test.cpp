#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
struct SettingsAudioProbe final:skullgirls::AudioOutput {
 skullgirls::AudioPreferences preferences;skullgirls::StoryVoiceStatus voice;bool focused=true;unsigned opponent_side=9;
 std::string music_intro,music_loop;
 void ui(const std::string&)override{} void music(const std::string& intro,const std::string& loop)override{++music_requests;music_intro=intro;music_loop=loop;} void stage_music(const std::string&,const std::string&)override{}
 void prepare_character(const std::string&)override{} void volumes(float,float,float)override{} void pause_combat(bool)override{} void stop_combat()override{} void tick()override{}
 skullgirls::AudioEventResult event(const std::string&,std::uint32_t,const skullgirls::FoitScriptState&,float,unsigned,const skullgirls::AudioEventNames&)override{return {};}
 unsigned configurations=0,previews=0,music_requests=0;
 void configure(const skullgirls::AudioPreferences& p)override{preferences=p;++configurations;}
 void announce(const std::string& slot)override{if(slot=="MatchStart")++previews;}
 void focus(bool value)override{focused=value;}
 void opponent_voices(const skullgirls::AudioPreferences&,unsigned side)override{opponent_side=side;}
 skullgirls::StoryVoiceStatus story_voice_status()override{return voice;}
};
void check(bool ok,const char* text){if(!ok)throw std::runtime_error(text);}
void check_overlay_handoffs(Menu& m) {
 const auto audio=std::make_shared<SettingsAudioProbe>();m.audio=audio;
 std::array<skullgirls::ControllerSample,2> pads{};pads[0].connected=pads[1].connected=true;
 // Both hosts handle key messages, then poll the pads, then advance the UI.
 const auto send=[&](WPARAM key) {
  if(m.accept_key_down(key,false)&&!m.replay_input(key,false)&&!m.controls_input(key,false)&&
     !m.credits_input(key,false)&&!m.online_input(key,false))
   check(!m.dispatch_menu_input(m.selection_key(key)),"Unexpected quit");
  m.controls_key_event(key,false);
  m.replay_input(key,false,false);m.controls_input(key,false,false);m.credits_input(key,false,false);
 };
 const auto poll=[&](unsigned first=0,unsigned second=0) {
  pads[0].buttons=first;pads[1].buttons=second;m.controller_frame(pads,true,send);m.tick_frontend();
 };
 const auto choose_action=[&](int section,const char* name) {
  m.selected=section;m.submenu=true;
  const auto& rows=m.options[section];
  const auto it=std::find_if(rows.begin(),rows.end(),[&](const auto& row){return row.keyword==name;});
  check(it!=rows.end(),"Missing menu action");m.cursor=it-rows.begin();poll();
 };
 for(const auto* action:{"Credits","Contributors"}) {
  choose_action(3,action);const auto calls=audio->music_requests;
  send('A');poll(2,64);poll(2,64);
  check(m.credits_playback&&!m.credits_playback->paused&&!m.credits_playback->accelerated&&
        audio->music_requests==calls+1,"Entry cannot also cancel or pause new credits");
  poll();send(VK_ESCAPE);poll(1);poll(1);
  check(!m.credits_open()&&m.submenu&&audio->music_requests==calls+2&&audio->music_intro=="menu_intro",
        "Cancel and simultaneous confirm restore menu music once without restarting credits");
  poll();poll(1);check(m.credits_open()&&audio->music_requests==calls+3,"Fresh confirm reopens credits");
  poll();send(VK_ESCAPE);send('A');poll();
  check(!m.credits_open()&&audio->music_requests==calls+4,"A second keyboard event cannot restart credits");
 }
 // The empty port fails local validation before any connection worker.
 m.online_fields[1].clear();
 for(const auto* action:{"LobbyPlay","QuickMatch_STEAM"}) {
  choose_action(5,action);send('A');poll(1);poll(1);
  check(m.online_open&&m.online_error.empty()&&!m.online_connection.valid(),"Show the form before submitting");
  poll();poll(1);
  check(!m.online_error.empty()&&!m.online_connection.valid(),"Fresh confirm validates the empty port");
  poll();send(VK_ESCAPE);poll(1);
  check(!m.online_open&&m.submenu,"Back cannot reopen the connection form");
 }
 choose_action(3,"Replay Theater");send('A');send(VK_ESCAPE);poll();
 check(m.replay_menu_open,"An overlapping Escape cannot dismiss Replay Theater");
 send(VK_ESCAPE);poll();check(!m.replay_menu_open,"A new Escape closes Replay Theater");
 m.controls_file=m.audio_preferences_file.parent_path()/"overlap-controls.ini";
 choose_action(7,"Controls");send('A');poll(64);poll(64);
 check(m.controls_open&&!m.controls_menu.panes[0].closed&&!std::filesystem::exists(m.controls_file),
       "Holding Start across entry cannot save and close Controls");
 poll();poll(2);check(m.controls_menu.panes[0].closed,"Fresh Back closes the Controls pane");
}
void check_settings_edges(Menu& m) {
 const auto audio=std::make_shared<SettingsAudioProbe>();m.audio=audio;
 const auto voices=m.audio_rows();
 const auto announcer=std::find_if(voices.begin(),voices.end(),[](const auto& r){return r.character=="announcer";});
 check(announcer!=voices.end(),"Announcer selector exists");
 m.open_original_settings();m.audio_settings=true;m.audio_cursor=announcer-voices.begin();
 m.audio_preferences.announcer=0;
 std::array<skullgirls::ControllerSample,2> pads{};pads[0].connected=true;
 std::vector<WPARAM> keys;
 const auto tick=[&](unsigned buttons){
  keys.clear();pads[0].buttons=buttons;
  m.controller_frame(pads,true,[&](WPARAM key){
   keys.push_back(key);
   if(m.audio_settings)m.audio_input(key,false);
  });
 };
 const auto bind_right=[&](unsigned slot){
  m.controls_profile={};
  skullgirls::OriginalControlsPad pad;pad.connected=pad.assigned=true;pad.current[slot]=1;
  std::vector<skullgirls::OriginalControlsUsedInput> used;
  check(skullgirls::original_controls_capture_update(0,m.controls_profile.keyboard_slots,pad,{},false,"Right",
        used,m.controls_profile.tables,m.controls_profile.settings).assignment.accepted,"Bind Right to a menu button");
  tick(0);
 };
 bind_right(12); // A is also fixed menu confirm.
 const auto file=m.audio_preferences_file;
 m.audio_preferences_file=file.parent_path(); // An existing directory cannot be replaced by a save.
 tick(1);
 check(m.audio_save_failed&&audio->configurations==1&&audio->previews==1&&m.audio_preferences.announcer==1,
       "One confirm changes, attempts to save and previews once even when saving fails");
 m.audio_preferences_file=file;
 for(unsigned i=1;i<18;++i)tick(1);
 check(audio->previews==1,"Held confirm has no delayed second edge");
 tick(1);check(audio->previews==2&&!m.audio_save_failed,"The first real direction repeat still works");
 tick(0);tick(1);check(audio->previews==3,"A second physical press still previews");
 bind_right(13); // B is also fixed menu cancel.
 tick(2);
 check(!m.audio_settings&&audio->previews==3&&audio->configurations==3,"Cancel cannot change the value before leaving");
 m.controls_profile={};tick(0);
 constexpr unsigned right=1u<<14;
 for(unsigned i=0;i<18;++i)tick(right);
 tick(right|1);
 check(keys==std::vector<WPARAM>{VK_RIGHT,'Z'},"An independent D-pad repeat survives a confirm tap");
 tick(right);check(keys.empty(),"Releasing confirm does not retrigger the held direction");
 m.controls_profile.tables.keyboard[0][9]={false,'Q'};
 const auto cancel=m.controls_menu_key('Q');
 m.audio_settings=true;m.audio_input(cancel,false);
 check(!m.audio_settings&&m.original_settings_open,"Configured MP backs out of Voice Settings");
 m.original_settings_open=false;m.open_video_settings();m.video_input(cancel,false);
 check(!m.video_settings_open&&m.video_draft.empty(),"Configured MP discards staged Video Settings");
}

void check_settings_text(Menu& m) {
 skullgirls::SpriteArchive core(m.game_data/"core.gfs"),ui(m.game_data/"ui.gfs");
 const auto bytes=ui.read("ui/config/Options/exitgame.ini");
 const auto dialog=skullgirls::read_original_settings(std::string(bytes.begin(),bytes.end()));
 check(dialog.size()==1&&dialog[0].keyword=="OPT_STR_EXITGAME_NO_SAVE"&&dialog[0].choices.size()==2,"Installed exit confirmation");
 const auto saved=m.audio_preferences.original_settings;
 Gdiplus::Bitmap surface(1280,720,PixelFormat32bppPARGB);
 Gdiplus::Graphics dc(&surface);
 const auto localized=[&](const std::wstring& s){
  const auto it=m.ui_translations.find(s);
  return it==m.ui_translations.end()?s:it->second;
 };
 const auto pair=[&](const std::wstring& name,const std::wstring& choice,float size,float value_size){
  const auto label=localized(name),value=localized(choice);
  const auto fitted=Menu::settings_label_size(dc,label.c_str(),value.c_str(),size,value_size);
  const auto width=Menu::settings_text_width(dc,label.c_str(),fitted)+Menu::settings_text_width(dc,value.c_str(),value_size);
  check(fitted>=14&&width+(value.empty()?0:8)<=Menu::settings_row_width,"Localized settings row fits one line with a visible gap");
 };
 for(const auto* language:{"English","French","German","Italian","Spanish","Japanese","Portuguese"}) {
  m.audio_preferences.original_settings["OPT_STR_GAME_LANGUAGE"]=language;
  m.load_settings_localization(core);
  const auto exact=[&](const std::string& key){return Menu::story_wide(m.ui_localization.by_key.at(key));};
  m.front_menu_input(VK_ESCAPE);
  const auto actions=m.front_menu_footer();
  check(m.exit_prompt&&localized(m.front_menu_caption())==(m.active_language=="en"?L"":exact("Exit")+L"\n")+exact(dialog[0].text),
        "Root exit prompt includes the installed unsaved-progress warning");
  check(actions.find(exact(dialog[0].choices[0]))!=std::wstring::npos&&actions.find(exact(dialog[0].choices[1]))!=std::wstring::npos,
        "Exit legend uses both installed choices");
  m.front_menu_input(VK_ESCAPE);
  check(!m.exit_prompt&&m.front_menu_footer().find(exact("Accept"))!=std::wstring::npos,"Cancel restores the menu legend");
  m.audio_preferences.original_settings["OPT_STR_GAME_LANGUAGE"]=m.active_language=="en"?"French":"English";
  auto restart=exact("RestartRequired");
  restart.erase(std::remove(restart.begin(),restart.end(),L'\n'),restart.end());
  check(m.settings_notice()==restart,"Complete restart notice fits a single footer line");
  m.audio_preferences.original_settings["OPT_STR_GAME_LANGUAGE"]=language;
  for(const auto& section:m.options)for(auto option:section) {
   const auto title=m.active_language=="en"?option.label:exact(option.keyword.empty()?"Back":option.keyword);
   float prior=0;
   for(std::size_t i=0;i<std::max<std::size_t>(1,option.choices.size());++i) {
    option.choice=i;
    const auto row=m.front_menu_row(option,i);
    auto expected=title;
    if(!option.choices.empty()) {
     const auto& value=option.choices[i];
     expected+=L"   ‹ "+(m.active_language=="en"?value:exact(std::string(value.begin(),value.end())))+L" ›";
    }
    check(row==expected,"Menu rows use the installed action and choice keys, preserving English labels");
    const auto size=m.front_menu_row_size(dc,option,row);
    check(size>=14&&(!prior||prior==size)&&Menu::settings_text_width(dc,row.c_str(),size)<=350,
          "All difficulty values share a readable size inside the submenu");
    prior=size;
   }
  }
  if(m.active_language=="fr") {
   check(localized(descriptions[3])==exact("ExtrasDesc")&&localized(descriptions[7])==exact("Optionsdesc"),
         "Root descriptions use the supplied Extras and Help keys");
   check(localized(L"VOICE SETTINGS")==L"Réglages des voix"&&localized(L"Male (English)")==exact("AnnouncerMale"),
         "Voice Settings uses the translated title and first English announcer");
  }
  for(const auto* rows:{&m.original_settings_rows,&m.original_video_rows})for(const auto& row:*rows) {
   const auto label=skullgirls::original_setting_label(row.text);
   if(row.choices.empty())pair(label,L"",21,20);
   for(const auto& choice:row.choices)
    pair(label,skullgirls::original_setting_label(choice),21,rows==&m.original_video_rows?19:20);
  }
  for(const auto& row:m.audio_rows()){
   if(row.choices.empty())pair(row.label,L"",19,18);
   for(const auto& choice:row.choices)pair(row.label,choice,19,18);
  }
 }
 m.audio_preferences.original_settings=saved;
 m.load_settings_localization(core);
}
void check_menu_column(const Menu& m) {
 const auto& rows=m.menu_column.rows;
 std::array<int,9> first{},last{};
 for(unsigned i=0;i<rows.size();++i){
  const auto& row=rows[i];
  check(row.image&&row.width==290&&row.height==32+2*Menu::MenuColumn::pad,"Shipped right column uses text bounds");
#ifdef _WIN32
  first[i]=row.height;last[i]=-1;
  for(int y=0;y<row.height;++y)for(int x=0;x<row.width;++x){
   Gdiplus::Color color;
   check(row.image->GetPixel(x,y,&color)==Gdiplus::Ok,"Read menu glyph");
   if(color.GetA()>=12){first[i]=std::min(first[i],y);last[i]=y;break;}
  }
  check(last[i]>=first[i],"Every localized heading contains visible text");
#endif
 }
#ifdef _WIN32
 // Cycling the selection can place any adjacent headings together.
 for(unsigned i=0;i<rows.size();++i)
  check(last[i]<39+first[(i+1)%rows.size()],"Neighboring menu headings fit the narrowest spacing");
#endif
}
std::size_t row(Menu& menu,const char* key){const auto& rows=menu.active_original_settings_rows();const auto found=std::find_if(rows.begin(),rows.end(),[&](const auto& r){return r.keyword==key;});check(found!=rows.end(),"Native row exists");return found-rows.begin();}
void choose(Menu& menu,const char* key,WPARAM keypress){menu.original_settings_cursor=row(menu,key);menu.original_settings_input(keypress,false);}
void check_settings_devices(const std::filesystem::path& data,const std::filesystem::path& file) {
 auto owner=std::make_unique<Menu>();auto& m=*owner;m.load(data,file);m.title_visible=m.entering_menu=false;
 auto audio=std::make_shared<SettingsAudioProbe>();m.audio=audio;
 std::array<skullgirls::ControllerSample,2> pads{};pads[0].connected=true;
 // Use the hosts' key-message / controller-poll / frontend order, including
 // repeated messages and their real releases. Never open a device or a window.
 const auto down=[&](WPARAM key,bool repeated=false){
  if(!m.accept_key_down(key,repeated))return;
  const auto logical=m.selection_key(key);
  if(!m.video_input(logical,repeated)&&!m.original_settings_input(logical,repeated)&&!m.audio_input(logical,repeated))
   check(!m.dispatch_menu_input(logical),"Unexpected quit during settings");
 };
 const auto tap=[&](WPARAM key){down(key);m.controls_key_event(key,false);};
 const auto poll=[&](unsigned buttons=0,bool focused=true){
  pads[0].buttons=buttons;m.controller_frame(pads,focused,tap);m.tick_frontend();
 };
 const auto select=[&](const char* keyword){
  m.selected=7;m.submenu=true;const auto& rows=m.options[7];
  const auto it=std::find_if(rows.begin(),rows.end(),[&](const auto& item){return item.keyword==keyword;});
  check(it!=rows.end(),"Missing settings action");m.cursor=it-rows.begin();poll();
 };
 select("Settings");tap('A');poll(1);poll(1);
 check(m.original_settings_open&&m.original_setting_value("OPT_INT_MASTER_VOL")=="100"&&
       !std::filesystem::exists(file)&&!audio->configurations,"Opening Settings must not save a muted profile");
 poll();m.original_settings_cursor=row(m,"voiceSettings.ini");tap('A');poll(1);poll(1);
 check(m.audio_settings&&!audio->configurations&&!std::filesystem::exists(file),
       "Entering Voice Settings must not change opponent voices");
 poll();
 const auto voices=m.audio_rows();
 const auto ann=std::find_if(voices.begin(),voices.end(),[](const auto& r){return r.character=="announcer";});
 check(ann!=voices.end(),"Missing announcer");m.audio_cursor=ann-voices.begin();
 m.controls_profile.tables.keyboard[0][8]={false,'Q'};m.controls_profile.save(m.controls_file);m.load_controls_profile();
 check(m.selection_key('Q')=='A'&&m.selection_key('A')==0,"Reload remapped accept");
 tap('Q');poll(1);poll(1);
 check(audio->previews==1&&audio->configurations==1&&skullgirls::read_audio_preferences(file).announcer==1,
       "Two confirms on one visible announcer row save and preview once");
 poll();down(VK_RIGHT);poll();down(VK_RIGHT,true);poll();
 check(audio->previews==3,"A held keyboard direction repeats normally");
 m.set_audio_focus(false);m.release_practice_inputs();poll(0,false);m.set_audio_focus(true);poll();
 down(VK_RIGHT,true);poll();
 check(audio->previews==3&&skullgirls::read_audio_preferences(file).announcer==3,
       "An orphan keyboard repeat after focus loss must not change the saved announcer");
 m.controls_key_event(VK_RIGHT,false);tap(VK_RIGHT);poll();
 check(audio->previews==4,"Fresh keyboard direction works after focus returns");
 tap(VK_ESCAPE);poll(1);poll(1);
 check(!m.audio_settings&&m.original_settings_open,"Back cannot reopen the voice panel");
 poll();tap(VK_ESCAPE);poll(1);poll(1);
 check(!m.original_settings_open&&m.submenu,"Back cannot reopen Settings");
 select("VideoSettings");tap('Q');poll(1);poll(1);
 check(m.video_settings_open&&m.video_draft==m.audio_preferences.original_settings,"Opening Video leaves its draft unchanged");
 poll();tap(VK_ESCAPE);poll(1);poll(1);
 check(!m.video_settings_open&&m.video_draft.empty(),"Back cannot reopen Video");
 select("Settings");tap('Q');tap('Z');poll();
 check(m.original_settings_open&&audio->configurations==4,"Two keyboard confirms cannot edit a newly opened row");
 tap(VK_ESCAPE);tap('Q');poll();check(!m.original_settings_open,"Fresh Back reaches Help");
 std::filesystem::remove(file);std::filesystem::remove(m.controls_file);
}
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
 const auto profile=out/("profile-"+std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
 if(!std::filesystem::create_directory(profile))return 1;
 const auto prefs=profile/"preferences.ini";
 try{
  check_settings_devices(argv[1],prefs);
  auto m=std::make_unique<Menu>();m->load(argv[1],prefs);m->title_visible=false;m->entering_menu=false;
  check(!std::filesystem::exists(prefs)&&!std::filesystem::exists(m->controls_file),"Startup leaves a fresh profile untouched");
  check_menu_column(*m);
  check_settings_text(*m);
  check(m->original_settings_rows.size()==16,"Native options.ini row count, commented entries excluded");
  check(m->original_voice_rows.size()==19,"Native voice page loaded");
  const auto front=[&](WPARAM key){return m->front_menu_input(m->controls_menu_key(key));};
  m->selected=0;
  front(VK_UP);check(m->selected==8,"Root up wraps to Exit");
  front(VK_DOWN);check(m->selected==0,"Root down wraps to the first header");
  for(int index=0;index<9;++index) {
   check(m->selected==index&&!m->submenu&&!m->unavailable&&!m->exit_prompt,"Fresh root selection");
   check(!front('A'),"Choosing a root item cannot close the window immediately");
   if(index<3) {
    check(m->unavailable,"Service-only header reports unavailable");
    front(VK_ESCAPE);check(!m->unavailable&&!m->exit_prompt,"Back dismisses unavailable");
    front('Z');
   } else if(index<8) {
    check(m->submenu&&m->cursor==m->default_cursor[index],"Submenu opens with its authored selection");
    const auto count=m->options[index].size();
    for(std::size_t i=0;i<count;++i)front(VK_DOWN);
    check(m->cursor==m->default_cursor[index],"Submenu selection wraps");
    front(VK_ESCAPE);check(!m->submenu&&m->selected==index,"Back returns to the same header");
   } else {
    check(m->exit_prompt&&front('Z'),"Only a second accept confirms exit");
    front('S');check(!m->exit_prompt,"Cancel returns to the root");
   }
   front(VK_DOWN);
  }
  auto& lp=m->controls_profile.tables.keyboard[0][8];
  const auto previous_lp=lp;lp={false,'Q'};
  check(m->front_menu_footer().find(L"Q")!=std::wstring::npos,"Menu legend follows the configured keyboard");
  check(m->settings_footer().find(L"Q")!=std::wstring::npos,"Settings and Voice follow remapped accept keys");
  front('A');check(!m->unavailable,"Unbound accept cannot activate an item");
  front('Q');check(m->unavailable,"The key from the legend activates the item");
  front(VK_ESCAPE);lp=previous_lp;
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
  check(!m->settings_notice().empty(),"Language change prompts for restart");
  auto restarted=std::make_unique<Menu>();restarted->load(argv[1],prefs);
  check(!std::filesystem::exists(restarted->controls_file)&&restarted->controls_key_binding(0,16,'V')&&
        restarted->controls_profile.tables.pad[0][13].code==17&&restarted->controls_profile.value("OPT_STR_RIGHTSTICKASSIST",0)=="On",
        "Saving Settings and restarting preserves fresh keyboard, trigger and assist defaults without writing Controls");
  check(restarted->active_language=="es","Saved Spanish choice selects the original Spanish asset");
  check(restarted->ui_localization.text("MasterVolume","")!="Master Volume","Stock UI strings are translated");
  check_menu_column(*restarted);
  const auto footer=restarted->settings_footer();
  check(footer.find(L"Navegar")!=std::wstring::npos&&footer.find(L"Aceptar")!=std::wstring::npos&&
        footer.find(L"Cancelar")!=std::wstring::npos,"Menu actions use installed Spanish labels");
  check(restarted->settings_notice().empty(),"Restart clears the language reminder");
  check(restarted->ui_translations.at(L"Yes")==L"Sí","UI keys override identical dialogue strings");
#ifdef _WIN32
  restarted->title_visible=false;restarted->original_settings_open=true;
  {Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color(255,0,0,0));restarted->paint(dc);check(image.Save((out/L"settings-spanish.png").c_str(),&png)==Gdiplus::Ok,"Localized settings render");}
#endif
  // Older releases saved the three gains before Controls had its own file.
  const auto reload=[&]{restarted->load_original_settings();restarted->load_controls_profile();};
  {std::ofstream legacy(prefs);legacy<<"effects 0.8\nmusic 0.65\nvoices 0.85\nstory_japanese 0\nannouncer 0\n";}
  // A temporarily unreadable startup must not replace existing preferences
  // with the fallback defaults when a later option change first reaches disk.
  const auto held=profile/"held-settings.ini";
  std::filesystem::rename(prefs,held);std::filesystem::create_directory(prefs);
  reload();check(restarted->audio_load_failed&&!restarted->settings_notice().empty(),"Unreadable settings are reported");
  std::filesystem::remove(prefs);std::filesystem::rename(held,prefs);
  restarted->audio_preferences.announcer=2;restarted->save_original_settings();
  check(restarted->audio_save_failed&&restarted->audio_preferences.announcer==2&&
        skullgirls::read_audio_preferences(prefs).announcer==0,
        "A fallback option edit stays live without overwriting the original settings");
  reload();
  check(!restarted->audio_save_failed&&restarted->controls_key_binding(1,8,'V')&&restarted->controls_profile.tables.pad[0][10].code==17,
        "Legacy settings retain the preview P2 keyboard and trigger bindings");
  restarted->original_settings_open=true;choose(*restarted,"ACT_RESTORE_DEFAULTS",VK_RETURN);reload();
  check(restarted->controls_key_binding(1,8,'V')&&!std::filesystem::exists(restarted->controls_file),
        "Restoring game settings preserves the preview layout on reload");
  skullgirls::ControlsProfile custom;custom.tables.keyboard[0][8]={false,'Q'};custom.save(restarted->controls_file);
  reload();
  check(restarted->controls_key_binding(0,8,'Q')&&restarted->controls_key_binding(0,16,'V'),
        "An explicit Controls save takes precedence over the preview fallback");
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
   const auto initial_frame=m->credits_playback->frame;
   for(unsigned tick=0;tick<30;++tick)m->tick_frontend();
   check(m->credits_playback->frame>initial_frame,"The shared Windows and Linux loop advances credits");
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
   m->credits_input('R',false,false);m->credits_tick();m->credits_input('R',false);
   check(!m->credits_playback->paused,"Rebound second keyboard Start resumes credits");
   m->credits_input('R',false,false);m->credits_tick();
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
   // Both hosts drain keyboard messages, poll the pads and then tick credits.
   m->credits_input(VK_RETURN,false);pads[1].buttons=1u<<6;
   m->controller_frame(pads,true,command_key);m->credits_tick();
   check(m->credits_playback->paused,"Keyboard and P2 pad Start pause once in the same tick");
   m->credits_input(VK_RETURN,false,false);m->controller_frame(pads,true,command_key);m->credits_tick();
   check(m->credits_playback->paused,"Held P2 Start cannot resume a tick later");
   pads[1].buttons=0;m->controller_frame(pads,true,command_key);m->credits_tick();
   m->credits_input(VK_ESCAPE,false);pads[1].buttons=2;
   m->controller_frame(pads,true,command_key);m->credits_tick();
   check(m->credits_playback&&!m->credits_playback->paused&&probe->music_intro=="skull_end_InJustAMomentsTime",
         "Keyboard and P2 pad cancel resume once without leaving credits or restoring menu music");
   m->credits_input(VK_ESCAPE,false,false);m->controller_frame(pads,true,command_key);m->credits_tick();
   check(m->credits_open(),"Held P2 cancel cannot exit a tick later");
   pads[1].buttons=0;m->controller_frame(pads,true,command_key);m->credits_tick();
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
  m->tick_frontend();
  check(!m->story&&!m->credits_open(),"The last credits page returns without a confirmation key");
  check_settings_edges(*m);
  check_overlay_handoffs(*m);
  std::cout<<"Original settings tests passed; "<<m->command_lists.size()<<" main-menu command lists checked\n";
 }catch(const std::exception& error){std::cerr<<error.what()<<'\n';result=1;}
 std::filesystem::remove(prefs);std::filesystem::remove(profile/"rough-cut-controls.ini");std::filesystem::remove(profile);
 Gdiplus::GdiplusShutdown(token);return result;
}
