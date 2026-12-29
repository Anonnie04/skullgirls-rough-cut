// Legal Hype acquisition, recovered regular tags and restored return playback.
#define SKULLGIRLS_NO_MAIN
#include "../src/main_menu.cpp"
#include <iomanip>
#include <iostream>
#include <sstream>
namespace {
#include "combat_fixture.inc"
void require(bool ok,const char* message){if(!ok)throw std::runtime_error(message);}
int run(Menu& m,unsigned limit) {
    load_combat_data(m,"filia");load_combat_data(m,"beowulf");
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;m.training_options.clear();unsigned completed=0,failures=0;
    for(unsigned side:{0u,1u})for(bool right:{false,true})for(const auto opponent:{"beowulf","filia"})
    for(unsigned hold:{0u,35u,180u}) {
        if(limit&&completed>=limit)return failures?1:0;
        m.fighters[side]={character("beowulf"),character("filia")};
        m.fighters[1-side]={character(opponent)};
        m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};
        m.practice_starts[side]=right?1200.f:2550.f;
        m.practice_starts[1-side]=m.practice_starts[side]+(right?1300.f:-1300.f);
        m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        for(auto& point:m.practice_players)point.set_meter(500.f);
        unsigned ticks=0;std::ostringstream trace;
        trace<<std::setprecision(std::numeric_limits<float>::max_digits10);
        const auto step=[&](unsigned key=0) {
            m.practice_keys_held={};m.practice_keys_held[side]=key;m.practice_tick();++ticks;
            const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
            trace<<t.active_slot<<' '<<bool(t.tag)<<' '<<bool(t.departing)<<' '<<t.assist_cooldown
                 <<' '<<p.tag_entry_ticks<<' '<<p.exact_meter()<<' '<<p.practice_x<<' '<<p.jump_height
                 <<' '<<p.jump_velocity<<' '<<(p.beowulf?int(p.beowulf->move):-1)
                 <<' '<<(p.beowulf?p.beowulf->value(0x64):-1.f)<<' '
                 <<Menu::online_state_checksum(m.capture_netplay_state())<<'\n';

        };
        const auto wait=[&](auto ready,const char* message) {
            for(unsigned i=0;i<1500;++i){if(ready())return;step();}
            std::cout<<"HYPE_FAILED_TRACE "<<side+1<<' '<<right<<' '<<opponent<<' '<<hold<<'\n'<<trace.str();
            throw std::runtime_error(message);
        };
        for(unsigned i=0;i<4;++i)step();
        for(unsigned i=0;i<hold;++i)step(16);
        for(unsigned i=0;i<80;++i)step();
        require(m.practice_players[side].beowulf&&m.practice_players[side].beowulf->move==21,
                "Legal LP release must recover before the first tag");
        // Acquisition is contact-free. Original TagIn_Swing (594) can hit
        // after stage separation; it does not write Hype64. Keep the full
        // contact-inclusive checksum replay and exact resource assertions.
        require(!m.hud_stats[0].total_hits&&!m.hud_stats[1].total_hits&&
                !m.hud_stats[0].total_blocks&&!m.hud_stats[1].total_blocks,
                "Hype acquisition control must remain free of contacts");
        const auto loaded=m.practice_players[side].beowulf->value(0x64);
        require(hold?(loaded>0&&loaded<=3):loaded==0,"Legal LP inputs must earn the Hype control");
        step(32|256);
        wait([&]{const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
            return t.active_slot==1&&!t.tag&&!t.departing&&!t.assist_cooldown&&!p.tag_entry_ticks&&!p.sequel_entry;},
            "Legal outgoing tag must recover to Filia");
        for(unsigned i=0;i<180;++i)step();
        const auto prefix=trace.str();const auto saved=m.capture_netplay_state();
        require(m.practice_beowulf_hype(side,0)==loaded,"Bench Hype must retain the earned member resource");
        const auto cpu=m.original_ai_frame(3);
        require(cpu.characters[side*3+1]&&cpu.characters[side*3+1]->state.variables[0x64]==loaded,
                "Original CPU reserve queries must receive earned Beowulf Hype");
        auto changed=std::make_unique<Menu::NetplayState>(saved);
        changed->simulation.teams[side].beowulf_hype[0]=loaded+1.f;
        require(Menu::online_state_checksum(saved)!=Menu::online_state_checksum(*changed),
                "Shipping checksum must include offscreen Beowulf Hype");
        const auto follow=[&] {
            trace.str("");trace.clear();step(32|256);
            wait([&]{const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
                return t.active_slot==0&&!t.tag&&!t.departing&&p.beowulf&&p.beowulf->move==21&&!p.tag_entry_ticks&&!p.sequel_entry;},
                "Legal return tag must recover to Beowulf Stand");
            for(unsigned i=0;i<60;++i)step();
            return std::pair{m.practice_players[side].beowulf->value(0x64),trace.str()};
        };
        const auto actual=follow();m.load_netplay_state(saved);const auto restored=follow();
        require(actual==restored,"Beowulf Hype return-tag timeline must survive restoration");
        const bool matched=actual.first==loaded;failures+=!matched;++completed;
        std::cout<<"HYPE_TEAM_TRACE "<<side+1<<' '<<right<<' '<<opponent<<' '<<hold<<'\n'<<prefix
                 <<"HYPE_RETURN_TRACE\n"<<actual.second;
        std::cout<<"HYPE_TEAM "<<side+1<<' '<<right<<' '<<opponent<<' '<<hold<<' '
                 <<std::setprecision(std::numeric_limits<float>::max_digits10)<<loaded<<' '<<actual.first<<' '
                 <<matched<<' '<<1<<' '<<ticks<<'\n';
    }
    std::cout<<"HYPE_TEAM_SUMMARY "<<completed<<' '<<failures<<'\n';return failures?1:0;
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc<2||argc>3)return 2;
    try{auto m=std::make_unique<Menu>();m->game_data=argv[1];
        return run(*m,argc==3?unsigned(std::stoul(argv[2])):0);}
    catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 2;}
}
