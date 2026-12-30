#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
void check(bool ok,const std::string& m){if(!ok)throw std::runtime_error(m);}
int character(std::string_view n){return int(std::find(roster.begin(),roster.end(),n)-roster.begin());}
void setup(Menu& m){m.load_movement_frames();m.load_fukua();m.load_parasoul();
 m.fighters[0]={character("fukua")};m.fighters[1]={character("parasoul")};
 for(auto name:{"fukua","parasoul"})m.palettes[character(name)].push_back({0,skullgirls::CharacterAssets(m.game_data,name).read_default_palette()});
 m.locked_colors[0]=m.locked_colors[1]={0};m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={700,1000};
 m.prepare_practice_bitmaps();m.load_practice_effects();m.prepare_combat_art();m.reset_practice();}
struct StepProbe final:skullgirls::AudioOutput {
 unsigned steps=0,side=0;
 void ui(const std::string&)override{} void music(const std::string&,const std::string&)override{}
 void stage_music(const std::string&,const std::string&)override{} void prepare_character(const std::string&)override{}
 void volumes(float,float,float)override{} void pause_combat(bool)override{} void stop_combat()override{} void tick()override{}
 skullgirls::AudioEventResult event(const std::string& name,unsigned id,const skullgirls::FoitScriptState&,
     float,unsigned actor,const skullgirls::AudioEventNames&)override {
    if(name=="fukua" && actor==side*3 && id==3791495454u)++steps;
    return {};
 }
};
void begin_result(Menu& m,unsigned side,bool right,unsigned choice) {
 m.fighters[side]={character("fukua")};m.fighters[1-side]={character("parasoul")};
 m.practice_width=3750;m.practice_starts[side]=right?1500.f:2250.f;
 m.practice_starts[1-side]=3750.f-m.practice_starts[side];
 m.reset_practice();m.practice_effects.clear();m.next_effect_id=1;
 m.training_rng_state=0;
 m.practice_presentation={};auto& scene=m.practice_presentation;
 scene.phase=Menu::PracticePresentation::Phase::knockout;scene.tick=44;
 scene.defeated[1-side]=true;
 auto& body=*m.practice_players[side].fukua;
 body.state.variables[0xa8]=float(choice);body.state.variables[0xa9]=1.f;
 body.state.variables[0x87]=2.f;
}
void trace_results(Menu& m) {
 auto audio=std::make_shared<StepProbe>();m.audio=audio;
 std::string key;unsigned side,right,choice,count;int restore;
 std::cout.precision(std::numeric_limits<float>::max_digits10);
 while(std::cin>>key>>side>>right>>choice>>count>>restore) {
  check(side<2&&right<2&&choice<6&&count<=1500,"Valid Fukua result parameters");
  begin_result(m,side,right!=0,choice);audio->side=side;
  for(unsigned t=0;t<count;++t) {
   if(int(t)==restore) {
    const auto save=m.capture_netplay_state();
    for(unsigned n=0;n<7;++n)m.practice_tick();
    m.load_netplay_state(save);
   }
   audio->steps=0;m.practice_tick();
   const auto& a=m.practice_presentation.actors[side].intro;
   check(bool(a),"Missing Fukua result playback");
   std::cout<<key<<' '<<t<<' '<<a->move<<' '<<int(a->record)-1<<' '<<a->ticks<<' '<<a->pose
            <<' '<<a->x<<' '<<a->y<<' '<<a->facing_right<<' '<<a->value(0x87)<<' '<<audio->steps<<'\n';
  }
 }
}
void tick(Menu& m,Menu::PracticeFighter& f,bool facing,unsigned dir=8,unsigned buttons=0){
 constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
 f.practice_left=dir>=3&&dir<=5;f.practice_right=dir==0||dir==1||dir==7;f.practice_down=dir>=1&&dir<=3;f.practice_up=dir>=5&&dir<=7;
 auto edges=buttons&~f.held_attack_buttons;f.pressed_punches=edges&7;f.pressed_kicks=edges>>3;f.held_attack_buttons=buttons;
 m.tick_fukua(f,facing?1500:100,0,1700,facing);}
void takeoff_inputs(Menu& m){
 constexpr unsigned attacks[]{107,109,111,108,110,113};
 constexpr unsigned poses[]{327,340,365,335,350,355};
 for(bool facing:{true,false})for(unsigned button=0;button<6;++button){
  Menu::PracticeFighter f;f.practice_x=800;auto& a=f.fukua.emplace();a.facing_right=facing;
  for(unsigned frame=0;frame<8;++frame)tick(m,f,facing,frame>=4?6u:8u);
  auto restored=f;
  tick(m,f,facing,8,1u<<button);tick(m,restored,facing,8,1u<<button);
  check(a.move==attacks[button]&&int(a.record)-1==1&&a.ticks==1&&a.pose==poses[button],
        "Fukua accepts the aerial normal on the original takeoff tick: button="+std::to_string(button));
  check(f.jump_height==32.f&&f.jump_velocity==30.5f,"Fukua consumes the original takeoff impulse once");
  for(unsigned frame=0;frame<32;++frame){
   const auto& b=*restored.fukua;
   check(b.move==a.move&&b.record==a.record&&b.ticks==a.ticks&&b.pose==a.pose&&
         restored.practice_x==f.practice_x&&restored.jump_height==f.jump_height&&
         restored.jump_velocity==f.jump_velocity&&restored.tension==f.tension&&
         b.state.team_variables[0x42]==a.state.team_variables[0x42]&&b.value(0x34)==a.value(0x34),
         "Fukua restores the accepted takeoff command, motion and meter");
   tick(m,f,facing);tick(m,restored,facing);
  }
 }
}
void commands(Menu& m,bool facing){
 struct Command{bool air,back;unsigned buttons,first,last,cost;};
 for(const auto c:{Command{false,false,1,158,161,0},{false,false,2,158,161,0},{false,false,4,158,161,0},
  {true,false,1,162,165,0},{true,false,2,162,165,0},{true,false,4,162,165,0},
  {false,false,8,148,150,0},{false,false,16,148,150,0},{false,false,32,148,150,0},
  {false,true,8,144,147,0},{false,true,16,144,147,0},{false,true,32,144,147,0},
  {false,false,9,152,152,0},{false,true,9,154,155,0},
  {false,false,3,172,172,1},{true,false,3,173,176,1},
  {false,true,24,177,179,1},{false,false,24,181,182,1},{true,false,24,187,188,1},{false,true,3,191,192,3}}){
  for(bool enough:{true,false}){
   if(!c.cost&&!enough)continue;
   m.practice_starts={800.f,facing?1400.f:200.f};
   m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
   auto& f=m.practice_players[0];auto& a=*f.fukua;a.facing_right=facing;
   f.tension=enough?std::max(1u,c.cost):0;
   if(c.air){a.start(78);f.jump_height=800;a.state.variables[0x3b]=2.0f;}
   const auto input=[&](unsigned dir,unsigned buttons){constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
    unsigned mask=buttons<<4;if(dir>=3&&dir<=5)mask|=1;if(dir==0||dir==1||dir==7)mask|=2;
    if(dir>=1&&dir<=3)mask|=4;if(dir>=5&&dir<=7)mask|=8;m.practice_keys_held[0]=mask;m.practice_tick();};
   for(unsigned n=0;n<6;++n)input(8,0);
   input(2,0);input(c.back?3:1,0);input(c.back?4:0,c.buttons);
   const bool entered=a.move>=c.first&&a.move<=c.last;
   check(entered==enough,"Original command/meter entry: expected="+std::to_string(c.first)+" got="+std::to_string(a.move));
   if(enough){bool freeze=false;for(unsigned n=0;n<900&&a.attacking();++n){input(8,0);freeze|=m.practice_super_frozen();}
    check(!a.attacking(),"Command recovers: "+std::to_string(c.first)+" got="+std::to_string(a.move));
    if(c.cost)check(freeze && f.tension==0,"Super freezes and spends its native meter once");}
  }
 }
 m.practice_keys_held={};m.practice_keys_previous={};
}
void held_shadow(Menu& m,bool facing){
 for(unsigned button:{8u,16u,32u}){
  m.practice_starts={800.f,facing?920.f:680.f};
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& f=m.practice_players[0];f.fukua->facing_right=facing;
  const auto input=[&](unsigned direction,unsigned press){constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)direction=mirror[direction];
   unsigned mask=press<<4;if(direction>=3&&direction<=5)mask|=1;if(direction==0||direction==1||direction==7)mask|=2;
   if(direction>=1&&direction<=3)mask|=4;m.practice_keys_held[0]=mask;m.practice_tick();};
  for(unsigned n=0;n<6;++n)input(8,0);input(2,0);input(3,0);input(4,button);
  for(unsigned n=0;n<60;++n)input(8,button);
  check(m.hud_stats[0].damage==0,"Holding kick delays shadow impact");
  unsigned damage=0;for(unsigned n=0;n<450;++n){input(8,0);damage=std::max(damage,m.hud_stats[0].damage);}
  check(damage>0,"Released shadow strikes or captures the opponent");
  check(m.practice_players[1].throw_phase!=Menu::PracticeFighter::ThrowPhase::grabbed,"Shadow releases its victim");
 }
 m.practice_keys_held={};m.practice_keys_previous={};
}
void combat(Menu& m,bool facing){
 for(unsigned move:{91u,93u,95u,96u,97u,98u,99u,101u,103u,104u,105u,106u,107u,108u,109u,110u,111u,113u,144u,145u,146u,148u,149u,150u,158u,159u,160u,162u,163u,164u,172u,176u,177u,181u,187u}){
  m.practice_starts={facing?700.f:1000.f,facing?820.f:880.f};
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.fukua;
  a.facing_right=facing;a.start(move);++f.attack_instance;
  bool air=(move>=107&&move<=119)||(move>=162&&move<=165)||move==176||move==187;
  if(air){f.jump_height=300;a.state.variables[0x3b]=2.0f;m.practice_players[1].jump_height=300;}
  unsigned damage=0;bool freeze=false;std::set<unsigned> children;
  for(unsigned t=0;t<450;++t){m.practice_tick();damage=std::max(damage,m.hud_stats[0].damage);freeze|=m.practice_super_frozen();
   for(auto& e:m.practice_effects)if(e.root==&m.fukua_assets)
    children.insert(unsigned(e.table-m.fukua_assets.children.data()));
  }
  check(damage>0,"Combat damages Parasoul: "+std::to_string(move));
  check(!a.attacking(),"Combat move recovers: "+std::to_string(move));
  check(m.practice_players[1].throw_phase!=Menu::PracticeFighter::ThrowPhase::grabbed,"Special releases opponent: "+std::to_string(move));
  if(move>=168)check(freeze && f.tension==4,"Blockbuster has freeze and one meter debit");

 }
}
void grabs(Menu& m){
 for(unsigned move:{120u,121u,133u,152u,155u,192u}){
  m.practice_starts={700.f,800.f};
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.fukua;
  a.start(move);++f.attack_instance;
  if(move==133){f.jump_height=300;m.practice_players[1].jump_height=300;a.state.variables[0x3b]=2.0f;}
  bool caught=false;unsigned damage=0;
  for(unsigned n=0;n<1000;++n){m.practice_tick();caught|=a.captured_target;damage=std::max(damage,m.hud_stats[0].damage);}
  std::cout<<"GRAB "<<move<<" caught "<<caught<<" damage "<<damage<<" end "<<a.move<<" captured "<<a.captured_target<<'\n';
  check(caught && damage>0 && !a.captured_target && !a.attacking(),"Throw captures, damages, releases and recovers: "+std::to_string(move));
 }
}
void throw_replay(Menu& m,bool right) {
    m.practice_starts={right?700.f:1000.f,right?820.f:880.f};
    m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
    auto& f=m.practice_players[0];auto& d=m.practice_players[1];
    f.tension=5;d.tension=0;f.fukua->facing_right=right;
    for(int i=0;i<6;++i)m.practice_tick();
    for(unsigned key:{right?2u:1u,4u,right?1u:2u,8u|(9u<<4)}) {
        m.practice_keys_held[0]=key;m.practice_tick();
    }
    m.practice_keys_held={};
    check(f.fukua->move==168,"Five-bar command");
    for(int n=1;n<=84;++n)m.practice_tick();
    check(f.fukua->captured_target && f.jump_height==-38,"Attached lift");
    const auto held=m.capture_netplay_state();
    for(int n=85;n<=111;++n)m.practice_tick();
    const auto armed=m.capture_netplay_state();
    const auto advance=[&](int from) {
        std::ostringstream result;result<<std::hexfloat;
        for(int n=from+1;n<=380;++n) {
            m.practice_tick();
            auto& owner=m.practice_players[0];auto& other=m.practice_players[1];
            result<<owner.practice_x<<' '<<owner.jump_height<<' '<<owner.fukua->move<<' '<<owner.fukua->record
                  <<' '<<owner.fukua->captured_target<<' '<<other.practice_x<<' '<<other.jump_height<<' '
                  <<other.jump_velocity<<' '<<other.exact_meter()<<' '<<m.hud_stats[0].hits<<' '
                  <<m.hud_stats[0].damage<<' '<<m.hud_stats[1].life<<'\n';
            for(const auto& e:m.practice_effects)if(e.root==&m.fukua_assets)
                result<<e.entity_id<<' '<<e.move<<' '<<e.record<<' '<<e.ticks<<' '<<e.x<<' '<<e.y<<'\n';
        }
        return result.str();
    };
    const auto landed=advance(111);
    check(m.hud_stats[0].damage==3000,"One landing hit");
    m.load_netplay_state(held);
    for(int n=85;n<=111;++n)m.practice_tick();
    check(advance(111)==landed,"Rollback through throw release and landing");
    // Force a hit at the host boundary, independent of the move's invulnerability.
    for(bool late:{false,true}) {
        m.load_netplay_state(late?armed:held);
        m.practice_players[0].take_hit({0,10,0,3},right,-1);
        advance(late?111:84);
        const auto& owner=m.practice_players[0];const auto& other=m.practice_players[1];
        check(!owner.jump_height && owner.fukua->value(0xa2)==1 && other.hurt_group<0 &&
              !owner.fukua->captured_target && other.throw_phase==Menu::PracticeFighter::ThrowPhase::none &&
              m.hud_stats[0].damage==(late?3000u:0u),"Capture interruption or independent landing hit");
    }
}
void snapshot(Menu& m){
 m.begin_netplay_match(1234);m.practice_presentation={};auto& a=*m.practice_players[0].fukua;a.start(172);
 for(unsigned t=0;t<55;++t)m.advance_netplay_frame({},false);
 const auto saved=m.capture_netplay_state();
 const auto observe=[&](){std::ostringstream o;auto s=m.capture_netplay_state();
  o<<s.next_entity<<','<<s.simulation.stage_tick<<','<<s.simulation.combat.tick<<','<<s.simulation.stats[0].damage<<','<<s.simulation.stats[1].life;
  auto& f=s.simulation.fighters[0];o<<','<<f.fukua->move<<','<<f.fukua->record<<','<<f.fukua->ticks;
  for(auto& e:s.simulation.effects)o<<','<<e.entity_id<<','<<e.move<<','<<e.record<<','<<e.ticks<<','<<e.x<<','<<e.y;
  return o.str();};
 for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},false);const auto expected=observe();
 m.load_netplay_state(saved);for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},true);
 check(observe()==expected,"Fukua rollback restores independent super, effects, entity IDs and damage state");
 m.network_mode=false;
}
void teams(Menu& m){
 m.fighters[0]={character("filia"),character("fukua")};m.locked_colors[0]={0,0};m.reset_practice();m.practice_presentation={};
 m.begin_practice_tag(0,1,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==1 && !m.practice_teams[0].tag && m.practice_players[0].fukua,"Tag activates Fukua playback");
 m.begin_practice_tag(0,0,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==0 && !m.practice_teams[0].tag && !m.practice_players[0].scripted(),"Fukua tags back to Filia");
 m.reset_practice();m.practice_presentation={};m.practice_key('A',true);m.practice_key('X',true);m.practice_tick();m.practice_key('A',false);m.practice_key('X',false);
 auto& team=m.practice_teams[0];check(team.assist && team.assist->fighter.fukua,"Fukua assist uses own playback");bool acted=false;
 for(unsigned t=0;t<450 && team.assist;++t){m.practice_tick();acted|=team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting;}
 check(acted && !team.assist,"Fukua assist acts and exits");
 m.fighters[0]={character("fukua")};m.locked_colors[0]={0};m.reset_practice();
}
void chain_at(Menu& m,bool facing,int distance){
 m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
 const float start=facing?700.f:1000.f;
 m.practice_starts={start,start+(facing?float(distance):-float(distance))};
 m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.fukua;
 a.facing_right=facing;
 const float origin=f.practice_x,sign=facing?1.0f:-1.0f;
 auto& target=m.practice_players[1];
 bool medium=false,launcher=false;
 unsigned stage=0,max_hits=0;float launch=0;bool air_attack=false;
 for(unsigned t=0;t<500;++t){unsigned mask=0;
  if(!stage){mask=16;stage=1;}
  else if(!f.hit_stop && a.value(1)>0){
   if(stage==1){mask=32;stage=2;}
   else if(stage==2){mask=64;stage=3;}
   else if(stage==3){mask=8|(facing?2u:1u);}
   else if(stage==4){mask=32;stage=5;}
  }
  if(stage==3 && f.jump_height>60){mask=16;stage=4;}
  m.practice_keys_held[0]=mask;m.practice_tick();
  if(!medium && a.move==95 && a.value(1)>0){
   // The second grounded hit uses -15. Slot 7 gates the -20 block impulse.
   check(target.recoil_x==sign*15 && target.hurt_hold==24,
         "Unblocked s.MP retains its own recoil and stun during a chain");
   medium=true;
  }
  if(!launcher && a.move==97 && a.hit){
   check(f.practice_x==origin+sign*57 && target.practice_x==origin+sign*(distance+108),
         "The launcher advances 57 after the two impulses move Parasoul 108");
   check(m.hud_stats[0].hits==(distance<=201?3u:2u),
         "Launcher contact is inclusive on the first active tick");
   launcher=true;
  }
  max_hits=std::max(max_hits,m.hud_stats[0].hits);launch=std::max(launch,m.practice_players[1].jump_height);
  air_attack|=a.move>=107&&a.move<=119;
 }
 std::cout<<"CHAIN distance "<<distance<<" stage "<<stage<<" hits "<<max_hits<<" launch "<<launch<<" air "<<air_attack<<'\n';
 check(medium&&launcher,"Chain must reach both medium and active launcher");
 if(distance>201)check(stage==3&&max_hits==2&&launch==0&&!air_attack,"Launcher misses by one unit after two hits");
 else check(stage==5&&max_hits==10&&launch>100&&air_attack,"Ground chain launches and follows with both air normals");
}
void chain(Menu& m,bool facing){
 // Test the touching edge and the adjacent miss as well as the original spacings.
 chain_at(m,facing,202);
 chain_at(m,facing,201);
 chain_at(m,facing,180);
 chain_at(m,facing,120);
}
void movement(Menu& m,bool facing){
 Menu::PracticeFighter f;f.practice_x=800;auto& a=f.fukua.emplace();a.facing_right=facing;
 for(unsigned n=0;n<10;++n)tick(m,f,facing,0);
 check(facing?f.practice_x>800:f.practice_x<800,"Walk respects facing");
 tick(m,f,facing,6);for(unsigned n=0;n<20;++n)tick(m,f,facing);
 check(f.jump_height>0,"Jump rises");const auto before=f.jump_height;
 tick(m,f,facing,6);for(unsigned n=0;n<8;++n)tick(m,f,facing);
 check(f.jump_height>before,"Double jump rises again");
 for(unsigned n=0;n<250;++n)tick(m,f,facing);
 check(f.jump_height==0 && (a.move==21||a.move==22),"Jump/double jump lands and recovers to idle");
}
#ifdef _WIN32
void preview(Menu& m,const std::filesystem::path& output){
 skullgirls::SpriteArchive ui_win(m.game_data/"ui-win.gfs"),ui(m.game_data/"ui.gfs");
 m.combat_scene=skullgirls::read_combat_scene(ui_win.read("ui/Win/InGame.gbs"));
 for(unsigned i=0;i<2;++i)m.hud_atlas[i].load(ui_win.read("ui/Win/Textures/TA_1001_"+std::to_string(i+1)+".dds"));
 for(auto name:{"fukua","parasoul"}){auto portrait=std::make_unique<Texture>();portrait->load(ui.read("ui/true_color_hud/super_"+std::string(name)+"01.dds"));m.super_portraits[character(name)]=std::move(portrait);}
 m.prepare_hud_portraits();m.prepare_combat_art();
 m.practice_background=std::make_unique<Texture>();m.practice_background->load(skullgirls::read_sprite_asset(m.game_data/"stages-textures2d.gfs","stages/textures/2D/stage_class_notes-alt.dds"),Texture::Encoding::stage_rgb);
 std::filesystem::create_directories(output);CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
 for(auto move:{91u,105u,109u,144u,172u}){m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];f.fukua->start(move);++f.attack_instance;
  if(move==109){f.jump_height=400;f.fukua->state.variables[0x3b]=2.0f;}
  for(unsigned t=0;t<(move==172?45u:12u);++t)m.practice_tick();
  Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color(255,0,0,0));m.paint_practice(dc);}
  check(canvas.Save((output/(std::to_string(move)+".png")).c_str(),&png)==Gdiplus::Ok,"Render Fukua preview");
 }
 for(unsigned choice:{0u,1u}) {
  begin_result(m,0,true,choice);
  for(unsigned t=0;t<=180;++t) {
   m.practice_tick();
   if(t!=15 && t!=50 && t!=180)continue;
   Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);
   {Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color(255,0,0,0));m.paint_practice(dc);}
   const auto name="result-"+std::to_string(choice)+"-"+std::to_string(t)+".png";
   check(canvas.Save((output/name).c_str(),&png)==Gdiplus::Ok,"Render Fukua result");
  }
 }
}
#endif
void basic(Menu& m,bool facing){
 for(unsigned stance=0;stance<3;++stance)for(unsigned button:{1u,2u,4u,8u,16u,32u}){
 Menu::PracticeFighter f;f.practice_x=800;f.fukua.emplace().facing_right=facing;
 if(stance==2){f.fukua->start(78);f.fukua->state.variables[0x3b]=2.0f;f.jump_height=800;}
 tick(m,f,facing,stance==1?2:8,button);check(f.fukua->attacking(),"Fukua normal starts: "+std::to_string(button)+" got "+std::to_string(f.fukua->move));
 for(unsigned t=0;t<400&&f.fukua->attacking();++t)tick(m,f,facing);
 check(!f.fukua->attacking(),"Normal recovers");}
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
if(takeoff_only){m->load_fukua();takeoff_inputs(*m);std::cout<<"Twelve Fukua takeoff and restoration checks passed\n";}
else{setup(*m);if(argc==3&&std::filesystem::path(argv[2])=="--trace-results")trace_results(*m);else if(argc>2){
#ifdef _WIN32
 if(std::filesystem::path(argv[2])==L"--commands"){commands(*m,true);commands(*m,false);}else if(std::filesystem::path(argv[2])==L"--preview")preview(*m,argc>3?std::filesystem::path(argv[3]):std::filesystem::path("build/fukua-check/preview"));else throw std::invalid_argument("Unknown preview option");
#endif
#ifndef _WIN32
 throw std::invalid_argument("Preview output requires Windows");
#endif
}else{basic(*m,true);basic(*m,false);commands(*m,true);commands(*m,false);movement(*m,true);movement(*m,false);held_shadow(*m,true);held_shadow(*m,false);combat(*m,true);combat(*m,false);grabs(*m);throw_replay(*m,true);throw_replay(*m,false);snapshot(*m);teams(*m);chain(*m,true);chain(*m,false);takeoff_inputs(*m);std::cout<<"Fukua movement, normals, specials, super meter/presentation, combat, throws, shadow and projectile, rollback and combo tests passed\n";}}}
catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}Gdiplus::GdiplusShutdown(token);return result;}
