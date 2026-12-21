#pragma once

#include "foit.hpp"
#include "move_categories.hpp"

#include <algorithm>
#include <memory>

namespace skullgirls {

struct FoitInputSample {
    std::uint8_t direction = 8;
    std::array<std::uint8_t, 15> buttons = {4,4,4,4,4,4,4,4,4,4,4,4,4,4,4};
};

using FoitInputHistory = std::array<FoitInputSample, 64>;

// Original palette numbers are one-based. Zero describes a non-character
// entity; its palette queries return zero. Colors retain the DDS BGRA order.
struct FoitScriptPalette {
    std::int32_t number = 0;
    SpriteBytes colors;
};

// A missing value means that the host has not implemented that engine variable.
struct FoitScriptState {
    // Native operand 0x11 follows entity + 0x2d8 (the opponent).
    // Immutable input keeps snapshots independent of later opponent updates.
    std::shared_ptr<const std::array<std::optional<float>, 0xb1>> opponent_variables;
    std::shared_ptr<const std::array<std::optional<bool>,128>> opponent_bits;
    std::optional<std::vector<std::uint32_t>> opponent_categories;
    void bind_opponent(const FoitScriptState& other) {
        opponent_variables=std::make_shared<const decltype(other.variables)>(other.variables);
        opponent_bits=std::make_shared<const decltype(other.bits)>(other.bits);
        opponent_categories=other.move_categories;
    }
    // Native entity +0x2e0: last contact, which may be a projectile rather
    // than the opposing point character. Immutable for rollback snapshots.
    std::shared_ptr<const FoitScriptState> last_contact;
    std::uint64_t last_contact_id=0;
    std::shared_ptr<const std::array<float,0xb1>> last_contact_defaults;
    std::vector<FoitExpression> contact_writes;
    std::vector<FoitExpression> opponent_writes;
    std::optional<bool> native_hit_pending;
    std::shared_ptr<const FoitScriptPalette> palette;
    std::vector<FoitNamedPoint> points;
    // FUN_0044d080 subtracts the layer offset before FUN_004971f0 adds
    // layer-offset minus origin: the combined point offset is -origin.
    std::array<std::int32_t,2> point_offset{};
    std::optional<std::vector<std::uint32_t>> move_categories;
    // Locked actions belong to an actor, even when the opponent uses the same table.
    MoveCategories locked;
    bool permits(const FoitMoveTable& table,unsigned target) const {
        return locked.tags.empty() || target>=table.categories.size() || !locked.matches(table.categories[target]);
    }
    std::array<std::optional<float>, 0xb1> variables{};
    std::array<std::optional<bool>, 128> bits{};
    std::array<std::optional<float>, 0xb1> team_variables{};
};

FoitInputSample foit_input_sample(unsigned direction, unsigned pressed, unsigned held, unsigned released);
std::optional<unsigned> match_foit_condition(const FoitCondition& condition, const FoitInputHistory& history,
                                             bool facing_right, const FoitScriptState& state,
                                             unsigned oldest_trigger = FoitInputHistory{}.size() - 1);

// FUN_0044e300 moves serialized bit 1 to record +0x1b bit 7.
// FUN_0049a7f0 copies the base bit and ANDs in enabled conditional records.
// This governs physical separation, independently of attack and hurt boxes.
template<class Matches>
bool foit_frame_pushes(const FoitMoveTable& table, unsigned move, unsigned record, Matches matches) {
    if (move>=table.animations.size() || !record || record>table.animations[move].size()) return true;
    const auto& frame=table.animations[move][record-1];
    constexpr unsigned push=2u;
    if (!(frame.serialized_flags & push)) return false;
    const auto disables=[&](const FoitFrameVariant& v) {
        return !(v.serialized_flags & push) && matches(v.condition);
    };
    if (std::any_of(frame.variants.begin(),frame.variants.end(),disables)) return false;
    if (move<table.tick_overrides.size()) {
        const auto& tick=table.tick_overrides[move];
        if (tick && !(tick->frame.serialized_flags & push) && matches(tick->condition)) return false;
        if (tick && std::any_of(tick->frame.variants.begin(),tick->frame.variants.end(),disables)) return false;
    }
    return true;
}
// Named sprite coordinates; transformed points are offsets, not absolute positions.
float foit_named_point(const FoitScriptState& state, std::uint32_t name, bool y, bool transformed);
// FUN_0049a7f0, including the native positive-zero stop result.
float foit_horizontal_drag(float velocity,float friction);
std::optional<bool> foit_palette_matches(const FoitScriptState& state, FoitOperand number,
                                         const FoitScriptState& variables);
inline bool capture_operand(FoitOperand operand) {
    return operand.flags==0x41 || operand.flags==0x60 || operand.flags==0x62;
}
inline bool contact_operand(FoitOperand operand) {
    return operand.flags==0x81 || operand.flags==0xa0 || operand.flags==0xa2;
}
void apply_foit_assignment(const FoitExpression& expression, FoitScriptState& state);
bool test_foit_expressions(const std::vector<FoitExpression>& expressions, const FoitScriptState& state);
void apply_foit_script(const std::vector<FoitExpression>& expressions, FoitScriptState& state,
                       const FoitScriptState& defaults);
// The capture relation is native entity + 0x2dc. Resolve sources before
// redirecting the destination, including default-value and bit operands.
void apply_foit_capture_expression(const FoitExpression& expression, FoitScriptState& state,
    const FoitScriptState& defaults, FoitScriptState* captured,
    const std::array<float, 0xb1>* captured_defaults = nullptr);
// FUN_0048bec0/0048c150 last-contact relation (+0x2e0). Related writes
// are evaluated immediately and queued for the host's actual source entity.
void apply_foit_contact_expression(const FoitExpression& expression,FoitScriptState& state,
    const FoitScriptState& defaults);
void apply_foit_opponent_expression(const FoitExpression& expression,FoitScriptState& state,
    const FoitScriptState& defaults);
// Capture pose selection and the camera use the same sprite-space point.
// The pose rotates this offset. Camera tracking only scales and mirrors it.
inline std::array<float,2> foit_capture_offset(const SpriteFrame* frame, int selector) {
    constexpr std::string_view names[]{"","Head","Shoulder","Hips","Knees","Feet","Victim"};
    if(!frame || selector<1 || selector>6)return {};
    const auto name=category_hash(names[selector]);
    for(const auto& point:frame->points)if(point.name==name)
        return {float(point.position[0]-frame->origin[0]),float(point.position[1]-frame->origin[1])};
    return {};
}

std::array<float,2> foit_capture_position(const FoitScriptState& controller,
    const FoitScriptState& victim,const SpriteFrame* attacker_frame,const SpriteFrame* victim_frame,
    float x,float y);

}
