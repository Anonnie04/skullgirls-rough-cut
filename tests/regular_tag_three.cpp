#include "tag_contact_body.inc"
namespace {
int three(Menu& m,bool restore) {
 load_combat_data(m,"filia");load_combat_data(m,"parasoul");
 m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;m.local_versus=true;
 for(unsigned player:{1u,2u})for(bool right:{false,true})for(std::string first:{"parasoul","filia"})for(bool rapid:{false,true}) {
  const unsigned side=player-1;const std::string second=first=="parasoul"?"filia":"parasoul";
  const auto id=first+".p"+std::to_string(player)+(right?".r.":".l.")+(rapid?"rapid":"settled");
  m.fighters[side]={character(first),character(second),character(first)};m.fighters[1-side]={character("filia")};
  m.locked_colors[side]={0,0,0};m.locked_colors[1-side]={0};m.training_options.clear();
  m.practice_starts[side]=right?1200.f:2550.f;m.practice_starts[1-side]=m.practice_starts[side]+(right?1600.f:-1600.f);
  m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};m.practice_stage_tick=0;m.next_effect_id=1;
  probe_enabled=false;m.reset_practice();m.practice_presentation={};for(auto& f:m.practice_players)f.set_meter(300.f);
  probe_side=side;probe_id=id;
  for(unsigned tick=0;tick<750;++tick) {
   if(restore && (tick==31||tick==146||tick==251||tick==501||tick==600)) {
    auto saved=std::make_unique<Menu::NetplayState>(m.capture_netplay_state());const auto sum=Menu::online_state_checksum(*saved);
    for(unsigned slot=0;slot<3;++slot)if(m.practice_teams[side].regular_departures[slot] &&
      &*m.practice_teams[side].regular_departures[slot]==&*saved->simulation.teams[side].regular_departures[slot])throw std::runtime_error("Aliased reserve carrier");
    probe_enabled=false;for(unsigned prediction=0;prediction<3;++prediction){m.practice_keys_held={18,129};m.practice_tick();}
    m.load_netplay_state(*saved);if(Menu::online_state_checksum(m.capture_netplay_state())!=sum)throw std::runtime_error("Three-tag restore checksum");
   }
   unsigned mask=tick==30||tick==500?288:tick==250?576:0;
   if(rapid && tick>=45 && tick<=205 && (tick-45)%20==0)mask=576;
   m.practice_keys_held={};m.practice_keys_held[side]=mask;m.practice_keys_held[1-side]=tick==60||tick==280||tick==530?8:0;
   probe_tick=tick;probe_enabled=true;m.practice_tick();probe_enabled=false;
   const auto& t=m.practice_teams[side];auto& f=m.practice_players[side];
   if(t.regular_departures[t.active_slot])throw std::runtime_error("Active actor still owns a bench carrier");
   std::cout<<id<<' '<<tick<<' '<<t.active_slot;
   for(unsigned slot=0;slot<3;++slot) {
    const auto* p=slot==t.active_slot?f.sequel_entry?&*f.sequel_entry:nullptr:t.regular_departures[slot]?&t.regular_departures[slot]->playback:nullptr;
    if(p)std::cout<<' '<<p->move<<' '<<p->pose<<' '<<p->record-1<<' '<<p->ticks+1<<' '<<p->value(0x1b)<<' '<<p->value(0x1a)<<' '<<(slot==t.active_slot?f.exact_meter():p->value(0x42))<<' '<<p->x<<' '<<p->y<<' '<<p->value(0x9e)<<' '<<p->value(0x9f)<<' '<<p->facing_right;
    else if(slot==t.active_slot)std::cout<<' '<<(f.scripted()?f.scripted()->move:20)<<' '<<f.sprite()<<" -1 -1 1 0 "<<f.exact_meter()<<' '<<f.practice_x<<' '<<f.jump_height<<" 0 0 "<<!f.mirror(m.practice_facing_right(side));
    else throw std::runtime_error("Missing real reserve carrier");
   }
   std::cout<<'\n';
   for(const auto& e:m.practice_effects)if(e.alive&&e.side==side&&e.root==&m.parasoul_assets&&e.table==&m.parasoul_assets.children[2])
    std::cout<<"BIKE "<<id<<' '<<tick<<' '<<e.palette_slot<<' '<<e.move<<' '<<e.pose<<' '<<e.x<<' '<<e.y<<' '<<e.facing_right<<'\n';
  }
  std::cout<<"CHECKSUM "<<id<<' '<<Menu::online_state_checksum(m.capture_netplay_state())<<'\n';
 }
 return 0;
}
}
int wmain(int argc,wchar_t** argv){
 if(argc>2&&(std::wstring(argv[2])==L"three"||std::wstring(argv[2])==L"three-restored")){
  try{auto m=std::make_unique<Menu>();m->game_data=argv[1];std::cout<<std::setprecision(9);return three(*m,std::wstring(argv[2])==L"three-restored");}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}
 }
 return contact_wmain(argc,argv);
}
