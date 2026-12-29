#pragma once
#include "foit_effects.hpp"
#include <type_traits>
#include <sstream>

namespace skullgirls {
// Logical values only: no object padding, resource addresses, GPU or audio state.
struct LogicalNetHash {
    std::uint32_t value=2166136261u;
    void byte(unsigned char b){value=(value^b)*16777619u;}
    template<class T,std::enable_if_t<std::is_integral_v<T> || std::is_enum_v<T>,int> = 0>
    void add(T v){std::uint64_t n=std::uint64_t(v);for(unsigned i=0;i<8;++i)byte(std::uint8_t(n>>(i*8)));}
    void add(float v){std::uint32_t bits=0;if(v!=0)std::memcpy(&bits,&v,4);add(bits);}
    void add(const std::string& s){add(s.size());for(unsigned char c:s)byte(c);}
    template<class T,std::size_t N>void add(const std::array<T,N>& a){for(const auto& v:a)add(v);}
    template<class T>void add(const std::vector<T>& a){add(a.size());for(const auto& v:a)add(v);}
    template<class T>void add(const std::optional<T>& v){add(bool(v));if(v)add(*v);}
    template<class... T>void fields(const T&... v){(add(v),...);}
    void add(const FoitInputSample& s){fields(s.direction,s.buttons);}
    void add(const FoitNamedPoint& p){fields(p.name,p.position);}
    void script(const FoitScriptState& s,unsigned depth=0){
        fields(s.variables,s.bits,s.team_variables,s.last_contact_id,s.point_offset,s.points,s.move_categories,s.native_hit_pending);
        fields(s.category_move,s.added_categories.size(),s.move_entry_latch);
        fields(s.voice_choice,s.opponent_voice_choice,s.team_member,s.team_categories,
               s.runtime_entity,s.opponent_runtime_entity,s.buttons_locked);
        for (const auto& entry : s.added_categories) fields(entry.first,entry.second);
        add(bool(s.opponent_bits));if(s.opponent_bits)add(*s.opponent_bits);
        add(bool(s.opponent_variables));if(s.opponent_variables)add(*s.opponent_variables);
        add(s.opponent_categories);
        add(bool(s.last_contact));if(s.last_contact && depth<2)script(*s.last_contact,depth+1);
        add(bool(s.palette));if(s.palette)add(s.palette->number);
    }
    void visual(const FoitVisualState& v){
        fields(v.freeze,v.super_mode,v.source,v.next_record,v.buffered_buttons,v.buffer_ticks,v.pending.size());
        for(const auto& p:v.pending){fields(p.effect,p.x,p.y,p.parameter,p.attached,p.spawn_position);script(p.parent);}
    }
    void effect(const FoitEffectPlayback& e){
        fields(e.move,e.record,e.ticks,e.pose,e.draw_layer,e.x,e.y,e.offset_x,e.offset_y,e.facing_right,e.alive,e.generic,
            e.authored_timeline,e.combat_entity,e.spawned_during_caster_flash,e.record_duration,e.inputs,e.input_facing,e.side,e.palette_slot,
            e.team_stage_records,e.team_supported,e.rescan_immediate_links,e.consume_immediate_ticks,e.initialize_before_links,e.independent_capture_damage,
            e.capture_release_pose,e.preserve_world_velocity_on_turn,e.script_facing_positions,
            e.owner_instance,e.entity_id,e.spawner_id,e.attachment_position,e.deferred_capture_step,e.contact_height,e.linked_world_y,e.hit_resolved,e.hit_stop,
            e.captured_target,e.capture_claimed,e.capture_damage,e.random_state,e.hit_owner,e.helper_contacts);
        for(const auto& contact:e.point_contacts)fields(bool(contact.descriptor),contact.instance,contact.slot);
        script(e.state);script(e.opponent);script(e.capture_state);visual(e.visual);
        fields(e.capture_damage_requests.size(),e.parent_writes.size(),e.spawner_writes.size());
        add(bool(e.pending_owner_signal));if(e.pending_owner_signal)script(*e.pending_owner_signal);
    }
};
}
