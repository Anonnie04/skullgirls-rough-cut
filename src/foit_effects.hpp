#pragma once

#include <memory>
#include <functional>

#include "foit_script.hpp"
#include "foit_damage.hpp"
#include "stage_shake.hpp"

#include <algorithm>
#include <cmath>
#include <cstring>

namespace skullgirls {

// A live timeline contains several entity contexts. Keep that storage off the
// Windows stack while preserving value semantics for Training save states.
template<class T> class FoitPlaybackState {
    std::unique_ptr<T> value;
public:
    FoitPlaybackState() = default;
    FoitPlaybackState(const FoitPlaybackState& other) : value(other ? std::make_unique<T>(*other) : nullptr) {}
    FoitPlaybackState(FoitPlaybackState&&) noexcept = default;
    FoitPlaybackState& operator=(const FoitPlaybackState& other) {
        if (this != &other) value = other ? std::make_unique<T>(*other) : nullptr;
        return *this;
    }
    FoitPlaybackState& operator=(FoitPlaybackState&&) noexcept = default;
    explicit operator bool() const { return bool(value); }
    T& operator*() { return *value; }
    const T& operator*() const { return *value; }
    T* operator->() { return value.get(); }
    const T* operator->() const { return value.get(); }
    T& emplace() { value = std::make_unique<T>(); return *value; }
    void reset() { value.reset(); }
};

struct FoitVisualRequest {
    unsigned effect = 0;
    const FoitSpawn* spawn = nullptr;
    float x = 0, y = 0, parameter = 0;
    bool attached = false;
    FoitScriptState parent;
    std::optional<FoitScriptState> owner;
    // Hit-triggered callbacks synthesize a spawn record. Own it so queued
    // requests and rollback copies never keep a pointer to a stack record.
    std::shared_ptr<const FoitSpawn> owned_spawn;
    std::optional<std::array<float,2>> spawn_position;
    // Table-owned script that runs after this immediate birth.
    const std::vector<FoitExpression>* after_birth = nullptr;
};

// Presentation commands execute even in records skipped by the animation's
// immediate-frame flag. The fighter and the effects keep independent clocks.
struct FoitVisualState {
    float freeze = 0;
    float super_mode = 0;
    int source = -1;
    unsigned next_record = 0;
    unsigned buffered_buttons = 0, buffer_ticks = 0;
    std::vector<FoitVisualRequest> pending;
    std::vector<std::pair<std::uint32_t, FoitScriptState>> pending_sounds;
    StageShakeRequest stage_shake;
    void sound(const std::vector<std::uint32_t>& ids, const FoitScriptState& context) {
        for (auto id : ids) if (pending_sounds.size() < 128) pending_sounds.emplace_back(id, context);
    }

    void enter(const FoitAnimationFrame& frame, const FoitScriptState& context,
               const FoitInputHistory& inputs, bool facing_right) {
        auto state = context;
        state.variables[0x3f] = 0.f;
        state.variables[0x47] = freeze;
        state.variables[0x48] = super_mode;
        state.variables[0x6b] = state.variables[0x6c] = state.variables[0x6d] = 0.0f;
        state.variables[0x6e] = 0.0f;
        const auto apply = [&](const auto& script) {
            for (const auto& expression : script) {
                const auto slot = expression.destination.value;
                if (expression.destination.flags==1 && slot==0x3f) {
                    apply_foit_assignment(expression,state);
                    stage_shake.add(state.variables[0x3f].value_or(0));
                }
                if (expression.destination.flags == 1 && (slot == 0x47 || slot == 0x48 || (slot >= 0x6b && slot <= 0x6e)))
                    apply_foit_assignment(expression, state);
            }
        };
        const auto spawn = [&](const auto& entries) {
            for (const auto& entry : entries) pending.push_back({0, &entry, 0, 0, 1, false, context});
        };
        sound(frame.sounds, context);
        apply(frame.script);
        spawn(frame.spawns);
        for (const auto& variant : frame.variants) {
            if (!match_foit_condition(variant.condition, inputs, facing_right, context)) continue;
            sound(variant.sounds, context);
            apply(variant.script);
            spawn(variant.spawns);
        }
        freeze = state.variables[0x47].value_or(0.0f);
        super_mode = state.variables[0x48].value_or(0.0f);
        const auto id = state.variables[0x6b].value_or(0.0f);
        if (id > 0 && std::isfinite(id)) {
            const float parameter = state.variables[0x6e].value_or(0.0f);
            pending.push_back({static_cast<unsigned>(id > 1000 ? id - 1000 : id), nullptr,
                state.variables[0x6c].value_or(0), state.variables[0x6d].value_or(0),
                parameter, id > 1000, context});
        }
    }

    void enter_records(const FoitMoveTable& table, unsigned move, unsigned through,
                       const FoitScriptState& state, const FoitInputHistory& inputs, bool facing) {
        if (source != int(move) || (through != unsigned(-1) && through + 1 < next_record)) {
            source = int(move);
            next_record = 0;
        }
        const auto& frames = table.animations.at(move);
        while (next_record < frames.size() && next_record <= through)
            enter(frames[next_record++], state, inputs, facing);
    }
};

// FUN_0049e400 compares the two team slots and the low four bits of 8f.
inline bool foit_contact_allowed(bool same_team,unsigned attack_flags,unsigned target_flags) {
    return same_team ? (attack_flags&1u) || (target_flags&2u) :
        !(attack_flags&4u) && !(target_flags&8u);
}

// FUN_0049e470, 49ecbf..49ed08. The low byte of the current
// protection mask is compared with the entire attack class byte.
// Bit 5 also excludes a source with nonzero projectile slot 90.
inline bool foit_contact_protected(float protection,unsigned attack,float projectile=0) {
    const auto mask=protection>=-2147483648.f && protection<2147483648.f ?
        std::uint8_t(std::int32_t(protection)) : 0;
    return (mask&attack)!=0 || ((mask&0x20u) && projectile!=0);
}

struct FoitHorizontalStep {
    float displacement;
    float correction;
};

// 0049c840 computes the excess from the projected integer box and then
// subtracts it from the displacement. Directly clamping the origin loses
// a rounding step that affects diagonal floor intersections.
inline FoitHorizontalStep foit_horizontal_step(const WorldBox& box, float dx, float low, float high) {
    float correction=0;
    if(float(box[3])+dx>=high) {
        const float excess=(float(box[3])+dx)-high;
        dx-=excess;
        correction-=excess;
    }
    if(float(box[2])+dx<=low) {
        const float excess=low-(float(box[2])+dx);
        dx+=excess;
        correction+=excess;
    }
    return {dx,correction};
}

// Flat stage segment from 0049c840. On first contact the original clips
// both axes to the intersection. A fighter already on that segment keeps
// moving horizontally. The origin may be below the floor during an attack.
struct FoitFloorStep {
    float horizontal;
    float height;
    bool contact;
};

inline FoitFloorStep foit_floor_step(float y, float dx, float dy, float offset, bool supported,
                                      float floor = 0.f, std::optional<float> absolute_origin = {},
                                      float* absolute_result = nullptr) {
    // 0049c840 stores the final sum at world height. Subtracting
    // BottomClearance before the sum can leave a spurious gap on the
    // next tick, e.g. Double's 15-unit descent at horizontal speed 20.
    const float origin = absolute_origin.value_or(y + floor);
    const float bottom = origin + offset;
    bool contact = supported && bottom <= floor && dy <= 0;
    if (dy < 0) {
        if (contact) {
            dy = 0;
        } else {
            // 004b6020 normalizes the travel vector before calculating
            // the fraction. Keep both divisions for single-precision replay.
            const float length = std::sqrt(dx * dx + dy * dy);
            if (length > 0) {
                const float fraction = (floor - std::max(floor, bottom)) / (dy / length) / length;
                if (fraction <= 1.0f) {
                    dx *= fraction;
                    dy *= fraction;
                    contact = true;
                }
            }
        }
    }
    if (origin + dy + offset <= floor) {
        dy = floor - bottom;
        contact = true;
    }
    const float world = origin + dy;
    if(absolute_result)*absolute_result=world;
    return {dx, world - floor, contact};
}

// These links live outside each character's numeric locomotion range.
// Blockstun, pushblock and their dispatchers have separate contact state.
inline bool guard_motion(const FoitMoveTable& table, unsigned target) {
    if (target >= table.names.size()) return false;
    const std::string_view name = table.names[target];
    if (name.size() < 3 || name[1] != '.') return false;
    const auto motion = name.substr(2);
    return motion == "PreBlock" || motion == "BlockIdle" || motion == "BlockIdle_AfterBlockstun" ||
           motion == "PostBlock" || motion == "PostBlock_Recovery";
}

enum class MotionEntry { current, successor, recovery, recovery_after_timers, successor_after_timers };

// Tracks one running entity's move, pose, variables, and visual requests.
struct FoitEffectPlayback {
    const FoitMoveTable* root = nullptr;
    const FoitMoveTable* table = nullptr;
    unsigned move = 0, record = 0, ticks = 0, pose = 0;
    std::uint8_t draw_layer = 4;
    FoitScriptState state, defaults;
    std::optional<float> owner_default_life;
    // Index in the immutable root table, independent of later owner commands.
    std::optional<unsigned> challenge_origin;
    std::shared_ptr<const FoitScriptState> pending_owner_signal;
    FoitVisualState visual;
    float x = 0, y = 0, offset_x = 0, offset_y = 0;
    bool facing_right = true, alive = true, generic = false;
    bool forward_team_meter=false; // Native child writes to its owner team.
    bool script_facing_positions = false;
    bool native_point_attachments = false;
    bool floor_collision = false;
    std::optional<float> contact_height;
    // Preserve the engine's world coordinate across linked-grab updates.
    // Rebuilding it from a height below the floor can discard low bits.
    std::optional<float> linked_world_y;
    bool preserve_world_velocity_on_turn = false;
    bool consume_immediate_ticks = false;
    bool rescan_immediate_links = false;
    bool team_stage_records = false;
    bool team_supported = false;
    bool check_command_locks = false;
    bool persistent_owner = false;
    bool independent_owner = false;
    bool initialize_before_links = false;
    // Presentation and locomotion use the original live record evaluator.
    // Fighter adapters integrate separately after their input/collision work.
    bool authored_timeline = false;
    unsigned movement_first = 0, movement_end = 0;
    static constexpr std::array<unsigned,5> timer_slots{0x80,0x81,0x82,0x89,0x8a};
    // Transient clock input for an immediate point-command handoff. The
    // next authored update overwrites it before another handoff can use it.
    std::array<float,5> before_timer_tick{};
    bool combat_entity = false;
    // Inherited from the actual spawner for the current super flash only.
    bool spawned_during_caster_flash = false;
    unsigned record_duration = 0;
    FoitInputHistory inputs;
    std::optional<bool> input_facing;
    std::size_t side = 0, palette_slot = 0;
    std::uint64_t owner_instance = 0;
    std::uint64_t entity_id = 0, spawner_id = 0;
    std::optional<FoitScriptState> spawner;
    std::optional<std::array<float, 2>> attachment_position;
    // A contact-time capture scan may defer its displacement until the
    // normal stage pass. This is a delta, unlike the carrier origin above.
    std::optional<std::array<float, 2>> deferred_capture_step;
    const FoitHit* hit = nullptr;
    bool hit_resolved = false;
    // A helper and a point can both overlap a single descriptor. Keep
    // their contact history independent and include it in snapshots.
    struct PointContact {
        const FoitHit* descriptor=nullptr;
        std::uint64_t instance=0;
        std::size_t slot=0;
    };
    std::array<PointContact,2> point_contacts{};
    std::vector<std::uint64_t> helper_contacts;
    bool contacted_helper(std::uint64_t id) const {
        return std::find(helper_contacts.begin(),helper_contacts.end(),id)!=helper_contacts.end();
    }
    void report_helper_contact(std::uint64_t id) {
        helper_contacts.push_back(id);
        state.variables[1]=value(1)+1;
        state.variables[3]=value(3)+1;
    }
    bool hit_owner=false;
    unsigned hit_stop = 0;
    FoitScriptState opponent;
    FoitScriptState capture_state;
    bool captured_target = false;
    bool independent_capture_damage = false;
    // FUN_0049a7f0 flag 0x200 claims the owner's last captured victim.
    // Immutable context survives root release, child creation and rollback.
    std::shared_ptr<const FoitScriptState> inherited_capture;
    bool capture_claimed=false;

    float capture_release_pose = 0;
    const std::array<float, 0xb1>* captured_defaults = nullptr;
    unsigned capture_damage = 0;
    std::vector<FoitDamageRequest> capture_damage_requests;
    std::vector<FoitExpression> parent_writes;
    std::vector<FoitExpression> spawner_writes;
    std::uint32_t random_state = 0x9e3779b9u;

    void descriptor(const FoitAnimationFrame& frame) {
        if (frame.clear_hit) hit = nullptr;
        if (frame.hit) { hit = &*frame.hit; hit_resolved = hit_owner = false; helper_contacts.clear(); }
    }

    void report_contact(bool blocked,bool point=true) {
        if(point)hit_resolved = true;
        // The strike increments the contact counters. Only an incoming
        // script writing through 0xA0 sets local flags such as Peacock's
        // j.HK flag 1. Other multi-hit children keep their existing flags.
        const unsigned slot = blocked ? 2 : 1;
        state.variables[slot] = value(slot) + 1;
        state.variables[3] = value(3) + 1;
    }

    float value(unsigned slot) const { return state.variables[slot].value_or(0.0f); }
    // Only a move restriction still held by a living child should survive
    // a fresh fighter playback. Read the owner's command tests once at
    // handoff. Local counters and temporary attack flags stay on the old move.
    using CommandFlags=std::array<bool,128>;
    static std::size_t flag_index(const FoitOperand& field) {
        float v;
        std::memcpy(&v,&field.value,sizeof(v));
        constexpr auto limit=std::tuple_size<CommandFlags>::value;
        return v>=0 && v<limit && v==std::trunc(v)?std::size_t(v):limit;
    }
    static CommandFlags pending_commands(const FoitMoveTable& root,const FoitScriptState& saved) {
        CommandFlags pending{};
        const auto stand=std::find(root.names.begin(),root.names.end(),"Stand");
        const std::size_t source=stand-root.names.begin();
        if(stand==root.names.end() || source>=root.transitions.size())return pending;
        for(const auto& link:root.transitions[source])for(const auto& step:link.condition.steps)
            for(const auto& test:step.tests)for(const auto& field:{test.left,test.destination}) {
                if(field.flags!=0x20)continue;
                const auto bit=flag_index(field);
                if(bit<pending.size() && saved.bits[bit].value_or(false))pending[bit]=true;
            }
        return pending;
    }
    void restore_owner_commands(const CommandFlags& pending,FoitScriptState& owner) const {
        if(!alive || !combat_entity || !table || table==root)return;
        const auto inspect=[&](const auto& script) {
            for(const auto& op:script) {
                // 0x28 addresses the owner. 0xb0 addresses the spawner,
                // which is the fighter only for a direct child.
                if(op.comparison || op.left.flags || op.left.value ||
                   (op.destination.flags!=0x28 && (op.destination.flags!=0xb0 || spawner)))continue;
                const auto bit=flag_index(op.destination);
                if(bit>=pending.size() || !pending[bit])continue;
                // Fukua's returning fireball uses a conditional assignment.
                if(op.opcode==0x0e) {
                    const auto which=flag_index(op.right);
                    if(op.right.flags!=0x20 || which>=state.bits.size() || !state.bits[which].value_or(false))continue;
                } else if(op.opcode!=1)continue;
                owner.bits[bit]=true;
            }
        };
        const auto frame=[&](const auto& f) {
            inspect(f.script);
            for(const auto& v:f.variants)inspect(v.script);
        };
        for(const auto& script:table->scripts)inspect(script);
        for(const auto& clip:table->animations)for(const auto& f:clip)frame(f);
        for(const auto& tick:table->tick_overrides)if(tick)frame(tick->frame);
    }

    // An off-camera combat child can still own the final write to its
    // fighter or to another child. For example, each member of Dahlia's
    // brigade decrements the tracker after flying above the stage.
    bool pending_owner_write() const {
        if(!combat_entity || !table || move>=table->animations.size())return false;
        const auto& clip=table->animations[move];
        const auto writes=[](const auto& script) {
            return std::any_of(script.begin(),script.end(),[](const auto& op) {
                if(op.comparison)return false;
                switch(op.destination.flags) {
                case 9: case 0x28: case 0x2a:
                case 0x91: case 0xb0: case 0xb2: return true;
                default:return false;
                }
            });
        };
        if(move<table->scripts.size() && writes(table->scripts[move]))return true;
        // A self-successor still owns its next iteration. Reaching the
        // displayed clip end cannot discard a living manager's writes.
        const auto first=table->successors[move]==move?std::size_t(0):std::size_t(record);
        for(std::size_t i=first;i<clip.size();++i) {
            if(writes(clip[i].script))return true;
            for(const auto& v:clip[i].variants)if(writes(v.script))return true;
        }
        return false;
    }

    bool intercepts_projectiles() const {
        return combat_entity && table!=root && (unsigned(value(0x8f))&0x40000u);
    }
    std::uint32_t texture() const {
        const float number = value(0x50);
        std::uint32_t bits;
        std::memcpy(&bits, &number, sizeof(bits));
        return bits;
    }

    void initialize(const FoitMoveTable& definition) {
        table = &definition;
        state.runtime_entity = true;
        draw_layer = definition.draw_layer;
        // Ordinary effects have no player palette context. Root character
        // proxies supply their owning player's palette after initialization.
        static const auto no_palette = std::make_shared<const FoitScriptPalette>();
        state.palette = no_palette;
        state.voice_choice = 0;
        for (unsigned i = 0; i < state.variables.size(); ++i) state.variables[i] = definition.initial_variables[i];
        for (auto& bit : state.bits) bit = false;
        defaults = state;
    }

    // Resolve reads from related entities before passing the operation to the local evaluator.
    FoitExpression bind(FoitExpression expression, const FoitScriptState& parent) const {
        if(authored_timeline && table==root)for(auto* item:{&expression.left,&expression.right,&expression.destination}) {
            if(item->flags==9)item->flags=1;
            else if(item->flags==0x28 || item->flags==0x2a)item->flags &= ~8u;
        }
        // Read the owner's default before binding its current value. Blood
        // collection uses this cap after each incremental health write.
        // KitePoseImposter restores its spawner's default gravity.
        // A direct entrance prop has the root fighter as its spawner.
        if(!expression.comparison && expression.opcode==8 &&
           (expression.left.flags==9 || (authored_timeline && table!=root && !spawner &&
            expression.left.flags==0x91)) &&
           root && expression.left.value<root->initial_variables.size()) {
            expression.opcode=1;
            const float value=expression.left.value==0x40 && owner_default_life ?
                *owner_default_life : root->initial_variables[expression.left.value];
            expression.left={0,0};std::memcpy(&expression.left.value,&value,sizeof(value));
            expression.right={0,0};
        }
        const auto palette_flags = expression.left.flags;
        const auto* palette_source = palette_flags == 9 ? (table==root?&state:&parent) : palette_flags == 0x91 ? (spawner ? &*spawner : &parent) :
            palette_flags == 0x11 ? &opponent : palette_flags == 1 ? &state : nullptr;
        if((expression.opcode==0x28||expression.opcode==0x29||expression.opcode==0x2c||expression.opcode==0x2d)&&expression.right.flags==0x24) {
            const auto flags=expression.left.flags;
            const auto* source=flags==9?&parent:flags==0x91?(spawner?&*spawner:&parent):flags==0x11?&opponent:flags==1?&state:nullptr;
            if(source) {
                const float number=foit_named_point(*source,expression.right.value,
                    expression.opcode==0x29||expression.opcode==0x2d,
                    expression.opcode==0x28||expression.opcode==0x29);
                // The original lookup returns its zero point when the current
                // sprite has no matching tag; do not retain a previous pose.
                expression.opcode=1;expression.left.flags=0;std::memcpy(&expression.left.value,&number,4);expression.right={0,0};
            }
        }
        const bool category_test=expression.comparison && (expression.opcode==0x20 || expression.opcode==0x21);
        const bool category_value=!expression.comparison && (expression.opcode==0x26 || expression.opcode==0x27);
        if(category_test || category_value) {
            const auto flags=expression.left.flags;
            const auto* source=flags==9?&parent:flags==0x91?(spawner?&*spawner:&parent):
                flags==0x11?&opponent:flags==0x41&&captured_target?&capture_state:
                flags==0x81?state.last_contact.get():flags==1?&state:nullptr;
            const auto hash=category_test?expression.destination:expression.right;
            const auto found=source?foit_category_matches(*source,expression.left,hash,state):std::nullopt;
            if(found) {
                bool result=*found;
                if(expression.opcode==0x21 || expression.opcode==0x27)result=!result;
                const float number=result?1.0f:0.0f;std::uint32_t bits;std::memcpy(&bits,&number,4);
                expression.left={0,bits};expression.right={0,0};
                if(category_test){expression.opcode=0x12;expression.destination={0,0x3f800000};}
                else expression.opcode=1;
            }
        }
        const auto operand = [&](FoitOperand item) {
            if (captured_target && item.flags == 0x41 && item.value < capture_state.variables.size() && capture_state.variables[item.value]) {
                const float number = *capture_state.variables[item.value];
                item.flags = 0;
                std::memcpy(&item.value, &number, sizeof(number));
                return item;
            }
            const auto& context = item.flags == 0x11 ? opponent : item.flags == 0x91 && spawner ? *spawner : parent;
            if ((item.flags == 9 || item.flags == 0x11 || item.flags == 0x19 || item.flags == 0x91 ||
                 (item.flags==0x13 && table && table->entity_name=="DOUBLE_FORTUNEHEAD")) &&
                item.value < context.variables.size() && context.variables[item.value]) {
                const float number = *context.variables[item.value];
                item.flags = 0;
                std::memcpy(&item.value, &number, sizeof(number));
            } else if ((captured_target && (item.flags == 0x60 || item.flags == 0x62)) || item.flags == 0x30 || item.flags == 0x32 || item.flags == 0x28 || item.flags == 0x2a ||
                       item.flags == 0x38 || item.flags == 0xb0 || item.flags == 0xb2) {
                float index;
                std::memcpy(&index, &item.value, sizeof(index));
                const auto& context = (item.flags == 0x60 || item.flags == 0x62) ? capture_state :
                    (item.flags == 0x30 || item.flags == 0x32) ? opponent : (item.flags == 0xb0 || item.flags == 0xb2) && spawner ? *spawner : parent;
                if (index >= 0 && index < 96 && std::trunc(index)==index && context.bits[unsigned(index)]) {
                    const float number = *context.bits[unsigned(index)] ? 1.0f : 0.0f;
                    item.flags = 0;
                    std::memcpy(&item.value, &number, sizeof(number));
                }
            }
            return item;
        };
        expression.left = operand(expression.left);
        expression.right = operand(expression.right);
        if (expression.comparison) expression.destination = operand(expression.destination);
        if ((expression.opcode == 0x32 || expression.opcode == 0x36 ||
             (expression.opcode == 0x2f && !expression.comparison)) && palette_source) {
            const auto number=expression.comparison ? expression.destination : expression.right;
            const auto result = expression.opcode==0x32 ? foit_palette_matches(*palette_source,number,state) :
                expression.opcode==0x36 ? foit_voice_matches(*palette_source,number,state) :
                foit_team_category(*palette_source,number,state);
            if (result) {
                expression.left = {0, *result ? 0x3f800000u : 0u};
                expression.right = {0, 0};
                if (expression.comparison) { expression.opcode = 0x12; expression.destination = {0, 0x3f800000u}; }
                else expression.opcode = 1;
            } else {
                // Missing related context must not fall back to this child's palette.
                expression.left = {0xff, 0};
            }
        }
        return expression;
    }

    void apply(const std::vector<FoitExpression>& script, FoitScriptState parent, bool raw_position=false,
               std::uint32_t* match_random=nullptr) {
        const auto previous_facing=value(0x38);
        for (const auto& original : script) {
            if(original.destination.flags==0x11 || original.destination.flags==0x30 || original.destination.flags==0x32) {
                state.bind_opponent(opponent);
                apply_foit_opponent_expression(original,state,defaults);
                if(state.opponent_bits)opponent.bits=*state.opponent_bits;
                if(state.opponent_variables)opponent.variables=*state.opponent_variables;
                continue;
            }
            if((contact_operand(original.left)||contact_operand(original.right)||contact_operand(original.destination)) &&
               !capture_operand(original.left)&&!capture_operand(original.right)&&!capture_operand(original.destination)) {
                apply_foit_contact_expression(original,state,defaults);continue;
            }
            if (original.opcode==0x19 || original.opcode==0x1a ||
                capture_operand(original.left) || capture_operand(original.right) || capture_operand(original.destination)) {
                // Resolve self/parent operands in this child, then execute the
                // capture operation before the next authored expression.
                auto expression = original;
                const auto related = [&](FoitOperand operand) {
                    if (capture_operand(operand)) return operand;
                    FoitExpression probe{1,false,operand,{0,0},{1,0x7f}};
                    return bind(probe,parent).left;
                };
                expression.left=related(expression.left);expression.right=related(expression.right);
                apply_foit_capture_expression(expression,state,defaults,
                    captured_target?&capture_state:nullptr,captured_defaults);
                continue;
            }
            // Palette-number binding consumes its numeric argument. Resolve
            // the host's random operand first, then bind the entity query.
            const bool palette_query = !original.comparison && original.opcode == 0x32;
            auto expression = palette_query ? original : bind(original, parent);
            for (auto* operand : {&expression.left, &expression.right}) {
                if (operand->flags != 4) continue;
                float limit;
                std::memcpy(&limit, &operand->value, sizeof(limit));
                float number;
                if (match_random || (authored_timeline && table && table == root && table->entity_name == "Filia" &&
                    (move == 518 || move == 524))) {
                    // 0048be70 uses one 15-bit draw. Successive projectiles
                    // share the match stream. Isolated intro playback keeps
                    // its own seeded state.
                    auto& rng=match_random ? *match_random : random_state;
                    rng = rng * 0x41c64e6du + 0x3039u;
                    number = std::trunc(limit * float((rng >> 16) & 0x7fffu) / 32768.f);
                } else {
                    random_state ^= random_state << 13;
                    random_state ^= random_state >> 17;
                    random_state ^= random_state << 5;
                    number = std::trunc(limit * float(random_state & 0xffffffu) / 16777216.0f);
                }
                operand->flags = 0;
                std::memcpy(&operand->value, &number, sizeof(number));
            }
            if (palette_query) expression = bind(expression, parent);
            if(forward_team_meter&&!expression.comparison&&expression.destination.flags==0x19&&expression.destination.value==0x42) {
                for(auto* item:{&expression.left,&expression.right})
                    if(item->flags==1&&item->value<state.variables.size()&&state.variables[item->value]) {
                        const float number=*state.variables[item->value];item->flags=0;std::memcpy(&item->value,&number,4);
                    }
                parent_writes.push_back(expression);apply_foit_assignment(expression,parent);
                parent.variables[0x42]=parent.team_variables[0x42];continue;
            }
            // At JumpLand_Recovery_F the rider signals the active
            // point through the opponent's target (0048BEC0).
            if (!expression.comparison && authored_timeline && table &&
                table->entity_name == "BLACKDAHLIA_INTRO_CAR_IMPOSTOR" &&
                expression.destination.flags == 0x38)
                expression.destination.flags = 0x28;
            if (!expression.comparison && (expression.destination.flags == 9 || expression.destination.flags == 0x91 || expression.destination.flags == 0x28 ||
                expression.destination.flags == 0x2a || expression.destination.flags == 0xb0 || expression.destination.flags == 0xb2)) {
                // Resolve child operands now; the caller commits these owner handshakes
                // before advancing the next child or collecting a nested spawn.
                for (auto* operand : {&expression.left, &expression.right}) {
                    if (operand->flags == 1 && operand->value < state.variables.size() && state.variables[operand->value]) {
                        const float number = *state.variables[operand->value];
                        operand->flags = 0;
                        std::memcpy(&operand->value, &number, sizeof(number));
                    } else if(operand->flags==0x20 || operand->flags==0x22) {
                        float index;std::memcpy(&index,&operand->value,sizeof(index));
                        if(index>=0&&index<state.bits.size()&&std::trunc(index)==index&&state.bits[unsigned(index)]) {
                            const float number=*state.bits[unsigned(index)]?1.0f:0.0f;
                            operand->flags=0;std::memcpy(&operand->value,&number,sizeof(number));
                        }
                    }
                }
                const bool to_spawner = (expression.destination.flags == 0x91 || expression.destination.flags == 0xb0 ||
                    expression.destination.flags == 0xb2) && spawner.has_value();
                expression.destination.flags = (expression.destination.flags & 0x20) ? (expression.destination.flags & 0x22) : 1;
                (to_spawner ? spawner_writes : parent_writes).push_back(expression);
                apply_foit_assignment(expression,to_spawner?*spawner:parent);
                continue;
            }
            if (!expression.comparison && expression.opcode == 1 && expression.destination.flags == 1 &&
                expression.destination.value == 0x50 && expression.left.flags == 0x24) {
                float hash;
                std::memcpy(&hash, &expression.left.value, sizeof(hash));
                state.variables[0x50] = hash;
            } else {
                const float previous_x = value(0xa0);
                // Binding converts the spawner's X to a literal. Its signed
                // offset is still local to the arriving actor (Float Down).
                if (authored_timeline && script_facing_positions && value(0x38)<0 &&
                    expression.destination.flags==1 && expression.destination.value==0xa0 &&
                    original.left.flags==0x91 && original.left.value==0xa0 &&
                    (expression.opcode==2 || expression.opcode==3))
                    expression.opcode = expression.opcode==2 ? 3 : 2;
                apply_foit_script({expression}, state, defaults);
                if (!raw_position && (script_facing_positions ? value(0x38)<0 : !facing_right) &&
                    expression.destination.flags == 1 && expression.destination.value == 0xa0 &&
                    expression.left.flags == 1 && expression.left.value == 0xa0 &&
                    (expression.opcode == 2 || expression.opcode == 3))
                    state.variables[0xa0] = previous_x - (value(0xa0) - previous_x);
            }
        }
        const auto flags=unsigned(value(0x8f));
        if(flags&0x200u){
            state.variables[0x8f]=float(flags&~0x200u);
            if(inherited_capture){capture_state=*inherited_capture;captured_target=true;capture_claimed=true;
                state.variables[0x09]=1.0f;inherited_capture.reset();}
        }
        // Same facing-change velocity remap used by CerebellaPlayback::apply.
        // Squigly's tail head faces its owner while extending away from them.
        if(preserve_world_velocity_on_turn && value(0x38)!=previous_facing) {
            state.variables[0x9e]=-value(0x9e);facing_right=value(0x38)>0;
        }
        if (captured_target && !independent_capture_damage && value(0x73) != 0 && value(0x74) > 0) {
            const auto damage=static_cast<unsigned>(value(0x74));
            capture_damage_requests.push_back({damage,move,state,capture_state,hit,table});
            capture_damage += damage;
            state.variables[0x73] = 0.0f;
        }
        if(captured_target && value(0x6f)<0)capture_release_pose=value(0x6f);
    }

    void start(unsigned target) {
        if(persistent_owner) {
            // FUN_0049cdf0 runs for every move entry, including self loops.
            // The descriptor survives until a record clears or replaces it.
            // Bite installs its hit before entering the Bite_Loop lunge.
            hit_resolved=false;
        }
        state.category_definitions = table && (combat_entity || table == root) ? &table->categories : nullptr;
        state.enter_move(target, defaults, move);
        move = target;
#ifdef SKULLGIRLS_FOIT_MOVE_OBSERVER
        SKULLGIRLS_FOIT_MOVE_OBSERVER(state,target);
#endif
        if(table && move<table->categories.size())state.move_categories=table->categories[move];
        record = ticks = 0;
        record_duration = 0;
    }

    bool matches(FoitCondition condition, const FoitScriptState& parent) const {
        for (auto& step : condition.steps)
            for (auto& test : step.tests) test = bind(test, parent);
        if (condition.reject)
            for (auto& test : condition.reject->tests) test = bind(test, parent);
        return match_foit_condition(condition, inputs, input_facing.value_or(facing_right), state).has_value();
    }

    static bool returns_intro_timer(const FoitSpawn& spawn) {
        return std::any_of(spawn.script.begin(), spawn.script.end(), [](const auto& op) {
            return !op.comparison && op.destination.flags == 0x91 && op.destination.value == 0x81;
        });
    }

    void advance_authored(FoitScriptState parent, bool integrate_motion = true, float floor = 0.f,
                          std::optional<std::array<float,2>> horizontal_limits = {},
                          std::uint32_t* match_random=nullptr, MotionEntry entry=MotionEntry::current,
                          std::array<float,2>* linked_step=nullptr,
                          std::optional<std::array<float,2>> carrier_origin={},
                          const std::function<void()>& on_capture_record={}) {
        if(table!=root)state.team_categories=parent.team_categories;
        const auto permitted=[&](unsigned target){
            if(check_command_locks && !state.permits(*table,target))return false;
            return !movement_end || (target>=movement_first && target<movement_end) || guard_motion(*table, target);
        };
        if(move<table->categories.size())state.move_categories=table->categories[move];
        // FUN_00499980 tests links before advancing the record clock;
        // FUN_0049a7f0 reevaluates conditional record data every tick.
        if (table==root) {
            state.variables[0xa0]=x;
            state.variables[0xa1]=y;
        }
        // FUN_0049c840 tests the entity origin plus the signed ground
        // offset (+238). Landing links need the incoming velocity and
        // contact from the same tick, before start() clears that offset.
        const float origin_x = x, origin_y = y;
        const float floor_y = floor_collision ? -value(0x8e) : 0.0f;
        // On attack expiry the point already sampled support before
        // start() cleared 8e. Immediate movement records keep that sample
        // until the next integration, even with an origin below zero.
        const bool recovering = entry == MotionEntry::recovery || entry == MotionEntry::recovery_after_timers;
        const bool on_floor = team_stage_records ? team_supported : recovering ? value(5) != 0.f :
            y <= floor_y || (contact_height && *contact_height == y);
        state.variables[0x05] = on_floor ? 1.f : 0.f;
        // A newly created or restarted entity enters its first record before
        // expiry links inspect values initialized by that record.
        if(!initialize_before_links || record || ticks) for (const auto& link : table->transitions[move]) {
            if(link.target==move) {
                // Grab Mode can chain a headbutt or knee into itself. Only a
                // fresh button in a captive fighter's command may restart
                // the current record. Never reuse a buffered edge here.
                if(table!=root || !captured_target || link.condition.steps.size()!=1)continue;
                const auto& buttons=link.condition.steps.front().buttons;
                if(!((buttons[6]==0 && inputs.front().buttons[6]==0) ||
                     (buttons[7]==0 && inputs.front().buttons[7]==0)))continue;
            }
            if (permitted(link.target) && state.permits_transition(link) && matches(link.condition, parent)) { start(link.target); break; }
        }
        // 0049c840 clips the displacement. Leave velocity in the script
        // state until the next move changes it, including on the ground.
        if ((!combat_entity || authored_timeline) && table!=root && floor_collision && on_floor &&
            value(0x9f) < 0 && (value(0x3b) == 1 || value(0x3b) == 2))
            state.variables[0x9f] = 0.f;
        // Original child update caches the carrier every tick, before
        // the record can enable 39. The first attached update therefore
        // includes the real preceding carrier delta.
        const bool track_tag_bike=combat_entity && table!=root && root && root->entity_name=="Parasoul" &&
            root->children.size()>2 && table==&root->children[2];
        if (value(0x39) == 1 || track_tag_bike) {
            const auto& source = spawner ? *spawner : parent;
            const std::array<float, 2> position=carrier_origin.value_or(std::array<float,2>{
                source.variables[0xa0].value_or(x),source.variables[0xa1].value_or(y)});
            if (value(0x39)==1 && attachment_position) {
                x += position[0] - (*attachment_position)[0];
                y += position[1] - (*attachment_position)[1];
            }
            attachment_position = position;
        }
        state.variables[0xa0] = x;
        state.variables[0xa1] = y;
        if (!recovering && !team_stage_records) state.variables[0x05] = y <= floor_y || (contact_height && *contact_height == y) ? 1.f : 0.f;
        // 004981d0 includes BottomClearance in Y. The bunny tests its
        // absolute height against Marie's crouching kick. Moai's children
        // also read the intermediate X before the final facing adjustment.
        // Beatdown_End writes A0 on an immediate record. 004984b0
        // stages its delta in CA, then the next pass rereads the
        // uncommitted origin before calculating the victim offset.
        // 004984b0 stages authored displacement in CA/CB for every actor,
        // including child captors. 0049c7b0 propagates that same displacement
        // to the victim. Immediate records reread the uncommitted origin.
        const bool staged_grab = independent_capture_damage &&
            (linked_step || (authored_timeline && table == root && move < table->names.size() && table->names[move] == "Beatdown_End"));
        const float record_world_y = staged_grab && linked_world_y && *linked_world_y-floor==y
            ? *linked_world_y : y+floor;
        if(!staged_grab)linked_world_y.reset();
        // The flame's immediate launch and steering records read the
        // uncommitted origin. Convert both related Y values only after
        // applying the carrier's ordinary attachment displacement.
        const bool flame = combat_entity && !authored_timeline && table != root &&
            !table->names.empty() && table->names.front() == "Lv3_Flame_StartState";
        const auto old_target_y = opponent.variables[0xa1];
        if (flame) {
            parent.variables[0xa1] = parent.variables[0xa1].value_or(0.f) + floor;
            opponent.variables[0xa1] = old_target_y.value_or(0.f) + floor;
        }
        // Gigan moves toward absolute Y 64+50. Its laser reads absolute
        // height before positioning the explosion relative to the floor.
        const bool gigan = combat_entity && !authored_timeline && table != root &&
            (table->entity_name == "SPECIAL_GIGAN" || table->entity_name == "SPECIAL_GIGAN_LASER_LASER");
        const bool hoop = authored_timeline && table == root && table->entity_name == "Cerebella" &&
            move < table->names.size() && table->names[move] == "Intro_Hoop_ForReal";
        const bool parts = authored_timeline && table != root && root && root->entity_name == "RoboFortune" &&
            move < table->names.size() && table->names[move] == "Intro_Parts";
        const bool landing = authored_timeline && table != root && root && root->entity_name == "BigBand" &&
            move < table->names.size() && table->names[move] == "LandingPoseImposter";
        // Landing sets its apex relative to the owner's absolute A1,
        // then reads its own world height during the descent.
        const bool rider = authored_timeline && table != root && table->entity_name == "BLACKDAHLIA_INTRO_CAR_IMPOSTOR";
        if (landing || rider) parent.variables[0xa1] = parent.variables[0xa1].value_or(0.f) + floor;
        if (rider && spawner) spawner->variables[0xa1] = spawner->variables[0xa1].value_or(0.f) + floor;
        const bool wave = authored_timeline && table != root && table->entity_name == "INTRO_WaveToAudience_VFX";
        // Flame particles can reverse 38 between two offsets in
        // one marker. Commit the entire delta in the final facing.
        const bool spark = authored_timeline && table != root && table->entity_name == "SKULLGIRL_BACK_FLAME";
        // The dash's end marker reads the previous absolute A0
        // before its immediate approach offset is committed.
        const bool dash = authored_timeline && table != root && table->entity_name == "MARIE_INTRO_CMK_IMPOSTOR";
        // A rolling fighter can adjust A1 on every held record. The
        // script reads stage Y before motion is clipped to the floor.
        const bool roll = authored_timeline && floor_collision && table == root &&
            move < table->names.size() && table->names[move].rfind("Tech_Face", 0) == 0;
        // Parasoul's departure prop uses the same original 004981D0
        // absolute world-coordinate writes and staged 004984B0 commit.
        // Its A2 remains disabled, including while its attached Y is below floor.
        const bool tag_bike=combat_entity && table!=root && root && root->entity_name=="Parasoul" &&
            root->children.size()>2 && table==&root->children[2];
        const bool world_record=team_stage_records || tag_bike || hoop || parts || landing || rider || wave || spark || dash || roll || staged_grab || flame || gigan || (combat_entity && !authored_timeline && table!=root &&
            (table->entity_name.rfind("DOUBLE_GRADIUS_",0)==0 || table->entity_name=="SPECIAL_BUNNY" ||
             table->entity_name=="BLACKDAHLIA_SPECIAL_DOILY" ||
             table->entity_name=="LeiLeiSpikeBall_NoUndizzy" || table->entity_name=="HUNGERN_TONGUEGRAB_TONGUE"));
        float pending_x=0, pending_y=0;
        if(world_record) {
            state.variables[0x11]=value(0x11)+floor;
            state.variables[0x12]=value(0x12)+floor;
        }
        // 00498e82..00498ed1 allows the first scan and 500 repeats.
        // Operation's cinematic helper can consume over 190 records in
        // one tick when its hold ends. Other clocks retain their guard.
        const bool timed_prop = combat_entity && consume_immediate_ticks && table != root;
        const unsigned immediate_limit = timed_prop ? 501u : 64u;
        unsigned immediate = 0;
        do {
            const bool entering = ticks == 0;
            if (entering) {
                if (record == table->animations[move].size()) {
                    auto successor = table->successors[move];
                    for (const auto& link : table->transitions[move])
                        if (link.target != move && permitted(link.target) && state.permits_transition(link) && matches(link.condition, parent)) { successor = link.target; break; }
                    // 00499980 selects the next record of a looping
                    // entrance prop in this pass. Wrapping itself does
                    // not consume another of 00498EB2's 500 rescans.
                    const bool wrap = authored_timeline && timed_prop && successor == move &&
                        !table->animations[move].empty();
                    start(successor);
                    if (!wrap) continue;
                }
                const auto& frame = table->animations[move][record++];
                ticks = record_duration = frame.ticks;
                if (frame.sprites[1]) pose = frame.sprites[1]; // 0 retains, 1 hides.
                descriptor(frame);
            }
            // FUN_004981d0 refreshes the direction to the opposing point.
            // On equal integer X positions, keep the current facing.
            if(combat_entity && !authored_timeline && table!=root && opponent.variables[0xa0]) {
                const float target=std::trunc(*opponent.variables[0xa0]),self=std::trunc(x);
                state.variables[0x17]=target==self ? value(0x38) : target>self ? 1.f : -1.f;
            }
            // FUN_0049a7f0 clears 96 on every record pass, including
            // immediate ones. The toss re-arms it only for held buttons.
            if(world_record) {
                state.variables[0xa0]=x;
                state.variables[0xa1]=staged_grab?record_world_y:y+floor;
            }
            state.variables[0x96] = 0.0f;
            if (independent_capture_damage)
                state.variables[0x73] = state.variables[0x74] = 0.f;
            state.variables[0x3a] = 0.0f;
            state.variables[0x3d]=0.0f;
            const auto run = [&](const auto& script) {
                const auto first = parent_writes.size(), first_spawner = spawner_writes.size();
                apply(script, parent,world_record,match_random);
                for (const auto& op:script)
                    if (op.destination.flags==1 && op.destination.value==0x3f)
                        visual.stage_shake.add(value(0x3f));
                for (auto i = first; i < parent_writes.size(); ++i) apply_foit_assignment(parent_writes[i], parent);
                if (spawner) for (auto i = first_spawner; i < spawner_writes.size(); ++i)
                    apply_foit_assignment(spawner_writes[i], *spawner);
            };
            run(table->scripts[move]);
            // FUN_0049a7f0 restores the entity layer, then applies each
            // enabled record's override, including conditional records.
            draw_layer = table->draw_layer;
            const auto execute = [&](const auto& data, bool fresh) {
                if (data.draw_layer) draw_layer = *data.draw_layer;
                const auto saved = state;
                // 0049ADBA emits the flash before 0049AE9A rolls the
                // owner's next delay. Preserve the order of scene draws.
                const bool after_birth = authored_timeline && table == root &&
                    table->entity_name == "Beowulf" && move < table->names.size() &&
                    table->names[move] == "Intro_FingerPoint_ForReal" &&
                    data.spawns.size() == 1 && data.spawns.front().child == 28;
                if (!after_birth && (!(data.script_flags & 1) || fresh)) run(data.script);
                if (data.clear_hit) hit = nullptr;
                if (data.hit && (fresh || hit != &*data.hit)) {
                    hit = &*data.hit;hit_resolved=hit_owner=false;helper_contacts.clear();
                }
                // Temporary expression modes restore the same slots as the
                // original evaluator after computing this tick's presentation.
                if (data.script_flags & 2) {
                    for (unsigned i = 0; i < state.variables.size(); ++i)
                        if (i != 0x5d && i != 0x54 && i != 0x56 && i != 0x5b) state.variables[i] = saved.variables[i];
                } else if (data.script_flags & (4 | 8)) {
                    for (auto i : {0xa0, 0xa1, 0x9e, 0x9f}) state.variables[i] = saved.variables[i];
                }
                if (fresh) visual.sound(data.sounds, state);
                // A held FingerPoint frame checks B0 every tick. The
                // variant that resets it emits its flash on that pass.
                const bool flash = authored_timeline && table == root &&
                    table->entity_name == "Beowulf" && move < table->names.size() &&
                    table->names[move] == "Intro_FingerPoint_ForReal";
                if (fresh || combat_entity || flash) {
                    for (const auto& spawn : data.spawns) {
                        // The weight alternates its aim after each emission.
                        // The ball reads the sign at the start of the marker.
                        const bool weight = spawn.child==39 && move<table->names.size() &&
                            table->names[move]=="LeiLeiWeight_Land";
                        FoitVisualRequest request{0, &spawn, 0, 0, 1, false, weight ? saved : state};
                        request.owner = parent;
                        if (after_birth) request.after_birth = &data.script;
                        // 0049A260 executes the proxy's initial assignments
                        // before the owner's next immediate record and timer
                        // pass. From Pieces and Messatsu both read this timer.
                        if (authored_timeline && table == root && move < table->names.size() &&
                            table->names[move].rfind("Intro_", 0) == 0 && returns_intro_timer(spawn)) {
                            FoitEffectPlayback child;
                            child.state.variables[0x81] = 0.f;
                            child.apply(spawn.script, state);
                            for (const auto& write : child.parent_writes)
                                if (write.destination.flags == 1 && write.destination.value == 0x81)
                                    apply_foit_assignment(write, state);
                        }
                        // A staged point evaluates A1 in world coordinates.
                        // The host spawn queue expects height above the floor.
                        if (team_stage_records || hoop || staged_grab || gigan || wave || spark || dash) request.parent.variables[0xa1] = value(0xa1) - floor;
                        // This root actor is the spawner and owner. The
                        // external parent argument only supplies team context.
                        if(team_stage_records || (authored_timeline && table==root))request.owner=request.parent;
                        // Landing emits its nested prop before the scripted
                        // A0/A1 correction is committed to the spawner.
                        if (landing) request.spawn_position = std::array<float, 2>{x,y};
                        visual.pending.push_back(std::move(request));
                    }
                }
                if (data.destroys_entity) alive = false;
            };
            const auto& frame = table->animations[move][record - 1];
            execute(frame, entering);
            unsigned duration = frame.ticks;
            for (const auto& variant : frame.variants) {
                if (!matches(variant.condition, parent)) continue;
                execute(variant, entering);
                if (variant.duration) duration = *variant.duration;
            }
            if (const auto& tick = table->tick_overrides[move]; tick) {
                if (matches(tick->condition, parent)) execute(tick->frame, true);
                for (const auto& variant : tick->frame.variants)
                    if (matches(variant.condition, parent)) execute(variant, true);
            }
            // 004978c0 processes every marker, including hit-only and
            // damage-only records in the same attached animation.
            if (independent_capture_damage && captured_target && (value(0x73) || value(0x74))) {
                auto& req = capture_damage_requests.emplace_back();
                req.move = move;
                req.source = state;
                req.victim = capture_state;
                req.definition = table;
                req.descriptor = hit;
                req.native_capture = true;
                req.capture_hits = unsigned(std::max(0.f, value(0x73)));
                req.capture_damage = int(value(0x74));
                // 004978C0 settles damage before the next immediate
                // record can read the victim's resulting health.
                if(on_capture_record)on_capture_record();
            }
            if(intercepts_projectiles() && value(6)!=0) {
                // 004981d0 publishes the pending hit for one record pass.
                // An immediate successor must not award the same meter again.
                state.variables[6]=0.f;
                for(auto slot:{0x40,0x41})state.variables[slot]=std::floor(value(slot));
            }
            if (duration != record_duration) {
                ticks = unsigned(std::max(0, int(ticks) + int(duration) - int(record_duration)));
                record_duration = duration;
            }
            // Generic effect requests are transient engine slots, independent
            // of the frame's remaining time.
            FoitAnimationFrame events{};
            for (auto i : {0x47, 0x48, 0x6b, 0x6c, 0x6d, 0x6e}) {
                const float number = value(i);
                std::uint32_t bits; std::memcpy(&bits, &number, sizeof(bits));
                events.script.push_back({1, false, {0, bits}, {0, 0}, {1, unsigned(i)}});
            }
            if(world_record) {
                const float delta=value(0xa0)-x;
                pending_x+=value(0x38)==1.f || value(0x39)==3.f ? delta : -delta;
                pending_y+=value(0xa1)-(staged_grab?record_world_y:y+floor);
            }
            visual.enter(events, state, inputs, facing_right);
            state.variables[0x6b] = 0.0f;
            if (value(0x3a) != 0) {
                // 0049a7f0 calls 004985c0 again on an immediate record.
                // A new velocity or floor flag can take a link even when
                // there are more frames in this clip. End links run above.
                // Every movement marker uses that same original scan,
                // including dispatchers entered earlier in this update.
                // The movement bounds retain ownership of attack handoffs.
                const bool rescan = rescan_immediate_links || movement_end;
                if(rescan && record<table->animations[move].size()) {
                    for(const auto& link:table->transitions[move]) {
                        if(link.target!=move && permitted(link.target) && state.permits_transition(link) && matches(link.condition,parent)) {
                            start(link.target);
                            break;
                        }
                    }
                }
                if(consume_immediate_ticks) {
                    // The original update loop advances the record clock on
                    // each immediate pass, including multi-tick spawn records.
                    if(ticks)--ticks;
                    if(alive)continue;
                } else ticks=0;
            }
            if (ticks || !alive) break;
        } while (++immediate < immediate_limit);
        // FUN_0049a7f0 / FUN_0044df20 select a one-based frame after the
        // scripts run. Only tagged moves use slot 0x8b as a frame cursor.
        const auto cursor=value(0x8b);
        if (cursor>=1 && move<table->categories.size()) {
            const auto& tags=table->categories[move];
            const auto& clip=table->animations[move];
            if (!clip.empty() && std::find(tags.begin(),tags.end(),
                    category_hash("UseAltFramesFrameOverride"))!=tags.end()) {
                record=unsigned(std::min(cursor,float(clip.size())));
                const auto& selected=clip[record-1];
                ticks=record_duration=selected.ticks;
                if (selected.sprites[1]) pose=selected.sprites[1];
            }
        }
        // The capped immediate record already paid its timer tick.
        if (ticks && !(authored_timeline && timed_prop && immediate == immediate_limit)) --ticks;
        for (unsigned i=0;i<timer_slots.size();++i) before_timer_tick[i]=value(timer_slots[i]);
        if (entry != MotionEntry::recovery_after_timers && entry != MotionEntry::successor_after_timers)
            advance_foit_record_timers(state);
        if(world_record) {
            if (flame) opponent.variables[0xa1] = old_target_y;
            if (rider && spawner) spawner->variables[0xa1] = spawner->variables[0xa1].value_or(0.f) - floor;
            state.variables[0x11]=value(0x11)-floor;
            state.variables[0x12]=value(0x12)-floor;
            state.variables[0xa0]=x+pending_x;
            state.variables[0xa1]=((staged_grab?record_world_y:y+floor)+pending_y)-floor;
        }
        if(!world_record || value(0x3b)==4 || !integrate_motion) {
            x = value(0xa0);y = value(0xa1);
        }
        const auto attachment=value(0x39);
        if(native_point_attachments&&(attachment==7||attachment==8||attachment==11)) {
            // FUN_0049c4c0 uses FUN_004971f0 for named sprite-point
            // attachments: owner (7), spawner (8), or opponent (11).
            const auto& source=attachment==11?opponent:attachment==8&&spawner?*spawner:parent;
            const float key=value(0x2d);std::uint32_t hash;std::memcpy(&hash,&key,4);
            const auto point=std::find_if(source.points.begin(),source.points.end(),[&](const auto& p){return p.name==hash;});
            if (attachment==8 && spawner) {
                // 0049c536 stores an integer delta, preserving the
                // child's fractional position at a spawner attachment.
                x+=std::trunc(source.variables[0xa0].value_or(x))-std::trunc(x)+foit_named_point(source,hash,false,true);
                y+=std::trunc(source.variables[0xa1].value_or(y)+floor)-std::trunc(y+floor)+foit_named_point(source,hash,true,true);
                state.variables[0xa0]=x;state.variables[0xa1]=y;
            } else if(point!=source.points.end()) {
                x=source.variables[0xa0].value_or(x)+foit_named_point(source,hash,false,true);
                y=source.variables[0xa1].value_or(y)+foit_named_point(source,hash,true,true);
                state.variables[0xa0]=x;state.variables[0xa1]=y;
            } else {
                x=source.variables[0xa0].value_or(x);y=source.variables[0xa1].value_or(y);
                state.variables[0xa0]=x;state.variables[0xa1]=y;
            }
        }
        facing_right = value(0x38) > 0;
        if(!integrate_motion)return;
        const int mode = int(value(0x3b));
        if (mode == 4 && authored_timeline && table == root && y != origin_y) {
            // Even without velocity integration, 0049c7b0 commits record
            // offsets in stage coordinates. Keep the rounding of each sum.
            y = ((origin_y + floor) + (y - origin_y)) - floor;
            state.variables[0xa1] = y;
        }
        if(staged_grab && mode==4) {
            linked_world_y=record_world_y+pending_y;
            state.variables[0xa1]=y=*linked_world_y-floor;
        }
        if (mode != 4) {
            // 0049c7b0 commits the same CA/CB displacement to a linked
            // victim. Subtracting rounded world positions loses precision.
            if (linked_step) {
                pending_x += (*linked_step)[0];
                pending_y += (*linked_step)[1];
            }
            const float dx = pending_x+value(0x9e) * (facing_right ? 1.f : -1.f);
            const float dy = pending_y+value(0x9f);
            if (linked_step) *linked_step = {dx, dy};
            if (mode == 1 || mode == 2) state.variables[0x9f] = value(0x9f) - value(0x36);
            // The stage collision is one step along both axes. Ground-set
            // projectiles keep the point of impact until the next record.
            // An intro proxy can enable the same stage collision as a
            // projectile. Float Down sets slot a2 before its descent, so
            // the landing clips both axes at the floor intersection.
            const bool combat_child = combat_entity && table != root;
            const bool reaction = authored_timeline && table == root;
            if (floor_collision && (combat_child || reaction) && value(0xa2) != 0) {
                // 004984b0 adds the record's displacement before 0049c840
                // resolves velocity and ground contact in world coordinates.
                // Authored records can move on both axes. Clip the combined
                // vector from the original position, including the X offset.
                float horizontal=(x-origin_x)+dx;
                if(reaction && horizontal_limits && value(0xa3)==1.f) {
                    // 0049c840 limits X against the viewport before the
                    // floor intersection clips a diagonal landing.
                    const auto box=foit_world_box(table->camera_bounds,int(origin_x),0,facing_right);
                    const float low=float(box[2])+((*horizontal_limits)[0]-origin_x);
                    const float high=float(box[3])+((*horizontal_limits)[1]-origin_x);
                    horizontal=foit_horizontal_step(box,horizontal,low,high).displacement;
                }
                float world_result=0;
                const auto step = reaction
                    ? foit_floor_step(origin_y, horizontal, (y - origin_y) + dy, value(0x8e), on_floor, floor,
                                      staged_grab?std::optional<float>{record_world_y}:std::nullopt,
                                      staged_grab?&world_result:nullptr)
                    : foit_floor_step(y, dx, dy, value(0x8e), on_floor, floor);
                if(staged_grab)linked_world_y=world_result;
                x = (reaction ? origin_x : x) + step.horizontal;
                y = step.height;
                if (step.contact) contact_height = y;
                else contact_height.reset();
            } else {
                contact_height.reset();
                x += dx;
                // 0049c7b0 commits movement in stage coordinates even
                // for entrance props that have no active floor collision.
                const bool entrance_prop = authored_timeline && table != root && root &&
                    root->entity_name != "Filia" && !value(0xa2);
                // Gigan's approach reads its absolute A1 again on the
                // next tick. Round the step in world space at 0049c7b0.
                if(staged_grab) {
                    linked_world_y=record_world_y+dy;
                    y=*linked_world_y-floor;
                } else if (entrance_prop || (gigan && table->entity_name == "SPECIAL_GIGAN"))
                    y = ((y + floor) + dy) - floor;
                else y += dy;
                if (!entrance_prop && floor_collision && (!team_stage_records || value(0xa2)!=0) && (!combat_child || authored_timeline) &&
                    (mode == 1 || mode == 2 || hit) && value(0x9f) < 0)
                    y = std::max(y, -value(0x8e));
            }
            if (mode == 1 || mode == 3) state.variables[0x9e] = foit_horizontal_drag(value(0x9e),value(0x37));
        }
        // 0049C840's horizontal wall clip is independent of the floor
        // enable in A2. Mode4 still commits authored record displacement.
        if(team_stage_records && horizontal_limits && value(0xa3)==1.f &&
           (value(0xa2)==0 || mode==4)) {
            const auto box=foit_world_box(table->camera_bounds,int(origin_x),0,facing_right);
            const float low=float(box[2])+((*horizontal_limits)[0]-origin_x);
            const float high=float(box[3])+((*horizontal_limits)[1]-origin_x);
            x=origin_x+foit_horizontal_step(box,x-origin_x,low,high).displacement;
        }
        if(team_stage_records)team_supported=value(0xa2)!=0 && y<=-value(0x8e);
    }

    void advance(const FoitScriptState& parent, bool owner_active, bool frozen = false, float floor = 0.f,
                 std::uint32_t* match_random=nullptr, std::array<float,2>* linked_step=nullptr,
                 std::optional<std::array<float,2>> carrier_origin={}, bool pending_hit=false) {
        if(table!=root)state.team_categories=parent.team_categories;
        if (!alive || (frozen && !(unsigned(value(0x8f)) & 8u))) return;
        // 0048C150 writes the actor's live stop slot. 00499980 reads
        // that same slot on its next clock tick, including a head's
        // authored copy of owner hitstop during Roll_Bowled.
        // 00499A80..00499A89 lets an eligible pending contact scan first.
        // A settled tear chooses its ignition before that record sets stop.
        if (!pending_hit) hit_stop = std::max(hit_stop, unsigned(std::max(0.f, value(0x34))));
        if (hit_stop) {
            // A parry can write 34 through the last-contact relation.
            // Resume the projectile with the elapsed pause cleared.
            state.variables[0x34]=float(--hit_stop);
            return;
        }
        // Native combat children retain their real owner through recovery
        // and tags. 0058CB3A removes them only after their authored destroy
        // flag; the legacy visual-effect owner-active heuristic is not a
        // substitute for those records (e.g. idle Headrone and held bubbles).
        if (authored_timeline || combat_entity) {
            advance_authored(parent, true, floor, {}, match_random, MotionEntry::current, linked_step, carrier_origin);
            return;
        }
        const auto& script = table->scripts[move];
        const bool positioned_by_owner = std::any_of(script.begin(), script.end(), [](const auto& expression) {
            return expression.destination.flags == 1 &&
                (expression.destination.value == 0xa0 || expression.destination.value == 0xa1) &&
                (expression.left.flags == 9 || expression.left.flags == 0x19);
        });
        if (!persistent_owner && !independent_owner && !owner_active && (value(0x39) == 1 || positioned_by_owner)) {
            state.variables[0xb0] = 1.0f;
            const auto end = std::find(table->names.begin(), table->names.end(), "End");
            if (end == table->names.end()) {
                alive = false;
                return;
            }
            const auto target = unsigned(end - table->names.begin());
            if (move != target) start(target);
        }
        if (value(0x39) == 1) {
            // A 1000+ effect attaches to the emitting entity (+2e4).
            // A nested forcefield follows its front layer above the floor.
            const auto& anchor=generic && spawner ? *spawner : parent;
            x = anchor.variables[0xa0].value_or(x) + offset_x;
            y = anchor.variables[0xa1].value_or(y) + offset_y;
        }
        state.variables[0x05] = y <= 0 ? 1.0f : 0.0f;
        state.variables[0xa0] = x;
        state.variables[0xa1] = y;
        for (const auto& link : table->transitions[move]) {
            if (link.target != move && matches(link.condition, parent)) {
                start(link.target);
                break;
            }
        }
        unsigned immediate = 0;
        while (alive && !ticks && immediate++ < 64) {
            const auto& clip = table->animations[move];
            if (record == clip.size()) {
                auto next = table->successors[move];
                for (const auto& link : table->transitions[move]) {
                    if (link.target != move && matches(link.condition, parent)) { next = link.target; break; }
                }
                start(next);
                continue;
            }
            const auto& frame = clip[record++];
            state.variables[0x3a] = 0.0f;
            draw_layer=frame.draw_layer.value_or(table->draw_layer);
            apply(frame.script, parent);
            descriptor(frame);
            ticks = frame.ticks;
            if (frame.sprites[1]) pose = frame.sprites[1];
            alive = !frame.destroys_entity;
            for (const auto& variant : frame.variants) {
                if (!matches(variant.condition, parent)) continue;
                if (variant.draw_layer) draw_layer=*variant.draw_layer;
                apply(variant.script, parent);
                if (variant.clear_hit) hit = nullptr;
                if (variant.hit) { hit = &*variant.hit; hit_resolved = false; }
                if (variant.duration) ticks = *variant.duration;
                if (variant.destroys_entity) alive = false;
            }
            visual.enter(frame, state, FoitInputHistory{}, facing_right);
            if (value(0x3a) != 0) ticks = 0;
        }
        if (ticks) --ticks;
        state.variables[0x3a] = 0.0f;
        apply(table->scripts[move], parent);
        if (const auto& tick_override = table->tick_overrides[move]; tick_override) {
            const bool base_matches=matches(tick_override->condition,parent);
            const auto execute = [&](const auto& data) {
                if (data.draw_layer) draw_layer=*data.draw_layer;
                FoitAnimationFrame events{};
                events.script=data.script; events.sounds=data.sounds;
                visual.enter(events,state,inputs,input_facing.value_or(facing_right));
                for (const auto& spawn : data.spawns)
                    visual.pending.push_back({0, &spawn, 0, 0, 1, false, state});
                apply(data.script,parent);
                if(data.clear_hit)hit=nullptr;
                if(data.hit){hit=&*data.hit;hit_resolved=false;}
                if(data.destroys_entity)alive=false;
            };
            if(base_matches)execute(tick_override->frame);
            for (const auto& variant : tick_override->frame.variants) {
                if(!base_matches && !persistent_owner)break;
                if (!matches(variant.condition, parent)) continue;
                execute(variant);
            }
        }
        x = value(0xa0);
        y = value(0xa1);
        const int mode = int(value(0x3b));
        facing_right = value(0x38) > 0;
        if (mode != 4) {
            x += value(0x9e) * (facing_right ? 1.0f : -1.0f);
            y += value(0x9f);
            if (mode == 1 || mode == 2) state.variables[0x9f] = value(0x9f) - value(0x36);
            if (floor_collision && (mode == 1 || mode == 2) && y <= 0 && value(0x9f) < 0) {
                y = 0;
                if (!persistent_owner) state.variables[0x9f] = 0.0f;
            }
            if (mode == 1 || mode == 3) state.variables[0x9e] = foit_horizontal_drag(value(0x9e),value(0x37));
        }
    }
};

}
