#pragma once
#include "original_replay_controls.hpp"

namespace skullgirls {
struct OriginalReplayPlaybackStep {
    bool applied=false,random_restored=false,diagnostic_update=false;
    std::array<OriginalReplayInput,2> inputs{};
};

// 005BF6C0. The ordinary path indexes simulation_frame-1. An active offline
// takeover instead uses the saved cursor and replaces exactly one side with
// live input. The original restores both RNG streams only outside takeover.
inline OriginalReplayPlaybackStep original_replay_step(int& cursor,OriginalReplayControls& controls,
        bool enabled,bool offline,unsigned simulation_frame,const OriginalReplayRound& round,
        std::array<std::uint32_t,2>& random,const OriginalReplayInput& live={}) {
    OriginalReplayPlaybackStep result;
    if(!enabled||cursor<0)return result;
    const bool takeover=offline&&controls.has_takeover&&controls.takeover_ticks>0;
    if(!takeover) {
        // Native callers start at frame 1. Reject invalid host state rather
        // than reproducing the native out-of-bounds read for frame zero.
        if(!simulation_frame||simulation_frame>std::uint32_t(std::numeric_limits<int>::max()))
            throw std::runtime_error("Invalid replay simulation frame");
        cursor=int(simulation_frame)-1;
    }
    result.applied=true;
    if(std::size_t(cursor)>=round.frames.size()) {
        // The global neutral packet at 00848180 uses direction 8, not the
        // new-record constructor's unassigned direction 9.
        for(auto& input:result.inputs)input.direction=8;
        return result;
    }
    const auto& frame=round.frames[std::size_t(cursor)];result.inputs=frame.inputs;
    if(offline) {
        if(takeover) {
            result.inputs[controls.takeover_side?1:0]=live;
            --controls.takeover_ticks;
        }else {random=frame.random;result.random_restored=true;}
    }
    if(!takeover||std::uint32_t(controls.takeover_ticks)-1u<2160u) {
        ++cursor;result.diagnostic_update=true;
    }
    return result;
}
} // namespace skullgirls
