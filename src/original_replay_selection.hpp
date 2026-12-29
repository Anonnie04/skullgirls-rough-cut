#pragma once
#include <cstdint>

namespace skullgirls {
// 00593AD0, after the initial preview has loaded. The previous direction is
// also the previous non-neutral latch (+522). Reversing while still holding
// a direction waits for repeat; releasing to neutral permits a fresh move.
inline int original_replay_selection(unsigned& previous,int& held,unsigned direction) {
    bool move=false;int multiplier=1;
    if(direction!=8) {
        if(direction==previous) {
            held=std::int32_t(std::uint32_t(held)+1u);
            if(held>25&&(held-20)%7==0)move=true;
            if(held>120)multiplier=4;
        }else held=0;
        if(previous==8)move=true;
    }
    previous=direction;
    const int delta=direction==0?1:direction==4?-1:direction==6?25:direction==2?-25:0;
    return move?delta*multiplier:0;
}
// Replay-specific branch of 005A53B0. The regular presentation loop consumes
// this predicate; other original modes handled by that function are separate.
inline bool original_replay_skip_presentation(int speed,int frame) {
    return speed==1?frame%5==0:speed==2?frame%3==0:speed==3?frame%5!=0:false;
}
}
