#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
void check(bool ok,const std::string& m){if(!ok)throw std::runtime_error(m);}
int character(std::string_view n){return int(std::find(roster.begin(),roster.end(),n)-roster.begin());}
void setup(Menu& m){m.load_movement_frames();m.load_eliza();m.load_parasoul();
 m.fighters[0]={character("eliza")};m.fighters[1]={character("parasoul")};
 for(auto name:{"eliza","parasoul"})m.palettes[character(name)].push_back({0,skullgirls::CharacterAssets(m.game_data,name).read_default_palette()});
 m.locked_colors[0]=m.locked_colors[1]={0};m.practice_width=1700;m.practice_height=900;m.practice_floor=64;m.practice_starts={700,1000};
 m.prepare_practice_bitmaps();m.load_practice_effects();m.prepare_combat_art();m.reset_practice();}
void tick(Menu& m,Menu::PracticeFighter& f,bool facing,unsigned dir=8,unsigned buttons=0){
 constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
 f.practice_left=dir>=3&&dir<=5;f.practice_right=dir==0||dir==1||dir==7;f.practice_down=dir>=1&&dir<=3;f.practice_up=dir>=5&&dir<=7;
 auto edges=buttons&~f.held_attack_buttons;f.pressed_punches=edges&7;f.pressed_kicks=edges>>3;f.held_attack_buttons=buttons;
 m.tick_eliza(f,facing?1500:100,0,1700,facing);}
void commands(Menu& m,bool facing){
 struct Command{unsigned motion,buttons,first,last,cost;bool air=false;};
 for(const auto c:{Command{0,8,173,173,0},{0,16,174,174,0},{0,32,175,175,0},
  {3,8,176,177,0},{3,16,178,178,0},{3,32,179,179,0},
  {2,1,180,183,0},{2,2,181,183,0},{2,4,182,183,0},
  {3,1,204,207,0},{3,2,205,207,0},{3,4,206,207,0},
  {3,1,208,211,0,true},{3,2,209,211,0,true},{3,4,210,211,0,true},
  {0,3,202,213,1},{3,3,190,194,3},{0,24,195,196,1,true}}){
  for(bool enough:{true,false}){
   if(!c.cost&&!enough)continue;
   m.practice_starts={800.f,facing?1400.f:200.f};
   m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
   auto& f=m.practice_players[0];auto& a=*f.eliza;a.facing_right=facing;
   f.tension=enough?std::max(1u,c.cost):0;
   if(c.air){a.start(99);f.jump_height=800;a.state.variables[0x3b]=2.0f;}
   const auto input=[&](unsigned dir,unsigned buttons){constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
    unsigned mask=buttons<<4;if(dir>=3&&dir<=5)mask|=1;if(dir==0||dir==1||dir==7)mask|=2;
    if(dir>=1&&dir<=3)mask|=4;if(dir>=5&&dir<=7)mask|=8;m.practice_keys_held[0]=mask;m.practice_tick();};
   for(unsigned n=0;n<7;++n)input(8,0);
   if(c.motion==0){input(2,0);input(1,0);input(0,c.buttons);}
   if(c.motion==2){input(0,0);input(2,0);input(1,c.buttons);}
   if(c.motion==3){input(2,0);input(3,0);input(4,c.buttons);}
   if(c.motion==4){for(unsigned n=0;n<50;++n)input(4,0);input(0,c.buttons);}
   const bool entered=a.move>=c.first&&a.move<=c.last;
   check(entered==enough,"Original command/meter entry: expected="+std::to_string(c.first)+" got="+std::to_string(a.move));
   if(enough){bool freeze=false;for(unsigned n=0;n<1100&&a.attacking();++n){input(8,0);freeze|=m.practice_super_frozen();}
    check(!a.attacking(),"Command recovers: "+std::to_string(c.first)+" got="+std::to_string(a.move)+" x="+std::to_string(f.practice_x)+" target="+std::to_string(m.practice_players[1].practice_x)+" a8="+std::to_string(a.value(0xa8))+" a9="+std::to_string(a.value(0xa9))+" b0="+std::to_string(a.value(0xb0))+" hits="+std::to_string(a.value(3))+" desc="+std::to_string(a.hit?a.hit->damage:0));
    if(c.cost)check(freeze && f.tension==0,"Super freezes and spends its native meter once");
    check(f.practice_x>=0&&f.practice_x<=1700,"Move returns its owner to the playfield");}
  }
 }
 m.practice_keys_held={};m.practice_keys_previous={};
}
void combat(Menu& m,bool facing){
 for(unsigned move:{119u,122u,123u,124u,130u,133u,135u,137u,138u,140u,142u,143u,144u,145u,146u,147u,148u,149u,173u,174u,175u,176u,178u,179u,180u,181u,182u,190u}){
  m.practice_starts={facing?700.f:1000.f,facing?820.f:880.f};
  if(move==174)m.practice_starts[1]=facing?1100.f:600.f;
  if(move==181)m.practice_starts[1]=facing?1050.f:650.f;
  if(move==182)m.practice_starts[1]=facing?1210.f:490.f;
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.eliza;
  a.facing_right=facing;a.start(move);++f.attack_instance;
  bool air=(move>=144&&move<=149);
  if(air){f.jump_height=300;a.state.variables[0x3b]=2.0f;m.practice_players[1].jump_height=300;}

  unsigned hits=0;unsigned damage=0;bool freeze=false,caught=false;
  for(unsigned t=0;t<1100;++t){m.practice_tick();damage=std::max(damage,m.hud_stats[0].damage);hits=std::max(hits,m.hud_stats[0].hits);freeze|=m.practice_super_frozen();
   for(auto& e:m.practice_effects)if(e.root==&m.eliza_assets){
    caught|=e.captured_target;
}
  }
  check(move==175?caught:damage>0,"Combat damages/captures Parasoul: "+std::to_string(move)+" facing="+std::to_string(facing));
  check(!a.attacking(),"Combat move recovers: "+std::to_string(move));
  check(m.practice_players[1].throw_phase!=Menu::PracticeFighter::ThrowPhase::grabbed,"Special releases opponent: "+std::to_string(move));

  if(move==190)check(freeze && f.tension==2u,"Blockbuster has freeze and one meter debit");

 }
}
void servant_recovery(Menu& m,bool facing){
 const unsigned forward=facing?2u:1u;
 for(unsigned kick:{0u,1u}){
  m.practice_starts={facing?650.f:1050.f,facing?1050.f:650.f};
  m.reset_practice();m.practice_presentation={};
  m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
  auto& actor=*m.practice_players[0].eliza;actor.facing_right=facing;
  auto used=[&](){return actor.state.bits[64+kick].value_or(false);};
  auto active=[&](){return actor.state.bits[24].value_or(false);};
  const auto step=[&](unsigned mask=0){m.practice_keys_held[0]=mask;m.practice_tick();};
  const auto summon=[&](){step(4);step(4|forward);step(forward|(128u<<kick));};
  for(int i=0;i<20;++i)step();
  summon();
  check(actor.move==173+kick,"Eliza first servant command enters");
  for(int i=0;i<170&&(!used()||active());++i)step();
  check(used()&&!active()&&m.hud_stats[0].combo,"The contact lock survives the servant during a combo");
  summon();
  check(used()&&actor.move!=173+kick,"Eliza cannot summon that servant again in the same combo");
  for(int i=0;i<220&&(m.hud_stats[0].combo||actor.attacking());++i)step();
  check(!used()&&!m.hud_stats[0].combo,"Eliza can reuse a connected servant after the opponent recovers");
  for(int i=0;i<36;++i)step();
  summon();
  check(actor.move==173+kick,"Eliza next servant command enters after recovery");
  step();
 }
 m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
}
void grabs(Menu& m){
 for(unsigned move:{154u,162u}){
  m.practice_starts={700.f,800.f};
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.eliza;
  a.start(move);++f.attack_instance;
  if(move==162){f.jump_height=300;a.state.variables[0x3b]=2.0f;}
  if(move==162)m.practice_players[1].jump_height=300;
  bool caught=false;unsigned damage=0;
  for(unsigned n=0;n<1000;++n){m.practice_tick();caught|=a.captured_target;damage=std::max(damage,m.hud_stats[0].damage);}
  std::cout<<"GRAB "<<move<<" caught "<<caught<<" damage "<<damage<<" end "<<a.move<<" captured "<<a.captured_target<<'\n';
  check(caught && damage>0 && !a.captured_target && !a.attacking(),"Throw captures, damages, releases and recovers: "+std::to_string(move));
 }
}
void healing(Menu& m){
 m.local_versus=true;
 for(unsigned life:{8000u,14250u}) {
  m.reset_practice();m.practice_presentation={};
  auto& f=m.practice_players[0];auto& actor=*f.eliza;
  f.practice_x=700;m.practice_players[1].practice_x=800;
  m.hud_stats[0].reset_life(life);
  actor.start(257);actor.captured_target=true;
  actor.target_state=m.capture_state_for(m.practice_players[1]);
  actor.captured_defaults=&m.parasoul_assets.initial_variables;
  actor.record=11;actor.ticks=0;
  const auto before=m.hud_stats[1].life;
  m.tick_eliza(f,800,0,1700,true);
  const auto lost=before-m.hud_stats[1].life;
  const auto expected=std::min(unsigned(m.eliza_assets.initial_variables[0x40]),life+lost*3/4);
  std::cout<<"Vampire damage="<<lost<<" life="<<m.hud_stats[0].life<<" expected="<<expected<<" move="<<actor.move<<" record="<<actor.record<<std::endl;
  check(lost>0 && m.hud_stats[0].life==expected && !actor.throw_damage,"Vampire uses actual damage and owner cap");
 }
 for(unsigned distance:{80u,149u,150u,200u}) {
  m.reset_practice();m.practice_presentation={};m.hud_stats[0].reset_life(8000);
  auto& f=m.practice_players[0];f.practice_x=700;f.eliza->start(21);m.tick_eliza(f,1000,0,1700,true);
  auto& pool=m.practice_effects.emplace_back();pool.root=&m.eliza_assets;
  pool.initialize(m.eliza_assets.children.at(65));pool.initialize_before_links=pool.combat_entity=pool.independent_owner=true;
  pool.x=700+float(distance);pool.state.variables[0xa0]=pool.x;
  pool.state.variables[0x63]=300;pool.start(3);
  for(int i=0;i<30;++i)m.advance_practice_effects(false);
  std::cout<<"Pool distance="<<distance<<" life="<<m.hud_stats[0].life<<std::endl;
  check(m.hud_stats[0].life==(distance<150?8200u:8000u),"Ground blood collection distance and ten healing ticks");
 }
 m.local_versus=false;
 // Blood_Ground_Collected reads the owner's default Health on every
 // healing tick. An enhanced challenge raises it for this slot only.
 auto& run=m.arcade.emplace();run.mode=skullgirls::ArcadeRun::Mode::challenge;
 auto& encounter=run.route.emplace_back();encounter.seconds=99;
 const auto base=unsigned(m.eliza_assets.initial_variables[0x40]);
 struct Pickup {float ratio;unsigned life,expected;};
 for(auto sample:{Pickup{1.5f,19400,19600},Pickup{1.5f,21400,21450},
                  Pickup{1.f,14250,14300},Pickup{.5f,7150,7350},Pickup{.5f,14250,14300}}) {
  encounter.player_health=sample.ratio;
  m.reset_practice();m.hud_stats[0].reset_life(sample.life);
  auto& f=m.practice_players[0];f.practice_x=700;f.eliza->start(21);m.tick_eliza(f,1000,0,1700,true);
  skullgirls::FoitSpawn blood{};blood.child=65;blood.x=80;
  skullgirls::FoitVisualState visual;
  visual.pending.push_back({0,&blood,0,0,1,false,m.effect_parent_state(f)});
  m.spawn_practice_visuals(visual,m.eliza_assets,0,0,700,0,true,0);
  check(!m.practice_effects.empty(),"Blood helper spawned");
  auto& pool=m.practice_effects.back();
  pool.state.variables[0x63]=300;pool.start(3);
  for(int i=0;i<30;++i)m.advance_practice_effects(false);
  std::cout<<"Challenge pool ratio="<<sample.ratio<<" before="<<sample.life<<" after="<<m.hud_stats[0].life
           <<" expected="<<sample.expected<<std::endl;
  check(m.hud_stats[0].life==sample.expected&&m.eliza_assets.initial_variables[0x40]==base,
        "Blood collection uses the encounter maximum without editing shared fighter data");
 }
 // Challenge 22 gives Eliza 300% health. A successful Sekhmet
 // strike must heal her without clamping her to an ordinary life bar.
 const auto kopesh=m.named_record(m.eliza_assets,"s.Sek_Kopesh_ForReal");
 const auto& hit=m.eliza_assets.animations.at(kopesh).at(9).hit.value();
 struct Strike { float ratio; unsigned life,expected; bool heal; };
 for(auto sample:{Strike{3.f,40768,40768,false},Strike{3.f,40768,40868,true},Strike{3.f,42850,42900,true},
                  Strike{1.5f,19400,19500,true},Strike{1.f,14250,14300,true},Strike{.5f,7150,7250,true}}) {
  encounter.player_health=sample.ratio;
  m.reset_practice();m.hud_stats[0].reset_life(sample.life);
  // Kopesh checks the owner's bit 29 before restoring 25% of hit damage.
  m.practice_players[0].eliza->state.bits[29]=sample.heal;
  auto& target=m.native_fighter_state(m.practice_players[1]);
  m.bind_native_contact(target,m.effect_parent_state(m.practice_players[0],true),m.eliza_assets,m.point_entity_id(0));
  m.apply_contact_meter(0,hit,false,400);
  std::cout<<"Sekhmet contact ratio="<<sample.ratio<<" before="<<sample.life<<" after="<<m.hud_stats[0].life
           <<" expected="<<sample.expected<<std::endl;
  check(m.hud_stats[0].life==sample.expected && m.eliza_assets.initial_variables[0x40]==base,
        "Sekhmet must heal up to the individual encounter maximum");
 }
 m.arcade.reset();m.reset_practice();
}
void sekhmet(Menu& m){
 for(unsigned entry:{204u,205u,206u,208u,209u,210u,202u,203u}){
  m.practice_starts={700.f,900.f};
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.eliza;
  if(entry>=208&&entry<=210){f.jump_height=400;a.state.variables[0x3b]=2.0f;}
  // The original air lunge hits this grounded target from a low air entry.
  if(entry==208)f.jump_height=10;
  a.start(entry);++f.attack_instance;unsigned damage=0;bool anchor=false;
  for(unsigned t=0;t<400;++t){m.practice_tick();damage=std::max(damage,m.hud_stats[0].damage);for(auto& e:m.practice_effects)anchor|=e.root==&m.eliza_assets&&e.table==&m.eliza_assets.children[42];}
  std::cout<<"SEKH "<<entry<<" move="<<a.move<<" damage="<<damage<<" anchor="<<anchor<<" x="<<f.practice_x<<"\n";
  check(anchor,"Sekhmet summons native anchor");
  // The summoned air axe is checked for entry, landing and return here;
  // this ground target is outside its airborne active region.
  if(entry!=209&&entry!=210)check(damage>0,"Sekhmet authored attack damages opponent: "+std::to_string(entry));
  a.start(293);
  for(unsigned t=0;t<400;++t)m.practice_tick();
  check(a.move==21,"Sekhmet returns to Eliza: "+std::to_string(a.move));
 }
}
void sekhmet_combat(Menu& m){
 for(unsigned move:{228u,234u,237u}){
  m.practice_starts={700.f,800.f};
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.eliza;
  f.jump_height=m.practice_players[1].jump_height=300;
  a.start(move);++f.attack_instance;unsigned damage=0;
  for(unsigned t=0;t<300;++t){m.practice_tick();damage=std::max(damage,m.hud_stats[0].damage);}
  check(damage>0,"Sekhmet air attack hits an airborne opponent: "+std::to_string(move));
 }
 m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.eliza;
 a.start(259);a.animate(m.eliza_assets);
 const auto life=m.hud_stats[0].life;skullgirls::NormalHit strike{};strike.height_mask=1;strike.stop=4;
 check(a.sekhmet(),"Sekhmet native category is active");
 f.take_hit(strike,false,-1);m.record_practice_damage(1,600);
 check(a.move==259&&f.hurt_group<0&&m.hud_stats[0].life==life-450,"Native Sekhmet armor preserves the move and applies authored 75 percent damage");
 for(unsigned n=0;n<4;++n){f.take_hit(strike,false,-1);m.record_practice_damage(1,1);}
 check(m.hud_stats[0].life==life-454 && m.hud_stats[0].recoverable_life==life-304,
       "Sekhmet floors both life layers after each armored hit");
 m.reset_practice();m.practice_presentation={};m.practice_players[0].eliza->start(204);
 const auto before=m.hud_stats[0].life;for(unsigned t=0;t<150;++t)m.practice_tick();
 check(m.hud_stats[0].life<before,"Native anchor health drain reaches the HUD");
}
void snapshot(Menu& m){
 for(unsigned entry:{190u,204u,202u}){
 m.begin_netplay_match(1234);m.practice_presentation={};auto& a=*m.practice_players[0].eliza;a.start(entry);
 for(unsigned t=0;t<55;++t)m.advance_netplay_frame({},false);
 const auto saved=m.capture_netplay_state();
 const auto observe=[&](){std::ostringstream o;auto s=m.capture_netplay_state();
  o<<s.next_entity<<','<<s.simulation.stage_tick<<','<<s.simulation.combat.tick<<','<<s.simulation.stats[0].damage<<','<<s.simulation.stats[1].life<<','<<s.simulation.stats[0].life;
  auto& f=s.simulation.fighters[0];o<<','<<f.eliza->move<<','<<f.eliza->record<<','<<f.eliza->ticks<<','<<s.simulation.stats[0].life_remainder<<','<<f.eliza->native_hit_pending;
  for(auto& e:s.simulation.effects)o<<','<<e.entity_id<<','<<e.move<<','<<e.record<<','<<e.ticks<<','<<e.x<<','<<e.y;
  return o.str();};
 for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},false);const auto expected=observe();
 m.load_netplay_state(saved);for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},true);
 check(observe()==expected,"Eliza rollback restores independent super, effects, entity IDs and damage state");
 m.network_mode=false;
 }
}
void teams(Menu& m){
 m.fighters[0]={character("filia"),character("eliza")};m.locked_colors[0]={0,0};m.reset_practice();m.practice_presentation={};
 m.begin_practice_tag(0,1,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==1 && !m.practice_teams[0].tag && m.practice_players[0].eliza,"Tag activates Eliza playback");
 for(unsigned n=0;n<650;++n)m.practice_tick();
 const auto& arrived=m.practice_players[0];
 check(arrived.eliza->move==21&&arrived.jump_height==0&&arrived.eliza->value(0xa4)==1&&arrived.eliza->value(0xa5)==1&&arrived.eliza->value(0xa6)>0,"Two-pass tag-in lands in visible playable idle: move="+std::to_string(arrived.eliza->move));
 m.begin_practice_tag(0,0,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==0 && !m.practice_teams[0].tag && !m.practice_players[0].scripted(),"Eliza tags back to Filia");
 m.reset_practice();m.practice_presentation={};m.practice_key('A',true);m.practice_key('X',true);m.practice_tick();m.practice_key('A',false);m.practice_key('X',false);
 auto& team=m.practice_teams[0];check(team.assist && team.assist->fighter.eliza,"Eliza assist uses own playback");bool acted=false;
 for(unsigned t=0;t<450 && team.assist;++t){m.practice_tick();acted|=team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting;}
 check(acted && !team.assist,"Eliza assist acts and exits");
 m.fighters[0]={character("eliza")};m.locked_colors[0]={0};m.reset_practice();
}
void chain(Menu& m,bool facing){
 m.practice_starts={facing?700.f:1000.f,facing?800.f:900.f};
 m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.eliza;
 a.facing_right=facing;
 unsigned stage=0,max_hits=0;float launch=0;bool air_attack=false;
 for(unsigned t=0;t<500;++t){unsigned mask=0;
  if(!stage){mask=16;stage=1;}
  else if(!f.hit_stop && a.value(1)>0){
   if(stage==1){mask=64|4;stage=3;}
   else if(stage==3 && m.practice_players[1].jump_height>80){mask=8|(facing?2u:1u);}
   else if(stage==4){mask=32;stage=5;}
  }
  if(stage==3 && f.jump_height>60){mask=16;stage=4;}
  m.practice_keys_held[0]=mask;m.practice_tick();
  max_hits=std::max(max_hits,m.hud_stats[0].hits);launch=std::max(launch,m.practice_players[1].jump_height);
  air_attack|=a.move>=144&&a.move<=149;
 }
 std::cout<<"CHAIN "<<stage<<" hits "<<max_hits<<" launch "<<launch<<" air "<<air_attack<<'\n';
 check(max_hits>=3 && launch>100 && air_attack,"Ground chain launches and follows with air normals");
}
void movement(Menu& m,bool facing){
 Menu::PracticeFighter f;f.practice_x=800;auto& a=f.eliza.emplace();a.facing_right=facing;
 for(unsigned n=0;n<10;++n)tick(m,f,facing,0);
 check(facing?f.practice_x>800:f.practice_x<800,"Walk respects facing");
 tick(m,f,facing,6);for(unsigned n=0;n<20;++n)tick(m,f,facing);
 check(f.jump_height>0,"Jump rises");const auto before=f.jump_height;
 tick(m,f,facing,6);for(unsigned n=0;n<8;++n)tick(m,f,facing);
 check(f.jump_height>before,"Eliza jump rises again");
 for(unsigned n=0;n<250;++n)tick(m,f,facing);
 check(f.jump_height==0 && a.move==21,"Jump/double jump lands and recovers to idle");
}
#ifdef _WIN32
void preview(Menu& m,const std::filesystem::path& output){
 skullgirls::SpriteArchive ui_win(m.game_data/"ui-win.gfs"),ui(m.game_data/"ui.gfs");
 m.combat_scene=skullgirls::read_combat_scene(ui_win.read("ui/Win/InGame.gbs"));
 for(unsigned i=0;i<2;++i)m.hud_atlas[i].load(ui_win.read("ui/Win/Textures/TA_1001_"+std::to_string(i+1)+".dds"));
 for(auto name:{"eliza","parasoul"}){auto portrait=std::make_unique<Texture>();portrait->load(ui.read("ui/true_color_hud/super_"+std::string(name)+"01.dds"));m.super_portraits[character(name)]=std::move(portrait);}
 m.prepare_hud_portraits();m.prepare_combat_art();
 m.practice_background=std::make_unique<Texture>();m.practice_background->load(skullgirls::read_sprite_asset(m.game_data/"stages-textures2d.gfs","stages/textures/2D/stage_class_notes-alt.dds"),Texture::Encoding::stage_rgb);
 std::filesystem::create_directories(output);CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
 for(auto move:{119u,142u,146u,173u,176u,190u,195u,204u}){m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];f.eliza->start(move);++f.attack_instance;
  if(move==146){f.jump_height=400;f.eliza->state.variables[0x3b]=2.0f;}
  for(unsigned t=0;t<(move==190?65u:move==195?75u:move==204?50u:12u);++t){m.practice_tick();
   }

  Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color(255,0,0,0));m.paint_practice(dc);}
  check(canvas.Save((output/(std::to_string(move)+".png")).c_str(),&png)==Gdiplus::Ok,"Render Eliza preview");
 }
}
#endif
void basic(Menu& m,bool facing){
 for(unsigned stance=0;stance<3;++stance)for(unsigned button:{1u,2u,4u,8u,16u,32u}){
 Menu::PracticeFighter f;f.practice_x=800;f.eliza.emplace().facing_right=facing;
 if(stance==2){f.eliza->start(98);f.eliza->state.variables[0x3b]=2.0f;f.jump_height=800;}
 tick(m,f,facing,stance==1?2:8,button);check(f.eliza->attacking(),"Eliza normal starts: "+std::to_string(button)+" got "+std::to_string(f.eliza->move));
 for(unsigned t=0;t<400&&f.eliza->attacking();++t)tick(m,f,facing);
 check(!f.eliza->attacking(),"Normal recovers");}
}

void takeoff(Menu& m) {
 // Match the original comparison's stage floor. The world-height sum
 // changes binary32 rounding for j.HP's fractional entry impulse.
 const float saved_floor=m.practice_floor;
 m.practice_floor=64.f;
 constexpr unsigned attacks[]{144,146,148,145,147,149};
 constexpr unsigned poses[]{345,361,379,354,370,387};
 constexpr unsigned ticks_left[]{1,2,3,1,2,3};
 for(bool facing:{false,true})for(unsigned button=0;button<6;++button) {
  Menu::PracticeFighter f;f.practice_x=800;f.eliza.emplace().facing_right=facing;
  for(unsigned frame=0;frame<8;++frame)tick(m,f,facing,frame>=4?6:8);
  auto restored=f;
  tick(m,f,facing,8,1u<<button);tick(m,restored,facing,8,1u<<button);
  const auto& a=*f.eliza;
  const float height=button==2?21.333335876464844f:32.f;
  const float velocity=button==2?19.83333396911621f:30.5f;
  check(a.move==attacks[button]&&int(a.record)-1==1&&a.pose==poses[button]&&a.ticks==ticks_left[button],
        "Eliza accepts the original first-takeoff aerial normal: button="+std::to_string(button));
  check(f.jump_height==height&&f.jump_velocity==velocity,
        "Eliza applies the original aerial entry impulse exactly once");
  for(unsigned frame=0;frame<32;++frame) {
   const auto& b=*restored.eliza;
   check(a.move==b.move&&a.record==b.record&&a.ticks==b.ticks&&a.pose==b.pose&&
         f.practice_x==restored.practice_x&&f.jump_height==restored.jump_height&&
         f.jump_velocity==restored.jump_velocity&&a.state.variables==b.state.variables&&
         a.state.bits==b.state.bits&&a.state.team_variables==b.state.team_variables,
         "Eliza takeoff restoration preserves movement and scripted resource state");
   tick(m,f,facing);tick(m,restored,facing);
  }
 }
 m.practice_floor=saved_floor;
 std::cout<<"Twelve Eliza takeoff and restoration checks passed\n";
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2)return 2;Gdiplus::GdiplusStartupInput gi;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&gi,nullptr);int result=0;
try{auto m=std::make_unique<Menu>();m->game_data=argv[1];
if(argc==3&&std::filesystem::path(argv[2])=="--takeoff"){m->load_eliza();takeoff(*m);}
else{setup(*m);if(argc>2){
#ifdef _WIN32
 if(std::filesystem::path(argv[2])==L"--healing")healing(*m);else if(std::filesystem::path(argv[2])==L"--sekhmet"){sekhmet(*m);}else if(std::filesystem::path(argv[2])==L"--commands"){commands(*m,true);commands(*m,false);}else if(std::filesystem::path(argv[2])==L"--preview")preview(*m,"build/eliza-check/preview");else throw std::invalid_argument("Unknown preview option");
#endif
#ifndef _WIN32
 throw std::invalid_argument("Preview output requires Windows");
#endif
}else{healing(*m);takeoff(*m);basic(*m,true);basic(*m,false);commands(*m,true);commands(*m,false);movement(*m,true);movement(*m,false);combat(*m,true);combat(*m,false);servant_recovery(*m,true);servant_recovery(*m,false);grabs(*m);sekhmet(*m);sekhmet_combat(*m);snapshot(*m);teams(*m);chain(*m,true);chain(*m,false);std::cout<<"Eliza movement, normals, specials, armor, super meter/presentation, combat, throws, rollback and combo tests passed\n";}}}
catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}Gdiplus::GdiplusShutdown(token);return result;}
