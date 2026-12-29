// Standalone legal-input observer; build separately from the shared trace.
#define SKULLGIRLS_NO_MAIN
#include "../src/main_menu.cpp"
#include <iostream>
#include <sstream>

namespace {
#include "combat_fixture.inc"

unsigned flags(const skullgirls::ValentinePlayback& actor) {
    unsigned result=0;
    for(unsigned i=0;i<3;++i)if(actor.state.bits[23+i].value_or(false))result|=1u<<i;
    return result;
}

void require(bool ok,const char* message) {if(!ok)throw std::runtime_error(message);}

int run(Menu& m,unsigned limit) {
    load_combat_data(m,"filia");load_combat_data(m,"valentine");
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;m.training_options.clear();
    unsigned completed=0,failures=0;
    for(unsigned side:{0u,1u})for(bool right:{false,true})for(unsigned kind=0;kind<3;++kind)
    for(unsigned level:{1u,2u,3u}) {
        if(limit&&completed>=limit)return failures?1:0;
        m.fighters[side]={character("valentine"),character("filia")};
        m.fighters[1-side]={character("filia")};
        m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};
        m.practice_starts[side]=right?1200.f:2550.f;
        m.practice_starts[1-side]=m.practice_starts[side]+(right?1300.f:-1300.f);
        m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        for(auto& point:m.practice_players)point.set_meter(500.f);
        unsigned count=0;
        std::ostringstream trace;
        const auto step=[&](unsigned key=0) {
            if(!right)key=(key&~3u)|((key&1u)<<1)|((key&2u)>>1);
            m.practice_keys_held={};m.practice_keys_held[side]=key;m.practice_tick();++count;
            const auto& team=m.practice_teams[side];const auto& point=m.practice_players[side];
            trace<<team.active_slot<<' '<<bool(team.tag)<<' '<<bool(team.departing)<<' '
                 <<point.exact_meter()<<' ';
            if(point.valentine)trace<<point.valentine->move<<' '<<point.valentine->record<<' '
                <<point.valentine->ticks<<' '<<point.valentine->value(0x63)<<' '<<flags(*point.valentine);
            else trace<<-1<<' '<<0<<' '<<0<<' '<<0<<' '<<0;
            trace<<'\n';
        };
        const auto wait=[&](auto ready,const char* message) {
            for(unsigned tick=0;tick<1500;++tick){if(ready())return;step();}
            const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
            std::cerr<<"VIAL_STOP "<<side+1<<' '<<right<<' '<<kind<<' '<<level<<' '
                     <<t.active_slot<<' '<<bool(t.tag)<<' '<<bool(t.departing)<<' '<<p.tag_entry_ticks<<' '
                     <<p.practice_x<<' '<<p.jump_height<<' '<<p.jump_velocity<<' ';
            if(p.valentine)std::cerr<<p.valentine->move<<' '<<p.valentine->record<<' '
                <<p.valentine->ticks<<' '<<p.valentine->value(0xa4)<<' '<<p.valentine->value(0xa5)<<' '
                <<p.valentine->value(0xa6)<<' '<<p.valentine->value(0x63);
            std::cerr<<'\n';
            throw std::runtime_error(message);
        };
        for(unsigned i=0;i<4;++i)step();
        for(unsigned charge=0;charge<level;++charge) {
            step(4);step(5);step(1|(16u<<kind));
            for(unsigned tick=0;tick<110;++tick)step();
        }
        require(m.practice_players[side].valentine&&m.practice_players[side].valentine->move==20,
                "Legal vial load must finish in Stand");
        const auto loaded=m.practice_players[side].valentine->value(0x63);
        const auto loaded_flags=flags(*m.practice_players[side].valentine);
        require(loaded==level&&loaded_flags==(1u<<kind),"Legal inputs must earn the requested vial level and type");
        step(32|256);
        wait([&]{const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
            return t.active_slot==1&&!t.tag&&!t.departing&&!t.assist_cooldown&&!p.tag_entry_ticks&&!p.sequel_entry;},
            "Real tag input must reach recovered Filia");
        for(unsigned tick=0;tick<180;++tick)step();
        const auto bench=m.practice_valentine_vials(side,0);
        require(bench.first==loaded&&bench.second==loaded_flags,
                "Bench resource reader must retain earned vial strength and type");
        const auto cpu=m.original_ai_frame(3);
        require(cpu.characters[side*3+1]&&cpu.characters[side*3+1]->state.variables[0x63]==loaded,
                "Original CPU reserve predicates receive the actual loaded vial strength");
        for(unsigned i=0;i<3;++i)
            require(cpu.characters[side*3+1]->state.bits[23+i].value_or(false)==bool(loaded_flags&(1u<<i)),
                    "Original CPU reserve predicates receive the actual loaded vial type");
        const auto saved=m.capture_netplay_state();
        auto changed=std::make_unique<Menu::NetplayState>(saved);
        changed->simulation.teams[side].valentine_vials[0]=loaded+1.f;
        require(Menu::online_state_checksum(saved)!=Menu::online_state_checksum(*changed),
                "Shipping checksum covers offscreen vial strength without living effects");
        const auto follow=[&] {
            trace.str("");trace.clear();
            step(32|256);
            wait([&]{const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
                return t.active_slot==0&&!t.tag&&!t.departing&&p.valentine&&p.valentine->move==20&&!p.tag_entry_ticks&&!p.sequel_entry;},
                "Real return tag must recover in Valentine's Stand");
            const float returned=m.practice_players[side].valentine->value(0x63);
            const unsigned returned_flags=flags(*m.practice_players[side].valentine);
            step(4);step(6);step(2|16);
            for(unsigned tick=0;tick<40;++tick)step(16);
            for(unsigned tick=0;tick<110;++tick)step();
            require(m.practice_players[side].valentine&&m.practice_players[side].valentine->move==20,
                    "Post-tag syringe input must finish in Stand");
            return std::tuple{returned,returned_flags,m.practice_players[side].valentine->value(0x63),
                              flags(*m.practice_players[side].valentine),trace.str()};
        };
        const auto expected=follow();m.load_netplay_state(saved);const auto restored=follow();
        require(expected==restored,"Vial tag-back and syringe timeline must survive restoration");
        const bool matched=std::get<0>(expected)==level&&std::get<1>(expected)==(1u<<kind)&&
                           std::get<2>(expected)==0&&std::get<3>(expected)==0;
        failures+=!matched;++completed;
        std::cout<<"VIAL_TEAM "<<side+1<<' '<<right<<' '<<kind<<' '<<level<<' '<<loaded<<' '
                 <<loaded_flags<<' '<<std::get<0>(expected)<<' '<<std::get<1>(expected)<<' '
                 <<std::get<2>(expected)<<' '<<std::get<3>(expected)<<' '<<matched<<' '<<count<<'\n';
    }
    std::cout<<"VIAL_SUMMARY "<<completed<<' '<<failures<<'\n';
    return failures?1:0;
}
}

#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc<2||argc>3)return 2;
    try {
        auto menu=std::make_unique<Menu>();menu->game_data=argv[1];
        return run(*menu,argc==3?unsigned(std::stoul(argv[2])):0u);
    } catch(const std::exception& error) {std::cerr<<error.what()<<'\n';return 2;}
}
