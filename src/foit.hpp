#pragma once

#include "sprite_layer.hpp"

#include <optional>
#include <string>

namespace skullgirls {

using FoitBox = std::array<std::int32_t, 4>;
using WorldBox = std::array<std::int64_t, 4>;

// Unscaled world edges in engine order: upper Y, lower Y, left X, right X.
WorldBox foit_world_box(const FoitBox& box, std::int32_t x, std::int32_t y, bool facing_right);
bool foit_boxes_overlap(const WorldBox& a, const WorldBox& b);

struct FoitNamedPoint {
    std::uint32_t name;
    std::array<std::int32_t, 2> position;
};

struct SpriteFrame {
    std::uint8_t art_bank;
    std::array<std::optional<SpriteLayer>, 8> layers;
    std::array<std::int32_t, 2> origin;
    std::array<std::int32_t, 2> primary_layer_offset;
    std::array<std::array<std::int32_t, 2>, 8> layer_offsets{};
    std::array<std::vector<FoitBox>, 3> box_groups;
    std::vector<FoitNamedPoint> points;
};

std::vector<SpriteFrame> read_foit_frames(const SpriteBytes& foit, std::size_t main_art_size);

struct FoitOperand {
    std::uint8_t flags;
    std::uint32_t value;
};

struct FoitExpression {
    std::uint8_t opcode;
    bool comparison;
    FoitOperand left, right, destination;
};

struct FoitInputStep {
    std::array<std::uint8_t, 3> directions;
    std::array<std::uint8_t, 15> buttons;
    std::uint16_t hold;
    bool invert_direction;
    std::vector<FoitExpression> tests;
};

struct FoitCondition {
    std::uint16_t window, buffer;
    std::uint8_t flags;
    std::vector<FoitInputStep> steps;
    std::optional<FoitInputStep> reject;
};

struct FoitTransition {
    std::uint16_t target;
    FoitCondition condition;
};

struct FoitHit {
    std::uint16_t stun, stop, damage;
    std::uint8_t height, strength;
    float meter = 0; // Descriptor + 0x2c, published to victim slot 0x59.
    float minimum_scaling = 0; // Descriptor + 0x04, consumed by FUN_0049dd80.
    std::array<std::vector<FoitExpression>, 4> scripts;
    // FUN_00484500 fields previously skipped by the reader. The four
    // response bytes select hit/block/capture for standing and crouching.
    std::uint16_t chip = 0;
    std::uint8_t reaction = 0;
    std::uint32_t effect = 0;
    std::array<std::uint8_t,4> responses{};
    std::uint8_t flags = 0, extra_flags = 0;
    std::int16_t child_on_hit = -2; // Descriptor +0x0a; -2 disables the callback.
};

struct FoitSpawn {
    std::uint16_t child;
    std::int32_t x, y;
    std::uint8_t flags;
    std::vector<FoitExpression> script;
};

struct FoitFrameVariant {
    FoitCondition condition;
    std::optional<std::uint16_t> duration;
    std::vector<FoitExpression> script;
    std::optional<FoitHit> hit;
    bool clear_hit = false;
    std::vector<FoitSpawn> spawns;
    bool destroys_entity = false;
    std::uint8_t script_flags = 0;
    std::uint32_t serialized_flags = 0;
    std::vector<std::uint32_t> sounds;
    std::optional<std::uint8_t> draw_layer;
};

struct FoitAnimationFrame {
    std::array<std::uint16_t, 3> sprites;
    std::uint16_t ticks;
    std::vector<FoitExpression> script;
    std::vector<FoitFrameVariant> variants;
    std::optional<FoitHit> hit;
    bool clear_hit = false;
    std::vector<FoitSpawn> spawns;
    bool destroys_entity = false;
    std::uint8_t script_flags = 0;
    std::uint32_t serialized_flags = 0;
    std::vector<std::uint32_t> sounds;
    std::optional<std::uint8_t> draw_layer;
};

using FoitAnimation = std::vector<FoitAnimationFrame>;

struct FoitTickOverride {
    FoitCondition condition;
    FoitAnimationFrame frame;
};

// Move-indexed arrays describe one entity. Child entities share the root sprite table.
struct FoitMoveTable {
    // Assist commands in header order, paired with Assist_Called_DoAction.
    struct Assist {
        std::string name;
        std::uint16_t move;
        int offset;
    };
    std::vector<Assist> assists;
    // FUN_004927d0: definition +14, +18 and +1c. The group field is
    // an IPS group when group_reference is false, a reference otherwise.
    struct MoveMetadata {
        std::uint32_t group = 0;
        bool group_reference = false;
        std::uint8_t type = 0;
    };
    std::vector<MoveMetadata> metadata;
    const Assist* find_assist(const std::string& name) const {
        // Alternate input patterns can share a name. FUN_00450dd0 takes the first.
        for(const auto& assist:assists)if(assist.name==name)return &assist;
        return nullptr;
    }
    std::vector<FoitAnimation> animations;
    std::vector<std::vector<std::uint32_t>> categories;
    std::vector<std::uint16_t> successors;
    std::vector<std::vector<FoitTransition>> transitions;
    std::vector<std::vector<FoitExpression>> scripts;
    std::vector<std::string> names;
    std::vector<FoitMoveTable> children;
    std::array<float, 0xb1> initial_variables{};
    std::array<std::vector<FoitExpression>,3> entity_scripts;
    std::string entity_name;
    std::vector<std::optional<FoitTickOverride>> tick_overrides;
    // Entity bounds at +0x360 in FUN_004927d0, in local FOIT box order.
    FoitBox camera_bounds{};
    // FUN_004927d0 stores the default at +0x373. A record can override it.
    std::uint8_t draw_layer = 4;
};

struct FoitAnimationAsset : FoitMoveTable {
    std::vector<SpriteFrame> sprites;
};

// Reads the visual timelines in version 9 FOIT files.
FoitAnimationAsset read_foit_animation_asset(const SpriteBytes& foit, std::size_t main_art_size,
                                             bool read_children = false);

bool is_versioned_foit(const SpriteBytes& foit);
SpriteBytes read_dds_palette(const SpriteBytes& dds);
SpriteBytes read_legacy_palette(const SpriteBytes& foit);
std::vector<std::uint32_t> read_foit_palette_line_colors(const SpriteBytes& foit);

class SpritePaletteLookup {
public:
    explicit SpritePaletteLookup(const SpriteBytes& palette);
    std::uint32_t argb(std::uint8_t index, std::uint8_t shade) const
    {
        return colors_[unsigned(index) * 256 + shade];
    }

private:
    std::vector<std::uint32_t> colors_;
};

SpriteBytes colorize_sprite_with_palette(const SpriteBytes& pixels, const SpriteBytes& palette);
SpriteBytes colorize_sprite(const SpriteBytes& pixels, const SpriteBytes& palette_dds);
void composite_sprite_rgba(SpriteBytes& base, const SpriteBytes& overlay);

}
