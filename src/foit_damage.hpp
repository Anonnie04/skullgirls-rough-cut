#pragma once

#include "foit_script.hpp"

namespace skullgirls {

// Inputs to FUN_0049dd80. Relation fields are engine pointers in the original;
// keep them explicit rather than deriving them from a character's move number.
struct FoitDamageContext {
    float scaling = 1;                 // victim 53
    float minimum_scaling = 0;         // active hit descriptor + 04
    float undizzy = 0, undizzy_limit = 240; // victim 26 and its default
    float point = 1;                   // victim 1b
    float state_16 = 0, state_83 = 0;
    float capture_minimum = 0;         // controller 78, negative minimum
    bool victim_is_owner = true;
    bool attacker_present = true;
    bool reciprocal_capture = false;
    bool attacker_has_linked_entity = false; // attacker + 3e8
    bool attacker_flag25 = false;
    std::uint32_t attacker_categories = 0, victim_categories = 0;
};

enum FoitDamageCategory : std::uint32_t {
    damage_respect_capture_minimum = 1,
    damage_level3 = 2,
    damage_level3_flag25 = 4,
    damage_level5 = 8,
    damage_level5_flag25 = 16,
    damage_no_combo_hit = 32
};

std::uint32_t foit_damage_categories(const FoitScriptState& state);
struct FoitDamageResult { std::int32_t damage = 0; float scaling = 1; };
FoitDamageResult foit_scale_damage(std::int32_t damage,const FoitDamageContext& context);

// FUN_0044e300 maps bit 2 of the third flag byte to frame+1c bit 4.
// The current hit's damage was calculated at contact. FUN_0049a7f0 advances the
// defender's counter before executing this frame's incoming script.
inline void foit_combo_record(unsigned& hits,FoitScriptState& victim,std::uint32_t flags,
                              std::uint32_t source_categories) {
    if(!(flags&0x40000u) || (source_categories&damage_no_combo_hit))return;
    if(++hits>2) {
        auto& scale=victim.variables[0x53];
        scale=std::max(.2f,scale.value_or(1.f)*.875f);
    }
}

// FUN_0049a7f0 settles capture damage between immediate record passes. The
// host may drain later, so retain the inputs before a subsequent record writes
// proration, changes move, or releases the victim.
struct FoitDamageRequest {
    unsigned damage = 0, move = 0;
    FoitScriptState source, victim;
    const FoitHit* descriptor = nullptr;
    const FoitMoveTable* definition = nullptr;
    // Native capture callbacks carry independent hit-count and signed damage
    // channels (entity slots 73 and 74). Legacy adapters retain their default.
    bool native_capture = false;
    unsigned capture_hits = 0;
    std::int32_t capture_damage = 0;
};

}
