#include "foit_effects.hpp"
#include "netplay_hash.hpp"
#include <iostream>
#include <stdexcept>

using namespace skullgirls;
namespace {
void check(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
FoitOperand number(float x){FoitOperand v{0,0};std::memcpy(&v.value,&x,4);return v;}
}
int main(int argc,char**) {
 try {
  if(argc>1) {
   unsigned kind,flags,character,word,tag,mask,dynamic,present,order;
   float side,voice;
   while(std::cin>>kind>>flags>>character>>side>>voice>>word>>tag>>mask>>dynamic>>present>>order) {
    FoitScriptState state;for(auto& v:state.variables)v=0.f;
    state.voice_choice=character?std::int32_t(voice):0;state.variables[0x19]=side;
    for(unsigned team=0;team<2;++team) {
     auto& members=state.team_categories[team].emplace();
     constexpr unsigned orders[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
     for(unsigned i=0;i<3;++i) {
      const auto slot=team*3+orders[order%6][i];
      if((present&(1u<<slot)) && ((mask|dynamic)&(1u<<slot)))members[i].push_back(tag);
     }
    }
    FoitExpression e{std::uint8_t(kind==2?0x2f:0x36),kind==0,{std::uint8_t(flags),0x27},
      kind==2?FoitOperand{0x24,tag}:FoitOperand{0,word},kind==0?FoitOperand{0,word}:FoitOperand{1,0x92}};
    if(flags==0x11)state.bind_opponent(state);
    if(kind==0)std::cout<<test_foit_expressions({e},state)<<'\n';
    else {apply_foit_assignment(e,state);std::cout<<int(state.variables[0x92].value_or(-1))<<'\n';}
   }
   return 0;
  }
  FoitScriptState state;state.variables[0x19]=1.f;state.variables[0x27]=0.f;state.voice_choice=-1;
  check(foit_voice_matches(state,number(-1.9f),state)==true,"Voice choice uses integer truncation");
  check(foit_voice_matches(state,number(0.f),state)==false,"Voice variant exclusion");
  check(!foit_team_category(state,{0x24,123},state),"Unbound roster is explicit");
  state.team_categories[0].emplace();state.team_categories[1].emplace();
  (*state.team_categories[0])[2]={123};
  check(foit_team_category(state,{0x24,123},state)==true,"Third reserve is queried");
  state.variables[0x19]=2.f;
  check(foit_team_category(state,{0x24,123},state)==false,"Other side is excluded");
  state.variables[0x19]=1.f;
  const std::vector<std::vector<std::uint32_t>> definitions{{7}};
  state.category_definitions=&definitions;state.enter_category_move(0);state.team_member=0;
  state.added_categories[0]={0xffffffffu};
  check(foit_team_category(state,{0x24,0xffffffffu},state)==true,"Live additions precede team query");
  auto saved=state;LogicalNetHash before;before.script(state);
  state.team_categories[0]->at(2).clear();state.voice_choice=0;
  LogicalNetHash after;after.script(state);check(before.value!=after.value,"Query context is hashed");
  check(foit_team_category(saved,{0x24,123},saved)==true,"Roster snapshot owns its vectors");
  FoitMoveTable root,child;FoitEffectPlayback effect;effect.root=&root;effect.initialize(child);
  FoitExpression e{0x36,true,{9,0x27},{0,0},number(-1.f)};
  check(test_foit_expressions({effect.bind(e,saved)},effect.state),"Child resolves original owner voice");
  effect.initialize(root);effect.state.voice_choice=-1;
  check(test_foit_expressions({effect.bind(e,state)},effect.state),"Root owner is itself");
  std::cout<<"Entity query and snapshot checks passed\n";
  return 0;
 } catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
