#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
#include <iomanip>
#include "roster_hunger_reserve.inc"
namespace {
void check(bool ok,const std::string& m){if(!ok)throw std::runtime_error(m);}
int character(std::string_view n){return int(std::find(roster.begin(),roster.end(),n)-roster.begin());}
void setup(Menu& m){m.load_movement_frames();m.load_umbrella();m.load_parasoul();
 m.fighters[0]={character("umbrella")};m.fighters[1]={character("parasoul")};
 for(auto name:{"umbrella","parasoul"})m.palettes[character(name)].push_back({0,skullgirls::CharacterAssets(m.game_data,name).read_default_palette()});
 m.locked_colors[0]=m.locked_colors[1]={0};m.practice_width=1700;m.practice_height=900;m.practice_floor=64;m.practice_starts={700,1000};
 m.prepare_practice_bitmaps();m.load_practice_effects();m.prepare_combat_art();m.reset_practice();}
void tick(Menu& m,Menu::PracticeFighter& f,bool facing,unsigned dir=8,unsigned buttons=0){
 constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
 f.practice_left=dir>=3&&dir<=5;f.practice_right=dir==0||dir==1||dir==7;f.practice_down=dir>=1&&dir<=3;f.practice_up=dir>=5&&dir<=7;
 auto edges=buttons&~f.held_attack_buttons;f.pressed_punches=edges&7;f.pressed_kicks=edges>>3;f.held_attack_buttons=buttons;
 m.tick_umbrella(f,facing?1500:100,0,1700,facing);}
void commands(Menu& m,bool facing){
 struct Command{unsigned motion,buttons,first,last,cost;};
 for(auto c:{Command{3,8,205,205,0},{3,16,206,207,0},{3,32,208,208,0},
  {0,1,226,226,0},{4,2,218,219,0},{6,4,209,213,0},
  {3,24,244,244,1},{0,3,245,245,1},{0,24,246,248,1},{3,3,249,249,3}}){
 for(bool enough:{true,false}){if(!c.cost&&!enough)continue;
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& f=m.practice_players[0];auto& a=*f.umbrella;f.practice_x=800;a.facing_right=facing;m.practice_players[1].practice_x=facing?1500:100;f.tension=enough?std::max(1u,c.cost):0;
  for(unsigned n=0;n<7;++n)tick(m,f,facing);
  if(c.motion==0){tick(m,f,facing,2);tick(m,f,facing,1);tick(m,f,facing,0,c.buttons);}
  if(c.motion==3){tick(m,f,facing,2);tick(m,f,facing,3);tick(m,f,facing,4,c.buttons);}
  if(c.motion==4){for(unsigned n=0;n<55;++n)tick(m,f,facing,4);tick(m,f,facing,0,c.buttons);}
  if(c.motion==6){for(unsigned n=0;n<55;++n)tick(m,f,facing,2);tick(m,f,facing,6,c.buttons);}
  check((a.move>=c.first&&a.move<=c.last)==enough,"Command entry expected="+std::to_string(c.first)+" got="+std::to_string(a.move));
  if(enough){for(unsigned n=0;n<1500&&a.attacking();++n)tick(m,f,facing);
   check(!a.attacking(),"Command recovery expected="+std::to_string(c.first)+" got="+std::to_string(a.move));
   if(c.cost)check(f.tension==0,"Native super spends its authored meter");}
 }}
}
void combat(Menu& m){
 for(bool facing:{true,false})for(unsigned move:{124u,126u,132u,136u,140u,147u,148u,149u,150u,151u,153u,154u,155u,161u,162u,171u,175u,205u,218u,226u,244u,245u}) {
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& f=m.practice_players[0];auto& a=*f.umbrella;f.practice_x=facing?700:1000;m.practice_players[1].practice_x=facing?800:900;a.facing_right=facing;
  for(unsigned n=0;n<3;++n)m.practice_tick();a.start(move);++f.attack_instance;
  // j.HP installs its attack in the later loop; give that fixture enough
  // airtime to reach the authored hit rather than landing during startup.
  if(move>=154&&move<=175){const float height=move==171?600.0f:300.0f;f.jump_height=height;a.state.variables[0x3b]=2.0f;m.practice_players[1].jump_height=height;}
  unsigned damage=0;bool freeze=false;for(unsigned t=0;t<1500;++t){m.practice_tick();damage=std::max(damage,m.hud_stats[0].damage);freeze|=m.practice_super_frozen();}
  check(damage>0,"Umbrella combat damage move="+std::to_string(move)+" facing="+std::to_string(facing));
  check(!a.attacking(),"Umbrella combat recovery move="+std::to_string(move)+" end="+std::to_string(a.move));
  if(move>=244)check(freeze&&f.tension==4,"Super freezes and spends one bar");
 }
}
void jump_hp_startup(Menu& m){
 // The original startup has no descriptor; the loop's per-tick variants
 // install the 150-damage hit. A short fall must not acquire an invented hit.
 const auto& startup=m.umbrella_assets.animations[171];
 for(const auto& frame:startup){check(!frame.hit,"Native j.HP startup has no hit descriptor");for(const auto& variant:frame.variants)check(!variant.hit,"Native j.HP startup alternatives have no hit descriptor");}
 for(bool facing:{true,false})for(float height:{300.0f,600.0f}){
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& fighter=m.practice_players[0];auto& actor=*fighter.umbrella;
  fighter.practice_x=facing?700:1000;m.practice_players[1].practice_x=facing?800:900;
  for(unsigned tick=0;tick<3;++tick)m.practice_tick();
  actor.facing_right=facing;actor.start(171);++fighter.attack_instance;
  fighter.jump_height=m.practice_players[1].jump_height=height;actor.state.variables[0x3b]=2.0f;
  bool loop=false,descriptor=false;unsigned damage=0;
  for(unsigned tick=0;tick<200;++tick){m.practice_tick();loop|=actor.move==172;descriptor|=actor.hit&&actor.hit->damage>0;damage=std::max(damage,m.hud_stats[0].damage);}
  if(height==300)check(!loop&&!descriptor&&damage==0,"Low-height j.HP lands before the original active loop and correctly whiffs");
  else check(loop&&descriptor&&damage>0,"High-height j.HP reaches its original active loop and damages the target");
  check(fighter.jump_height==0&&!actor.attacking(),"j.HP returns to ground control after either hit or startup whiff");
 }
}
void heavy_kick_gate(Menu& m){
 // Record 142 sets a four-tick countdown. The loop should not install
 // its capture descriptor until Umbrella passes the opponent.
 for(bool right:{true,false})for(bool crossed:{false,true}) {
  m.reset_practice();m.practice_presentation={};
  auto& owner=m.practice_players[0];auto& a=*owner.umbrella;
  owner.practice_x=right?450:1250;a.facing_right=right;
  a.start(141);
  const float ahead=right?1600.f:100.f;
  for(int i=0;i<50&&a.move!=143;++i)m.tick_umbrella(owner,ahead,0,1700,true);
  check(a.move==143&&!a.hit&&a.value(0xaa)==4,"Heavy kick enters its unarmed loop");
  for(int i=0;i<4;++i) {
   const float behind=owner.practice_x+(right?-60.f:60.f);
   m.tick_umbrella(owner,crossed?behind:ahead,0,1700,true);
   check(bool(a.hit)==(crossed&&i==3),"Heavy kick activation requires crossing and four ticks");
  }
  if(crossed)check(a.hit->responses[0]==3&&a.hit->responses[2]==3&&a.grab_successor()==144,
      "Heavy kick uses the authored capture response");
 }
 m.reset_practice();
}
void heavy_kick_contact(Menu& m) {
 m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
 m.fighters[0]={character("umbrella")};m.locked_colors[0]=m.locked_colors[1]={0};
 for(auto name:{"parasoul","filia","umbrella"})for(bool right:{true,false})for(int distance:{180,440,600}) {
  m.fighters[1]={character(name)};
  const float x=right?1500.f:2250.f;
  m.practice_starts={x,x+(right?distance:-distance)};
  m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
  m.reset_practice();m.practice_presentation={};
  auto& owner=m.practice_players[0];auto& victim=m.practice_players[1];
  auto& actor=*owner.umbrella;actor.facing_right=right;
  if(victim.scripted())victim.scripted()->facing_right=!right;
  for(int i=0;i<6;++i)m.practice_tick();
  bool crossed=false,grabbed=false,landed=false;unsigned landing_hits=0,previous_damage=0;
  for(int t=0;t<120;++t) {
   m.practice_keys_held[0]=t==0?512u:0u;
   m.practice_tick();
   if(m.hud_stats[0].damage!=previous_damage){++landing_hits;previous_damage=m.hud_stats[0].damage;}
   crossed|=right?owner.practice_x>victim.practice_x:owner.practice_x<victim.practice_x;
   if(actor.captured_target) {
    check(crossed && !m.hud_stats[0].damage,"Standing HK crosses before capture and deals no midair damage");
    grabbed=true;
   }
   if(!landed && m.hud_stats[0].damage) {
    check(grabbed && victim.jump_height==0 && m.hud_stats[0].damage==1200,
          "FloorSplat_Hit follows the captured fighter to the ground");
    landed=true;
   }
  }
  check(!actor.captured_target && grabbed==(distance<600) && landed==grabbed,
        std::string("Standing HK capture, release and whiff against ")+name+" at "+std::to_string(distance));
  // Original 004978c0 counts the zero-damage grab marker as one hit.
  // FloorSplat_Hit supplies the second contact and the only damage event.
  if(landed)check(landing_hits==1 && m.hud_stats[0].damage==1200 && m.hud_stats[0].hits==2,
                   "Native grab contact plus one landing hit");
 }
}
void grabs(Menu& m){
 for(unsigned move:{186u,196u,249u,226u,209u,233u}) {
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};auto& f=m.practice_players[0];auto& a=*f.umbrella;
  f.practice_x=700;m.practice_players[1].practice_x=move==233?1100:800;for(unsigned n=0;n<3;++n)m.practice_tick();
  if(move==226||move==209){a.state.variables[0x6a]=900.0f;a.state.variables[0x68]=2.0f;}
  a.start(move);++f.attack_instance;
  if(move==141)m.practice_players[1].jump_height=300;
  if(move==196){f.jump_height=m.practice_players[1].jump_height=300;a.state.variables[0x3b]=2.0f;}
  bool caught=false;unsigned damage=0;
  for(unsigned n=0;n<2500;++n){m.practice_keys_held[0]=a.captured_target&&move==226&&n%8==0?16:0;m.practice_tick();caught|=a.captured_target;damage=std::max(damage,m.hud_stats[0].damage);}
  std::cout<<"GRAB "<<move<<" caught="<<caught<<" damage="<<damage<<" end="<<a.move<<" captured="<<a.captured_target<<'\n';
  check(caught&&damage>0&&!a.captured_target&&!a.attacking(),"Capture damages, releases and recovers: "+std::to_string(move));
 }
}
void snapshot(Menu& m){
 for(unsigned entry:{244u,205u,186u}){
 m.practice_keys_held={};m.practice_keys_previous={};
 m.begin_netplay_match(1234);m.practice_presentation={};auto& a=*m.practice_players[0].umbrella;a.animate(m.umbrella_assets);a.start(entry);
 for(unsigned t=0;t<55;++t)m.advance_netplay_frame({},false);
 const auto saved=m.capture_netplay_state();
 const auto observe=[&](){std::ostringstream o;auto s=m.capture_netplay_state();
  o<<s.next_entity<<','<<s.simulation.stage_tick<<','<<s.simulation.combat.tick<<','<<s.simulation.stats[0].damage<<','<<s.simulation.stats[1].life;
  auto& f=s.simulation.fighters[0];o<<','<<f.umbrella->move<<','<<f.umbrella->record<<','<<f.umbrella->ticks<<','<<f.umbrella->captured_target<<','<<f.umbrella->value(0x6a)<<','<<f.umbrella->value(0x68);
  for(auto& e:s.simulation.effects)o<<','<<e.entity_id<<','<<e.move<<','<<e.record<<','<<e.ticks<<','<<e.x<<','<<e.y;
  return o.str();};
 for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},false);const auto expected=observe();
 m.load_netplay_state(saved);for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},true);
 check(observe()==expected,"Umbrella rollback restores independent super, effects, entity IDs and damage state");
 m.network_mode=false;
 }
}
void teams(Menu& m){
 m.fighters[0]={character("filia"),character("umbrella")};m.locked_colors[0]={0,0};m.reset_practice();m.practice_presentation={};
 m.begin_practice_tag(0,1,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==1 && !m.practice_teams[0].tag && m.practice_players[0].umbrella,"Tag activates Umbrella playback");
 for(unsigned n=0;n<650;++n)m.practice_tick();
 const auto& arrived=m.practice_players[0];
 check(arrived.umbrella->move==21&&arrived.jump_height==0&&arrived.umbrella->value(0xa4)==1&&arrived.umbrella->value(0xa5)==1&&arrived.umbrella->value(0xa6)>0,"Two-pass tag-in lands in visible playable idle: move="+std::to_string(arrived.umbrella->move));
 m.begin_practice_tag(0,0,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==0 && !m.practice_teams[0].tag && !m.practice_players[0].scripted(),"Umbrella tags back to Filia");
 m.reset_practice();m.practice_presentation={};m.practice_key('A',true);m.practice_key('X',true);m.practice_tick();m.practice_key('A',false);m.practice_key('X',false);
 auto& team=m.practice_teams[0];check(team.assist && team.assist->fighter.umbrella,"Umbrella assist uses own playback");bool acted=false;
 for(unsigned t=0;t<450 && team.assist;++t){m.practice_tick();acted|=team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting;}
 check(acted && !team.assist,"Umbrella assist acts and exits");
 m.fighters[0]={character("umbrella")};m.locked_colors[0]={0};m.reset_practice();
}
// Use the actual quarter circle and kick to create the bubble. A hit
// changes the child's next link without consuming the normal.
void bubble_contacts(Menu& m) {
    const int id=character("umbrella");
    m.fighters[0]=m.fighters[1]={id};
    m.locked_colors[0]=m.locked_colors[1]={0};
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    const auto start=[&](unsigned side,bool right,float distance) {
        m.practice_starts[side]=1750;
        m.practice_starts[1-side]=1750+(right?distance:-distance);
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        const auto back=right?1u:2u;
        for(int t=-6;t<47;++t) {
            m.practice_keys_held[side]=t==0?4:t==1?4|back:t==2?back|256:0;
            m.practice_tick();
        }
        check(m.practice_players[side].umbrella->state.bits[16].value_or(false),"Missing Bobblin' Bubble");
    };
    const auto& bubble=m.umbrella_assets.children.at(66);
    unsigned trial=0,pops=0,landed=0;
    std::cout<<std::setprecision(9)<<std::noboolalpha;
    for(bool right:{true,false})for(unsigned delay:{0u,8u,16u,24u,32u})
    for(unsigned button:{16u,32u,64u,128u,256u,20u,36u,68u}) {
        const unsigned side=right?0u:1u;
        start(side,right,750);
        auto& point=m.practice_players[side];
        const auto press=47+delay;
        int contact=-1,pop=-1;
        std::unique_ptr<Menu::NetplayState> pending;
        const auto sample=[&](unsigned tick,const skullgirls::FoitEffectPlayback& child) {
            const auto& actor=*point.umbrella;
            if(!actor.hit || point.sprite()<=1 || child.pose<=1)return;
            const auto& attack=m.practice_metadata(point).at(point.sprite()-1).box_groups[0];
            const auto& hurt=m.umbrella_assets.sprites.at(child.pose-1).box_groups[1];
            if(attack.empty() || hurt.empty())return;
            const auto [sx,sy]=m.fighter_scale(point);
            const auto impact=m.practice_box_contact(attack,point.practice_x,point.jump_height,actor.facing_right,
                hurt,child.x,child.y,child.facing_right,sx,sy,child.value(0xa4),child.value(0xa5));
            const auto& hit=*actor.hit;
            const bool accepted=child.value(6)!=0;
            if(accepted) {
                check(impact && !point.hit_stop && !actor.value(3) && !actor.hit_resolved &&
                      child.state.last_contact_id==Menu::point_entity_id(side),"Bubble consumed the attack");
                contact=int(tick);
            }
            // Emit misses as well as hits for the independent x86 overlap test.
            std::cout<<trial<<' '<<tick<<' '<<side<<' '<<accepted
                     <<' '<<(accepted&&impact?int(impact->X):0)<<' '<<(accepted&&impact?int(impact->Y):0)
                     <<' '<<child.value(0x54)<<' '<<child.value(0x34)<<' '<<child.value(0x35)
                     <<' '<<point.hit_stop<<' '<<actor.value(1)<<' '<<actor.value(2)<<' '<<actor.value(3)
                     <<' '<<int(child.x)<<' '<<int(child.y)<<' '<<child.facing_right
                     <<' '<<child.value(0xa4)<<' '<<child.value(0xa5)<<' '<<child.value(0x8f)
                     <<' '<<child.value(0x90)<<' '<<child.value(0x3d)<<' '<<child.value(0x45)
                     <<' '<<child.value(0x53)<<' '<<hurt.size();
            for(const auto& box:hurt)for(auto edge:box)std::cout<<' '<<edge;
            std::cout<<' '<<int(point.practice_x)<<' '<<int(point.jump_height)<<' '<<actor.facing_right
                     <<' '<<sx<<' '<<sy<<' '<<actor.value(0x8f)<<' '<<actor.value(0x90)<<' '<<actor.value(0x3d)
                     <<' '<<hit.stun<<' '<<hit.damage<<' '<<hit.chip<<' '<<hit.stop<<' '<<int(hit.reaction)
                     <<' '<<int(hit.height)<<' '<<int(hit.strength)<<' '<<int(hit.flags)<<' '<<int(hit.extra_flags)
                     <<' '<<hit.meter;
            for(auto r:hit.responses)std::cout<<' '<<int(r);
            std::cout<<' '<<attack.size();
            for(const auto& box:attack)for(auto edge:box)std::cout<<' '<<edge;
            std::cout<<'\n';
        };
        for(unsigned t=47;t<160;++t) {
            m.practice_keys_held[side]=t<press?(right?2:1):t==press?button:0;
            m.practice_tick();
            for(const auto& child:m.practice_effects)if(child.table==&bubble) {
                if(child.move>=2 && child.move<=5 && contact<0)sample(t,child);
                if(child.move==7 && pop<0) {
                    check(contact>=0 && int(t)==contact+1 && child.hit && child.hit->damage==550 &&
                          !child.hit_stop && !child.value(6),"Bubble explosion entry or timing");
                    pop=int(t);
                }
            }
            if(int(t)==contact)pending.reset(new Menu::NetplayState(m.capture_netplay_state()));
        }
        check((contact>=0)==(pop>=0),"Missing bubble pop");
        pops+=pop>=0;
        if(m.hud_stats[side].damage) {
            check(pop>=0 && m.hud_stats[side].damage==550,"Wrong explosion damage");
            ++landed;
        }
        if(pending) {
            const auto hash=Menu::online_state_checksum(m.capture_netplay_state());
            m.load_netplay_state(*pending);
            for(int t=contact+1;t<160;++t) {
                m.practice_keys_held[side]=0;
                m.practice_tick();
            }
            check(Menu::online_state_checksum(m.capture_netplay_state())==hash,"Bubble rollback");
        }
        ++trial;
    }
    check(pops==72 && landed==10,"Bobblin' Bubble contacts "+std::to_string(pops)+" landed "+std::to_string(landed));

    // Jump toward the live bubble and press Up when its distance test
    // opens. Waiting longer misses it and leaves the ordinary jump intact.
    for(unsigned side:{0u,1u})for(bool right:{false,true})for(int jump:{48,60,72}) {
        start(side,right,900);
        auto& point=m.practice_players[side];
        bool enabled=false,rose=false,consumed=false;
        for(int t=47;t<200;++t) {
            const bool jumpable=point.umbrella->state.bits[27].value_or(false);
            m.practice_keys_held[side]=t==jump?8u|(right?2u:1u):jumpable?8u:0;
            m.practice_tick();
            enabled|=jumpable;
            if(jumpable)check(t==86 && point.umbrella->move==60,"Bubble Jump startup");
            if(point.umbrella->move==62 && !rose) {
                check(t==96 && point.jump_velocity==38.75f,"Bubble Jump launch");
                rose=true;
            }
            for(const auto& e:m.practice_effects)if(e.table==&bubble && e.move==8) {
                check(!e.hit,"Jump pop must not attack");
                consumed=true;
            }
        }
        check(enabled==(jump==48) && rose==enabled && consumed==enabled && !point.jump_height,
              "Bubble Jump eligibility or landing");
    }
}

void bubbles(Menu& m){
 for(auto entry:{206u,208u}) {
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& f=m.practice_players[0];auto& a=*f.umbrella;m.practice_players[1].practice_x=1500;
  for(unsigned n=0;n<3;++n)m.practice_tick();a.start(entry);++f.attack_instance;bool bubble=false;
  for(unsigned n=0;n<600;++n){m.practice_tick();for(auto& e:m.practice_effects) {
   bubble|=e.root==&m.umbrella_assets&&e.table==&m.umbrella_assets.children[entry==206?66:68]&&e.alive;
   check(std::isfinite(e.x)&&std::isfinite(e.y),"Bubble coordinates remain finite");
  }}
  check(bubble&&!a.attacking(),"Native bubble entity spawns and owner recovers");
 }
}
void hunger_options(Menu& m){
 const auto saved=m.training_options;
 m.training_options={{L"Mode",{},1,"OPT_STR_TRAINING_UMBRELLA_HUNGER_MODE"},
                    {L"Level",{},6,"OPT_STR_TRAINING_UMBRELLA_HUNGER_LEVEL"}};
 for(unsigned index=0;index<=10;++index) {
  m.training_options[1].choice=index;m.reset_practice();
  auto& actor=*m.practice_players[0].umbrella;
  const float expected=index==0?1000.f:float(111*(10-index));
  check(actor.value(0x6a)==expected,"Training Hunger initial level");
 }
 m.training_options[0].choice=2;m.training_options[1].choice=9;
 m.reset_practice();m.practice_presentation={};
 for(int i=0;i<12;++i)m.practice_tick();
 auto& actor=*m.practice_players[0].umbrella;
 check(actor.value(0x6a)==111&&actor.value(0x68)==4,"Hold preserves Ravenous gauge");
 m.training_options[0].choice=0;actor.state.variables[0x6a]=600;m.hud_stats[1].combo=true;
 m.practice_tick();check(actor.value(0x6a)<120,"Refill restores gauge after a combo");
 m.local_versus=true;m.reset_practice();
 check(m.practice_players[0].umbrella->value(0x6a)==444,"Versus ignores training Hunger overrides");
 m.local_versus=false;m.training_options=saved;m.reset_practice();
}
void hunger_reaction(Menu& m){
 struct Probe final:skullgirls::AudioOutput{
  unsigned requests=0;
  void music(const std::string&,const std::string&)override{}
  void stage_music(const std::string&,const std::string&)override{}
  void announce(const std::string&)override{}
  void stop_combat()override{}
  void prepare_character(const std::string&)override{}
  void ui(const std::string&)override{}
  void volumes(float,float,float)override{}
  void pause_combat(bool)override{}
  void tick()override{}
  skullgirls::AudioEventResult event(const std::string& name,unsigned id,const skullgirls::FoitScriptState&,
        float,unsigned,const skullgirls::AudioEventNames&)override{
    if(name=="umbrella" && id==2347818743u)++requests;
    return {};
  }
 };
 m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
 for(unsigned i=0;i<10;++i)m.practice_tick();
 const auto previous=m.audio;
 auto probe=std::make_shared<Probe>();m.audio=probe;
 auto& point=m.practice_players[0];
 const auto& moves=m.umbrella_assets;
 const auto hit=std::find(moves.names.begin(),moves.names.end(),"s.Hit");
 check(hit!=moves.names.end(),"Hunger reaction move");
 auto& live=m.start_victim_reaction(point,point.umbrella->state,unsigned(hit-moves.names.begin()));
 live.state.variables[0x68]=0.f;
 live.state.variables[0x6a]=444.f;
 live.state.variables[0xa4]=1.f;
 live.state.variables[0x40]=10000.f;
 const auto managers=[&]{
  return std::count_if(m.practice_effects.begin(),m.practice_effects.end(),[&](const auto& e){
   return e.side==0 && e.palette_slot==0 && e.alive && e.table==&moves.children[0];
  });
 };
 check(managers()==1,"Hunger starts with a single manager");
 const auto before=m.capture_netplay_state();
 for(int pass=0;pass<2;++pass){
  if(pass)m.load_netplay_state(before);
  probe->requests=0;
  for(unsigned i=0;i<84;++i)m.advance_practice_effects(false);
  check(probe->requests==1,"Hunger announces a tier change once during a reaction");
  auto& state=m.related_fighter_state(point);
  check(state.variables[0x68]==3.f && point.umbrella->value(0x68)==3.f,"Hunger tier survives the reaction");
  state.variables[0x6a]=100.f;m.advance_practice_effects(false);
  check(state.variables[0x68]==4.f,"Second Hunger threshold crossed");
  state.variables[0x6a]=444.f;m.advance_practice_effects(false);
  check(probe->requests==2,"A new Hunger transition can announce the same tier again");
 }
 skullgirls::FoitSpawn spawn{};spawn.child=0;
 skullgirls::FoitVisualState pending;
 pending.pending.push_back({0,&spawn,0,0,0,false,point.umbrella->state});
 m.spawn_practice_visuals(pending,moves,0,0,point.practice_x,0,true,1);
 check(managers()==1,"Recovery cannot install a second live Hunger manager for one slot");
 m.audio=previous;m.reset_practice();
}
void hunger(Menu& m){
 m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
 auto& a=*m.practice_players[0].umbrella;
 for(unsigned n=0;n<10;++n)m.practice_tick();
 std::cout<<"INITIAL hunger="<<a.value(0x6a)<<" mode="<<a.value(0x68)<<" effects="<<m.practice_effects.size()<<'\n';
 check(std::any_of(m.practice_effects.begin(),m.practice_effects.end(),[&](auto& e){return e.root==&m.umbrella_assets&&e.table==&m.umbrella_assets.children[0]&&e.alive;}),"Native Hunger manager spawns");
 for(float gauge:{100.0f,400.0f,850.0f,1000.0f}) {
  a.state.variables[0x6a]=gauge;for(unsigned n=0;n<5;++n)m.practice_tick();
  check(a.value(0x68)==(gauge<223?4.0f:gauge<777?3.0f:gauge<1000?2.0f:1.0f),"Native Hunger thresholds select their authored modes");
  check(a.value(0x6a)>=0&&a.value(0x6a)<=1000,"Hunger gauge stays bounded");
  std::cout<<"HUNGER input="<<gauge<<" result="<<a.value(0x6a)<<" mode="<<a.value(0x68)<<'\n';
 }
}

void immediate_hunger_overrides(const skullgirls::FoitMoveTable& moves) {
 skullgirls::UmbrellaPlayback actor;
 actor.state.variables[0x17]=1.f;
 actor.state.variables[0x68]=3.f;
 actor.state.variables[0x65]=.52f;
 actor.start(124);
 actor.animate(moves);
 check(actor.record==2 && actor.value(0xac)==.52f,
       "s.WP applies the 3a-gated increment only on the visible record");
 actor.start(253);
 for(unsigned i=0;i<35;++i)actor.animate(moves);
 check(actor.move==253,"Taunt reaches the last startup tick");
 const auto before=actor.value(0x6a);
 actor.animate(moves);
 check(actor.move==255 && actor.value(0x6a)==before+6.f && actor.value(0x80)==14.f,
       "Taunt_Loop applies the marker and visible increments, then decrements its timer once");
}

// Batched, metadata-only Umbrella mirrors for the offline x86 probes.
// Keep presentation and child scheduling on the normal practice tick.
void umbrella_trace(Menu& m,bool intro,bool commands) {
 m.umbrella_assets=skullgirls::CharacterAssets(m.game_data,"umbrella").read_animations(true);
 if(commands)immediate_hunger_overrides(m.umbrella_assets);
 m.fighters[0]=m.fighters[1]={character("umbrella")};
 m.locked_colors[0]=m.locked_colors[1]={0};
 m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
 m.local_versus=true;m.training_options.clear();
 std::cout<<std::setprecision(std::numeric_limits<float>::max_digits10);
 const auto& pieces=m.umbrella_assets.children;
 std::string id;
 unsigned side,right,gauge,teeth,count;
 while(std::cin>>id) {
  check(bool(std::cin>>side>>right>>gauge>>teeth>>count) && side<2 && right<2 &&
        gauge<=(intro?2u:1000u) && teeth<=3 && count>0 && count<=2000,"Invalid Umbrella probe");
  const float x=right?1500.f:2250.f;
  m.practice_starts[side]=x;m.practice_starts[1-side]=x+(right?780.f:-780.f);
  m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
  m.practice_stage_tick=0;m.next_effect_id=1;
  m.reset_practice();m.practice_presentation={};
  auto& owner=*m.practice_players[side].umbrella;
  if(intro) {
   m.practice_intro_cycle=(gauge+3-side)%3;
   m.start_practice_intro();
  } else {
   owner.state.variables[0x6a]=float(gauge);
   owner.state.variables[0x64]=float(teeth);
  }
  for(unsigned tick=0;tick<count;++tick) {
   if(commands) {
    unsigned mask;
    check(bool(std::cin>>mask) && mask<=1023,"Missing or invalid Umbrella input mask");
    m.practice_keys_held[side]=mask;
   }
   m.practice_tick();
   std::cout<<id<<' '<<tick;
   if(intro) {
    const auto& actor=m.practice_presentation.actors[side];
    check(actor.intro && actor.variant==gauge,"Missing requested entrance");
    const auto& p=*actor.intro;
    std::cout<<' '<<p.move<<' '<<int(p.record)-1<<' '<<p.ticks<<' '<<p.pose<<' '<<p.x<<' '<<p.y
             <<' '<<p.facing_right<<' '<<p.value(0xa4)<<' '<<p.value(0x63)<<' '<<p.value(0x8b);
    const auto order=m.practice_effect_draw_order();
    const auto index=[&](const auto& list,const auto* e) {
     auto i=std::find(list.begin(),list.end(),e);
     return i==list.end()?-1:int(i-list.begin());
    };
    for(const auto& e:m.practice_effects) if(e.side==side && e.alive && e.root==&m.umbrella_assets) {
     for(unsigned child:{1u,17u,18u,19u,20u,21u,22u,23u}) if(e.table==&pieces.at(child))
      std::cout<<' '<<child<<' '<<e.move<<' '<<int(e.record)-1<<' '<<e.ticks<<' '<<e.pose
               <<' '<<e.x<<' '<<e.y<<' '<<e.facing_right<<' '<<e.value(0xa4)<<' '<<e.value(0xa6)
               <<' '<<int(e.draw_layer)<<' '<<index(order.front,&e)<<' '<<index(order.behind,&e)
               <<' '<<e.entity_id<<' '<<e.spawner_id;
    }
   } else {
    unsigned managers=0;
    for(const auto& e:m.practice_effects) if(e.side==side && e.alive && e.table==&pieces.at(0)) {
     ++managers;
     std::cout<<' '<<owner.move<<' '<<owner.facing_right<<' '<<owner.value(0x6a)<<' '<<owner.value(0x68)
              <<' '<<owner.value(0x64)<<' '<<owner.value(0x65)<<' '<<e.move<<' '<<int(e.record)-1
              <<' '<<e.ticks<<' '<<e.value(0x80)<<' '<<e.value(0x81);
    }
    check(managers==1,"Expected exactly one live Hunger manager");
    if(commands) {
     const auto& stats=m.hud_stats[side];
     check(!stats.total_hits && !stats.total_blocks,"Unexpected contact in isolated Hunger probe");
    }
   }
   std::cout<<'\n';
  }
 }
}
void movement(Menu& m,bool facing){
 Menu::PracticeFighter f;f.practice_x=800;auto& a=f.umbrella.emplace();a.facing_right=facing;
 for(unsigned n=0;n<10;++n)tick(m,f,facing,0);
 check(facing?f.practice_x>800:f.practice_x<800,"Walk respects facing");
 tick(m,f,facing,6);for(unsigned n=0;n<20;++n)tick(m,f,facing);
 check(f.jump_height>0,"Jump rises");const auto before=f.jump_height;
 tick(m,f,facing,6);for(unsigned n=0;n<8;++n)tick(m,f,facing);
 check(f.jump_height>before,"Umbrella jump rises again");
 for(unsigned n=0;n<250;++n)tick(m,f,facing);
 check(f.jump_height==0 && a.move==21,"Jump/double jump lands and recovers to idle");
}
#ifdef _WIN32
void preview(Menu& m,const std::filesystem::path& output){
 skullgirls::SpriteArchive ui_win(m.game_data/"ui-win.gfs"),ui(m.game_data/"ui.gfs");
 m.combat_scene=skullgirls::read_combat_scene(ui_win.read("ui/Win/InGame.gbs"));
 for(unsigned i=0;i<2;++i)m.hud_atlas[i].load(ui_win.read("ui/Win/Textures/TA_1001_"+std::to_string(i+1)+".dds"));
 for(auto name:{"umbrella","parasoul"}){auto portrait=std::make_unique<Texture>();portrait->load(ui.read("ui/true_color_hud/super_"+std::string(name)+"01.dds"));m.super_portraits[character(name)]=std::move(portrait);}
 m.prepare_hud_portraits();m.prepare_combat_art();
 m.practice_background=std::make_unique<Texture>();m.practice_background->load(skullgirls::read_sprite_asset(m.game_data/"stages-textures2d.gfs","stages/textures/2D/stage_class_notes-alt.dds"),Texture::Encoding::stage_rgb);
 std::filesystem::create_directories(output);CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
 for(auto move:{21u,124u,151u,161u,205u,209u,244u,245u,249u}){m.reset_practice();m.practice_presentation={};for(unsigned n=0;n<2;++n)m.practice_tick();auto& f=m.practice_players[0];f.umbrella->start(move);++f.attack_instance;
  if(move==161){f.jump_height=400;f.umbrella->state.variables[0x3b]=2.0f;}
  for(unsigned t=0;t<(move==244?75u:move==245?50u:move==249?100u:12u);++t){m.practice_tick();
   }

  Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color(255,0,0,0));m.paint_practice(dc);}
  check(canvas.Save((output/(std::to_string(move)+".png")).c_str(),&png)==Gdiplus::Ok,"Render Umbrella preview");
 }
}
#endif
void basic(Menu& m,bool facing){
 for(unsigned mode=1;mode<=4;++mode)for(unsigned stance=0;stance<3;++stance)for(unsigned button:{1u,2u,4u,8u,16u,32u}){
 Menu::PracticeFighter f;f.practice_x=800;f.umbrella.emplace().facing_right=facing;f.umbrella->state.variables[0x68]=float(mode);
 if(stance==2){f.umbrella->start(111);f.umbrella->state.variables[0x3b]=2.0f;f.jump_height=800;}
 tick(m,f,facing,stance==1?2:8,button);check(f.umbrella->attacking(),"Umbrella normal mode="+std::to_string(mode)+" button="+std::to_string(button)+" got "+std::to_string(f.umbrella->move));
 for(unsigned t=0;t<400&&f.umbrella->attacking();++t)tick(m,f,facing);
 check(!f.umbrella->attacking(),"Normal recovers");}
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2)return 2;Gdiplus::GdiplusStartupInput gi;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&gi,nullptr);int result=0;
try{auto m=std::make_unique<Menu>();m->game_data=argv[1];
const auto mode=argc==3?std::filesystem::path(argv[2]):std::filesystem::path{};
if(mode=="--reserve-hunger-trace") hunger_reserve::trace(*m);
else if(mode=="--hunger-trace" || mode=="--prop-trace" || mode=="--active-hunger-trace")
 umbrella_trace(*m,mode=="--prop-trace",mode=="--active-hunger-trace");
else { setup(*m);if(argc==3 && std::filesystem::path(argv[2])=="--bubbles")bubble_contacts(*m);
else if(argc>2){
#ifdef _WIN32
 if(std::filesystem::path(argv[2])==L"--commands"){}else if(std::filesystem::path(argv[2])==L"--preview")preview(*m,"build/umbrella-check/preview");else throw std::invalid_argument("Unknown preview option");
#endif
#ifndef _WIN32
 throw std::invalid_argument("Preview output requires Windows");
#endif
}else{immediate_hunger_overrides(m->umbrella_assets);heavy_kick_gate(*m);basic(*m,true);basic(*m,false);movement(*m,true);movement(*m,false);hunger(*m);hunger_reaction(*m);hunger_options(*m);commands(*m,true);commands(*m,false);grabs(*m);jump_hp_startup(*m);combat(*m);bubbles(*m);snapshot(*m);teams(*m);heavy_kick_contact(*m);std::cout<<"Umbrella tests passed\n";}}}
catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}Gdiplus::GdiplusShutdown(token);return result;}
