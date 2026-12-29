#pragma once
#include <array>
#include <cstdint>
#include <utility>

namespace skullgirls {
struct OriginalHelpState {
    bool active=false;
    unsigned phase=0,owner=0;
    int exit_animation=-1;
};
// 0062BAF0's release/exit decisions. Animation execution and the native input
// packet producer belong to the enclosing host, not this decision component.
inline bool original_help_step(OriginalHelpState& state,int assignment,
        bool connected,bool pad_activity,std::uint8_t accept,std::uint8_t cancel,
        int exit_animation) {
    if(!state.active)return false;
    if(state.phase==0) {
        if(assignment!=-1&&state.owner<5&&connected&&pad_activity)return false;
        state.phase=1;
    }else if(state.phase!=1)return false;
    if(accept!=0&&cancel!=0)return false;
    state.exit_animation=exit_animation;state.phase=2;
    return true;
}
// 0062BF00 pops one screen only for the recorded reverse-Intro completion.
inline bool original_help_animation_finished(const OriginalHelpState& state,int animation) {
    return animation==state.exit_animation;
}
// The named labels localized by the activation callback 0062BC30.
inline constexpr std::array<std::pair<const char*,const char*>,19> original_help_labels{{
    {"Title","HowToPlay"},{"Text","HowToPlayDescription"},{"DefaultControls","DefaultControls"},
    {"MenuPauseText","Pause"},{"bt","BackMenu"},{"MoveText","Move"},{"JumpText","Jump"},
    {"CrouchText","Crouch"},{"ptext","Punches"},{"KicksText","Kicks"},{"Tag 2","Tag1"},
    {"PlusSign","+"},{"Tag 2B","Tag2"},{"PlusSignB","+"},{"Ensemble1","Ensemble1"},
    {"e2txt","Ensemble2"},{"t2-3","Throw"},{"t2-4","+"},{"lt","BlockHelp"}
}};
} // namespace skullgirls
