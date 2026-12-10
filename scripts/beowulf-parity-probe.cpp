// Diagnostic adapter runner for compare-beowulf-functions.py; not a parity assertion.
#include "beowulf.hpp"
#include <iostream>
#include <string>

void capture_result(const skullgirls::BeowulfPlayback& actor) {
    unsigned hits=0;std::int64_t damage=0;
    for(const auto& request:actor.throw_damage_requests){hits+=request.capture_hits;damage+=request.capture_damage;}
    std::cout<<hits<<' '<<damage<<' '<<actor.value(0x73)<<' '<<actor.value(0x74)<<'\n';
}

int main(int argc,char** argv) {
    if(argc!=2)return 2;
    const std::string mode=argv[1];
    if(mode=="--loop") {
        skullgirls::FoitMoveTable table;
        table.animations.resize(185);table.scripts.resize(185);table.transitions.resize(185);
        table.successors.resize(185);table.categories.resize(185);table.tick_overrides.resize(185);
        skullgirls::FoitAnimationFrame frame{};frame.ticks=1;
        frame.script={{1,false,{0,0x3f800000},{0,0},{1,0x3a}},
                      {2,false,{1,0xa9},{0,0x3f800000},{1,0xa9}}};
        table.animations[184]={frame};table.successors[184]=184;
        skullgirls::BeowulfPlayback actor;actor.bind_defaults(table);actor.start(184);
        actor.state.variables[0x80]=2.0f;actor.animate(table);
        std::cout<<actor.value(0xa9)<<' '<<actor.value(0x80)<<'\n';return 0;
    }
    if(mode=="--record-reset") {
        skullgirls::BeowulfPlayback actor;
        actor.captured_target=true;
        actor.state.variables[0x73]=1.0f;actor.state.variables[0x74]=250.0f;
        skullgirls::FoitAnimationFrame frame{};frame.ticks=1;
        actor.load_frame(frame);
        capture_result(actor);
        return 0;
    }
    if(mode=="--capture") {
        float hits,damage;
        while(std::cin>>hits>>damage) {
            skullgirls::BeowulfPlayback actor;
            actor.captured_target=true;
            actor.state.variables[0x73]=hits;
            actor.state.variables[0x74]=damage;
            actor.flush_capture_damage();
            capture_result(actor);
        }
        return 0;
    }
    if(mode=="--timer") {
        skullgirls::FoitMoveTable table;
        table.animations.resize(343);table.scripts.resize(343);
        table.transitions.resize(343);table.successors.resize(343);
        table.categories.resize(343);table.tick_overrides.resize(343);
        skullgirls::FoitAnimationFrame frame{};frame.ticks=10;
        table.animations[184].push_back(frame);
        float timer;
        while(std::cin>>timer) {
            skullgirls::BeowulfPlayback actor;
            actor.bind_defaults(table);actor.start(184);
            actor.state.variables[0x80]=timer;
            actor.animate(table);
            std::cout<<actor.value(0x80)<<'\n';
        }
        return 0;
    }
    return 2;
}
