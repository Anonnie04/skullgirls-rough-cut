// Standalone legal-input observer. Pin a frozen source/lib copy when building privately.
#define SKULLGIRLS_NO_MAIN
#include "../src/main_menu.cpp"
#include <iostream>
#include <sstream>

namespace {
#include "combat_fixture.inc"

unsigned charge_flags(const skullgirls::SquiglyPlayback& actor) {
    return unsigned(actor.state.bits[15].value_or(false)) |
        (unsigned(actor.state.bits[16].value_or(false))<<1) |
        (unsigned(actor.state.bits[30].value_or(false))<<2);
}
void require(bool ok,const char* message){if(!ok)throw std::runtime_error(message);}

int run(Menu& m,unsigned limit) {
    load_combat_data(m,"filia");load_combat_data(m,"squigly");
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;m.training_options.clear();
    unsigned completed=0,failures=0;
    for(unsigned side:{0u,1u})for(bool right:{false,true})for(unsigned kind=0;kind<4;++kind) {
        if(limit&&completed>=limit)return failures?1:0;
        m.fighters[side]={character("squigly"),character("filia")};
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
            const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
            trace<<t.active_slot<<' '<<bool(t.tag)<<' '<<bool(t.departing)<<' '
                 <<t.assist_cooldown<<' '<<p.tag_entry_ticks<<' '<<p.exact_meter()<<' '
                 <<p.practice_x<<' '<<p.jump_height<<' '<<p.jump_velocity<<' ';
            if(p.squigly)trace<<p.squigly->move<<' '<<p.squigly->record<<' '
                <<p.squigly->ticks<<' '<<p.squigly->value(0x63)<<' '<<p.squigly->value(0x64)<<' '<<charge_flags(*p.squigly);
            else trace<<-1<<' '<<0<<' '<<0<<' '<<0<<' '<<0<<' '<<0;
            trace<<' '<<t.reserve_commands[0]<<'\n';
        };
        const auto wait=[&](auto ready,const char* message) {
            for(unsigned tick=0;tick<1500;++tick){if(ready())return;step();}
            const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
            std::cerr<<"CHARGE_STOP "<<side+1<<' '<<right<<' '<<kind<<' '
                     <<t.active_slot<<' '<<bool(t.tag)<<' '<<bool(t.departing)<<' '<<p.tag_entry_ticks;
            if(p.squigly)std::cerr<<' '<<p.squigly->move<<' '<<p.squigly->record<<' '
                <<p.squigly->ticks<<' '<<p.squigly->value(0x63)<<' '<<p.squigly->value(0x64)<<' '<<charge_flags(*p.squigly);
            std::cerr<<'\n';
            std::cout<<"CHARGE_FAILED_TRACE "<<side+1<<' '<<right<<' '<<kind<<'\n'<<trace.str();
            throw std::runtime_error(message);
        };
        for(unsigned i=0;i<(kind?4u:100u);++i)step();
        for(unsigned bit:{1u,2u})if(kind&bit) {
            const auto button=bit==1?16u:128u,cancel=bit==1?32u:256u;
            step(4);step(6);step(2|button);
            for(unsigned tick=0;tick<180;++tick)step(button);
            step(button|cancel);
            for(unsigned tick=0;tick<100;++tick)step();
        }
        require(m.practice_players[side].squigly&&m.practice_players[side].squigly->move==21,
                "Legal charge cancel must finish in Squigly Stand");
        const auto loaded_flags=charge_flags(*m.practice_players[side].squigly);
        const auto loaded_dragon=m.practice_players[side].squigly->value(0x63);
        const auto loaded_counter=m.practice_players[side].squigly->value(0x64);
        require(loaded_flags==kind&&loaded_dragon==((kind&1)?40.f:0.f)&&loaded_counter==((kind&2)?40.f:0.f),
                "Legal inputs must earn the requested stance charges");
        step(32|256);
        wait([&]{const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
            return t.active_slot==1&&!t.tag&&!t.departing&&!t.assist_cooldown&&!p.tag_entry_ticks;},
            "Legal tag must recover to Filia with no pending transition");
        for(unsigned tick=0;tick<180;++tick)step();
        const auto prefix=trace.str();
        const auto saved=m.capture_netplay_state();
        const auto bench=m.practice_squigly_charges(side,0);
        require(bench==std::array<float,2>{loaded_dragon,loaded_counter},
                "Bench resource reader must retain both earned charge counters");
        const auto cpu=m.original_ai_frame(3);
        require(cpu.characters[side*3+1]&&
                cpu.characters[side*3+1]->state.variables[0x63]==loaded_dragon&&
                cpu.characters[side*3+1]->state.variables[0x64]==loaded_counter,
                "Original CPU reserve predicates receive both earned charge counters");
        constexpr unsigned charge_slots[]{15,16,30};
        for(unsigned i=0;i<3;++i)
            require(cpu.characters[side*3+1]->state.bits[charge_slots[i]].value_or(false)==bool(loaded_flags&(1u<<i)),
                    "Original CPU reserve predicates receive the earned charge flags");
        auto changed=std::make_unique<Menu::NetplayState>(saved);
        (*changed->simulation.teams[side].squigly_charges[0])[0]+=1.f;
        require(Menu::online_state_checksum(saved)!=Menu::online_state_checksum(*changed),
                "Shipping checksum covers offscreen stance progress without living effects");
        const auto follow=[&] {
            trace.str("");trace.clear();step(32|256);
            wait([&]{const auto& t=m.practice_teams[side];const auto& p=m.practice_players[side];
                return t.active_slot==0&&!t.tag&&!t.departing&&p.squigly&&p.squigly->move==21&&!p.tag_entry_ticks;},
                "Legal return tag must finish in Squigly Stand");
            for(unsigned tick=0;tick<60;++tick)step();
            return std::tuple{charge_flags(*m.practice_players[side].squigly),
                              m.practice_players[side].squigly->value(0x63),
                              m.practice_players[side].squigly->value(0x64),trace.str()};
        };
        const auto expected=follow();m.load_netplay_state(saved);const auto restored=follow();
        require(expected==restored,"Charge return-tag timeline must survive restoration");
        const auto returned_flags=std::get<0>(expected);
        const auto returned_dragon=std::get<1>(expected);
        const auto returned_counter=std::get<2>(expected);
        const bool matched=returned_flags==loaded_flags&&returned_dragon==loaded_dragon&&returned_counter==loaded_counter;
        failures+=!matched;++completed;
        std::cout<<"CHARGE_TRACE "<<side+1<<' '<<right<<' '<<kind<<'\n'<<prefix
                 <<"CHARGE_RETURN_TRACE\n"<<std::get<3>(expected);
        std::cout<<"CHARGE_TEAM "<<side+1<<' '<<right<<' '<<kind<<' '<<loaded_flags<<' '
                 <<loaded_dragon<<' '<<loaded_counter<<' '<<returned_flags<<' '<<returned_dragon<<' '<<returned_counter<<' '
                 <<matched<<' '<<1<<' '<<count<<'\n';
    }
    std::cout<<"CHARGE_SUMMARY "<<completed<<' '<<failures<<'\n';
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
    try {auto menu=std::make_unique<Menu>();menu->game_data=argv[1];
        return run(*menu,argc==3?unsigned(std::stoul(argv[2])):0u);
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}
}
