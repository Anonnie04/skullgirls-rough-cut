// Experimental observer for the separately sealed regular-tag prototype.
// Requires that prototype's carrier state; intentionally not a C64 CMake target.
// See docs/regular-tag-dispatch.md and docs/regular-tag-three.md.
#define SKULLGIRLS_NO_MAIN
#include "../src/main_menu.cpp"
#include <iostream>
#include <iomanip>
namespace {
#include "combat_fixture.inc"
int run(Menu& m,bool restore) {
 load_combat_data(m,"filia");load_combat_data(m,"parasoul");
 m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;m.local_versus=true;
 for(unsigned player:{1u,2u})for(bool right:{false,true})for(std::string first:{"parasoul","filia"}) {
  const unsigned side=player-1;const std::string second=first=="parasoul"?"filia":"parasoul";
  m.fighters[side]={character(first),character(second)};m.fighters[1-side]={character("filia")};
  m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};m.training_options.clear();
  m.practice_starts[side]=right?1200.f:2550.f;m.practice_starts[1-side]=m.practice_starts[side]+(right?1600.f:-1600.f);
  m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};m.practice_stage_tick=0;m.next_effect_id=1;
  m.reset_practice();m.practice_presentation={};m.practice_players[side].set_meter(300.f);
  for(unsigned tick=0;tick<500;++tick) {
   if(restore && (tick==31 || tick==55 || tick==251 || tick==280)) {
    auto saved=std::make_unique<Menu::NetplayState>(m.capture_netplay_state());
    const auto checksum=Menu::online_state_checksum(*saved);
    if(m.practice_teams[side].regular_departure && saved->simulation.teams[side].regular_departure &&
       &*m.practice_teams[side].regular_departure==&*saved->simulation.teams[side].regular_departure)
      throw std::runtime_error("Departure snapshot aliased live playback");
    for(unsigned prediction=0;prediction<3;++prediction){m.practice_keys_held={18,129};m.practice_tick();}
    m.load_netplay_state(*saved);
    if(Menu::online_state_checksum(m.capture_netplay_state())!=checksum)throw std::runtime_error("Tag snapshot checksum");
   }
   m.practice_keys_held={};m.practice_keys_held[side]=tick==30||tick==250?32|256:0;
   m.practice_keys_held[1-side]=tick==60||tick==280?8:0;m.practice_tick();
   const auto& t=m.practice_teams[side];const auto& f=m.practice_players[side];
   std::cout<<first<<".p"<<player<<(right?".r":".l")<<' '<<tick<<' '<<t.active_slot;
   for(unsigned slot=0;slot<2;++slot) {
    const auto* p=t.active_slot==slot?f.sequel_entry?&*f.sequel_entry:nullptr:
     t.regular_departure&&t.regular_departure->slot==slot?&t.regular_departure->playback:nullptr;
    if(p)std::cout<<' '<<p->move<<' '<<p->pose<<' '<<p->record-1<<' '<<p->ticks+1<<' '<<p->value(0x1b)<<' '<<p->value(0x42)<<' '<<p->x<<' '<<p->y<<' '<<p->value(0x9e)<<' '<<p->value(0x9f);
    else if(t.active_slot==slot)std::cout<<' '<<(f.scripted()?f.scripted()->move:20)<<' '<<f.sprite()<<" -1 -1 1 "<<f.exact_meter()<<' '<<f.practice_x<<' '<<f.jump_height<<" 0 0";
    else std::cout<<" -1 1 -1 -1 0 0 0 0 0 0";
   }
   const auto view=m.practice_viewport(false);std::cout<<' '<<view.left<<' '<<view.right<<'\n';
  }
  std::cout<<"CHECKSUM "<<first<<".p"<<player<<(right?".r":".l")<<' '<<Menu::online_state_checksum(m.capture_netplay_state())<<'\n';
 }
 return 0;
}
}
namespace {
std::vector<unsigned> keys(){
 std::vector<unsigned> v(4,0);v.insert(v.end(),{4,0,4|384});v.insert(v.end(),300,0);
 v.push_back(32|256);v.insert(v.end(),249,0);v.push_back(32|256);v.insert(v.end(),350,0);return v;
}
int run(Menu& m,unsigned limit){
 load_combat_data(m,"filia");load_combat_data(m,"annie");
 m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;m.local_versus=true;m.training_options.clear();
 unsigned completed=0,failures=0;
 for(unsigned player:{1u,2u})for(bool right:{false,true})for(std::string opponent:{"annie","filia"}){
  if(limit&&completed>=limit)return failures?1:0;const unsigned side=player-1;
  m.fighters[side]={character("annie"),character("filia")};m.fighters[1-side]={character(opponent)};
  m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};
  m.practice_starts[side]=right?1200.f:2550.f;m.practice_starts[1-side]=m.practice_starts[side]+(right?1300.f:-1300.f);
  m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};m.practice_stage_tick=0;m.next_effect_id=1;
  m.reset_practice();m.practice_presentation={};for(auto& p:m.practice_players)p.set_meter(500.f);
  const auto input=keys();std::ostringstream trace;trace<<std::setprecision(std::numeric_limits<float>::max_digits10);
  std::set<std::uint64_t> born;bool entered=false;
  const auto gauge=[&](){const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
   if(t.active_slot==0&&p.annie)return p.annie->value(0x63);
   return t.effect_owners[0]?t.effect_owners[0]->variables[0x63].value_or(0.f):0.f;};
  const auto managers=[&](){unsigned count=0;for(const auto& e:m.practice_effects)
   if(e.alive&&e.side==side&&e.palette_slot==0&&e.root==&m.annie_assets&&e.table==&m.annie_assets.children[23]){++count;born.insert(e.entity_id);}return count;};
  const auto step=[&](unsigned tick){unsigned key=input[tick];if(!right)key=(key&~3u)|((key&1u)<<1)|((key&2u)>>1);
   m.practice_keys_held={};m.practice_keys_held[side]=key;m.practice_tick();
   const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
   if(p.annie&&p.annie->move==237)entered=true;
   trace<<tick<<' '<<t.active_slot<<' '<<bool(t.tag)<<' '<<bool(t.departing)<<' '<<t.assist_cooldown<<' '
        <<p.tag_entry_ticks<<' '<<(p.annie?int(p.annie->move):-1)<<' '<<gauge()<<' '<<managers()<<' '<<p.exact_meter()<<' '
        <<p.practice_x<<' '<<p.jump_height<<'\n';
  };
  for(unsigned tick=0;tick<307;++tick)step(tick);
  const auto loaded=gauge();const auto loaded_managers=managers();const bool acquired=entered&&loaded>0&&loaded_managers==1&&m.practice_players[side].annie&&m.practice_players[side].annie->move==21;
  const auto save=m.capture_netplay_state();trace.str("");trace.clear();
  for(unsigned tick=307;tick<input.size();++tick)step(tick);const auto forward=trace.str();
  const float returned=gauge();const auto final_managers=managers();const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
  const bool complete=t.active_slot==0&&!t.tag&&!t.departing&&!p.tag_entry_ticks&&p.annie&&p.annie->move==21;
  const bool confirmed=acquired&&complete&&returned>0&&final_managers==1&&born.size()==1;
  const auto checksum=Menu::online_state_checksum(m.capture_netplay_state());
  m.load_netplay_state(save);trace.str("");trace.clear();for(unsigned tick=307;tick<input.size();++tick)step(tick);
  const bool restored=trace.str()==forward&&Menu::online_state_checksum(m.capture_netplay_state())==checksum;
  failures+=!confirmed||!restored;
  std::cout<<"ANNIE_STAR_TEAM "<<player<<' '<<right<<' '<<opponent<<' '<<loaded<<' '<<returned<<' '<<loaded_managers<<' '<<final_managers<<' '<<input.size()<<' '<<confirmed<<' '<<restored<<' '<<complete<<'\n';
  std::cout<<"TRACE_BEGIN "<<player<<' '<<right<<' '<<opponent<<'\n'<<forward<<"TRACE_END\n";
  ++completed;
 }
 return failures?1:0;
}

}
int wmain(int argc,wchar_t** argv){if(argc<2 || argc>3)return 2;try{auto m=std::make_unique<Menu>();m->game_data=argv[1];std::cout<<std::setprecision(9);if(argc>2 && std::wstring(argv[2])==L"annie")return run(*m,0u);return run(*m,argc>2);}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}}
