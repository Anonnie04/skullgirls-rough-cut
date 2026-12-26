// Legal-input observer for the Sekhmet and regular-tag continuity panel.
#define SKULLGIRLS_NO_MAIN
#include "../src/main_menu.cpp"
#include <iostream>
#include <sstream>
#include <iomanip>
namespace {
#include "combat_fixture.inc"
void require(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
std::vector<unsigned> masks(unsigned kind){
 std::vector<unsigned> keys(4,0);const unsigned p=16u<<kind;
 for(unsigned key:{4u,5u,1u|p})keys.push_back(key);
 keys.insert(keys.end(),80,0);for(unsigned key:{4u,6u,2u|16u})keys.push_back(key);
 keys.insert(keys.end(),100,0);keys.push_back(32|256);keys.insert(keys.end(),249,0);
 keys.push_back(32|256);keys.insert(keys.end(),350,0);keys.push_back(16);keys.insert(keys.end(),100,0);return keys;
}
int run(Menu& m,unsigned limit){
 load_combat_data(m,"filia");load_combat_data(m,"eliza");m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;m.local_versus=true;m.training_options.clear();
 unsigned completed=0;
 for(unsigned player:{1u,2u})for(bool right:{false,true})for(unsigned kind=0;kind<3;++kind)for(std::string opponent:{"eliza","filia"}){
  if(limit&&completed>=limit)return 0;const unsigned side=player-1;
  m.fighters[side]={character("eliza"),character("filia")};m.fighters[1-side]={character(opponent)};
  m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};m.practice_starts[side]=right?1200.f:2550.f;m.practice_starts[1-side]=m.practice_starts[side]+(right?1300.f:-1300.f);
  m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};m.reset_practice();m.practice_presentation={};
  for(auto& stats:m.hud_stats)stats.reset_life(15500);for(auto& point:m.practice_players)point.set_meter(500);
  m.practice_teams[side].health[0].reset_life(15500);
  auto keys=masks(kind);std::ostringstream out;out<<std::setprecision(std::numeric_limits<float>::max_digits10);
  bool summoned=false,returned=false,post_normal=false;std::set<std::uint64_t> anchors;
  const auto step=[&](unsigned t){unsigned key=keys[t];if(!right)key=(key&~3u)|((key&1u)<<1)|((key&2u)>>1);m.practice_keys_held={};m.practice_keys_held[side]=key;m.practice_tick();
   const auto& team=m.practice_teams[side];const auto& point=m.practice_players[side];const auto* actor=point.eliza?&*point.eliza:nullptr;
   unsigned anchor=0,horace=0;for(const auto& effect:m.practice_effects)if(effect.alive&&effect.root==&m.eliza_assets){
    if(effect.table==&m.eliza_assets.children[42]){++anchor;anchors.insert(effect.entity_id);}if(effect.table==&m.eliza_assets.children[34])++horace;
   }
   if(t>=791&&actor&&actor->move==119)post_normal=true;
   if(actor&&actor->move>=215&&actor->move<=226)summoned=true;if(t<190&&summoned&&actor&&actor->move==21)returned=true;
   const float life=team.active_slot==0?m.hud_stats[side].exact_life():team.health[0].exact_life();
   out<<t<<' '<<team.active_slot<<' '<<bool(team.tag)<<' '<<bool(team.departing)<<' '<<team.assist_cooldown<<' '<<point.tag_entry_ticks<<' '<<life<<' '<<point.exact_meter()<<' '<<(actor?int(actor->move):-1)<<' '<<(actor?int(actor->record)-1:-1)<<' '<<(actor?actor->ticks:0)<<' '<<point.practice_x<<' '<<point.jump_height<<' '<<anchor<<' '<<horace<<' '<<m.hud_stats[side].hits<<' '<<m.hud_stats[1-side].life<<'\n';
  };
  for(unsigned t=0;t<190;++t)step(t);require(summoned&&returned,"legal summon and return must succeed");
  const float earned=m.hud_stats[side].exact_life();require(earned<15500,"Sekhmet must spend owner health");
  auto save=m.capture_netplay_state();out.str("");out.clear();for(unsigned t=190;t<keys.size();++t)step(t);const std::string forward=out.str();
  const auto& team=m.practice_teams[side];const auto& point=m.practice_players[side];
  const bool final_ok=team.active_slot==0&&!team.tag&&!team.departing&&point.eliza&&point.eliza->move==21&&!point.tag_entry_ticks;
  const float final=m.hud_stats[side].exact_life();const unsigned final_anchor=unsigned(anchors.size());
  m.load_netplay_state(save);out.str("");out.clear();for(unsigned t=190;t<keys.size();++t)step(t);require(forward==out.str(),"normal and restored full host tag timelines differ");
  require(final_ok&&post_normal,"full host legal tag roundtrip must accept a fresh normal and recover in Eliza Stand");
  std::cout<<"ELIZA_TEAM "<<player<<' '<<right<<' '<<kind<<' '<<opponent<<' '<<earned<<' '<<final<<' '<<final_anchor<<' '<<keys.size()<<" 1 1\n";
  std::cout<<"TRACE_BEGIN "<<player<<' '<<right<<' '<<kind<<' '<<opponent<<'\n'<<forward<<"TRACE_END\n";
  ++completed;
 }
 return 0;
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2||argc>3)return 2;try{auto m=std::make_unique<Menu>();m->game_data=argv[1];return run(*m,argc==3?unsigned(std::stoul(argv[2])):0u);}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}}
