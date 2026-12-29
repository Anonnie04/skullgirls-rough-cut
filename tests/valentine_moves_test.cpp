#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
void check(bool ok,const std::string& m){if(!ok)throw std::runtime_error(m);}
int character(std::string_view n){return int(std::find(roster.begin(),roster.end(),n)-roster.begin());}
void setup(Menu& m){m.load_movement_frames();m.load_valentine();m.load_parasoul();
 m.fighters[0]={character("valentine")};m.fighters[1]={character("parasoul")};
 for(auto name:{"valentine","parasoul"})m.palettes[character(name)].push_back({0,skullgirls::CharacterAssets(m.game_data,name).read_default_palette()});
 m.locked_colors[0]=m.locked_colors[1]={0};m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={700,1000};
 m.prepare_practice_bitmaps();m.load_practice_effects();m.prepare_combat_art();m.reset_practice();}
void tick(Menu& m,Menu::PracticeFighter& f,bool facing,unsigned dir=8,unsigned buttons=0){
 constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
 f.practice_left=dir>=3&&dir<=5;f.practice_right=dir==0||dir==1||dir==7;f.practice_down=dir>=1&&dir<=3;f.practice_up=dir>=5&&dir<=7;
 auto edges=buttons&~f.held_attack_buttons;f.pressed_punches=edges&7;f.pressed_kicks=edges>>3;f.held_attack_buttons=buttons;
 m.tick_valentine(f,facing?1500:100,0,1700,facing);}
void commands(Menu& m,bool facing){
 struct Command {std::initializer_list<unsigned> dirs;unsigned button,entry;bool air=false;};
 for(const auto& c:{Command{{2,1,0},1,170},{{2,1,0},2,171},{{2,1,0},4,172},
  {{2,1,0},8,198},{{2,1,0},16,199},{{2,1,0},32,200},
  {{2,3,4},1,183},{{2,3,4},2,184},{{2,3,4},4,185},
  {{2,1,0},3,214},{{2,1,0},24,219},
  {{2,1,0},1,177,true},{{2,1,0},8,204,true},{{2,1,0},3,215,true},{{2,1,0},24,223,true}}){
  Menu::PracticeFighter f;f.practice_x=800;f.valentine.emplace().facing_right=facing;
  if(c.air){f.valentine->start(98);f.valentine->state.variables[0x3b]=2.0f;f.jump_height=800;}
  for(auto d=c.dirs.begin();d!=c.dirs.end();++d)tick(m,f,facing,*d,d+1==c.dirs.end()?c.button:0);
  const auto expected=c.entry>=170&&c.entry<=172?175u:c.entry>=177&&c.entry<=179?181u:
   c.entry>=198&&c.entry<=200?201u:c.entry>=204&&c.entry<=206?207u:c.entry;
  check(f.valentine->move==expected,"Command "+std::to_string(c.entry)+" got "+std::to_string(f.valentine->move));
  for(unsigned n=0;n<1200&&f.valentine->attacking();++n)tick(m,f,facing);
  check(!f.valentine->attacking(),"Command recovers "+std::to_string(c.entry));
  check(f.tension==(c.entry>=214?4u:5u),"Special/Blockbuster spends its authored meter exactly once");
 }
}
void combat(Menu& m,bool facing){
 const auto starts=m.practice_starts;
 for(unsigned move:{119u,127u,128u,130u,131u,132u,135u,136u,138u,139u,140u,141u,142u,143u,144u,145u,146u,147u,170u,177u,198u,204u,214u,215u,219u,223u}){
  m.practice_starts={facing?700.f:1000.f,facing?820.f:880.f};
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.valentine;
  a.facing_right=facing;a.start(move);++f.attack_instance;
  bool air=(move>=142&&move<=147)||move==177||move==204||move==215||move==223;
  if(air){f.jump_height=move==143?150.0f:300.0f;a.state.variables[0x3b]=2.0f;m.practice_players[1].jump_height=move==143?0.0f:300.0f;}
  unsigned damage=0;bool freeze=false;std::set<unsigned> children;
  for(unsigned t=0;t<450;++t){m.practice_tick();damage=std::max(damage,m.hud_stats[0].damage);freeze|=m.practice_super_frozen();
   for(auto& e:m.practice_effects)if(e.root==&m.valentine_assets)
    children.insert(unsigned(e.table-m.valentine_assets.children.data()));
  }
  check(damage>0,"Combat damages Parasoul: "+std::to_string(move));
  check(!a.attacking(),"Combat move recovers: "+std::to_string(move));
  if(move>=214)check(freeze && f.tension==4,"Blockbuster has freeze and one meter debit");
  if(move==170||move==177)check(children.count(34),"Dead Cross creates authored projectile");
 }
 m.practice_starts=starts;
}
void grabs(Menu& m){
 for(unsigned move:{152u,161u}){
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.valentine;
  f.practice_x=700;m.practice_players[1].practice_x=800;a.start(move);++f.attack_instance;
  if(move==161){f.jump_height=300;m.practice_players[1].jump_height=300;a.state.variables[0x3b]=2.0f;}
  bool caught=false;unsigned damage=0;
  for(unsigned n=0;n<1000;++n){m.practice_tick();caught|=a.captured_target;damage=std::max(damage,m.hud_stats[0].damage);}
  std::cout<<"GRAB "<<move<<" caught "<<caught<<" damage "<<damage<<" end "<<a.move<<" captured "<<a.captured_target<<'\n';
  check(caught && damage>0 && !a.captured_target && !a.attacking(),"Throw captures, damages, releases and recovers: "+std::to_string(move));
 }
}
void surgical_grabs(Menu& m){
 const auto starts=m.practice_starts;
 for(unsigned move:{187u,237u})for(bool facing:{true,false}){
  m.practice_starts={facing?700.f:1000.f,facing?800.f:900.f};
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.valentine;auto& victim=m.practice_players[1];
  a.facing_right=facing;a.start(move);++f.attack_instance;
  bool caught=false,released=false;unsigned damage=0;
  for(unsigned n=0;n<1500;++n){m.practice_tick();
   caught|=a.captured_target;released|=caught&&!a.captured_target;damage=std::max(damage,m.hud_stats[0].damage);}
  std::cout<<"SURGERY "<<move<<" facing "<<facing<<" caught "<<caught<<" damage "<<damage<<" released "<<released<<" end "<<a.move<<'\n';
  check(caught&&damage==(move==187?1200u:5000u)&&released&&!a.attacking(),"Native surgical throw captures, damages and releases");
 }
 m.practice_starts=starts;
}
void vials(Menu& m){
 for(unsigned type=0;type<3;++type){m.reset_practice();m.practice_presentation={};m.practice_keys_held={};auto& f=m.practice_players[0];auto& a=*f.valentine;
  for(unsigned level=1;level<=3;++level){
   for(unsigned mask:{4u,5u,1u|(16u<<type)}){m.practice_keys_held[0]=mask;m.practice_tick();}
   m.practice_keys_held[0]=16u<<type;
   for(unsigned n=0;n<400&&a.attacking();++n)m.practice_tick();
   m.practice_keys_held[0]=0;for(unsigned n=0;n<4;++n)m.practice_tick();
   check(a.value(0x63)==float(level),"Vial level: type="+std::to_string(type)+" expected="+std::to_string(level)+" got="+std::to_string(a.value(0x63)));}
  for(unsigned mask:{4u,6u,2u|16u}){m.practice_keys_held[0]=mask;m.practice_tick();}
  // Holding the punch through the authored decision selects the loaded syringe.
  m.practice_keys_held[0]=16;for(unsigned n=0;n<40 && a.move!=176;++n)m.practice_tick();
  check(a.move==176,"Loaded vial changes Dead Cross into syringe toss: got="+std::to_string(a.move));m.practice_keys_held[0]=0;
 }
}
void counter_dummy(Menu& m) {
 const auto saved_options=m.training_options;
 m.local_versus=true;
 m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
 m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
 enum Source { point, reserve, tear, miss };
 for(bool right:{true,false})for(const auto kind:{point,reserve,tear,miss})for(int type=-1;type<=2;++type) {
  if(type>=0 && kind!=point)continue;
  m.fighters[0]={character("valentine")};m.fighters[1]={character("parasoul")};
  m.locked_colors[0]=m.locked_colors[1]={0};
  if(kind==reserve){m.fighters[1]={character("filia"),character("parasoul")};m.locked_colors[1]={0,0};}
  m.practice_starts={1875.5f,1875.5f+(right?130:-130)};
  m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};m.reset_practice();m.practice_presentation={};
  auto& f=m.practice_players[0];auto& a=*f.valentine;auto& d=m.practice_players[1];
  f.tension=5;d.tension=0;a.facing_right=right;
   for(int i=0;i<6;++i)m.practice_tick();
  if(type>=0){a.state.bits[23+type]=true;a.state.variables[0x63]=3;}
  if(kind==reserve)d.practice_x=right?2500:1250;
  const unsigned back=right?1u:2u;
  int caught=-1,dummy=-1,visible=0,hidden=0;float origin=0;
  bool sealed=false,poisoned=false;
  for(int t=-2;t<410;++t) {
   m.practice_keys_held[0]=t==-2?back:t==-1?4:t==0?(4|back|(24u<<4)):0;
   m.practice_keys_held[1]=kind==point&&t==0?16:0;
   if(t==0&&kind==reserve) {
    auto& assist=m.practice_teams[1].assist.emplace();
    assist.actor.slot=1;assist.actor.home_on_left=!right;
    assist.phase=Menu::PracticeAssist::Phase::acting;
    auto& body=assist.fighter;body.practice_x=1875.f+(right?120:-120);
    body.palette_slot=1;body.active_normal=112;
    auto& p=body.parasoul.emplace();p.facing_right=!right;p.start(112);
   }
   if(t==0&&kind==tear){d.parasoul->start(210);++d.attack_instance;}
   m.practice_tick();
   if(t==0)check(a.move==227,"Reverse motion and two kicks enter Countervenom");
   if(a.move==231) {
    if(caught<0)caught=t;
    origin=std::trunc(f.practice_x);
   }
   if(m.fighter_scale(f)[0]==0)++hidden;
   for(const auto& e:m.practice_effects)if(e.root==&m.valentine_assets && e.alive) {
    if(e.table==&m.valentine_assets.children[44])sealed=true;
    if(e.table==&m.valentine_assets.children[36])poisoned=true;
    if(e.table!=&m.valentine_assets.children[43] || !e.value(0xa4))continue;
    if(dummy<0)dummy=t;
    const auto pose=1474+std::min(7,visible/4)+std::max(0,visible-28)/5;
    check(e.pose==unsigned(pose) && e.x==origin && e.facing_right==right &&
          t==dummy+visible,"Counter dummy must play at the original attachment");
    ++visible;
   }
  }
  if(kind==point || kind==reserve) {
   check(caught>=0 && dummy==caught+24 && visible==43 && hidden==20 &&
         m.hud_stats[1].damage==0 && f.exact_meter()==300,"Counter and dummy timing");
   check(sealed==(type<0) && poisoned==(type>=0),"Counter must select the correct vial branch");
   if(kind==point && type<0)check(!d.hit_stop,"Seal releases the attacker");
  } else {
   check(caught<0 && !visible && !sealed && !poisoned && !a.attacking() &&
         (m.hud_stats[1].damage>0)==(kind==tear),"Ordinary projectiles and whiffs do not create a dummy");
  }
 }
 m.local_versus=false;m.training_options=saved_options;
 m.practice_width=1700;m.practice_starts={700,1000};
 m.reset_practice();
}
void revival_flow(Menu& m) {
 const auto saved_options=m.training_options;
 m.local_versus=true;
 m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"},{L"Death",{},1,"OPT_STR_DEATHALLOWED"}};
 m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
 for(bool right:{true,false})for(unsigned chord:{18u,36u}) {
  m.fighters[0]={character("filia"),character("valentine"),character("parasoul")};
  m.locked_colors[0]={0,0,0};m.fighters[1]={character("filia")};m.locked_colors[1]={0};
  m.practice_starts={1875.f,right?2600.f:1150.f};
  m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
  m.reset_practice();m.practice_presentation={};
  auto& team=m.practice_teams[0];auto& f=m.practice_players[0];
   for(int i=0;i<6;++i)m.practice_tick();
  // A point KO must keep its location through the incoming tag.
  m.hud_stats[0].reset_life(0);
  for(int i=0;i<400 && team.active_slot==0;++i)m.practice_tick();
  check(team.active_slot==1 && f.valentine && team.fallen[0] && !team.health[0].life,
        "Valentine enters while the defeated point stays on stage");
  f.tension=5;
  for(int i=0;i<60;++i)m.practice_tick();
  const unsigned back=right?1:2;
  for(unsigned key:{4u,4u|back,back|(chord<<4)}) {
   m.practice_keys_held[0]=key;m.practice_tick();
  }
  check(f.valentine && f.valentine->move==250 && !team.tag,"Revival takes priority over tagging a healthy reserve");
  m.practice_keys_held[0]=0;
  for(int n=1;n<75;++n)m.practice_tick();
  check(!team.health[0].life,"No healing before the active frame");
  const auto saved=m.capture_netplay_state();
  const auto run=[&] {
   std::ostringstream events;
   for(int n=75;n<330;++n) {
    m.practice_tick();
    const auto& p=m.practice_teams[0];const auto& owner=m.practice_players[0];
    events<<p.health[0].life<<' '<<p.health[2].life<<' '<<owner.exact_meter()<<' ';
    if(p.fallen[0]) {
     const auto& a=p.fallen[0]->playback;
     events<<a.move<<' '<<a.record<<' '<<a.hit_stop<<' '<<a.pose<<' '<<a.x<<' '<<a.y;
    }
    for(const auto& e:m.practice_effects)if(e.root==&m.valentine_assets && e.table==&m.valentine_assets.children[69])
     events<<' '<<e.entity_id<<' '<<e.record<<' '<<e.ticks;
    events<<'\n';
   }
   return events.str();
  };
  const auto expected=run();
  check(!team.fallen[0] && team.health[0].life==4766 && team.health[2].life==15500 &&
        f.exact_meter()==0 && !team.tag,"Revived teammate exits and the healthy teammate is unchanged");
  m.load_netplay_state(saved);
  check(run()==expected,"Rollback across the revival must preserve resources, effect IDs and poses");
  m.practice_keys_held[0]=18u<<4;m.practice_tick();m.practice_keys_held[0]=0;
  for(int n=0;n<300&&team.tag;++n)m.practice_tick();
  check(team.active_slot==0 && m.hud_stats[0].life==4766,"Revived fighter can tag in with restored life");
 }
 m.local_versus=false;m.training_options=saved_options;
 m.practice_width=1700;m.practice_starts={700,1000};
 m.fighters[0]={character("valentine")};m.fighters[1]={character("parasoul")};m.locked_colors[0]=m.locked_colors[1]={0};
 m.reset_practice();
}
void revival_edges(Menu& m) {
 const auto saved_options=m.training_options;
 m.local_versus=true;
 m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"},{L"Death",{},1,"OPT_STR_DEATHALLOWED"}};
 m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
 for(bool right:{true,false})for(unsigned chord:{18u,36u})for(int mode=0;mode<4;++mode) {
  const float sign=right?1.f:-1.f;
  m.fighters[0]={character("valentine")};m.locked_colors[0]={0};
  if(mode==2){m.fighters[0].push_back(character("filia"));m.locked_colors[0].push_back(0);}
  m.fighters[1]={character("parasoul")};m.locked_colors[1]={0};
  m.practice_starts={1875.f,1875.f+sign*(mode==2?850.f:300.f)};
  m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
  m.reset_practice();m.practice_presentation={};
  auto& team=m.practice_teams[0];auto& f=m.practice_players[0];
  // Allow the authored reserve startup to reach Offscreen_Idle_Loop.
  for(int i=0;i<20;++i)m.practice_tick();
  if(mode==2) {
   m.practice_keys_held[0]=17u<<4;m.practice_tick();m.practice_keys_held[0]=0;
   for(int i=0;i<220 && team.assist && team.assist->phase!=Menu::PracticeAssist::Phase::acting;++i)
    m.practice_tick();
   check(bool(team.assist) && team.assist->phase==Menu::PracticeAssist::Phase::acting,"Assist setup");
   team.health[1].reset_life(0);
   for(int i=0;i<240 && team.assist;++i)m.practice_tick();
   check(!team.assist && team.fallen[1],"An eliminated assist remains on the floor");
   f.practice_x=team.fallen[1]->playback.x-sign*100.f;
  }
  f.set_meter(mode==0?499.75f:mode==3?497.f:500.f);
  const unsigned back=right?1:2;
  for(unsigned key:{4u,4u|back,back|(chord<<4)}) {m.practice_keys_held[0]=key;m.practice_tick();}
  m.practice_keys_held[0]=0;
  if(mode==3) {
   // The immediate vial grant remains below the AED threshold here.
   check(f.valentine->move==(chord==18?184u:185u) && f.exact_meter()==499.5f,
         "Below the grant-adjusted threshold, the appropriate vial load wins");
   continue;
  }
  if(!mode) {
   // The original rescans the same command after the vial's 2.5 grant.
   check(f.valentine->move==250 && f.exact_meter()==500.f,
         "The immediate vial grant enables AED on the same input");
   continue;
  }
  check(f.valentine->move==250,"Five-bar AED entry");
  int contact=-1;bool callback=false;
  for(int t=1;t<365;++t) {
   m.practice_tick();
   for(const auto& e:m.practice_effects)
    if(e.root==&m.valentine_assets && e.table==&m.valentine_assets.children[69] && e.alive)callback=true;
   if(contact<0 && (mode==2?team.health[1].life:m.hud_stats[0].damage))contact=t;
  }
  if(mode==1)check(contact==79 && m.hud_stats[0].damage==4500,"AED offensive hit after the two reserve checks");
  else check(contact==(chord==18?76:75) && team.health[1].life==4766 && !team.fallen[1] &&
             callback,"Revive a defeated assist on the preferred or fallback contact");
 }
 m.local_versus=false;m.training_options=saved_options;
 m.practice_width=1700;m.practice_starts={700,1000};
 m.fighters[0]={character("valentine")};m.locked_colors[0]={0};m.reset_practice();
}
void counters(Menu& m){
 const auto starts=m.practice_starts;
 for(bool facing:{true,false})for(int type:{-1,0,1,2}) {
  m.practice_starts={facing?700.f:1000.f,facing?800.f:900.f};
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& f=m.practice_players[0];auto& a=*f.valentine;auto& enemy=m.practice_players[1];
  a.facing_right=facing;enemy.parasoul->facing_right=!facing;
  if(type>=0){a.state.bits[23+type]=true;a.state.variables[0x63]=3;}
  a.start(227);enemy.parasoul->start(112);++f.attack_instance;++enemy.attack_instance;
  bool caught=false,poisoned=false;unsigned returned=0,incoming=0;
  for(unsigned n=0;n<1200;++n){m.practice_tick();caught|=a.move>=231&&a.move<=236;
   returned=std::max(returned,m.hud_stats[0].damage);incoming=std::max(incoming,m.hud_stats[1].damage);
   for(const auto& e:m.practice_effects)poisoned|=e.root==&m.valentine_assets&&e.table==&m.valentine_assets.children[36]&&e.alive;
  }
  std::cout<<"COUNTER type="<<type<<" facing="<<facing<<" caught="<<caught<<" incoming="<<incoming<<" returned="<<returned<<" poison="<<poisoned<<" meter="<<f.exact_meter()<<" end="<<a.move<<'\n';
  check(caught&&incoming==0&&!a.attacking(),"Countervenom intercepts the strike and completes its native follow-up");
  if(type>=0)check(returned>0&&poisoned,"A loaded counter retaliates and applies its native status callback");
 }
 m.practice_starts=starts;
}
void poison(Menu& m){
 const auto options=m.training_options;
 const auto starts=m.practice_starts;
 m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
 for(bool facing:{true,false})for(unsigned type=0;type<3;++type){
  m.practice_starts={facing?700.f:1000.f,850.f};
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& f=m.practice_players[0];auto& a=*f.valentine;auto& victim=m.practice_players[1];
  a.facing_right=facing;
  a.state.bits[23+type]=true;a.state.variables[0x63]=3.0f;m.practice_keys_held[0]=16;
  a.start(170);++f.attack_instance;
  bool spawned=false,registered=false,needle=false;unsigned first_life=0,last_life=0,max_stun=0;float delay=0,undizzy=0;
  for(unsigned n=0;n<650;++n){
   if(type==1&&n==120){f.practice_x=facing?700:1000;victim.practice_x=facing?800:900;a.start(119);++f.attack_instance;}
   m.practice_tick();
   if(n==100)m.practice_keys_held[0]=0;
   for(const auto& e:m.practice_effects)if(e.root==&m.valentine_assets&&e.table==&m.valentine_assets.children[36]&&e.alive)spawned=true;
   for(const auto& e:m.practice_effects)if(e.root==&m.valentine_assets&&e.table==&m.valentine_assets.children[35])needle=true;
   auto state=m.effect_parent_state(victim,true);
   const float marker=state.variables[0x4f].value_or(0);std::uint32_t hash;std::memcpy(&hash,&marker,4);
   registered|=hash==(type==0?0x230afd1bu:type==1?0x230afd18u:0x230afd19u);
   delay=std::max(delay,state.variables[0x8d].value_or(0));
   undizzy=std::min(undizzy,state.variables[0x26].value_or(0));max_stun=std::max(max_stun,victim.hurt_hold);
   if(spawned&&!first_life)first_life=m.hud_stats[1].life;
   last_life=m.hud_stats[1].life;
  }
  std::cout<<"POISON type="<<type<<" facing="<<facing<<" needle="<<needle<<" spawned="<<spawned<<" registered="<<registered<<" first="<<first_life<<" last="<<last_life<<" delay="<<delay<<" stun="<<max_stun<<" undizzy="<<undizzy<<'\n';
  check(spawned&&registered,"The needle hit creates and registers its native status controller");
  if(type==0)check(last_life<first_life,"Type A applies damage after the initial needle hit");
  if(type==1)check(max_stun>28 && undizzy<=-100,"Type B extends authored hitstun and reduces undizzy");
  if(type==2)check(victim.parasoul->value(0x8d)==0,"Type C clears its input delay on expiration");
  if(type==2)check(delay==7,"Level-three Type C authors seven frames of input delay");
 }
 m.training_options=options;m.practice_starts=starts;
}
void snapshot(Menu& m){
 for(unsigned entry:{214u,187u,237u,170u}){
 m.begin_netplay_match(1234);m.practice_presentation={};
 m.practice_players[0].practice_x=700;m.practice_players[1].practice_x=800;
 auto& a=*m.practice_players[0].valentine;a.start(entry);++m.practice_players[0].attack_instance;
 std::array<Menu::PracticeInput,2> input{};
 if(entry==170){a.state.bits[23]=true;a.state.variables[0x63]=3;input[0].held=16;}
 for(unsigned t=0;t<65;++t)m.advance_netplay_frame(input,false);
 if(entry==187||entry==237)check(std::any_of(m.practice_effects.begin(),m.practice_effects.end(),[](const auto& e){return e.captured_target;}),
  "Surgical rollback checkpoint holds the victim in the toss entity");
 if(entry==170)check(std::any_of(m.practice_effects.begin(),m.practice_effects.end(),[&](const auto& e){
  return e.root==&m.valentine_assets&&e.table==&m.valentine_assets.children[36]&&e.alive;}),"Poison rollback checkpoint holds an active native status controller");
 check(m.native_hit_spawns.empty(),"Native hit callbacks flush before a rollback checkpoint");
 const auto saved=m.capture_netplay_state();
 const auto observe=[&](){std::ostringstream o;auto s=m.capture_netplay_state();
  o<<s.next_entity<<','<<s.simulation.stage_tick<<','<<s.simulation.combat.tick<<','<<s.simulation.stats[0].damage<<','<<s.simulation.stats[1].life;
  auto& f=s.simulation.fighters[0];o<<','<<f.valentine->move<<','<<f.valentine->record<<','<<f.valentine->ticks;
  for(auto& e:s.simulation.effects)o<<','<<e.entity_id<<','<<e.move<<','<<e.record<<','<<e.ticks<<','<<e.x<<','<<e.y<<','<<e.value(0xa8)<<','<<e.value(0xad)<<','<<e.state.last_contact_id;
  return o.str();};
 for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},false);const auto expected=observe();
 m.load_netplay_state(saved);for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},true);
 check(observe()==expected,"Valentine rollback restores independent super, effects, entity IDs and damage state");
 m.network_mode=false;
 }
}
void teams(Menu& m){
 m.fighters[0]={character("filia"),character("valentine")};m.locked_colors[0]={0,0};m.reset_practice();m.practice_presentation={};
 m.begin_practice_tag(0,1,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==1 && !m.practice_teams[0].tag && m.practice_players[0].valentine,"Tag activates Valentine playback");
 m.begin_practice_tag(0,0,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==0 && !m.practice_teams[0].tag && !m.practice_players[0].scripted(),"Valentine tags back to Filia");
 m.reset_practice();m.practice_presentation={};m.practice_key('A',true);m.practice_key('X',true);m.practice_tick();m.practice_key('A',false);m.practice_key('X',false);
 auto& team=m.practice_teams[0];check(team.assist && team.assist->fighter.valentine,"Valentine assist uses own playback");bool acted=false;
 for(unsigned t=0;t<450 && team.assist;++t){m.practice_tick();acted|=team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting;}
 check(acted && !team.assist,"Valentine assist acts and exits");
 m.fighters[0]={character("valentine")};m.locked_colors[0]={0};m.reset_practice();
}
void chain(Menu& m,bool facing){
 const auto starts=m.practice_starts;
 m.practice_starts={facing?700.f:1000.f,facing?880.f:820.f};
 m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.valentine;
 a.facing_right=facing;
 unsigned stage=0,max_hits=0;float launch=0;bool air_attack=false;
 for(unsigned t=0;t<500;++t){unsigned mask=0;
  if(!stage){mask=16;stage=1;}
  else if(!f.hit_stop && a.value(1)>0){
   if(stage==1){mask=32;stage=2;}
   else if(stage==2){mask=4|64;stage=3;}
   else if(stage==3){mask=8|(facing?2u:1u);}
   else if(stage==4){mask=32;stage=5;}
  }
  if(stage==3 && f.jump_height>60){mask=16;stage=4;}
  m.practice_keys_held[0]=mask;m.practice_tick();
  max_hits=std::max(max_hits,m.hud_stats[0].hits);launch=std::max(launch,m.practice_players[1].jump_height);
  air_attack|=a.move>=142&&a.move<=147;
 }
 std::cout<<"CHAIN "<<stage<<" hits "<<max_hits<<" launch "<<launch<<" air "<<air_attack<<'\n';
 check(max_hits>=4 && launch>100 && air_attack,"Ground chain launches and follows with air normals");
 m.practice_starts=starts;
}
void movement(Menu& m,bool facing){
 Menu::PracticeFighter f;f.practice_x=800;auto& a=f.valentine.emplace();a.facing_right=facing;
 for(unsigned n=0;n<10;++n)tick(m,f,facing,0);
 check(facing?f.practice_x>800:f.practice_x<800,"Walk respects facing");
 tick(m,f,facing,6);for(unsigned n=0;n<20;++n)tick(m,f,facing);
 check(f.jump_height>0,"Jump rises");const auto before=f.jump_height;
 tick(m,f,facing,6);for(unsigned n=0;n<8;++n)tick(m,f,facing);
 check(f.jump_height>before,"Double jump rises again");
 for(unsigned n=0;n<250;++n)tick(m,f,facing);
 check(f.jump_height==0 && a.move==20,"Jump/double jump lands and recovers to idle");
}
void takeoff_inputs(Menu& m){
 constexpr unsigned attacks[]{142,144,146,143,145,147};
 constexpr unsigned poses[]{368,390,410,380,401,422};
 constexpr unsigned ticks_left[]{0,3,3,1,2,4};
 for(bool facing:{true,false})for(unsigned button=0;button<6;++button){
  Menu::PracticeFighter f;f.practice_x=800;auto& a=f.valentine.emplace();a.facing_right=facing;
  for(unsigned frame=0;frame<8;++frame)tick(m,f,facing,frame>=4?6u:8u);
  auto restored=f;
  tick(m,f,facing,8,1u<<button);tick(m,restored,facing,8,1u<<button);
  check(a.move==attacks[button]&&int(a.record)-1==1&&a.ticks==ticks_left[button]&&a.pose==poses[button],
        "Valentine accepts the aerial normal on the original takeoff tick: button="+std::to_string(button));
  check(f.jump_height==31.f&&f.jump_velocity==29.5f,"Valentine integrates the native takeoff impulse once");
  for(unsigned frame=0;frame<32;++frame){
   const auto& b=*restored.valentine;
   check(b.move==a.move&&b.record==a.record&&b.ticks==a.ticks&&b.pose==a.pose&&
         restored.practice_x==f.practice_x&&restored.jump_height==f.jump_height&&
         restored.jump_velocity==f.jump_velocity&&restored.tension==f.tension,
         "Valentine restores the takeoff input and subsequent aerial playback");
   tick(m,f,facing);tick(m,restored,facing);
  }
 }
}
#ifdef _WIN32
void preview(Menu& m,const std::filesystem::path& output){
 skullgirls::SpriteArchive ui_win(m.game_data/"ui-win.gfs"),ui(m.game_data/"ui.gfs");
 m.combat_scene=skullgirls::read_combat_scene(ui_win.read("ui/Win/InGame.gbs"));
 for(unsigned i=0;i<2;++i)m.hud_atlas[i].load(ui_win.read("ui/Win/Textures/TA_1001_"+std::to_string(i+1)+".dds"));
 for(auto name:{"valentine","parasoul"}){auto portrait=std::make_unique<Texture>();portrait->load(ui.read("ui/true_color_hud/super_"+std::string(name)+"01.dds"));m.super_portraits[character(name)]=std::move(portrait);}
 m.prepare_hud_portraits();m.prepare_combat_art();
 m.practice_background=std::make_unique<Texture>();m.practice_background->load(skullgirls::read_sprite_asset(m.game_data/"stages-textures2d.gfs","stages/textures/2D/stage_class_notes-alt.dds"),Texture::Encoding::stage_rgb);
 std::filesystem::create_directories(output);CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
 for(auto move:{119u,140u,144u,198u,214u}){m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];f.valentine->start(move);++f.attack_instance;
  if(move==144){f.jump_height=400;f.valentine->state.variables[0x3b]=2.0f;}
  for(unsigned t=0;t<(move==214?45u:12u);++t)m.practice_tick();
  Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color(255,0,0,0));m.paint_practice(dc);}
  check(canvas.Save((output/(std::to_string(move)+".png")).c_str(),&png)==Gdiplus::Ok,"Render Valentine preview");
 }
}
#endif
void basic(Menu& m,bool facing){
 for(bool air:{false,true})for(unsigned button:{1u,2u,4u,8u,16u,32u}){
 Menu::PracticeFighter f;f.practice_x=800;f.valentine.emplace().facing_right=facing;
 if(air){f.valentine->start(98);f.valentine->state.variables[0x3b]=2.0f;f.jump_height=800;}
 tick(m,f,facing,8,button);check(f.valentine->attacking(),"Valentine normal starts: "+std::to_string(button)+" got "+std::to_string(f.valentine->move));
 for(unsigned t=0;t<400&&f.valentine->attacking();++t)tick(m,f,facing);
 check(!f.valentine->attacking(),"Normal recovers");}
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2)return 2;Gdiplus::GdiplusStartupInput gi;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&gi,nullptr);int result=0;
try{auto m=std::make_unique<Menu>();m->game_data=argv[1];
if(argc==3&&std::filesystem::path(argv[2])=="--takeoff"){
 m->valentine_assets=skullgirls::CharacterAssets(m->game_data,"valentine").read_animations(true);
 takeoff_inputs(*m);std::cout<<"Twelve Valentine takeoff and restored-playback checks passed\n";
}else{setup(*m);if(argc>2){
#ifdef _WIN32
 if(std::filesystem::path(argv[2])==L"--counters")counters(*m);else if(std::filesystem::path(argv[2])==L"--poison")poison(*m);else if(std::filesystem::path(argv[2])==L"--surgery")surgical_grabs(*m);else if(std::filesystem::path(argv[2])==L"--vials")vials(*m);else if(std::filesystem::path(argv[2])==L"--preview")preview(*m,"build/valentine-check/preview");else throw std::invalid_argument("Unknown preview option");
#endif
#ifndef _WIN32
 throw std::invalid_argument("Preview output requires Windows");
#endif
}else{basic(*m,true);basic(*m,false);commands(*m,true);commands(*m,false);movement(*m,true);movement(*m,false);takeoff_inputs(*m);combat(*m,true);combat(*m,false);grabs(*m);surgical_grabs(*m);vials(*m);poison(*m);counters(*m);snapshot(*m);teams(*m);chain(*m,true);chain(*m,false);
 counter_dummy(*m);revival_flow(*m);revival_edges(*m);std::cout<<"Valentine movement, normals, specials, super meter/presentation, combat, throws, vials, rollback and combo tests passed\n";}}}
catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}Gdiplus::GdiplusShutdown(token);return result;}
