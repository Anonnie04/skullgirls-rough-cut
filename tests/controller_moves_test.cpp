#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
void check(bool b,const char* message){if(!b)throw std::runtime_error(message);}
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
 {mapping();auto m=std::make_unique<Menu>();m->load(argv[1]);controls_screen(*m);integration(*m);std::cout<<"Controls UI, persistence, controller mapping and integration tests passed\n";}}
catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}Gdiplus::GdiplusShutdown(token);return result;}
