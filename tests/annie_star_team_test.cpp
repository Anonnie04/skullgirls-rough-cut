// Standalone legal-input observer; compile against a pinned source/lib copy.
#define SKULLGIRLS_NO_MAIN
#include "../src/main_menu.cpp"
#include <iostream>
#include <iomanip>
#include <sstream>
namespace {
#include "combat_fixture.inc"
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
   if(tick==500) {
    const auto power=m.practice_annie_star_power(side,0);
    const auto cpu=m.original_ai_frame(3);
    const auto& reserve=cpu.characters[side*3+1];
    if(!reserve)throw std::runtime_error("Original AI frame must retain the benched Annie");
    for(unsigned i=0;i<3;++i)
     if(reserve->state.variables[0x63+i]!=power[i])
      throw std::runtime_error("Original AI reserve predicates must receive the live Star Power fields");
    if((unsigned(reserve->state.variables[0x8f].value_or(0.f))&64u)!=unsigned(power[3]))
     throw std::runtime_error("Original AI reserve predicates must receive the Star Power owner flag");
    if(std::none_of(reserve->children.begin(),reserve->children.end(),[&](const auto& child) {
        return child.name==m.annie_assets.children[23].entity_name;
       }))throw std::runtime_error("Original AI reserve predicates must retain the living Star Power manager");
   }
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
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2||argc>3)return 2;try{auto m=std::make_unique<Menu>();m->game_data=argv[1];return run(*m,argc==3?unsigned(std::stoul(argv[2])):0u);}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}}
