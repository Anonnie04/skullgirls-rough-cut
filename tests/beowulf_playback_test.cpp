#include "beowulf.hpp"
#include <iostream>
#include <stdexcept>

using namespace skullgirls;
namespace {
void check(bool ok,const char* message){if(!ok)throw std::runtime_error(message);}
FoitExpression set(unsigned slot,float value){std::uint32_t bits;std::memcpy(&bits,&value,4);return {1,false,{0,bits},{0,0},{1,slot}};}
FoitExpression add(unsigned slot,float value){auto e=set(slot,value);e.opcode=2;e.right=e.left;e.left={1,slot};return e;}
FoitMoveTable table(){
 FoitMoveTable t;t.animations.resize(343);t.scripts.resize(343);t.transitions.resize(343);
 t.successors.resize(343);t.categories.resize(343);t.tick_overrides.resize(343);return t;
}
FoitCondition gate(unsigned slot){
 FoitCondition c{};c.window=1;c.flags=4;FoitInputStep step{};
 step.directions={9,10,10};step.buttons.fill(10);
 auto expression=set(slot,1);expression.opcode=0x12;expression.comparison=true;
 expression.destination=expression.left;expression.left={1,slot};
 step.tests.push_back(expression);c.steps.push_back(step);return c;
}
void generic_links(){
 for(auto pair:{std::pair{112u,114u},{184u,185u},{300u,301u},{317u,319u},{326u,330u}}){
  auto t=table();FoitAnimationFrame first{};first.ticks=1;first.script={set(0x3a,1),set(0xac,1)};
  FoitAnimationFrame missed{};missed.ticks=7;missed.script={set(0xac,0)};
  FoitAnimationFrame target{};target.ticks=7;target.script={set(0xa8,7)};
  t.animations[pair.first]={first,missed};t.animations[pair.second]={target};
  t.transitions[pair.first].push_back({std::uint16_t(pair.second),gate(0xac)});
  BeowulfPlayback a;a.bind_defaults(t);a.start(pair.first);a.state.variables[0x80]=2.0f;
  a.sample(8,0,0,true,0);a.animate(t);
  check(a.move==pair.second&&a.value(0xa8)==7,"Immediate links use data, not move-number exceptions");
  check(a.ticks==7&&a.value(0x80)==1,"Link consumption precedes the next record clock; only final pass advances timers");
 }
}
void record_clock(){
 auto t=table();FoitAnimationFrame first{};first.ticks=3;first.script={set(0x3a,1),add(0xa9,1)};
 FoitAnimationFrame last{};last.ticks=5;t.animations[184]={first,last};
 BeowulfPlayback a;a.bind_defaults(t);a.start(184);a.state.variables[0x80]=2.0f;a.animate(t);
 check(a.value(0xa9)==3&&a.record==2&&a.ticks==5&&a.value(0x80)==1,"Immediate records retain authored duration and repeat their live script");
 first.ticks=1;t.animations[184]={first};t.successors[184]=184;
 BeowulfPlayback loop;loop.bind_defaults(t);loop.start(184);loop.state.variables[0x80]=2.0f;loop.animate(t);
 check(loop.value(0xa9)==501&&loop.value(0x80)==2,"Native loop permits one pass plus 500 repeats without advancing timers");
 auto self=table();first.script={set(0x3a,1),add(0xa9,1)};self.animations[184]={first,last};
 self.transitions[184].push_back({184,gate(0xa9)});
 BeowulfPlayback same;same.bind_defaults(self);same.start(184);same.sample(8,0,0,true,0);same.animate(self);
 check(same.value(0xa9)==2&&same.record==2,"A matching conditional self-link restarts its move");
}
void capture_records(){
 BeowulfPlayback a;a.captured_target=true;a.state.variables[0x74]=999.0f;
 FoitAnimationFrame frame{};frame.ticks=1;frame.script={set(0x73,1)};a.load_frame(frame);
 check(a.throw_damage_requests.size()==1&&a.throw_damage_requests.back().capture_hits==1&&a.throw_damage_requests.back().capture_damage==0,"Throw-to-grab counts a zero-damage hit and cannot inherit stale damage");
 frame.script={set(0x74,250)};a.load_frame(frame);
 check(a.throw_damage_requests.back().capture_hits==0&&a.throw_damage_requests.back().capture_damage==250,"Capture damage does not require a hit-count increment");
 frame.script={set(0x73,2),set(0x74,-250)};a.load_frame(frame);
 check(a.throw_damage_requests.back().capture_hits==2&&a.throw_damage_requests.back().capture_damage==-250,"Capture count and signed damage remain separate");
 frame.script={set(0x73,1),set(0x74,250),set(0xac,1)};
 FoitFrameVariant variant{};variant.condition=gate(0xac);variant.script={set(0x74,600)};frame.variants={variant};
 a.sample(8,0,0,true,0);a.load_frame(frame);
 check(a.throw_damage_requests.back().capture_damage==600,"Capture settles after conditional record adjustments");
 frame.script.clear();frame.variants.clear();const auto count=a.throw_damage_requests.size();a.load_frame(frame);
 check(a.throw_damage_requests.size()==count&&a.value(0x73)==0&&a.value(0x74)==0,"An empty next record does not replay the previous callback");
}
void settlement_order(){
 auto t=table();FoitAnimationFrame first{};first.ticks=1;
 first.script={set(0x3a,1),set(0x73,1),set(0x74,250)};
 FoitAnimationFrame last{};last.ticks=5;t.animations[184]={first,last};t.animations[185]={last};
 auto alive=gate(0x40);alive.steps[0].tests[0].left={0x41,0x40};
 t.transitions[184].push_back({185,alive});
 BeowulfPlayback a;a.bind_defaults(t);a.start(184);a.captured_target=true;
 a.target_state.variables[0x40]=1.0f;a.sample(8,0,0,true,0);unsigned callbacks=0;
 a.animate(t,[&]{++callbacks;a.throw_damage_requests.clear();a.throw_damage=0;a.target_state.variables[0x40]=0.0f;});
 check(callbacks==1&&a.move==184&&a.record==2,"Capture settlement precedes conditional victim reads and record advance");
 auto loop=table();first.script={set(0x3a,1),add(0xa9,1)};loop.animations[184]={first};loop.successors[184]=184;loop.animations[185]={last};
 auto limit=gate(0xa9);limit.steps[0].tests[0].destination=set(0,501).left;
 loop.transitions[184].push_back({185,limit});
 BeowulfPlayback b;b.bind_defaults(loop);b.start(184);b.sample(8,0,0,true,0);b.animate(loop);
 check(b.cached_link==185,"Eligible link survives the immediate repeat limit");
 b.animate(loop);check(b.move==185,"Next update consumes the cached eligible link");
}
}
int main(){try{generic_links();record_clock();capture_records();settlement_order();std::cout<<"Beowulf native record, capture and link checks passed\n";return 0;}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
