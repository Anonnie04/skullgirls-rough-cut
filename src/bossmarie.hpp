#pragma once
#include "cerebella.hpp"

namespace skullgirls {
// The original boss has an 88-move table, separate from playable DLC Marie.
// Phase changes and summons remain authored FOIT root/child scripts.
struct BossMariePlayback : CerebellaPlayback {
    bool phase_controller=false;
    BossMariePlayback() {move=2;mirror_script_positions=true;}
    void initialize(const FoitMoveTable& table) {
        if(character_defaults)return;
        for(unsigned i=0;i<state.variables.size();++i)state.variables[i]=table.initial_variables[i];
        for(auto& bit:state.bits)bit=false;
        state.variables[0x1b]=1.0f;
        character_defaults=std::make_shared<const FoitScriptState>(state);
    }
    void animate(const FoitMoveTable& table) {
        initialize(table);
        animate_movement(table,0,unsigned(table.animations.size()));
    }
    bool attacking() const {return move>=20&&move<=50;}
    unsigned grab_successor() const {return 0;}
};
}
