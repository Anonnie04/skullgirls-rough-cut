#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
void check(bool b,const char* message){if(!b)throw std::runtime_error(message);}
void controls_short_taps(Menu& m){
 const auto original=m.controls_profile;const auto file=m.controls_file;
 m.controls_file=file.parent_path()/"quick-controls.ini";m.open_controls();
 std::array<skullgirls::ControllerSample,2> pads{};pads[1].connected=true;pads[1].instance_id=72;
 const auto poll=[&](unsigned second=0){pads[1].buttons=second;m.controls_frame(pads,true);};
 const auto pulse=[&](WPARAM key){
  check(m.accept_key_down(key,false)&&m.controls_input(key,false),"Controls receives a keyboard press");
  m.controls_key_event(key,false);m.controls_input(key,false,false);
 };
 const auto tap=[&](WPARAM key){pulse(key);poll();};
 const auto move=[&](unsigned side){if(side){poll(1u<<12);poll();}else tap(VK_DOWN);};
 const auto& panes=m.controls_menu.panes;
 poll();
 for(unsigned side=0;side<2;++side){
  if(side)tap(9); // Tab directs the keyboard to player two.
  for(int row=0;row<9;++row)move(side);
  check(m.controls_keyboard_side==side&&panes[side].cursor==9,"Each pane reaches Light Punch");
  pulse(VK_RETURN);pulse('T');poll();
  check(m.controls_menu.capturing(side),"A second key during activation cannot become the binding");
  pulse('R');m.release_practice_inputs();poll();
  check(m.controls_menu.capturing(side),"A completed tap before focus loss cannot bind on return");
  const auto key=side?'W':'Q';tap(key);
  check(!m.controls_menu.capturing(side)&&m.controls_key_binding(side,8,key)&&!m.controls_keyboard.state.current[key],
        "Controls binds a released tap to the active keyboard bank only");
  move(side);check(panes[side].cursor==10,"The first Down after a completed tap is not swallowed");
  for(int row=10;row<21;++row)move(side);
 }
 tap('W');check(panes[1].closed&&!panes[0].closed,"P2 saves with the new binding");tap(9);tap('Q');
 for(int i=0;i<6;++i)poll();
 skullgirls::ControlsProfile loaded;loaded.load(m.controls_file);
 check(!m.controls_open&&loaded.tables.keyboard[0][8].code=='Q'&&loaded.tables.keyboard[1][8].code=='W',
       "Both quick bindings survive save and reload");
 m.open_controls();
 for(unsigned i=0;i<23&&m.controls_menu.rows[panes[0].cursor].keyword!="ACT_CONFIGALL";++i)move(0);
 tap('Q');tap('R');tap('T');
 check(panes[0].capture.action==2&&panes[0].used.size()==2&&m.controls_key_binding(0,0,'R')&&m.controls_key_binding(0,1,'T'),
       "Config All accepts consecutive short taps in separate polls");
 tap(VK_ESCAPE);tap(VK_ESCAPE);for(int i=0;i<6;++i)poll();
 check(!m.controls_open,"Cancel leaves the capture and editor");
 m.release_practice_inputs();m.controls_profile=original;m.controls_file=file;
}
void controls_screen(Menu& m){
 const auto original_profile=m.controls_profile;const auto original_file=m.controls_file;
 const auto file=std::filesystem::temp_directory_path()/("rough-cut-controls-live-"+std::to_string(Menu::Clock::now().time_since_epoch().count())+".ini");
 struct Cleanup {std::filesystem::path file;~Cleanup(){std::error_code e;std::filesystem::remove(file,e);}} cleanup{file};
 m.controls_file=file;m.controls_profile=skullgirls::ControlsProfile{};
 m.selected=7;const auto found=std::find_if(m.options[7].begin(),m.options[7].end(),[](const auto& row){return row.keyword=="Controls";});
 check(found!=m.options[7].end(),"Controls action is present in the authored Help menu");
 m.cursor=unsigned(found-m.options[7].begin());m.activate_menu_option();
 check(m.controls_open&&m.controls_scene&&m.controls_error.empty(),"Controls action loads original scene and textures");
 check(m.controls_menu.rows.size()==23,"All original desktop Controls rows are available");
 m.controls_menu.panes[0].cursor=9;
 m.controls_key_event(VK_RETURN,true);m.controls_input(VK_RETURN,false);
 std::array<skullgirls::ControllerSample,2> pads{};
 m.controls_frame(pads,true);check(m.controls_menu.panes[0].capture.waiting,"Controls activation key cannot be rebound immediately");
 m.controls_key_event(VK_RETURN,false);m.controls_frame(pads,true);
 m.controls_key_event('Q',true);m.controls_frame(pads,true);
 check(!m.controls_menu.capturing(0)&&m.controls_profile.tables.keyboard[0][8].code=='Q',"Live Controls captures a replacement LP key");
 m.controls_key_event('Q',false);m.controls_frame(pads,true);
 // A removed binding must not fall through as a legacy menu command.
 check(m.controls_menu_key('A')==0,"Unbound old LP is not a menu accept command");
 m.controls_input('A',false);
 check(!m.controls_menu.capturing(0),"Old LP cannot reopen capture after rebinding");
 m.controls_profile.tables.keyboard[0][1]=m.controls_profile.tables.keyboard[0][5]={false,'W'};
 const auto previous_cursor=m.controls_menu.panes[0].cursor;
 m.controls_input(VK_DOWN,false);
 check(m.controls_menu.panes[0].cursor==previous_cursor,"Old Down cannot move the Controls cursor after rebinding");
 m.controls_input('W',false);
 check(m.controls_menu.panes[0].cursor==previous_cursor+1,"Rebound Down moves the Controls cursor");
 m.controls_profile.tables.keyboard[0][1]=m.controls_profile.tables.keyboard[0][5]={false,VK_DOWN};
 m.controls_menu.panes[0].cursor=previous_cursor;
 check(m.controls_menu_key('V',1,true)==0,"Fresh unmapped P2 key cannot retain a preview menu command");
 m.controls_tick=30;
 Gdiplus::Bitmap image(1280,720,PixelFormat32bppARGB);Gdiplus::Graphics graphics(&image);m.paint_controls(graphics);
#ifdef _WIN32
 if(const auto* output=std::getenv("SKULLGIRLS_CONTROLS_CAPTURE")) {
  const CLSID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
  check(image.Save(std::filesystem::path(output).c_str(),&png,nullptr)==Gdiplus::Ok,"Controls screenshot saved");
 }
#endif
 m.controls_menu.panes[0].cursor=21;
 m.controls_file=file/"missing-parent"/"controls.ini";m.controls_command(0,VK_RETURN);
 check(m.controls_open&&!m.controls_menu.panes[0].closed&&!m.controls_error.empty(),"A failed save keeps the editable Controls screen open");
 m.controls_file=file;m.controls_command(0,VK_RETURN);
 check(m.controls_open,"Accept waits for the authored outro");
 for(unsigned tick=0;tick<6;++tick)m.controls_frame(pads,true);
 check(!m.controls_open&&std::filesystem::exists(file),"Accept saves and closes the untouched second pane");
 skullgirls::ControlsProfile loaded;loaded.load(file);check(loaded.tables.keyboard[0][8].code=='Q',"Live Controls save reloads the captured key");
 m.practice_paused=false;m.practice_keys_held={};m.practice_attack_edges={};
 m.practice_key('Q',true);m.practice_key('Q',false);
 check(m.practice_keys_held[0]==0&&m.practice_attack_edges[0]==16,"Remapped short keyboard tap reaches combat exactly once");
 check(m.controls_menu_key('Q')=='A',"Rebound LP retains its menu accept action");
 m.controls_profile.tables.keyboard[0][14]={false,'T'};
 check(m.controls_gameplay_command('T')==VK_RETURN&&m.controls_gameplay_command('T',true)==VK_RETURN,"Configured Start reaches offline and online pause commands");
 m.controls_profile.tables.keyboard[0][15]={false,'Y'};
 check(m.controls_gameplay_command('Y')==VK_BACK,"Configured Select reaches Training's existing Select action");
 m.controls_profile.tables.keyboard[1][8]={false,'U'};
 check(m.controls_menu_key('U',1,true)=='V',"P2 keyboard remap reaches the P2 selection consumer");
 m.intro_loading_key('Q',true);check(m.intro_loading_keys[0]==16,"Loading reads the same edited binding");m.intro_loading_key('Q',false);
 m.online_held=m.online_edges=0;m.controls_key_event('Q',true);m.online_held=m.controls_keyboard_input(0).held;m.online_key_up('Q');
 check(m.online_held==0,"Online release consumes the configured local keyboard bank");
 m.release_practice_inputs();m.controls_profile=original_profile;m.controls_file=original_file;
}
void controls_recovery(Menu& m){
 const auto file=m.controls_file;
 const auto read=[](const std::filesystem::path& path){
  std::ifstream in(path,std::ios::binary);
  return std::string(std::istreambuf_iterator<char>(in),std::istreambuf_iterator<char>());
 };
 const auto wait=[&]{
  std::array<skullgirls::ControllerSample,2> pads{};
  for(unsigned tick=0;tick<6;++tick)m.controls_frame(pads,true);
  check(!m.controls_open,"Controls recovery leaves through the authored outro");
 };
 unsigned backups=0;
 for(const std::string original:{"rough-cut-controls 1\n\"keyboard_slot_0\" \"1\"\n","rough-cut-controls 2\n\"end\" \"1\"\n"}){
  std::ofstream(file,std::ios::binary)<<original;
  m.load_controls_profile();m.open_controls();
  check(m.controls_scene&&!m.controls_error.empty(),"Opening Controls retains a profile load warning");
  m.controls_input(VK_ESCAPE,false);wait();
  check(read(file)==original,"Backing out leaves the unreadable file alone");
  m.open_controls();check(!m.controls_error.empty(),"The warning survives reopening the editor");
  m.controls_profile.tables.keyboard[0][8]={false,'Q'};
  m.controls_menu.panes[0].cursor=21;
  if(!backups){
   m.controls_file=file.parent_path()/"blocked";
   check(std::filesystem::create_directory(m.controls_file),"Simulate an invalid backup source");
   m.controls_input(VK_RETURN,false);
   check(!m.controls_menu.panes[0].closed&&!m.controls_error.empty()&&read(file)==original,
         "A backup failure leaves the original and editor intact");
   m.controls_file=file;
  }
  m.controls_input(VK_RETURN,false);wait();
  m.load_controls_profile();
  check(m.controls_error.empty()&&m.controls_key_binding(0,8,'Q'),"A replacement binding survives restart");
  unsigned count=0;bool matched=false;
  for(const auto& item:std::filesystem::directory_iterator(file.parent_path()))
   if(item.path().filename().string().find("rough-cut-controls.ini.bak-")==0){++count;matched|=read(item.path())==original;}
  ++backups;check(count==backups&&matched,"Explicit save preserves each failed profile byte for byte");
 }
 // A valid Windows text edit must not be treated as a damaged profile.
 const auto saved=read(file);std::ofstream crlf(file,std::ios::binary);
 for(char c:saved){if(c=='\n')crlf.put('\r');crlf.put(c);}crlf.close();
 m.load_controls_profile();
 check(m.controls_error.empty()&&m.controls_key_binding(0,8,'Q'),"Windows line breaks retain configured bindings");
}
void mapping(){
 using namespace skullgirls;ControllerMapper m;ControllerSample p;p.connected=true;m.update(p,true);
 const std::array<std::pair<unsigned,unsigned>,6> cases{{{2,16},{3,32},{0,128},{1,256},{9,112},{10,896}}};
 for(auto [button,mask]:cases){p.buttons=1u<<button;auto f=m.update(p,true);check(f.held==mask&&f.pressed==mask,"Six-button layout and bumper macros map to combat masks");check(m.update(p,true).pressed==0,"Held attacks produce one edge");p.buttons=0;m.update(p,true);}
 p.buttons=1u<<9;m.update(p,true);p.buttons=0;p.axes[5]=7000;check(m.update(p,true).held==0,"Releasing a bumper macro cannot latch a trigger");
 p.axes[5]=9000;check(m.update(p,true).held==64,"RT maps HP");p.axes[5]=7000;check(m.update(p,true).held==64,"Trigger hysteresis prevents threshold chatter");p.axes[5]=6000;check(m.update(p,true).held==0,"Trigger releases below lower threshold");p.axes[5]=0;p.axes[4]=9000;check(m.update(p,true).held==512,"LT maps HK");p.axes={};m.update(p,true);
 p.axes[0]=-20000;p.axes[1]=20000;check(m.update(p,true).held==5,"Analog stick maps diagonal directions");p.axes={};p.buttons=(1u<<13)|(1u<<14);check(m.update(p,true).held==0,"Opposing directions resolve neutral");
 p.buttons=1;m.update(p,false);check(m.update(p,true).held==0,"Focus return suppresses held buttons");p.buttons=0;m.update(p,true);p.buttons=1;check(m.update(p,true).pressed==128,"Release rearms controller after focus loss");
 p.connected=false;check(m.update(p,true).disconnected,"Unplug is reported once");check(!m.update(p,true).disconnected,"Disconnect is not repeated");p.connected=true;p.buttons=1;check(m.update(p,true).held==0,"Reconnect while held is neutral until release");
}
void remap_screen(Menu& m){
 const auto original_profile=m.controls_profile;const auto original_slots=m.controller_slots;
 m.controls_profile=skullgirls::ControlsProfile{};m.controls_keyboard.clear();m.training=Menu::TrainingView::none;
 std::array<skullgirls::ControllerSample,5> pads{};
 for(unsigned slot=0;slot<5;++slot){pads[slot].connected=true;pads[slot].instance_id=slot+1;pads[slot].name="Test Pad "+std::to_string(slot+1);}
 std::vector<WPARAM> commands;const auto emit=[&](WPARAM key){commands.push_back(key);};
 m.controller_frame(pads,true,emit);
 m.selected=7;const auto found=std::find_if(m.options[7].begin(),m.options[7].end(),[](const auto& row){return row.keyword=="ControllerRemap";});
 check(found!=m.options[7].end(),"Controller Remap action is present in authored Help");
 m.cursor=unsigned(found-m.options[7].begin());const auto cursor=m.cursor;m.activate_menu_option();
 check(m.controller_remap_open&&m.controller_remap_scene&&m.controller_remap_error.empty(),"Controller Remap action loads original scene and textures");
 m.controller_frame(pads,true,emit);
 pads[4].buttons=1u<<13;m.controller_frame(pads,true,emit);
 check(m.controller_remap.staged.pads[0]==4,"Fifth physical pad can choose P1");
 pads[4].buttons=0;m.controls_key_event(VK_RIGHT,true);m.controller_frame(pads,true,emit);
 check(m.controller_remap.staged.keyboards[1]==0,"First physical keyboard bank can choose P2");
 m.controls_key_event(VK_RIGHT,false);m.controller_frame(pads,true,emit);
 m.controller_remap_tick=30;
 Gdiplus::Bitmap image(1280,720,PixelFormat32bppARGB);Gdiplus::Graphics graphics(&image);m.paint_controller_remap(graphics);
#ifdef _WIN32
 if(const auto* output=std::getenv("SKULLGIRLS_REMAP_CAPTURE")) {
  const CLSID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
  check(image.Save(std::filesystem::path(output).c_str(),&png,nullptr)==Gdiplus::Ok,"Remap screenshot saved");
 }
#endif
 pads[4].buttons=1;m.controller_frame(pads,true,emit);
 check(m.controller_remap_closing&&m.controller_slots==std::array<int,2>{4,0}&&m.controls_profile.keyboard_slots==std::array<int,2>{1,0},"Confirm publishes native fallback assignments and swapped keyboard ownership");
 for(unsigned tick=0;tick<11;++tick)m.controller_frame(pads,true,emit);
 check(!m.controller_remap_open&&m.cursor==cursor&&m.selected==7,"Authored outro returns to the same Help entry");
 commands.clear();m.controller_frame(pads,true,emit);check(commands.empty(),"Held confirm cannot accept another menu action");
 pads[4].buttons=0;m.controller_frame(pads,true,emit);pads[0].buttons=1;m.controller_frame(pads,true,emit);
 check(commands.empty(),"Former P1 pad no longer drives P1 menu commands");
 pads[4].buttons=1;m.controller_frame(pads,true,emit);check(commands==std::vector<WPARAM>{'Z'},"New P1 pad drives menu commands through shared routing");
 check(m.controls_menu_key(VK_RIGHT,1)==VK_RIGHT&&m.controls_menu_key(VK_RIGHT,0)==0,"Menu keyboard consumers follow swapped bank ownership");
 pads[0].buttons=pads[4].buttons=0;m.controller_frame(pads,true,emit);
 m.practice_paused=false;m.practice_keys_held={};m.practice_attack_edges={};
 m.practice_key(VK_RIGHT,true);check(m.practice_keys_held[0]==0&&m.practice_keys_held[1]==2,"Combat keyboard consumer follows remapped bank");m.practice_key(VK_RIGHT,false);
 // No fight needs loading to verify the shared gameplay dispatch mask.
 m.training=Menu::TrainingView::practice;m.practice_presentation={};
 pads[4].axes[0]=20000;m.controller_frame(pads,true,emit);
 check(m.controller_held[0]==2&&m.controller_held[1]==0,"Fifth physical pad drives P1 gameplay");
 pads[4].axes={};m.controller_frame(pads,true,emit);m.training=Menu::TrainingView::none;
 m.activate_menu_option();m.controller_frame(pads,true,emit);
 pads[3].connected=false;m.controller_frame(pads,true,emit);
 pads[3].connected=true;pads[3].buttons=1u<<13;m.controller_frame(pads,true,emit);
 check(m.controller_remap.staged.pads[0]==-1,"Held reconnect cannot select a remap side");
 pads[3].buttons=0;m.controller_frame(pads,true,emit);pads[3].buttons=1u<<13;m.controller_frame(pads,true,emit);
 check(m.controller_remap.staged.pads[0]==3,"Neutral release rearms reconnected pad");
 m.controls_key_event(VK_ESCAPE,true);m.controller_frame(pads,true,emit);m.controls_key_event(VK_ESCAPE,false);
 for(unsigned tick=0;tick<11;++tick)m.controller_frame(pads,true,emit);
 check(!m.controller_remap_open&&m.controller_slots==std::array<int,2>{4,0}&&m.controls_profile.keyboard_slots==std::array<int,2>{1,0},"Cancel discards staged changes and retains both previous assignments");
 pads[3].buttons=0;m.activate_menu_option();m.controller_frame(pads,true,emit);
 m.controls_key_event(VK_RIGHT,true);m.controller_frame(pads,false,emit);m.controller_frame(pads,true,emit);
 check(m.controller_remap.staged.keyboards[1]==-1,"Focus return suppresses a held keyboard selection");
 m.controls_key_event(VK_RIGHT,true,true);m.controller_frame(pads,true,emit);
 check(m.controller_remap.staged.keyboards[1]==-1,"Repeated held key remains blocked after focus return");
 m.controls_key_event(VK_RIGHT,false);m.controller_frame(pads,true,emit);m.controls_key_event(VK_RIGHT,true);m.controller_frame(pads,true,emit);
 check(m.controller_remap.staged.keyboards[1]==0,"Keyboard release rearms side selection");
 m.controls_key_event(VK_RIGHT,false);m.controls_key_event(VK_ESCAPE,true);m.controller_frame(pads,true,emit);m.controls_key_event(VK_ESCAPE,false);
 for(unsigned tick=0;tick<11;++tick)m.controller_frame(pads,true,emit);
 // A device can disappear or be replaced after choosing a side, before
 // either player accepts. A new controller must opt in with a fresh edge.
 const auto poll=[&](bool focus=true){m.controller_frame(pads,focus,emit);};
 const auto pulse=[&](WPARAM key){
  check(m.accept_key_down(key,false)&&m.controller_remap_input(key,true),"Controller Choice receives the press");
  m.controls_key_event(key,false);m.controller_remap_input(key,false);
 };
 const auto prior_slots=m.controller_slots,prior_keys=m.controls_profile.keyboard_slots;
 m.open_controller_remap(Menu::ControllerChoicePurpose::local);poll();
 pads[2].buttons=1u<<13;pads[4].buttons=1u<<14;poll();
 check(m.controller_remap.staged.pads==std::array<int,2>{2,4},"Both sides selected");
 pads[2].buttons=1;pads[4].connected=false;poll();
 check(!m.controller_remap_closing&&m.controller_remap.staged.pads[1]==-1&&m.controller_remap_roles[6]==-1,
       "A disconnected P2 cannot satisfy both sides on P1 confirmation");
 pads[2].buttons=0;pads[4].connected=true;poll();
 check(m.controller_remap.staged.pads[1]==-1,"Reconnect with Right held cannot reclaim P2");
 pads[4].buttons=0;poll();pads[4].buttons=1u<<14;poll();
 check(m.controller_remap.staged.pads[1]==4,"A fresh Right after reconnect can reclaim P2");
 ++pads[2].instance_id;pads[2].buttons=1u<<13;poll();
 check(m.controller_remap.staged.pads[0]==-1&&m.controller_remap_roles[4]==-1&&m.controller_remap_roles[6]==1,
       "A replacement cannot inherit a staged side or disturb the other player");
 pads[4].buttons=pads[2].buttons=0;poll();
 pulse(VK_LEFT);poll(false);poll();
 check(m.controller_remap.staged.keyboards[0]==-1,"A pre-focus-loss keyboard tap cannot select a side");
 pulse(VK_LEFT);poll();
 check(m.controller_remap.staged.keyboards[0]==0,"A released keyboard tap claims the freed side");
 pulse(VK_ESCAPE);poll();
 check(m.controller_remap_closing,"A released Escape tap cancels Controller Choice");
 for(unsigned tick=0;tick<11;++tick)poll();
 check(!m.controller_remap_open&&!m.local_versus&&m.controller_slots==prior_slots&&m.controls_profile.keyboard_slots==prior_keys,
       "Cancellation preserves live assignments after a disconnect");
 m.controls_profile.tables.keyboard[0][2]={false,'T'};
 m.controls_profile.tables.keyboard[0][8]={false,'Q'};
 m.activate_menu_option();poll();
 pulse('T');poll();pulse('Q');poll();
 check(m.controller_remap_closing&&m.controller_remap_confirm[0],"Help remap honors quick rebound Left and LP");
 for(unsigned tick=0;tick<11;++tick)poll();
 // A replacement may occupy a vacated SDL slot before the next game poll.
 skullgirls::ConfiguredControllerMapper mapper;auto pad=pads[4];mapper.update(pad,true,m.controls_profile,0);
 pad.instance_id=100;pad.buttons=1;
 auto replaced=mapper.update(pad,true,m.controls_profile,0);
 check(replaced.disconnected&&replaced.held==0&&replaced.buttons_pressed==0,"Replacement identity releases the old device and suppresses held input");
 pad.buttons=0;mapper.update(pad,true,m.controls_profile,0);pad.buttons=1;
 check(mapper.update(pad,true,m.controls_profile,0).buttons_pressed==1,"Replacement pad rearms after release");
 m.release_practice_inputs();m.controls_profile=original_profile;m.controller_slots=original_slots;m.controller_mappers={};m.physical_controllers={};
}
void integration(Menu& m){
 m.controls_profile.migrate_preview_layout(); // This existing fixture exercises the preview's P2 keyboard layout.
 using Sample=skullgirls::ControllerSample;std::array<Sample,2> pads{};pads[0].connected=true;pads[0].name="Test Steam Controller";
 const auto emit=[&](WPARAM key){if(m.training==Menu::TrainingView::practice){m.practice_input(key,false);m.practice_key(key,false);}else m.training_input(key,key=='A'||key=='Z',key==VK_ESCAPE);};
 m.begin_local_versus();m.team_size={1,1};m.controller_frame(pads,true,emit);
 pads[0].buttons=1;m.controller_frame(pads,true,emit);check(m.training==Menu::TrainingView::fighters,"Controller confirms team size");
 pads[0].buttons=0;m.controller_frame(pads,true,emit);pads[0].buttons=1;m.controller_frame(pads,true,emit);check(m.player==1&&m.fighters[0].size()==1,"Controller selects P1 fighter");
 m.controller_frame(pads,true,emit);check(m.fighters[1].empty(),"P1 controller cannot pick P2 team");
 m.training_input('F',false,false);m.training_input('V',false,false);check(m.training==Menu::TrainingView::stage_select,"P2 keyboard remains independent from P1 controller");
 m.load_movement_frames();m.load_practice_effects();m.fighters[0]=m.fighters[1]={9};m.locked_colors[0]=m.locked_colors[1]={0};
 m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={400,1250};m.training=Menu::TrainingView::practice;m.reset_practice();m.practice_presentation={};
 pads[0].buttons=0;m.controller_frame(pads,true,emit);pads[0].axes[0]=20000;m.controller_frame(pads,true,emit);m.practice_key('J',true);
 for(unsigned i=0;i<8;++i)m.practice_tick();check(m.practice_players[0].practice_x>400&&m.practice_players[1].practice_x<1250,"Controller and keyboard fight simultaneously");
 pads[0].axes={};pads[0].buttons=1u<<2;m.controller_frame(pads,true,emit);m.practice_tick();check(m.practice_players[0].active_normal>=0,"Controller punch enters real combat normal");
 pads[0].buttons=1u<<6;m.controller_frame(pads,true,emit);check(m.practice_paused,"Start pauses a local match");
 pads[0].buttons=0;m.controller_frame(pads,true,emit);pads[0].buttons=1;m.controller_frame(pads,true,emit);check(!m.practice_paused&&m.practice_keys_held[0]==0,"A resumes without a stuck synthetic keyboard attack");
 pads[0].connected=false;m.controller_frame(pads,true,emit);check(m.practice_paused&&m.controller_held[0]==0,"Disconnect pauses Versus and releases input");
 pads[0].connected=true;pads[0].buttons=1;m.controller_frame(pads,true,emit);check(m.controller_held[0]==0,"Held reconnect does not attack or resume");
 m.network_mode=true;m.controller_frame(pads,true,emit);check(m.controller_held==std::array<unsigned,2>{},"Hardware inputs cannot leak into synchronized netplay frames");m.network_mode=false;
}
void in_game_controls(Menu& m){
 const auto original_profile=m.controls_profile;const auto original_file=m.controls_file;
 const auto file=std::filesystem::temp_directory_path()/("rough-cut-controls-game-"+std::to_string(Menu::Clock::now().time_since_epoch().count())+".ini");
 struct Cleanup {std::filesystem::path file;~Cleanup(){std::error_code e;std::filesystem::remove(file,e);}} cleanup{file};
 m.controls_file=file;
 std::array<skullgirls::ControllerSample,2> pads{};
 for(unsigned mode=0;mode<3;++mode){
  m.controls_profile=skullgirls::ControlsProfile{};m.controls_profile.migrate_preview_layout();
  m.controls_profile.tables.keyboard[1][14]={false,'T'};
  m.controls_keyboard.clear();m.local_versus=mode!=0;m.cpu_quick_match=mode==2;
  m.practice_paused=false;m.pause_page.reset();m.practice_presentation={};
  const auto frame=m.combat_presentation.tick;const auto x=m.practice_players[0].practice_x;
  if(mode==1){
   m.controller_mappers={};pads[1].connected=true;pads[1].instance_id=2;
   const auto emit=[&](WPARAM key){m.practice_input(key,false);};
   m.controller_frame(pads,true,emit);pads[1].buttons=1u<<6;m.controller_frame(pads,true,emit);
   pads[1].buttons=0;m.controller_frame(pads,true,emit);
  }else {m.practice_input('T',false);m.controls_key_event('T',false);}
  check(m.practice_paused&&m.pause_owner==1,"Configured keyboard or second-pad Start retains pause ownership");
  const unsigned help=mode?4:1;
  for(unsigned i=0;i<help;++i)m.practice_input('K',false);
  m.practice_input('F',false);
  check(m.pause_page==Menu::PauseOption::help&&m.pause_help_rows.size()==3,"Offline pause opens authored in-game Help actions");
  m.practice_input('K',false);m.practice_input('F',false);
  check(m.controls_open&&m.controls_scene&&m.controls_error.empty(),"Pause Help opens usable Controls assets");
  check(m.controls_context.asset=="InGame.gbs"&&m.controls_scene->scene.animations.at("P1MenuOutro").frames==7,"Gameplay Controls uses original seven-frame clips");
  check(m.controls_context.panes==(mode==2?1u:2u)&&m.controls_visible(1)&&m.controls_visible(0)==(mode!=2),"Shared Controls context selects both players or the single menu owner");
  check(m.controls_keyboard_side==1,"P2 pause entry selects its keyboard bank immediately");
  if(mode!=2)check(!m.controls_menu.panes[0].touched&&m.controls_menu.panes[1].touched,
                   "Original player-two entry activates only the second pane");
  m.controls_menu.panes[1].cursor=9;m.controls_command(1,VK_RETURN);m.controls_frame(pads,true);
  m.controls_key_event('Q',true);m.controls_frame(pads,true);
  check(m.controls_profile.tables.keyboard[1][8].code=='Q'&&m.controls_profile.tables.keyboard[0][8].code=='A',"In-game P2 capture edits only its own binding bank");
  m.controls_tick=30;
#ifdef _WIN32
  if(const auto* output=std::getenv("SKULLGIRLS_INGAME_CONTROLS_CAPTURE")) {
   Gdiplus::Bitmap image(1280,720,PixelFormat32bppARGB);Gdiplus::Graphics graphics(&image);m.paint_controls(graphics);
   const CLSID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
   const auto path=std::filesystem::path(std::string(output)+"-"+std::to_string(mode)+".png");
   check(image.Save(path.c_str(),&png,nullptr)==Gdiplus::Ok,"In-game Controls screenshot saved");
  }
#endif
  for(unsigned tick=0;tick<5;++tick)m.practice_tick();
  check(m.combat_presentation.tick==frame&&m.practice_players[0].practice_x==x,"Editing Controls leaves the paused combat state unchanged");
  m.controls_close(1,true);
  check(m.controls_menu.finished(),"Saving the owner pane also closes the untouched other pane");
  for(unsigned tick=0;tick<6;++tick)m.controls_frame(pads,true);
  check(m.controls_open,"In-game Controls does not use the six-frame main-menu outro");
  m.controls_frame(pads,true);
  check(!m.controls_open&&m.practice_paused&&m.pause_page==Menu::PauseOption::help&&m.pause_help_cursor==1,"Controls returns to its paused Help entry");
  check(m.controls_keyboard.blocked['Q']&&m.practice_keys_held==std::array<unsigned,2>{},"Held capture input cannot leak back into the match");
  m.controls_key_event('Q',false);skullgirls::ControlsProfile saved;saved.load(file);
  check(saved.tables.keyboard[1][8].code=='Q',"In-game Controls saves the owner binding");
  m.practice_input(VK_ESCAPE,false);
  for(unsigned tick=0;tick<7;++tick)m.pause_panel_frame();
  m.practice_input(VK_ESCAPE,false);
  check(!m.practice_paused,"Back returns through pause to the same match");
  m.practice_key('Q',true);check(m.practice_attack_edges[1]==16,"Saved in-game P2 binding reaches combat");m.practice_key('Q',false);
 }
 m.release_practice_inputs();m.controls_profile=original_profile;m.controls_file=original_file;m.cpu_quick_match=false;m.local_versus=false;
}
void in_game_help(Menu& m){
 m.practice_paused=true;m.pause_owner=1;m.open_pause_help();
 m.practice_input('F',false);
 check(m.help_screen.active&&m.help_screen_scene&&m.pause_help_error.empty(),"Authored How to Play opens from the original Help action");
 const auto* bottom=m.help_screen_scene->scene.find("Bottom");const auto* right=m.help_screen_scene->scene.find("Right");
 check(bottom&&bottom->flip_y&&!bottom->flip_x&&right&&right->flip_x&&!right->flip_y,"Original sprite flags distinguish the bottom and right border UV flips");
 const auto combat_tick=m.combat_presentation.tick;const auto x=m.practice_players[0].practice_x;
 std::array<skullgirls::ControllerSample,2> pads{};
 const auto frame=[&]{m.controller_frame(pads,true,[](WPARAM){});};
 // The opening controller's held button must be released before dismissal.
 pads[1].connected=true;pads[1].buttons=1;
 for(unsigned tick=0;tick<8;++tick){frame();m.practice_tick();}
 check(m.help_screen.active&&m.help_screen.phase==0,"Opening controller activity keeps the native Help release gate armed");
 pads[1].buttons=0;frame();
 check(m.help_screen.phase==1&&m.combat_presentation.tick==combat_tick&&m.practice_players[0].practice_x==x,"Neutral input arms Help while combat stays paused");
 m.help_screen_tick=30;
#ifdef _WIN32
 if(const auto* output=std::getenv("SKULLGIRLS_INGAME_HELP_CAPTURE")){
  Gdiplus::Bitmap image(1280,720,PixelFormat32bppARGB);Gdiplus::Graphics graphics(&image);m.paint_help_screen(graphics);
  const CLSID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
  check(image.Save(std::filesystem::path(output).c_str(),&png,nullptr)==Gdiplus::Ok,"How to Play screenshot saved");
 }
#endif
 m.practice_input(VK_RETURN,false);frame();
 check(m.help_screen.phase==1,"Start does not replace the original Help accept/cancel packet");
 m.practice_input('A',false); // The original combines both keyboard banks.
 for(unsigned tick=0;tick<4;++tick)frame();
 check(m.help_screen.active&&m.help_screen.phase==2,"Help retains its authored reverse Intro before returning");
 frame();
 check(!m.help_screen.active&&m.practice_paused&&m.pause_help_cursor==0&&m.pause_page==Menu::PauseOption::help,"Help returns to the same paused action after five frames");
 const auto original_preferences=m.audio_preferences;
 skullgirls::SpriteArchive core(m.game_data/"core.gfs");
 for(const char* language:{"Spanish","Japanese"}){
  m.audio_preferences.original_settings["OPT_STR_GAME_LANGUAGE"]=language;m.load_settings_localization(core);
  m.help_screen_scene.reset();m.open_help_screen();m.help_screen.phase=1;m.help_screen_tick=30;
  check(m.help_screen.active&&m.pause_help_error.empty(),"Localized Help loads its authored font pages");
  auto description=*m.help_screen_scene->scene.find("Text");if(m.active_language=="jp")description.font=38;
  const auto& font=m.help_screen_scene->scene.fonts.at(description.font);
  const auto text=skullgirls::original_credits_text(m.ui_localization.text("HowToPlayDescription",""));
  const auto glyphs=skullgirls::original_ui_glyphs(description,font,text);
  check(!glyphs.empty()&&glyphs.back().y>glyphs.front().y,"Localized Help description uses multiple authored text lines");
#ifdef _WIN32
  if(const auto* output=std::getenv("SKULLGIRLS_INGAME_HELP_CAPTURE")){
   const auto base=std::filesystem::path(output);const auto path=base.parent_path()/(base.stem().string()+"-"+m.active_language+".png");
   Gdiplus::Bitmap image(1280,720,PixelFormat32bppARGB);Gdiplus::Graphics graphics(&image);m.paint_help_screen(graphics);
   const CLSID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
   check(image.Save(path.c_str(),&png,nullptr)==Gdiplus::Ok,"Localized How to Play screenshot saved");
  }
#endif
  m.help_screen.active=false;
 }
 m.audio_preferences=original_preferences;m.load_settings_localization(core);m.help_screen_scene.reset();
 m.open_original_settings(true);m.pause_panel_tick=30;
#ifdef _WIN32
 if(const auto* output=std::getenv("SKULLGIRLS_INGAME_SETTINGS_CAPTURE")){
  Gdiplus::Bitmap image(1280,720,PixelFormat32bppARGB);Gdiplus::Graphics graphics(&image);m.paint_original_settings(graphics);
  const CLSID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
  check(image.Save(std::filesystem::path(output).c_str(),&png,nullptr)==Gdiplus::Ok,"In-game Settings screenshot saved");
 }
#endif
 m.original_settings_input(VK_ESCAPE,false);for(unsigned tick=0;tick<7;++tick)m.pause_panel_frame();
 check(!m.original_settings_open&&m.practice_paused,"Authored Settings returns without resuming combat");
 m.practice_input(VK_ESCAPE,false);for(unsigned tick=0;tick<7;++tick)m.pause_panel_frame();
 m.practice_input(VK_ESCAPE,false);check(!m.practice_paused,"Authored Help menu returns through pause to combat");
 m.physical_controllers={};m.release_practice_inputs();
}
void pause_device_handoffs(Menu& m){
 // Exercise the desktop dispatch order, after integration has loaded a fight.
 // The existing controller fixture owns a private temporary profile directory.
 const auto profile=m.audio_preferences_file.parent_path();
 std::array<skullgirls::ControllerSample,2> pads{};pads[0].connected=pads[1].connected=true;
 const auto tap=[&](WPARAM key){
  if(m.accept_key_down(key,false)&&!m.controls_input(key,false)&&!m.help_screen_input(key,false)){
   const auto logical=m.original_settings_open?m.controls_menu_key(key,m.pause_owner):key;
   if(!m.original_settings_input(logical,false))m.practice_input(logical,false);
  }
  m.controls_key_event(key,false);
  if(!m.controls_input(key,false,false)&&!m.help_screen_input(key,false,false))m.practice_key(key,false);
 };
 const auto poll=[&](unsigned first=0,unsigned second=0){
  pads[0].buttons=first;pads[1].buttons=second;m.controller_frame(pads,true,tap);m.tick_frontend();
 };
 const auto press=[&](WPARAM key){tap(key);poll();};
 for(unsigned side=0;side<2;++side){
  m.local_versus=side!=0;m.cpu_quick_match=false;m.practice_paused=false;m.pause_page.reset();
  m.training=Menu::TrainingView::practice;m.practice_presentation={};m.controller_mappers={};m.controls_keyboard.clear();
  m.audio_preferences_file=profile/("pause-"+std::to_string(side)+".ini");
  m.controls_file=profile/("pause-controls-"+std::to_string(side)+".ini");
  m.audio_preferences={};m.controls_profile={};m.controls_profile.migrate_preview_layout();
  const WPARAM start=side?'Y':'T',accept=side?'P':'Q',down=side?'K':VK_DOWN;
  m.controls_profile.tables.keyboard[side][14]={false,int(start)};
  m.controls_profile.tables.keyboard[side][8]={false,int(accept)};
  poll();tap(start);poll(64,64);poll();
  check(m.practice_paused&&m.pause_owner==side,"Simultaneous Start cannot resume before the first pause tick");
  for(unsigned i=0;i<(m.local_versus?4u:1u);++i)press(down);
  tap(accept);poll(1,1);poll();
  check(m.pause_page==Menu::PauseOption::help&&!m.help_screen.active,"Entering Help cannot open How to Play too");
  tap(accept);poll(side?1:0,side?0:1);poll();
  check(m.help_screen.active&&m.help_screen.phase==1,"The other pad cannot immediately dismiss How to Play");
  poll(1,0);for(int i=0;i<4;++i)poll();
  check(!m.help_screen.active&&m.practice_paused,"A fresh confirm closes How to Play after five ticks");
  press(down);tap(start);poll(64,64);poll();
  check(m.controls_open&&!m.controls_menu.panes[side].closed&&!std::filesystem::exists(m.controls_file),
        "Start during Controls entry cannot save before editing");
  tap(VK_ESCAPE);for(int i=0;i<7;++i)poll();
  check(!m.controls_open&&m.pause_help_cursor==1,"Controls returns to the same Help row");
  press(down);tap(accept);poll(1,1);poll();
  check(m.original_settings_ingame&&m.original_settings_open&&m.original_setting_value("OPT_INT_MASTER_VOL")=="100"&&
        !std::filesystem::exists(m.audio_preferences_file),"Overlapping accepts cannot mute the unseen in-game settings");
  tap(accept);poll(1,1);poll();
  check(skullgirls::read_audio_preferences(m.audio_preferences_file).original_settings.at("OPT_INT_MASTER_VOL")=="0",
        "A visible row receives just one edit from simultaneous keyboard and controller confirms");
  m.set_audio_focus(false);m.release_practice_inputs();m.set_audio_focus(true);
  tap(VK_ESCAPE);for(int i=0;i<7;++i)poll();
  check(!m.original_settings_open&&m.practice_paused&&m.pause_page==Menu::PauseOption::help&&m.pause_help_cursor==2,
        "Focus change while paused preserves the parent Help page and selection");
 }
}
void training_recording_handoffs(Menu& m){
 // The integration fixture loaded both teams and isolated the profile.
 m.local_versus=m.network_mode=false;m.training=Menu::TrainingView::practice;
 m.practice_paused=false;m.pause_page.reset();m.practice_presentation={};
 m.controls_profile={};m.controls_profile.migrate_preview_layout();m.controller_mappers={};
 m.release_practice_inputs();m.reset_practice();m.dummy_recordings={};
 std::array<skullgirls::ControllerSample,2> pads{};pads[0].connected=true;
 const auto tap=[&](WPARAM key){
  if(m.accept_key_down(key,false))m.practice_input(key,false);
  m.controls_key_event(key,false);m.practice_key(key,false);
 };
 const auto poll=[&](unsigned buttons=0,bool focused=true){
  pads[0].buttons=buttons;m.controller_frame(pads,focused,tap);m.tick_frontend();m.practice_tick();
 };
 const auto press=[&](WPARAM key){tap(key);poll();};
 const auto setting=[&](const char* name){
  auto it=std::find_if(m.training_options.begin(),m.training_options.end(),[&](const auto& row){return row.keyword==name;});
  check(it!=m.training_options.end(),"Missing training option");
  return std::size_t(it-m.training_options.begin());
 };
 const auto slot=setting("OPT_STR_PLAYBACKSLOT"),mode=setting("OPT_STR_PLAYBACKMODE");
 m.training_options[setting("OPT_STR_SELECTBUTTON")].choice=1;
 m.training_options[slot].choice=0;m.training_options[mode].choice=1;
 const auto options=[&]{press(VK_RETURN);press(VK_DOWN);press(VK_DOWN);};
 const auto edit=[&](std::size_t row,WPARAM step){
  options();press('A');
  for(std::size_t i=0;i<m.pause_training_options.size()+row-1;++i)press(VK_DOWN);
  press(step);press(VK_ESCAPE);press(VK_ESCAPE);
  check(!m.practice_paused,"Return to Training after an edit");
 };
 const auto lose_focus=[&]{
  m.set_audio_focus(false);m.release_practice_inputs();
  for(unsigned i=0;i<12;++i)poll(0,false);
  m.set_audio_focus(true);poll();
  check(m.practice_paused,"Training waits for resume during a recording or playback");
 };
 poll();press(VK_F8);press('V');lose_focus();
 const auto& take=m.dummy_recordings[0].input;
 check(m.dummy_recording==0&&take.size()==2,"Focus loss must not append blank frames");
 tap(VK_ESCAPE);poll(64);poll();
 check(!m.practice_paused&&take.size()==4,"Overlapping Start cannot pause again on resume");
 options();tap('A');poll(1);poll();
 check(m.practice_paused&&m.pause_page==Menu::PauseOption::options&&m.dummy_recording==0&&take.size()==4,
       "Opening Training Options cannot also reset the recording");
 press(VK_ESCAPE);press(VK_ESCAPE);press(VK_F8);
 check(!m.dummy_recording&&take.size()==5,"Stop preserves the recorded take");
 edit(slot,VK_RIGHT);press(VK_BACK);check(m.dummy_armed,"Select arms an empty slot");
 edit(slot,VK_LEFT);press(VK_BACK);
 check(m.dummy_playing==0&&!m.dummy_armed&&!m.dummy_recording&&take.size()==5,
       "Select on the occupied slot plays its recording without erasing it");
 lose_focus();check(m.dummy_cursor==1,"Focus loss preserves playback position");
 press(VK_ESCAPE);edit(slot,VK_RIGHT);press(VK_BACK);
 check(m.dummy_armed&&!m.dummy_playing,"Slot change cannot leave playback running while armed");
 edit(slot,VK_LEFT);edit(mode,VK_RIGHT);press(VK_F9);
 check(m.dummy_waiting_for_reversal,"Reversal waits before playback");
 edit(mode,VK_RIGHT);
 check(m.dummy_playing==0&&!m.dummy_waiting_for_reversal&&m.dummy_cursor==1,
       "Changing from reversal to single playback releases the wait");
 options();press('A');tap('A');poll(64);poll();
 check(!m.practice_paused&&!m.dummy_input_override()&&!m.dummy_cursor&&take.size()==5,
       "Reset stops playback once without erasing recordings or pausing again");
 const auto meter=setting("OPT_STR_METERSETTING"),level=setting("OPT_STR_METERLEVEL");
 check(m.training_options[meter].choices.size()==3&&!m.training_options[meter].choice,
       "Training exposes the installed meter behavior choices");
 m.training_options[level].choice=2;m.reset_practice();
 auto& p=m.practice_players[0];auto& q=m.practice_players[1];
 check(p.exact_meter()==200&&q.exact_meter()==200,"Reset gives both teams the selected meter");
 edit(meter,VK_RIGHT);p.set_meter(50.25f);q.set_meter(327.75f);poll();
 check(p.exact_meter()==50.25f&&q.exact_meter()==327.75f,"Start With keeps both meter gains and costs");
 edit(meter,VK_RIGHT);
 check(p.exact_meter()==200&&q.exact_meter()==200,"Hold takes effect on resume");
 p.set_meter(10);q.set_meter(370);q.blockstun=4;m.update_training_meter();
 check(p.exact_meter()==200&&q.exact_meter()==200,"Hold also applies during blockstun");
 q.blockstun=0;edit(meter,VK_RIGHT);
 p.set_meter(42);q.set_meter(41);q.blockstun=4;m.update_training_meter();
 check(p.exact_meter()==42&&q.exact_meter()==41,"Refill waits for guard recovery");
 q.blockstun=0;poll();check(p.exact_meter()==200&&q.exact_meter()==200,"Refill restores both meters in neutral");
 m.local_versus=true;p.set_meter(45);m.update_training_meter();
 check(p.exact_meter()==45,"Versus does not use Training meter choices");m.local_versus=false;
 const auto drama=setting("OPT_STR_UNDIZZY");
 check(m.training_options[drama].choices.size()==49&&!m.training_options[drama].choice,
       "Training offers Normal and all 48 Drama thresholds");
 edit(drama,VK_LEFT);
 auto gauge=[&](auto& fighter)->auto&{return m.native_fighter_state(fighter).variables[0x26];};
 check(m.point_drama(0).full&&m.point_drama(1).full&&gauge(q)==240.f,
       "Wrapping to 240 fills both Drama gauges on resume");
 m.training_options[drama].choice=24;m.reset_practice();poll();
 check(gauge(p)==120.f&&gauge(q)==120.f,"Reset applies the chosen Drama floor to both fighters");
 gauge(q)=90.f;q.hit_stop=2;poll();
 check(gauge(q)==90.f,"Hitstop prevents training Drama refill");
 q.hit_stop=0;gauge(q)=121.f;poll();
 check(gauge(q)==120.f,"Drama recovery stops at the selected floor");
 m.native_fighter_state(q).variables[0x24]=1.f;gauge(q)=240.f;poll();
 check(gauge(q)==240.f,"Full Drama keeps its authored recovery delay");
 poll();check(gauge(q)==238.f,"Full Drama starts recovery after the delay");
 m.training_options[drama].choice=0;gauge(q)=10.f;poll();
 check(gauge(q)==4.5f,"Normal uses the low Drama recovery rate");
 m.local_versus=true;gauge(q)=33.f;poll();
 check(gauge(q)==33.f,"Training Drama never changes Versus");m.local_versus=false;
 const auto skip=setting("OPT_STR_SKIPSUPERFLASHES");
 check(m.training_options[skip].choices.size()==2&&!m.training_options[skip].choice,"Skip Superflashes defaults to No");
 const auto gregor=[&](){
  m.reset_practice();m.practice_presentation={};
  const auto start=m.practice_stage_tick;
  const auto step=[&](unsigned held=0){m.practice_keys_held[0]=held;m.replay_presentation_tick();};
  step();step(4);step(5);step(1|(24<<4));
  check(p.active_normal==skullgirls::gregor_start,"Gregor from a back quarter-circle and two kicks");
  unsigned frames=0;bool seen=false;
  for(;frames<160;++frames){
   if(m.practice_super_frozen())seen=true;
   if(m.fighter_visuals(p).super_mode&&!m.practice_super_frozen())break;
   step();
  }
  check(frames<160 && p.exact_meter()==100.f,"The command must spend exactly one meter");
  return std::array<unsigned,4>{frames,unsigned(m.combat_presentation.tick),unsigned(m.practice_stage_tick-start),unsigned(seen)};
 };
 const auto full=gregor();
 m.practice_keys_held={};edit(skip,VK_RIGHT);
 const auto fast=gregor();
 check(fast[0]<full[0]&&full[3]&&!fast[3]&&fast[1]==full[1]&&fast[2]==full[2],
       "Superflash skip preserves the full simulation and stage clocks while hiding frozen frames");
 check(!m.super_flash_amount&&!m.practice_viewport().focus,"A skipped super cannot leave a flash or camera zoom");
 m.practice_keys_held={};
 const auto tech=setting("OPT_STR_GROUNDTECH"),stagger=setting("OPT_STR_STAGGERRECOVERY");
 check(m.training_options[tech].choice==1&&m.training_options[stagger].choice==1,
       "Installed defaults select Backward and Stagger Recovery");
 const auto hurt=[&](const char* name,int code,bool right){
  m.reset_practice();q.hurt_facing_right=right;q.hurt_group=skullgirls::stand_mid;
  q.practice_x=right?400.f:1250.f;p.practice_x=right?1250.f:400.f;
  q.reaction_code=code;q.hurt_hold=code==11?48:0;
  q.heavy_reaction=code==11?skullgirls::HeavyReaction::stagger:skullgirls::HeavyReaction::sweep;
  m.start_hit_reaction(q,code,name);
  check(bool(q.reaction_playback),"Training fixture needs the installed hurt record");
  q.reaction_playback->rescan_immediate_links=true;
 };
 edit(tech,VK_RIGHT);
 check(m.training_options[tech].choice==2,"Training pause changes roll direction to Forward");
 for(bool right:{false,true})for(unsigned mode:{0,1,2,3}){
  m.training_options[tech].choice=mode;
  hurt("OnFloor_Front_LieThere",1,right);
  check(m.training_dummy_input({4}).held==4,"Manual P2 keeps priority over Ground Tech");
  m.dummy_armed=true;
  check(m.training_dummy_input({}).attack_edges==0,"Armed recording must not gain a dummy roll");
  m.dummy_armed=false;
  for(unsigned i=0;i<20&&!q.ground_tech_direction&&q.hurt_group>=0;++i)poll();
  const int expected=mode==0?0:((mode==2)==right?1:-1);
  check(mode==3?q.ground_tech_direction!=0:q.ground_tech_direction==expected,
        "Training Ground Tech follows the selected direction relative to the defender");
 }
 unsigned stagger_ticks[2]{};
 for(unsigned enabled:{0,1}){
  m.training_options[stagger].choice=enabled;
  hurt("Hit_Stagger",11,false);
  for(;stagger_ticks[enabled]<120&&q.hurt_group>=0;++stagger_ticks[enabled])poll();
  check(q.hurt_group<0,"The stagger reaction must finish");
 }
 check(stagger_ticks[1]<stagger_ticks[0],"Training Stagger Recovery shortens the authored stagger");
 const auto burst=setting("OPT_STR_ESCAPEINFCOMBOS"),delay=setting("OPT_INT_BURSTDELAY");
 check(m.training_options[burst].choices.size()==12&&m.training_options[burst].choice==1&&
       m.training_options[delay].choices.size()==13&&!m.training_options[delay].choice,
       "Escape controls match both Training option files");
 for(unsigned mode:{0,1,2})for(unsigned wait:{0,1}){
  m.training_options[burst].choice=mode;m.training_options[delay].choice=wait;
  hurt("s.HitHigh1",0,false);q.heavy_reaction=skullgirls::HeavyReaction::none;
  q.hurt_hold=48;q.burst_available=true;
  auto& r=*q.reaction_playback;
  r.state.variables[0x16]=1.f;r.state.variables[0x3d]=4.f;r.state.variables[0x35]=48.f;
  m.hud_stats[0].hits=4;m.hud_stats[0].combo=true;
  q.hit_stop=2;
  for(unsigned i=0;i<14;++i){
   if(i==5)++m.hud_stats[0].hits;
   poll();
   const bool now=mode&&i==(mode==1?2:5)+wait*5;
   check((m.hud_inputs[1].last==16)==now,"Escape adds one button press after the requested hit and delay");
   if(now)check(!q.burst_available&&q.burst_ticks,"The installed Burst link must consume the input");
  }
 }
}
#ifdef _WIN32
void live(){
 skullgirls::WindowsControllers backend;check(backend.initialize(),backend.status.c_str());std::cout<<backend.status<<std::endl;
 std::array<skullgirls::ControllerMapper,2> mapper{};std::array<unsigned,2> previous{};bool seen=false;
 for(unsigned tick=0;tick<900;++tick){auto pads=backend.poll();for(unsigned side=0;side<2;++side){auto f=mapper[side].update(pads[side],true);if(pads[side].connected&&!seen){std::cout<<"Connected: "<<pads[side].name<<std::endl;seen=true;}if(previous[side]!=f.held){std::cout<<"P"<<side+1<<" mask="<<f.held<<" pressed="<<f.pressed<<std::endl;previous[side]=f.held;}}Sleep(16);}
 check(seen,"No live controller detected");
}
#endif
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2)return 2;Gdiplus::GdiplusStartupInput gi;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&gi,nullptr);int result=0;
try{
#ifdef _WIN32
 if(argc>2){live();}else
#endif
 {mapping();
 const auto profile=std::filesystem::temp_directory_path()/("rough-cut-controller-"+std::to_string(Menu::Clock::now().time_since_epoch().count()));
 check(std::filesystem::create_directory(profile),"Isolate the controller profile");
 struct Cleanup{std::filesystem::path path;~Cleanup(){std::error_code error;std::filesystem::remove_all(path,error);}} cleanup{profile};
 auto m=std::make_unique<Menu>();m->load(argv[1],profile/"preferences.ini");
 controls_short_taps(*m);controls_screen(*m);remap_screen(*m);integration(*m);in_game_controls(*m);in_game_help(*m);controls_recovery(*m);pause_device_handoffs(*m);training_recording_handoffs(*m);std::cout<<"Controls UI, in-game Help/settings, persistence, controller remap, mapping and integration tests passed\n";}}
catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}Gdiplus::GdiplusShutdown(token);return result;}
