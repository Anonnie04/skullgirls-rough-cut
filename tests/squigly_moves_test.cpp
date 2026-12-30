#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
void check(bool ok,const std::string& m){if(!ok)throw std::runtime_error(m);}
int character(std::string_view n){return int(std::find(roster.begin(),roster.end(),n)-roster.begin());}
void setup(Menu& m){m.load_movement_frames();m.load_squigly();m.load_parasoul();
 m.fighters[0]={character("squigly")};m.fighters[1]={character("parasoul")};
 for(auto name:{"squigly","parasoul"})m.palettes[character(name)].push_back({0,skullgirls::CharacterAssets(m.game_data,name).read_default_palette()});
 m.locked_colors[0]=m.locked_colors[1]={0};m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={700,1000};
 m.prepare_practice_bitmaps();m.load_practice_effects();m.prepare_combat_art();m.reset_practice();}
void tick(Menu& m,Menu::PracticeFighter& f,bool facing,unsigned dir=8,unsigned buttons=0){
 constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
 f.practice_left=dir>=3&&dir<=5;f.practice_right=dir==0||dir==1||dir==7;f.practice_down=dir>=1&&dir<=3;f.practice_up=dir>=5&&dir<=7;
 auto edges=buttons&~f.held_attack_buttons;f.pressed_punches=edges&7;f.pressed_kicks=edges>>3;f.held_attack_buttons=buttons;
 m.tick_squigly(f,facing?1500:100,0,1700,facing);}
void takeoff_inputs(Menu& m){
 constexpr unsigned attacks[]{134,136,138,135,137,139};
 constexpr unsigned poses[]{335,348,371,341,357,385};
 constexpr unsigned ticks_left[]{1,1,2,1,2,2};
 for(bool facing:{true,false})for(unsigned button=0;button<6;++button){
  Menu::PracticeFighter f;f.practice_x=800;auto& a=f.squigly.emplace();a.facing_right=facing;
  for(unsigned frame=0;frame<8;++frame)tick(m,f,facing,frame>=4?6u:8u);
  auto restored=f;
  tick(m,f,facing,8,1u<<button);tick(m,restored,facing,8,1u<<button);
  check(a.move==attacks[button]&&a.record==2&&a.ticks==ticks_left[button]&&a.pose==poses[button],
        "Squigly accepts the aerial normal on the original takeoff tick: button="+std::to_string(button));
  check(f.jump_height==32.f&&f.jump_velocity==30.5f,"Squigly consumes the original takeoff impulse once");
  for(unsigned frame=0;frame<32;++frame){
   const auto& b=*restored.squigly;
   check(b.move==a.move&&b.record==a.record&&b.ticks==a.ticks&&b.pose==a.pose&&
         restored.practice_x==f.practice_x&&restored.jump_height==f.jump_height&&
         restored.jump_velocity==f.jump_velocity&&restored.tension==f.tension&&
         b.state.bits[15]==a.state.bits[15]&&b.state.bits[16]==a.state.bits[16],
         "Squigly restores the accepted takeoff command, motion and stance charges");
   tick(m,f,facing);tick(m,restored,facing);
  }
 }
}
void commands(Menu& m,bool facing){
 for(unsigned button:{1u,2u,4u,8u,16u,32u}){
  m.practice_starts={800.f,facing?1400.f:200.f};
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& f=m.practice_players[0];auto& a=*f.squigly;
  const auto input=[&](unsigned dir,unsigned buttons){constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
   unsigned mask=buttons<<4;if(dir>=3&&dir<=5)mask|=1;if(dir==0||dir==1||dir==7)mask|=2;
   if(dir>=1&&dir<=3)mask|=4;if(dir>=5&&dir<=7)mask|=8;m.practice_keys_held[0]=mask;m.practice_tick();};
  for(unsigned n=0;n<6;++n)input(8,0); // Native spawn timer must elapse before commands.
  for(unsigned d:{2u,1u,0u})input(d,d==0?button:0);
  const bool dragon=button<8;check(a.move>=161&&a.move<=224,"Quarter circle enters stance: got="+std::to_string(a.move));
  check(a.value(0x65)==40.0f,"Native FOIT supplies a 40-tick stance charge threshold");
  for(unsigned n=0;n<25;++n)input(8,button);
  check(!a.state.bits[dragon?15:16].value_or(false),"Stance charge is not granted immediately");
  for(unsigned n=25;n<180;++n)input(8,button);
  check(a.state.bits[dragon?15:16].value_or(false),"Hold earns native stance charge: move="+std::to_string(a.move));
  for(unsigned n=0;n<900&&a.attacking();++n)input(8,0);
  check(!a.attacking(),"Released stance attack recovers: move="+std::to_string(a.move));
 }
 m.practice_keys_held={};
 for(unsigned button:{8u,16u,32u}){
  Menu::PracticeFighter f;f.practice_x=800;auto& a=f.squigly.emplace();a.facing_right=facing;a.start(102);f.jump_height=700;a.state.variables[0x3b]=2.0f;
  for(unsigned n=0;n<6;++n)tick(m,f,facing);
  for(unsigned d:{2u,1u,0u})tick(m,f,facing,d,d==0?button:0);
  check(a.move>=264&&a.move<=272,"Air quarter circle enters divekick: got="+std::to_string(a.move));
  for(unsigned n=0;n<500&&a.attacking();++n)tick(m,f,facing);
  check(!a.attacking()&&f.jump_height==0,"Divekick lands and recovers");
 }
}
void super_commands(Menu& m,bool facing){
 for(unsigned buttons:{24u,40u,48u,3u,9u})for(bool enough:{false,true}){
  m.practice_starts={800.f,facing?1400.f:200.f};
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& f=m.practice_players[0];auto& a=*f.squigly;f.tension=enough?5:0;
  const auto input=[&](unsigned dir,unsigned press){constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
   unsigned mask=press<<4;if(dir>=3&&dir<=5)mask|=1;if(dir==0||dir==1||dir==7)mask|=2;
   if(dir>=1&&dir<=3)mask|=4;if(dir>=5&&dir<=7)mask|=8;m.practice_keys_held[0]=mask;m.practice_tick();};
  for(unsigned n=0;n<6;++n)input(8,0);
  input(2,0);input(3,0);input(4,buttons);
  const bool super=a.move>=282&&a.move<=288;
  check(super==enough,"Super input respects meter: buttons="+std::to_string(buttons)+" move="+std::to_string(a.move));
  if(enough)check(buttons==3?a.move==288:buttons==9?a.move==286:a.move>=282&&a.move<=285,"Native command chooses intended super");
 }
 m.practice_keys_held={};m.practice_keys_previous={};
}
void opera_lifetime(Menu& m,bool facing){
 for(bool thrown:{false,true}){
  m.practice_starts={800.f,facing?1200.f:400.f};
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& f=m.practice_players[0];auto& a=*f.squigly;
  const auto step=[&](unsigned mask){m.practice_keys_held[0]=mask;m.practice_tick();};
  const auto opera=[&]{step(4);step(facing?5:6);step(facing?385:386);};
  for(unsigned i=0;i<6;++i)step(0);
  opera();
  for(unsigned i=0;i<95;++i)step(0);
  check(a.state.bits[20]==true,"The first Battle Opera note must be live");
  if(thrown) {
   auto captured=m.capture_state_for(f);
   captured.variables[0xb0]=3;captured.variables[0x5d]=8;
   captured.variables[0x35]=60;captured.variables[0x38]=facing?1.f:-1.f;
   f.jump_height=20;
   m.release_scripted_victim(f,captured);
  }
  bool expired=false;
  for(unsigned i=0;i<500;++i) {
   step(0);
   if(!a.state.bits[20].value_or(false)&&(!thrown||f.reaction_playback))expired=true;
  }
  check(expired&&a.state.bits[20]==false,"SingMidEnd must clear the Opera flag during a throw reaction");
  opera();
  check(a.move>=282&&a.move<=285,"A second Opera is legal after the first note has disappeared");
 }
 m.practice_keys_held={};m.practice_keys_previous={};
}
void combat(Menu& m,bool facing){
 for(unsigned move:{115u,117u,119u,120u,122u,127u,128u,129u,130u,131u,132u,133u,134u,135u,136u,137u,138u,139u,124u,180u,191u,198u,233u,240u,255u,264u,285u,288u}){
  m.practice_starts={facing?700.f:1000.f,facing?820.f:880.f};
  if(move==264)m.practice_starts[1]=facing?880.f:820.f;
  if(move==285)m.practice_starts[1]=facing?1150.f:550.f;
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.squigly;
  a.start(move);++f.attack_instance;
  bool air=(move>=134&&move<=139)||move==264;
  if(air){f.jump_height=move==135?150.0f:300.0f;a.state.variables[0x3b]=2.0f;m.practice_players[1].jump_height=move==135?0.0f:300.0f;}
  if(move==264){f.jump_height=300;m.practice_players[1].jump_height=0;}
  unsigned damage=0;bool freeze=false;std::set<unsigned> children;
  for(unsigned t=0;t<450;++t){m.practice_tick();damage=std::max(damage,m.hud_stats[0].damage);freeze|=m.practice_super_frozen();
   for(auto& e:m.practice_effects)if(e.root==&m.squigly_assets)
    children.insert(unsigned(e.table-m.squigly_assets.children.data()));
  }
  check(damage>0,"Combat damages Parasoul: "+std::to_string(move));
  check(!a.attacking(),"Combat move recovers: "+std::to_string(move));
  if(move>=282)check(freeze && f.tension==(move==288?2u:4u),"Blockbuster has freeze and one meter debit");

 }
}
void grabs(Menu& m){
 for(unsigned move:{144u,152u,286u}){
  m.practice_starts={700.f,800.f};
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.squigly;
  a.start(move);++f.attack_instance;
  if(move==152){f.jump_height=300;m.practice_players[1].jump_height=300;a.state.variables[0x3b]=2.0f;}
  bool caught=false;unsigned damage=0;
  for(unsigned n=0;n<1000;++n){m.practice_tick();caught|=a.captured_target;damage=std::max(damage,m.hud_stats[0].damage);}
  std::cout<<"GRAB "<<move<<" caught "<<caught<<" damage "<<damage<<" end "<<a.move<<" captured "<<a.captured_target<<'\n';
  check(caught && damage>0 && !a.captured_target && !a.attacking(),"Throw captures, damages, releases and recovers: "+std::to_string(move));
  if(move==286)check(damage==2500,"Daisy Pusher uses the two original damage records, 500 and 2000");
 }
}
void daisy(Menu& m){
 for(bool facing:{false,true})for(bool connects:{false,true}){
  m.practice_starts={850.f,850.f+(facing?1.f:-1.f)*(connects?100.f:650.f)};
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& f=m.practice_players[0];auto& a=*f.squigly;auto& victim=m.practice_players[1];
  victim.set_meter(0);
  a.start(286);++f.attack_instance;unsigned damage=0;bool captured=false,crumple=false,hidden=false;
  for(unsigned n=0;n<1000;++n){m.practice_tick();damage=std::max(damage,m.hud_stats[0].damage);captured|=a.captured_target;
   if(victim.reaction_playback)crumple|=victim.reaction_playback->table->names[victim.reaction_playback->move]=="Hit_Crumple";
   if(const auto* state=m.captured_visual_state(1))hidden|=state->variables[0xa4]==0;
  }
  check(captured==connects && damage==(connects?2500u:0u),"Daisy Pusher connects or whiffs without invented damage");
  check(!a.captured_target&&!a.attacking()&&!victim.reaction_playback,"Daisy Pusher and its victim return control");
  check(f.tension==4,"Daisy Pusher spends exactly one stock on hit or whiff");
  if(connects)check(crumple,"Daisy Pusher releases into the victim's authored crumple");
  if(connects)check(hidden,"Daisy Pusher hides its buried victim using the original throw-pose script");
  if(connects)check(victim.exact_meter()==9.0f,"Daisy Pusher forwards its original 3+6 victim meter writes");
 }
 m.practice_starts={700.f,800.f};
 m.reset_practice();m.practice_presentation={};
 auto& f=m.practice_players[0];auto& a=*f.squigly;auto& victim=m.practice_players[1];
 a.start(286);++f.attack_instance;
 for(unsigned n=0;n<300&&!a.captured_target;++n)m.practice_tick();
 check(a.captured_target,"Daisy Pusher interruption fixture must capture");
 const auto before=m.hud_stats[0].damage;f.take_hit({0,30,0,3},false,-1);
 for(unsigned n=0;n<1000;++n)m.practice_tick();
 check(!a.captured_target && victim.throw_phase!=Menu::PracticeFighter::ThrowPhase::grabbed && !victim.reaction_playback,
  "Interrupting the attacker must free the captured victim");
 check(m.hud_stats[0].damage<=before,"Interrupted Daisy Pusher must not apply its later damage records");
}
void snapshot(Menu& m){
 m.begin_netplay_match(1234);m.practice_presentation={};auto& a=*m.practice_players[0].squigly;a.start(285);
 for(unsigned t=0;t<55;++t)m.advance_netplay_frame({},false);
 const auto saved=m.capture_netplay_state();
 const auto observe=[&](){std::ostringstream o;auto s=m.capture_netplay_state();
  o<<s.next_entity<<','<<s.simulation.stage_tick<<','<<s.simulation.combat.tick<<','<<s.simulation.stats[0].damage<<','<<s.simulation.stats[1].life;
  auto& f=s.simulation.fighters[0];o<<','<<f.squigly->move<<','<<f.squigly->record<<','<<f.squigly->ticks;
  for(auto& e:s.simulation.effects)o<<','<<e.entity_id<<','<<e.move<<','<<e.record<<','<<e.ticks<<','<<e.x<<','<<e.y;
  return o.str();};
 for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},false);const auto expected=observe();
 m.load_netplay_state(saved);for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},true);
 check(observe()==expected,"Squigly rollback restores independent super, effects, entity IDs and damage state");
 m.network_mode=false;
}
void teams(Menu& m){
 m.fighters[0]={character("filia"),character("squigly")};m.locked_colors[0]={0,0};m.reset_practice();m.practice_presentation={};
 m.begin_practice_tag(0,1,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==1 && !m.practice_teams[0].tag && m.practice_players[0].squigly,"Tag activates Squigly playback");
 m.begin_practice_tag(0,0,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==0 && !m.practice_teams[0].tag && !m.practice_players[0].scripted(),"Squigly tags back to Filia");
 m.reset_practice();m.practice_presentation={};m.practice_key('A',true);m.practice_key('X',true);m.practice_tick();m.practice_key('A',false);m.practice_key('X',false);
 auto& team=m.practice_teams[0];check(team.assist && team.assist->fighter.squigly,"Squigly assist uses own playback");bool acted=false;
 for(unsigned t=0;t<450 && team.assist;++t){m.practice_tick();acted|=team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting;}
 check(acted && !team.assist,"Squigly assist acts and exits");
 m.fighters[0]={character("squigly")};m.locked_colors[0]={0};m.reset_practice();
}
void chain_at(Menu& m,bool facing,int distance){
 m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
 const float actor_x=facing?700.f:1000.f;
 m.practice_starts={actor_x,actor_x+(facing?float(distance):-float(distance))};
 m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.squigly;
 bool launcher=false, pulled=false;
 unsigned stage=0,max_hits=0;float launch=0;bool air_attack=false;
 for(unsigned t=0;t<500;++t){unsigned mask=0;
  if(!stage){mask=16;stage=1;}
  else if(!f.hit_stop && a.value(1)>0){
   if(stage==1){mask=32;stage=2;}
   else if(stage==2){mask=512;stage=3;}
   else if(stage==3){mask=8|(facing?2u:1u);}
   else if(stage==4){mask=32;stage=5;}
  }
  if(stage==3 && f.jump_height>60){mask=16;stage=4;}
  m.practice_keys_held[0]=mask;m.practice_tick();
  launcher|=a.move==127&&a.hit;
  if (a.move==119 && a.value(1)>0 && !pulled) {
   // The original s.MP expression sets local 0x9e to +12. Verify the
   // descriptor as well as its world-space sign for this facing.
   const auto& clip=m.squigly_assets.animations.at(119);
   const auto frame=std::find_if(clip.begin(),clip.end(),[](const auto& record){return bool(record.hit);});
   check(frame!=clip.end(),"Standing medium punch has a hit descriptor");
   skullgirls::FoitScriptState authored{};
   authored.variables[0x9e]=0.0f;
   authored.variables[0x07]=0.0f;
   skullgirls::apply_foit_script(frame->hit->scripts[1],authored,skullgirls::CerebellaPlayback::defaults());
   check(authored.variables[0x9e]==12 && m.practice_players[1].recoil_x==(facing?-12.f:12.f),
    "Standing medium punch pulls the defender toward Squigly");
   pulled=true;
  }
  max_hits=std::max(max_hits,m.hud_stats[0].hits);launch=std::max(launch,m.practice_players[1].jump_height);
  air_attack|=a.move>=134&&a.move<=139;
 }
 std::cout<<"CHAIN distance "<<distance<<" stage "<<stage<<" hits "<<max_hits<<" launch "<<launch<<" air "<<air_attack<<'\n';
 if(distance==360)check(stage==1&&!launcher&&!max_hits&&!launch&&!air_attack,"Out-of-range jab cannot start the chain");
 else check(pulled&&launcher&&stage==5&&max_hits==5&&launch>100&&air_attack,
            "The pull sets up the launcher and both airborne follow-ups");
}
void chain(Menu& m,bool facing){
 chain_at(m,facing,360);
 chain_at(m,facing,180);
 chain_at(m,facing,120);
}
void movement(Menu& m,bool facing){
 Menu::PracticeFighter f;f.practice_x=800;auto& a=f.squigly.emplace();a.facing_right=facing;
 for(unsigned n=0;n<10;++n)tick(m,f,facing,0);
 check(facing?f.practice_x>800:f.practice_x<800,"Walk respects facing");
 tick(m,f,facing,6);for(unsigned n=0;n<20;++n)tick(m,f,facing);
 check(f.jump_height>0,"Jump rises");const auto before=f.jump_height;
 tick(m,f,facing,6);for(unsigned n=0;n<8;++n)tick(m,f,facing);
 check(f.jump_height>before,"Double jump rises again");
 for(unsigned n=0;n<250;++n)tick(m,f,facing);
 check(f.jump_height==0 && a.move==21,"Jump/double jump lands and recovers to idle");
}
#ifdef _WIN32
void preview(Menu& m,const std::filesystem::path& output){
 skullgirls::SpriteArchive ui_win(m.game_data/"ui-win.gfs"),ui(m.game_data/"ui.gfs");
 m.combat_scene=skullgirls::read_combat_scene(ui_win.read("ui/Win/InGame.gbs"));
 for(unsigned i=0;i<2;++i)m.hud_atlas[i].load(ui_win.read("ui/Win/Textures/TA_1001_"+std::to_string(i+1)+".dds"));
 for(auto name:{"squigly","parasoul"}){auto portrait=std::make_unique<Texture>();portrait->load(ui.read("ui/true_color_hud/super_"+std::string(name)+"01.dds"));m.super_portraits[character(name)]=std::move(portrait);}
 m.prepare_hud_portraits();m.prepare_combat_art();
 m.practice_background=std::make_unique<Texture>();m.practice_background->load(skullgirls::read_sprite_asset(m.game_data/"stages-textures2d.gfs","stages/textures/2D/stage_class_notes-alt.dds"),Texture::Encoding::stage_rgb);
 std::filesystem::create_directories(output);CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
 for(auto move:{115u,132u,136u,191u,285u,286u}){m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];f.squigly->start(move);++f.attack_instance;
  if(move==136){f.jump_height=400;f.squigly->state.variables[0x3b]=2.0f;}
  if(move==286) {
   f.practice_x=700;m.practice_players[1].practice_x=800;
   for(unsigned t=0;t<300&&!f.squigly->captured_target;++t)m.practice_tick();
   for(unsigned t=0;t<50;++t)m.practice_tick();
   check(m.captured_visual_state(1)&&m.captured_visual_state(1)->variables[0xa4]==0,"Daisy preview reaches the hidden-victim record");
  }else for(unsigned t=0;t<(move==285?45u:12u);++t)m.practice_tick();
  Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color(255,0,0,0));m.paint_practice(dc);}
  check(canvas.Save((output/(std::to_string(move)+".png")).c_str(),&png)==Gdiplus::Ok,"Render Squigly preview");
 }
}
#endif
void basic(Menu& m,bool facing){
 for(bool air:{false,true})for(unsigned button:{1u,2u,4u,8u,16u,32u}){
 Menu::PracticeFighter f;f.practice_x=800;f.squigly.emplace().facing_right=facing;
 if(air){f.squigly->start(102);f.squigly->state.variables[0x3b]=2.0f;f.jump_height=800;}
 tick(m,f,facing,8,button);check(f.squigly->attacking(),"Squigly normal starts: "+std::to_string(button)+" got "+std::to_string(f.squigly->move));
 for(unsigned t=0;t<400&&f.squigly->attacking();++t)tick(m,f,facing);
 check(!f.squigly->attacking(),"Normal recovers");}
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2)return 2;const bool takeoff_only=argc==3&&std::filesystem::path(argv[2])=="--takeoff";
Gdiplus::GdiplusStartupInput gi;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&gi,nullptr);int result=0;
try{auto m=std::make_unique<Menu>();m->game_data=argv[1];
if(takeoff_only){m->load_squigly();takeoff_inputs(*m);std::cout<<"Twelve Squigly takeoff and restoration checks passed\n";}
else{setup(*m);if(argc>2){
#ifdef _WIN32
 if(std::filesystem::path(argv[2])==L"--commands"){commands(*m,true);commands(*m,false);}else if(std::filesystem::path(argv[2])==L"--preview")preview(*m,"build/squigly-check/preview");else throw std::invalid_argument("Unknown preview option");
#endif
#ifndef _WIN32
 throw std::invalid_argument("Preview output requires Windows");
#endif
}else{opera_lifetime(*m,true);opera_lifetime(*m,false);basic(*m,true);basic(*m,false);commands(*m,true);commands(*m,false);super_commands(*m,true);super_commands(*m,false);movement(*m,true);movement(*m,false);combat(*m,true);combat(*m,false);grabs(*m);daisy(*m);snapshot(*m);teams(*m);chain(*m,true);chain(*m,false);takeoff_inputs(*m);std::cout<<"Squigly movement, normals, specials, super meter/presentation, combat, throws, stance charges, rollback and combo tests passed\n";}}}
catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}Gdiplus::GdiplusShutdown(token);return result;}
