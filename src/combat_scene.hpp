#pragma once

#include "sprite_asset.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <map>
#include <string>
#include <string_view>

namespace skullgirls {

// The original HUD's filmstrip, vignette and combo panel retain their authored
// transforms. Only the character portrait is substituted at draw time.
struct CombatScene {
    struct Transform {
        float x = 0, y = 0, width = 0, height = 0, rotation = 0, opacity = 1;
        std::array<float, 3> color{1,1,1};
        float arc_radius = 0, arc_width = 0, arc_start = 0, arc_sweep = 0;
        float pivot_x = 0, pivot_y = 0;
    };
    struct Node {
        unsigned id = 0, texture = 0;
        std::string name;
        float pivot_x = 0, pivot_y = 0;
        bool arc = false;
        unsigned arc_segments = 0;
        bool arc_clockwise = true;
        Transform transform;
        std::vector<Node> children;
        bool flip_x = false, flip_y = false;
        unsigned font=0, alignment=0, vertical_alignment=0, text_fit=0;
        int text_tracking=0;
        std::uint32_t text_color=0xffffffff;
        float text_scale_x=1, text_scale_y=1, text_leading=0;
        std::string text;
    };
    struct Glyph {
        unsigned x,y,width,height,page;
        int top,advance,bearing;
    };
    struct Font {
        std::string name;
        unsigned width=0,height=0,pages=0;
        int top=0,line_height=0;
        std::map<unsigned,Glyph> glyphs;
        std::map<unsigned,Glyph> named_glyphs;
    };
    struct Tile {
        unsigned page = 0;
        std::array<float, 4> uv{};
    };
    struct Key { unsigned frame; Transform transform; int easing=0, strength=0; };
    struct Animation {
        unsigned frames = 0;
        bool native_timing = false;
        std::map<unsigned, std::vector<Key>> tracks;
        unsigned loop_start=~0u,loop_end=~0u;
        // FUN_006b7820: power easing, with the original 0..100 strength.
        static float ease(float t,int mode,int strength) {
            if(!mode || !strength)return t;
            const float exponent=float(std::clamp(strength,0,100))/100.0f*4.0f+1.0f;
            const auto power=[&](float x){return float(std::pow(double(x),double(exponent)));};
            if(mode==1)return power(t);
            if(mode==2)return float(1.0-double(power(1.0f-t)));
            if(t<0.5f)return power(t*2)*0.5f;
            return float(0.5+(1.0-double(power(1.0f-(t-0.5f)*2)))*0.5);
        }
        Transform sample(const Node& node, float frame) const {
            const auto found = tracks.find(node.id);
            if (found == tracks.end() || found->second.empty()) return node.transform;
            const auto& keys = found->second;
            const auto next = std::upper_bound(keys.begin(), keys.end(), frame,
                [](float tick, const Key& key) { return tick < key.frame; });
            if (next == keys.begin()) return next->transform;
            const auto& previous = *(next - 1);
            if (next == keys.end()) return previous.transform;
            float t = (frame - previous.frame) / float(next->frame - previous.frame);
            // FUN_006b03d0 truncates the interpolation fraction before easing.
            if(native_timing)t=ease(std::trunc(t*1000.0f)/1000.0f,previous.easing,previous.strength);
            const auto mix = [t](float a, float b) { return a + (b - a) * t; };
            const auto position = [t,this](float a,float b) { return native_timing?(1-t)*a+t*b:a+(b-a)*t; };
            const auto& a = previous.transform;
            const auto& b = next->transform;
            Transform result{position(a.x,b.x), position(a.y,b.y), position(a.width,b.width), position(a.height,b.height),
                position(a.rotation,b.rotation), mix(a.opacity,b.opacity)};
            result.pivot_x=position(a.pivot_x,b.pivot_x);result.pivot_y=position(a.pivot_y,b.pivot_y);
            for(unsigned i=0;i<3;++i)result.color[i]=mix(a.color[i],b.color[i]);
            // ArcControl::ApplyKeyframe (005da510) stores integer geometry
            // and truncates interpolated byte colors before drawing.
            result.arc_radius=std::trunc(mix(a.arc_radius,b.arc_radius));result.arc_width=std::trunc(mix(a.arc_width,b.arc_width));
            result.arc_start=std::trunc(mix(a.arc_start,b.arc_start));result.arc_sweep=std::trunc(mix(a.arc_sweep,b.arc_sweep));
            const auto color_byte=[&](float from,float to) {
                return std::trunc(mix(std::round(from*255),std::round(to*255)))/255;
            };
            for(unsigned i=0;i<3;++i)result.color[i]=color_byte(a.color[i],b.color[i]);
            result.opacity=color_byte(a.opacity,b.opacity);
            return result;
        }
    };
    std::vector<Node> nodes;
    std::map<std::string, unsigned> texture_names;
    std::map<unsigned, Tile> tiles;
    std::map<std::string, Animation> animations;
    std::map<unsigned,Font> fonts;

    const Node* find(std::string_view name) const {
        const auto search = [&](auto&& self, const auto& list) -> const Node* {
            for (const auto& node : list) {
                if (node.name == name) return &node;
                if (const auto* child = self(self, node.children)) return child;
            }
            return nullptr;
        };
        return search(search, nodes);
    }
};

inline CombatScene read_combat_scene(const SpriteBytes& data, std::string_view view_name="HUD") {
    const std::string_view bytes(reinterpret_cast<const char*>(data.data()), data.size());
    const auto word = [&](std::size_t at) {
        if (at > bytes.size() || bytes.size() - at < 4) throw std::runtime_error("Truncated combat scene");
        std::uint32_t value; std::memcpy(&value, bytes.data() + at, 4); return value;
    };
    const auto real = [&](std::size_t at) {
        const auto bits = word(at); float value; std::memcpy(&value, &bits, 4); return value;
    };
    const auto color = [](std::uint32_t argb) {
        return std::array<float,3>{float((argb>>16)&255)/255,float((argb>>8)&255)/255,float(argb&255)/255};
    };
    const auto name = [&](std::size_t at, std::size_t length) {
        if (at > bytes.size() || length > bytes.size() - at) throw std::runtime_error("Truncated combat scene name");
        const auto value = bytes.substr(at, length); return std::string(value.substr(0, value.find('\0')));
    };
    const auto end_record = [&](std::size_t at, std::size_t minimum, std::size_t limit) {
        if (at > limit || limit - at < minimum) throw std::runtime_error("Truncated combat scene record");
        const auto size = word(at + 4);
        if (size < minimum || size > limit - at) throw std::runtime_error("Invalid combat scene record");
        return at + size;
    };
    if (bytes.size() < 56 || bytes.substr(0,4) != "CSGG") throw std::runtime_error("Invalid InGame.gbs");
    CombatScene scene;
    if(view_name!="HUD") {
        auto at=56ull+word(36);
        for(unsigned i=0;i<word(16);++i) {
            const auto end=end_record(at,100,bytes.size());
            CombatScene::Font font;
            font.name=name(at+12,64);font.width=word(at+80);font.height=word(at+84);
            font.line_height=int(word(at+76));font.top=int(word(at+88));font.pages=word(at+92);
            if(!font.width||!font.height||!font.pages||font.pages>64||word(at+96)>(end-at-100)/40)
                throw std::runtime_error("Invalid combat font table");
            for(unsigned j=0;j<word(at+96);++j) {
                const auto g=at+100+j*40;
                CombatScene::Glyph glyph{word(g+8),word(g+12),word(g+16),word(g+20),word(g+36),int(word(g+24)),int(word(g+28)),int(word(g+32))};
                if(glyph.page>=font.pages||glyph.x>font.width||glyph.width>font.width-glyph.x||glyph.y>font.height||glyph.height>font.height-glyph.y)
                    throw std::runtime_error("Invalid combat font glyph");
                if(word(g+4))font.named_glyphs.emplace(word(g),glyph);
                else font.glyphs.emplace(word(g),glyph);
            }
            scene.fonts.emplace(word(at+8),std::move(font));at=end;
        }
    }
    const auto textures = 56ull + word(40);
    if (textures > bytes.size() || word(20) > (bytes.size() - textures) / 284) throw std::runtime_error("Invalid HUD texture table");
    for (unsigned i = 0; i < word(20); ++i) {
        const auto at = textures + i * 284;
        const auto page = word(at + 264);
        if (view_name=="HUD" && page != 0xe90203e8u && page != 0xe90203e9u) continue;
        scene.texture_names.emplace(name(at + 4,260), word(at));
        scene.tiles.emplace(word(at), CombatScene::Tile{view_name=="HUD" ? page - 0xe90203e8u : page,
            {real(at+268),real(at+272),real(at+276),real(at+280)}});
    }
    const auto objects = [&](auto&& self, std::size_t at, std::size_t limit, unsigned count,
                             unsigned depth) -> std::vector<CombatScene::Node> {
        if (depth > 32) throw std::runtime_error("Invalid combat scene nesting");
        std::vector<CombatScene::Node> result;
        for (unsigned i=0;i<count;++i) {
            const auto end = end_record(at,116,limit);
            const auto tag = bytes.substr(at,4);
            CombatScene::Node node;
            node.id = word(at+8); node.name = name(at+12,64);
            node.pivot_x = real(at+84); node.pivot_y = real(at+88);
            node.transform = {real(at+76),real(at+80),real(at+92),real(at+96),real(at+100),float(word(at+108)>>24)/255};
            node.transform.color=color(word(at+108));
            node.transform.pivot_x=node.pivot_x;node.transform.pivot_y=node.pivot_y;
            if(tag=="CCRA") {
                if(end-at<140)throw std::runtime_error("Truncated HUD arc");
                node.arc=true;
                node.arc_segments=word(at+112);node.arc_clockwise=word(at+136)!=0;
                node.transform.arc_radius=float(word(at+116));node.transform.arc_width=float(word(at+120));
                node.transform.color=color(word(at+124));node.transform.opacity*=float(word(at+124)>>24)/255;
                node.transform.arc_sweep=float(word(at+128));node.transform.arc_start=float(word(at+132));
            }
            if (tag == "PRGG") node.children = self(self,at+116,end,word(at+112),depth+1);
            else if (tag == "RPSG") {
                node.texture = word(at+112);
                // 006B4A40 reads both UV flip bits from the sprite's +7C
                // flags word: bit 0 is horizontal, bit 1 is vertical.
                if(end-at>=132){const auto flags=word(at+124);node.flip_x=(flags&1)!=0;node.flip_y=(flags&2)!=0;}
            } else if(tag=="LBLG") {
                if(end-at<160||word(at+156)>end-at-160)throw std::runtime_error("Truncated combat label");
                node.font=word(at+112);node.text_color=word(at+116);
                node.text_scale_x=real(at+120);node.text_scale_y=real(at+124);
                node.alignment=word(at+136);node.vertical_alignment=word(at+140);
                node.text_leading=real(at+144);node.text_tracking=int(word(at+148));node.text_fit=word(at+152);
                node.text=name(at+160,word(at+156));
            }
            result.push_back(std::move(node));
            at = end;
        }
        return result;
    };
    auto view = 56ull + word(48);
    for (unsigned i=0;i<word(28);++i) {
        const auto end = end_record(view,140,bytes.size());
        if (name(view+12,64) == view_name) {
            const auto object_table = view + 140 + word(view+132);
            scene.nodes = objects(objects,object_table,end,word(view+120),0);
            const auto table = view + 140 + word(view+136);
            const auto table_end = end_record(table,12,end);
            for (auto at=table+12;at<table_end;) {
                const auto animation_end = end_record(at,96,table_end);
                const auto title = name(at+8,64);
                {
                    CombatScene::Animation animation;
                    animation.frames = word(at+72);
                    animation.loop_start=word(at+76);animation.loop_end=word(at+80);
                    animation.native_timing=view_name!="HUD" || title.find("Hungern")!=std::string::npos ||
                        title.find("Dahlia")!=std::string::npos || title.find("_Stun_")!=std::string::npos;
                    auto track = at+96;
                    for (unsigned j=0;j<word(at+84);++j) {
                        const auto track_end = end_record(track,16,animation_end);
                        auto key = track+16;
                        for (unsigned k=0;k<word(track+12);++k) {
                            const auto key_end = end_record(key,88,track_end);
                            const auto kind = bytes.substr(key+52,4);
                            if (kind=="TLPG" || kind=="TLPS" || kind=="TLRA" || kind=="TLBL") {
                                if ((kind=="TLPS"||kind=="TLBL") && key_end-key<92) throw std::runtime_error("Truncated HUD color key");
                                if (kind=="TLRA" && key_end-key<108) throw std::runtime_error("Truncated HUD arc key");
                                const bool colored=kind=="TLPS"||kind=="TLBL";
                                const float opacity = colored ? float(word(key+88)>>24)/255 : 1;
                                CombatScene::Transform transform{real(key+68),real(key+72),real(key+76),real(key+80),real(key+84),opacity};
                                transform.pivot_x=real(key+60);transform.pivot_y=real(key+64);
                                if(colored)transform.color=color(word(key+88));
                                if(kind=="TLRA") {
                                    transform.arc_radius=float(word(key+88));transform.arc_width=float(word(key+92));
                                    transform.color=color(word(key+96));transform.opacity=float(word(key+96)>>24)/255;
                                    transform.arc_sweep=float(word(key+100));transform.arc_start=float(word(key+104));
                                }
                                animation.tracks[word(track+8)].push_back({word(key+8),transform,int(word(key+12)),int(word(key+16))});
                            }
                            key=key_end;
                        }
                        track=track_end;
                    }
                    scene.animations.emplace(title,std::move(animation));
                }
                at=animation_end;
            }
            break;
        }
        view=end;
    }
    if (view_name=="HUD" && (!scene.find("P1_Filmstrip") || !scene.animations.count("P1_Super_Anim_In"))) throw std::runtime_error("Missing original super presentation");
    if (scene.nodes.empty()) throw std::runtime_error("Missing combat scene view");
    if (view_name!="HUD") {
        // Activation establishes persistent values for controls omitted from the
        // subsequent timeline (including invisible editor reference sprites).
        const auto activation=scene.animations.find("OnActivate");
        if (activation==scene.animations.end()) throw std::runtime_error("Missing combat scene activation");
        const auto activate=[&](auto&& self,auto& nodes)->void {
            for(auto& node:nodes) { node.transform=activation->second.sample(node,0);self(self,node.children); }
        };
        activate(activate,scene.nodes);
    }
    return scene;
}

struct CombatPresentation {
    struct Cutin {
        bool frozen = false;
        unsigned frame = 0, exit_frame = 11;
        void advance(bool freeze) {
            if (freeze) {
                frame = frozen ? std::min(frame+1,79u) : 0;
                exit_frame = 0;
            } else if (frozen) exit_frame=0;
            else exit_frame=std::min(exit_frame+1,11u);
            frozen=freeze;
        }
        bool visible() const { return frozen || exit_frame<11; }
    };
    struct Ghost {
        unsigned sprite, age;
        std::size_t slot;
        float x,y;
        bool mirror;
    };
    struct Combo {
        unsigned hits = 0, age = 65, pop = 0;
        bool running = false;
        void advance(unsigned count, bool active, bool frozen) {
            if (active && count!=hits) { hits=count; age=0; pop=6; }
            if (running && !active) age=0;
            running=active;
            if (!frozen) { if (!running) age=std::min(age+1,65u); if (pop) --pop; }
        }
        bool visible() const { return hits>1 && (running || age<65); }
    };
    struct MatchStart {
        // UIHudHandler selects the numbered intro/action pair on later solo
        // rounds, and the ladies/gentlemen/showtime pair for a new match.
        enum class Stage { none, intro, round_intro, showtime, action };
        Stage stage=Stage::none;
        unsigned frame=0, round=1;
        bool visible() const { return stage!=Stage::none; }
        unsigned view() const { return stage==Stage::intro?0:stage==Stage::round_intro?1:stage==Stage::showtime?2:3; }
    } match_start;
    std::array<Cutin,2> cutins{};
    std::array<Combo,2> combos{};
    std::array<std::vector<Ghost>,2> ghosts;
    struct Meter {
        bool full = false;
        unsigned frame = 0;
        void advance(float value) {
            frame=value==500 && full ? (frame+1)%43 : 0;
            full=value==500;
        }
    };
    std::array<Meter,2> meters{};
    // The Stun_Glow_On clips loop from frame 0 through 99. A hit that
    // crosses the threshold later in this simulation step starts on frame 0.
    struct Drama {
        unsigned frame=0;
        void advance(bool was_full) { frame=was_full?(frame+1)%100:0; }
    };
    std::array<Drama,2> drama{};
    struct Hunger {
        unsigned level=0, previous=0, frame=0, glow=0;
        bool full=false;
        void advance(unsigned next,bool filled) {
            if(next!=level){previous=level;level=next;frame=0;}
            else frame=std::min(frame+1,1000u);
            glow=filled&&full?glow+1:0;
            full=filled;
            if(!next){previous=0;frame=glow=0;full=false;}
        }
    };
    std::array<Hunger,2> hunger{};
    unsigned tick = 0;
};

}
