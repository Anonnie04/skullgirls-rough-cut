#pragma once
#include "original_controls_input.hpp"
#include <array>
#include <vector>

namespace skullgirls {

struct OriginalControllerAssignment {
    std::array<int,2> pads{0,1};
    std::array<int,2> keyboards{0,1};
};

// Complete assignment/default publication from 0057BCE0. These are native
// device slots, not SDL instance IDs. Unchosen slots receive the original
// complementary 0/1 fallback even when a chosen pad is in slot 2, 3 or 4.
inline void original_controller_remap_finalize(OriginalControllerAssignment& staged,
        OriginalControllerAssignment& saved) {
    if(staged.pads[0]==-1)staged.pads[0]=staged.pads[1]==0?1:0;
    if(staged.pads[1]==-1)staged.pads[1]=staged.pads[0]==0?1:0;
    saved.pads=staged.pads;
    if(staged.keyboards[0]==-1)staged.keyboards[0]=staged.keyboards[1]==0?1:0;
    if(staged.keyboards[1]==-1)staged.keyboards[1]=staged.keyboards[0]==0?1:0;
    saved.keyboards=staged.keyboards;
}

struct OriginalControllerRemapState {
    OriginalControllerAssignment live, saved, staged{{-1,-1},{-1,-1}};
    int mode=20; // 18: two-player choice; 19: single-pad shortcut; 20: remap.
    int transition=0;
    bool entering=true, initialized=false, cancel_locked=false;
};
struct OriginalControllerRemapChange {
    bool keyboard=false;
    unsigned device=0;
    int side=-1; // -1 neutral, 0 left, 1 right.
};
struct OriginalControllerRemapResult {
    bool initialized=false, accepted=false, cancelled=false, rejected=false, automatic=false;
    std::array<bool,2> confirm{};
    std::vector<OriginalControllerRemapChange> changes;
};

// Input/assignment/accept/cancel decisions from 005844E0. Native presentation,
// speech and asynchronous mode-18 loading belong to the enclosing host. Input
// decisions use the two physical keyboard banks and five raw native pads.
inline OriginalControllerRemapResult original_controller_remap_step(
        OriginalControllerRemapState& state, const OriginalControlBindingTables& tables,
        const OriginalControlsKeyboard& keys, const std::array<OriginalControlsPad,5>& pads) {
    OriginalControllerRemapResult result;
    const auto apply=[&] {
        for(unsigned side=0;side<2;++side) {
            if(state.staged.pads[side]>-2)state.live.pads[side]=state.staged.pads[side];
            if(state.staged.keyboards[side]>-2)state.live.keyboards[side]=state.staged.keyboards[side];
        }
    };
    if(!state.initialized) {
        state.initialized=result.initialized=true;
        if(state.mode==18||state.mode==19||state.mode==20)state.saved=state.live;
        state.staged={{-1,-1},{-1,-1}};
    }
    unsigned connected=0;
    for(const auto& pad:pads)connected+=pad.connected;
    if(state.mode==19&&connected==1) {
        original_controller_remap_finalize(state.staged,state.saved);
        apply();state.mode=21;state.transition=1;state.entering=false;state.initialized=false;
        result.automatic=true;
        // The native function continues through this frame's input decisions.
    }
    const auto key_edge=[&](int code) {
        return code>=0&&unsigned(code)<keys.current.size()&&keys.previous[code]==0&&keys.current[code]==1;
    };
    const auto binding_edge=[&](unsigned bank,unsigned action) {
        // 00453B60 supplies the numeric code; this path does not inspect flag.
        return key_edge(tables.keyboard[bank][action].code);
    };
    const auto pad_edge=[&](unsigned pad,unsigned code) {
        return pads[pad].previous[code]<0.5f&&pads[pad].current[code]>=0.5f;
    };
    const auto occupied=[&](unsigned side) {
        return state.staged.pads[side]!=-1||state.staged.keyboards[side]!=-1;
    };
    const auto move=[&](bool keyboard,unsigned device,bool left,bool right) {
        auto& assignments=keyboard?state.staged.keyboards:state.staged.pads;
        int side=-1;
        if(left) {
            if(assignments[1]==int(device))assignments[1]=-1;
            else if(!occupied(0))assignments[side=0]=int(device);
            else return false;
        }else if(right) {
            if(assignments[0]==int(device))assignments[0]=-1;
            else if(!occupied(1))assignments[side=1]=int(device);
            else return false;
        }else return false;
        result.changes.push_back({keyboard,device,side});
        return true;
    };
    bool cancel=key_edge(27);
    for(unsigned bank=0;bank<2;++bank)
        cancel=cancel||binding_edge(bank,15)||binding_edge(bank,12)||binding_edge(bank,9);
    // At most one successful keyboard change per update, with bank 0 first.
    for(unsigned bank=0;bank<2;++bank)
        if(move(true,bank,binding_edge(bank,2),binding_edge(bank,3)))break;
    // All five pads are then considered in slot order, after keyboard changes.
    for(unsigned pad=0;pad<5;++pad)if(pads[pad].connected) {
        const bool left=pad_edge(pad,2)||pad_edge(pad,22);
        const bool right=pad_edge(pad,3)||pad_edge(pad,23);
        cancel=cancel||pad_edge(pad,5)||pad_edge(pad,13)||pad_edge(pad,15);
        move(false,pad,left,right);
    }
    for(unsigned side=0;side<2;++side) {
        const auto assigned=state.staged.pads[side];
        if(assigned>=0&&assigned<5&&pads[assigned].connected)
            result.confirm[side]=pad_edge(unsigned(assigned),12)||pad_edge(unsigned(assigned),14);
        // Native confirmation tests the player's bank, not staged keyboard ID.
        if(state.staged.keyboards[side]!=-1)
            result.confirm[side]=result.confirm[side]||binding_edge(side,8)||binding_edge(side,11);
    }
    const bool ready=occupied(0)&&(result.confirm[0]||(occupied(1)&&result.confirm[1]))&&
        (state.mode!=18||occupied(1));
    if(ready) {
        original_controller_remap_finalize(state.staged,state.saved);apply();result.accepted=true;
        if(state.mode==19||state.mode==20) {
            state.mode=21;state.transition=1;state.entering=false;
        }else if(state.mode!=21) {state.mode=22;state.entering=false;}
        state.initialized=false;
    }else result.rejected=result.confirm[0]||result.confirm[1];
    // Cancellation follows acceptance. A simultaneous confirm can publish
    // assignments before this redirects the manager to mode 21.
    if(state.mode!=19&&!state.cancel_locked&&cancel) {
        state.initialized=false;state.transition=1;state.mode=21;state.entering=false;
        result.cancelled=true;
    }
    return result;
}
} // namespace skullgirls
