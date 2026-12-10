#include "foit_damage.hpp"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <limits>

namespace skullgirls {
namespace {
constexpr std::uint32_t hash(const char* name) {
    std::uint32_t result=0x1505;
    while(*name) { unsigned ch=unsigned(*name++);if(ch>='a'&&ch<='z')ch-=32;result=result*33u^ch; }
    return result;
}
std::int32_t signed_bits(std::uint32_t value) {
    std::int32_t result;std::memcpy(&result,&value,4);return result;
}
// CVTTSS2SI returns the indefinite integer for an out-of-range conversion.
std::int32_t truncate(float value) {
    if(!std::isfinite(value)||double(value)<-2147483648.0||double(value)>=2147483648.0)
        return std::numeric_limits<std::int32_t>::min();
    return std::int32_t(value);
}
}

std::uint32_t foit_damage_categories(const FoitScriptState& state) {
    if(!state.move_categories)return 0;
    std::uint32_t result=0;
    // Names recovered from the executable's static hash initializers.
    for(const auto& entry:{std::pair{hash("RespectMinScalingAtMaxUndizzy"),damage_respect_capture_minimum},
        std::pair{hash("Lv3"),damage_level3},std::pair{hash("Lv3IfFlag25"),damage_level3_flag25},
        std::pair{hash("Lv5"),damage_level5},std::pair{hash("Lv5IfFlag25"),damage_level5_flag25}})
        if(std::find(state.move_categories->begin(),state.move_categories->end(),entry.first)!=state.move_categories->end())result|=entry.second;
    return result;
}

FoitDamageResult foit_scale_damage(std::int32_t damage,const FoitDamageContext& c) {
    if(!damage)return {};
    // Preserve the original wrapping absolute-value/sign operations, including
    // INT_MIN, without C++ signed overflow.
    const auto magnitude=signed_bits(damage<0?0u-std::uint32_t(damage):std::uint32_t(damage));
    float minimum=float(magnitude)<1000.0f?0.2f:0.275f;
    if(c.attacker_present) {
        if(c.minimum_scaling>0 && c.minimum_scaling<=1 && minimum<c.minimum_scaling)minimum=c.minimum_scaling;
        if(c.reciprocal_capture && (c.attacker_categories&damage_respect_capture_minimum) &&
            c.capture_minimum<0 && c.capture_minimum>=-1)minimum=std::max(minimum,-c.capture_minimum);
        if((c.attacker_categories&damage_level3) ||
            (c.attacker_has_linked_entity && (c.victim_categories&damage_level3)))minimum=std::max(minimum,0.45f);
        if(c.attacker_flag25 && (c.attacker_categories&damage_level3_flag25))minimum=std::max(minimum,0.375f);
        if((c.attacker_categories&damage_level5) ||
            (c.attacker_flag25 && (c.attacker_categories&damage_level5_flag25)) ||
            (c.attacker_has_linked_entity && (c.victim_categories&damage_level5)))minimum=std::max(minimum,0.55f);
    }
    float scaling=std::max(minimum,c.scaling);
    if(c.victim_is_owner && c.point==1) {
        if(c.undizzy_limit>0 && c.undizzy>=c.undizzy_limit)
            scaling=std::max(minimum,(c.state_83==0?0.55f:0.45f)*scaling);
        if(c.state_16>1)scaling*=0.5f;
    }
    const auto scaled=truncate(float(magnitude)*scaling);
    return {damage<0?signed_bits(0u-std::uint32_t(scaled)):scaled,scaling};
}

}
