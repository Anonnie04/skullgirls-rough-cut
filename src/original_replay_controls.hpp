#pragma once
#include "original_replay.hpp"
#include <optional>

namespace skullgirls {
struct OriginalReplayControls {
    bool hitbox_display=false,input_display=false,hide_hud=false; // +414..416
    int checkpoint_ticks=-1,checkpoint_action=0;                 // +418/+41C
    int slow_motion=0,takeover_action=0,takeover_hold=0;          // +420/+424/+430
    int takeover_ticks=0;bool takeover_side=false;               // +434/+438
    int speed=0;bool has_takeover=false;                         // +43C/+4BC
};
struct OriginalReplayControlEffects {
    bool clear_checkpoints=false;
    std::optional<bool> hud_message;
};

// 005A39F0. active is exactly !manager[0] && state(+168)==4 &&
// substate(+3B0)==7. Actions are consumed separately by 005A3D40; this
// component does not pretend that deciding to restore a snapshot restores it.
inline OriginalReplayControlEffects original_replay_controls(OriginalReplayControls& state,
        bool active,bool tick,const OriginalReplayInput* input) {
    OriginalReplayControlEffects effects;
    if(active&&tick) {
        state.checkpoint_ticks=int(std::uint32_t(state.checkpoint_ticks)-1u);
        if(state.checkpoint_ticks<0) {effects.clear_checkpoints=true;state.checkpoint_action=0;}
        if(state.checkpoint_ticks<=0) {
            if(!state.checkpoint_action)state.checkpoint_action=1;
            state.checkpoint_ticks=125;
        }
    }
    if(!input)return effects;
    const bool takeover=state.has_takeover&&state.takeover_ticks>0;
    const auto& buttons=input->buttons;
    if(!takeover) {
        if(buttons[0]==0)state.hitbox_display=!state.hitbox_display;
        if(buttons[3]==0)state.input_display=!state.input_display;
        if(buttons[1]==0){state.hide_hud=!state.hide_hud;effects.hud_message=state.hide_hud;}
    }
    state.speed=0;
    if(!active)return effects;
    // 00519804 consumes +420 as the slow-motion setting: mode 3 advances
    // simulation once per four host updates. MK does not pause playback.
    if(!takeover&&buttons[4]==0)state.slow_motion=state.slow_motion?0:3;
    const bool left=input->direction>=3&&input->direction<=5;
    const bool right=input->direction==0||input->direction==1||input->direction==7;
    if(!takeover) {
        if(buttons[2]==0){state.checkpoint_action=left?3:2;state.checkpoint_ticks=125;}
        if(buttons[5]==0||buttons[5]==3)state.speed=left?1:right?3:2;
    }
    if(buttons[14]==0) {
        state.takeover_action=1;state.takeover_hold=1;
        if(!takeover)state.takeover_side=right;
    }else if(buttons[14]==3&&state.has_takeover) {
        state.takeover_hold=int(std::uint32_t(state.takeover_hold)+1u);
        if(state.takeover_hold>54)state.takeover_action=2;
    }else state.takeover_hold=0;
    return effects;
}
} // namespace skullgirls
