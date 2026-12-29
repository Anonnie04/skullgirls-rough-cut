#pragma once
#include <array>
#include <cstdint>

namespace skullgirls {
// Complete 0044EA30 predicate. The tournament HUD setting is independent.
inline bool original_tournament(int submode,bool enabled) {return submode==0&&enabled;}

// Tournament override branches in 005878F0 and 0058A190. Encounter-specific
// rules and online modes are resolved by the caller before these local rules.
inline unsigned original_tournament_rounds(int submode,bool enabled,unsigned left,
        unsigned right,unsigned configured) {
    return original_tournament(submode,enabled)?(left==1&&right==1?2u:1u):configured;
}
inline int original_tournament_clock(int submode,bool enabled,int configured_ticks) {
    return original_tournament(submode,enabled)?99*125:configured_ticks;
}
// 005F6190 forces ButtonConfigOwnedByBothPlayers once both team-size panes
// have entered state 1. Its caller clears pending after opening the editor.
inline bool original_tournament_button_check(int submode,bool enabled,bool pending,
        int left_phase,int right_phase) {
    return pending&&original_tournament(submode,enabled)&&left_phase==1&&right_phase==1;
}

// Counter/threshold component of 005A3F00. Input packet 0 is a fresh Start,
// 3 is held; other values release the counter. Negative counters inhibit a
// held Start after resuming until release. Online/lobby exceptions are inputs.
struct OriginalPauseHold {
    std::array<int,2> frames{};
    unsigned threshold=20;
    void update(int submode,bool tournament,bool training_toggle,bool special_lobby,
            bool freeze_counters,const std::array<unsigned,2>& start) {
        if(!freeze_counters) {
            for(unsigned side=0;side<2;++side) {
                auto& value=frames[side];
                if(start[side]==0||start[side]==3) {
                    if(value>=0)value=int(std::uint32_t(value)+1u);
                }else value=0;
            }
            if(submode==7)frames[1]=0;
        }
        threshold=submode>=2&&submode<=7?1u:20u;
        if(training_toggle&&!original_tournament(submode,tournament))threshold=1;
        if(special_lobby&&submode==0)threshold=1;
    }
};
} // namespace skullgirls
