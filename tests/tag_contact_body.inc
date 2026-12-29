#include "../src/sprite_asset.hpp"
#include "../src/foit_effects.hpp"
#include <iostream>
namespace {
bool probe_enabled=false;unsigned probe_tick=0,probe_side=0;std::string probe_id;
void tag_visual_observer(const skullgirls::FoitVisualState& v,const skullgirls::FoitMoveTable& root,
                        std::size_t side,std::size_t slot,std::uint64_t spawner) {
 if(!probe_enabled || side!=probe_side || slot>=3 || spawner)return;
 for(const auto& s:v.pending_sounds)std::cout<<"EVENT "<<probe_id<<' '<<probe_tick<<' '<<slot<<" sound "<<s.first<<'\n';
 for(const auto& r:v.pending)std::cout<<"EVENT "<<probe_id<<' '<<probe_tick<<' '<<slot<<' '<<(r.spawn?"spawn ":"effect ")<<(r.spawn?r.spawn->child:r.effect)<<'\n';
}
}
#define SKULLGIRLS_TAG_VISUAL_OBSERVER tag_visual_observer
#define wmain clock_wmain
#include "regular_tag_test.cpp"
#undef wmain
namespace {
#include "tag_contact_observation.inc"
int contacts(Menu& m,bool restore) {
 load_combat_data(m,"filia");load_combat_data(m,"parasoul");
 m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;m.local_versus=true;
 for(unsigned player:{1u,2u})for(bool right:{false,true})for(std::string first:{"parasoul","filia"})for(unsigned control=0;control<(first=="filia"?3u:2u);++control) {
  const bool hit=control!=1;
  const unsigned side=player-1;const std::string second=first=="parasoul"?"filia":"parasoul";
  const auto id=first+".p"+std::to_string(player)+(right?".r.":".l.")+(control==2?"return-hit":hit?"hit":"whiff");
  probe_id=id;probe_side=side;probe_enabled=false;
  m.fighters[side]={character(first),character(second)};m.fighters[1-side]={character("filia")};
  m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};m.training_options.clear();
  m.practice_starts[side]=right?1200.f:2550.f;
  m.practice_starts[1-side]=m.practice_starts[side]+(right?1.f:-1.f)*(hit?300.f:1600.f);
  m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};m.practice_stage_tick=0;m.next_effect_id=1;
  m.reset_practice();m.practice_presentation={};for(auto& p:m.practice_players)p.set_meter(300.f);
  Observation enemy;
  for(unsigned tick=0;tick<500;++tick) {
   if(restore && (tick==31 || tick==61 || tick==62 || tick==77 || tick==251 || tick==308)) {
    auto saved=std::make_unique<Menu::NetplayState>(m.capture_netplay_state());const auto checksum=Menu::online_state_checksum(*saved);
    if(m.practice_teams[side].regular_departures[0] && &*m.practice_teams[side].regular_departures[0]==&*saved->simulation.teams[side].regular_departures[0])
     throw std::runtime_error("Aliased departure");
    probe_enabled=false;
    for(unsigned prediction=0;prediction<3;++prediction){m.practice_keys_held={18,129};m.practice_tick();}
    m.load_netplay_state(*saved);if(Menu::online_state_checksum(m.capture_netplay_state())!=checksum)throw std::runtime_error("Contact restore checksum");
   }
   const float previous_enemy=m.practice_players[1-side].practice_x;const bool frozen_enemy=m.practice_players[1-side].hit_stop!=0;
   m.practice_keys_held={};m.practice_keys_held[side]=tick==30||tick==250?32|256:0;
   m.practice_keys_held[1-side]=!hit&&(tick==60||tick==280)?8:
    control==2&&tick>=150&&tick<290?(right?1:2):0;
   probe_tick=tick;probe_enabled=true;m.practice_tick();probe_enabled=false;
   const auto& t=m.practice_teams[side];auto& f=m.practice_players[side];auto& target=m.practice_players[1-side];
   enemy.sample(target,m.practice_move_table(target),previous_enemy,frozen_enemy);
   std::cout<<id<<' '<<tick<<' '<<t.active_slot;
   for(unsigned slot=0;slot<2;++slot) {
    const auto* p=t.active_slot==slot?f.sequel_entry?&*f.sequel_entry:nullptr:
     t.regular_departures[slot]?&t.regular_departures[slot]->playback:nullptr;
    const auto& state=p?p->state:m.native_fighter_state(f);
    const auto value=[&](unsigned v){return state.variables[v].value_or(0.f);};
    if(p)std::cout<<' '<<p->move<<' '<<p->pose<<' '<<p->record-1<<' '<<p->ticks+1<<' '<<value(0x1b)<<' '<<(t.active_slot==slot?f.exact_meter():value(0x42))<<' '<<p->x<<' '<<p->y<<' '<<value(0x9e)<<' '<<value(0x9f);
    else std::cout<<' '<<(f.scripted()?f.scripted()->move:20)<<' '<<f.sprite()<<" -1 -1 1 "<<f.exact_meter()<<' '<<f.practice_x<<' '<<f.jump_height<<" 0 0";
    std::cout<<' '<<(t.active_slot==slot?m.hud_stats[side].life:t.health[slot].life)<<' '<<(t.active_slot==slot?f.hit_stop:unsigned(value(0x34)))<<' '<<value(0x35)<<' '<<value(1)<<' '<<value(2)<<' '<<value(3);
   }
   if(hit && player==1 && !right && (tick>=49&&tick<=100 || tick>=269&&tick<=315)) {
    for(const auto& e:m.practice_effects)if(e.root==&m.parasoul_assets && e.table==&m.parasoul_assets.children[1])
     std::cerr<<id<<' '<<tick<<" CHILD "<<e.alive<<' '<<e.move<<' '<<e.record<<' '<<e.pose<<' '<<e.x<<' '<<e.y<<' '<<bool(e.hit)<<' '<<e.hit_resolved<<' '<<e.facing_right<<'\n';
   }
   const auto& state=target.reaction_playback?target.reaction_playback->state:m.native_fighter_state(target);const float world_vx=target.hurt_group>=0||target.blockstun?target.recoil_x:enemy.vx;
   const float vx=world_vx*(!target.mirror(m.practice_facing_right(1-side))?1.f:-1.f);
   std::cout<<' '<<enemy.cursor.move<<' '<<target.sprite()<<' '<<enemy.cursor.record<<' '<<enemy.cursor.left+1<<" 1 "<<target.exact_meter()<<' '<<target.practice_x<<' '<<target.jump_height<<' '<<vx<<' '<<target.jump_velocity<<' '<<m.hud_stats[1-side].life<<' '<<target.hit_stop<<' '<<state.variables[0x35].value_or(0.f)<<' '<<state.variables[1].value_or(0.f)<<' '<<state.variables[2].value_or(0.f)<<' '<<state.variables[3].value_or(0.f)<<' '<<m.hud_stats[side].total_hits<<' '<<m.hud_stats[side].total_blocks<<' '<<target.fenrir_captured<<' '<<int(target.throw_phase==Menu::PracticeFighter::ThrowPhase::grabbed)<<'\n';
  }
  std::cout<<"CHECKSUM "<<id<<' '<<Menu::online_state_checksum(m.capture_netplay_state())<<'\n';
 }
 return 0;
}
}
int contact_wmain(int argc,wchar_t** argv){if(argc<2||argc>3)return 2;
 if(argc>2&&std::wstring(argv[2])==L"clocks")return clock_wmain(2,argv);
 if(argc>2&&(std::wstring(argv[2])==L"clocks-restored"||std::wstring(argv[2])==L"annie"))return clock_wmain(3,argv);
 try{auto m=std::make_unique<Menu>();m->game_data=argv[1];std::cout<<std::setprecision(9);return contacts(*m,argc>2);}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}}
