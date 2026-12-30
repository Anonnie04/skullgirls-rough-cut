#pragma once

#include "combat_scene.hpp"
#include <array>
#include <cmath>

namespace skullgirls {

// FUN_0063d990 reads slot 0x63 as decimal ammunition digits. The millions
// digit is the count; the units digit is the next round (large icon 06).
inline std::array<unsigned,6> dahlia_hud_ammo(float packed) {
    std::array<unsigned,6> result{};
    if(!std::isfinite(packed) || packed<1000000 || packed>=10000000)return result;
    auto digits=static_cast<unsigned>(packed);
    const auto count=std::min(digits/1000000,6u);
    for(unsigned i=0;i<count;++i,digits/=10)result[i]=std::min(digits%10,6u);
    return result;
}

// FUN_0063d990, 0063dc6d..0063dd66: a living reserve uses the
// small texture for its next round. A dead or different fighter resets
// the eye overlay with the big Empty texture, which is transparent.
// Values 0..6 identify the small textures; 7 is the big Empty texture.
inline unsigned dahlia_reserve_hud_ammo(float packed,bool alive,bool dahlia) {
    return alive && dahlia ? dahlia_hud_ammo(packed).front() : 7u;
}

struct DramaHud {
    unsigned frame=0;
    bool negative=false,full=false;
};

// FUN_0063bae0 samples the magnitude of live TotalStun against the
// character definition. Native cover seeks are one-based, from 1 to 1000.
inline DramaHud drama_hud(float total,float limit) {
    if(!std::isfinite(total)||!std::isfinite(limit)||limit<=0)return {};
    const float ratio=std::min(std::abs(total)/limit,1.f);
    return {std::max(1u,unsigned(ratio*1000.f))-1,total<0,total>=limit};
}

struct HungerHud {
    unsigned level=1, teeth=0;
    int solid=1, transparent=1;
    bool full=false;
};

// FUN_0063c4b0: level at 0x68, gauge at 0x6a and Ravenous teeth at 0x64.
// The covers seek 1..1000; transparent energy moves in authored 111-unit steps.
inline HungerHud hunger_hud(float level,float gauge,float teeth) {
    if(!std::isfinite(level))level=1;
    if(!std::isfinite(gauge))gauge=0;
    if(!std::isfinite(teeth))teeth=0;
    HungerHud result;
    result.level=static_cast<unsigned>(std::clamp(level,1.0f,4.0f));
    result.teeth=static_cast<unsigned>(std::clamp(teeth,0.0f,4.0f));
    gauge=std::clamp(gauge,0.0f,1000.0f);
    result.solid=1000-static_cast<int>(gauge);
    if(result.solid==0 && result.level==1)result.solid=1000;
    result.solid=std::clamp(result.solid,1,1000);
    result.transparent=std::clamp(1000+static_cast<int>(gauge/-111.0f)*111,1,1000);
    result.full=result.level==1 && gauge>=1000;
    return result;
}

// Multiple Otter animations write independent controls in the same hierarchy.
// Apply only tracks actually owned by an animation, preserving earlier writes.
inline void apply_hud_animation(CombatScene::Node& node,const CombatScene& scene,
                                const std::string& name,float frame) {
    const auto found=scene.animations.find(name);
    if(found==scene.animations.end())return;
    const auto apply=[&](auto&& self,CombatScene::Node& target)->void {
        if(found->second.tracks.count(target.id)) {
            target.transform=found->second.sample(target,frame);
            target.pivot_x=target.transform.pivot_x;
            target.pivot_y=target.transform.pivot_y;
        }
        for(auto& child:target.children)self(self,child);
    };
    apply(apply,node);
}

}
