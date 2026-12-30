#pragma once

#include "sprite_asset.hpp"
#include "move_categories.hpp"
#include "stage_shake.hpp"
#include <algorithm>
#include <array>
#include <stdexcept>
#include <cstring>
#include <cmath>
#include <ctime>
#include <memory>
#include <istream>
#include <unordered_map>

namespace skullgirls {

// FUN_004b2500 resolves ONOFF_CharPresent when the stage loads. The lookup
// key in 004a84d0 is the SGI shape name, which may differ from the node path.
class StageVisibility {
    std::vector<std::uint32_t> characters;
    std::unordered_map<std::string,bool> shapes;
public:
    void add_character(std::string_view name) {
        characters.push_back(category_hash(name)); // 005d4900, case-insensitive
    }
    void read_rule(std::istream& row) {
        std::string shape, character, modifier;
        if (!(row>>shape>>character)) return;
        row>>modifier;
        const auto id=category_hash(character);
        const bool present=std::find(characters.begin(),characters.end(),id)!=characters.end();
        shapes[shape]=modifier=="INVERT" ? !present : present;
    }
    bool visible(const std::string& shape) const {
        const auto rule=shapes.find(shape);
        return rule==shapes.end() || rule->second;
    }
};

// Bounds-checked reader for the big-endian stage and tiled-animation formats.
class StageReader {
    const SpriteBytes& bytes_;
    std::size_t offset_ = 0;
public:
    explicit StageReader(const SpriteBytes& bytes) : bytes_(bytes) {}
    std::size_t remaining() const { return bytes_.size() - offset_; }
    void skip(std::size_t size) {
        if (size > remaining()) throw std::runtime_error("Truncated stage asset");
        offset_ += size;
    }
    std::size_t count(unsigned stride) {
        const auto size = word(8);
        if (size > remaining() / stride) throw std::runtime_error("Invalid stage array length");
        return static_cast<std::size_t>(size);
    }
    std::uint64_t word(unsigned size) {
        const auto start = offset_;
        skip(size);
        std::uint64_t value = 0;
        for (auto i = start; i < offset_; ++i) value = (value << 8) | bytes_[i];
        return value;
    }
    std::string string() {
        const auto size = word(8);
        if (size > bytes_.size() - offset_) throw std::runtime_error("Invalid stage string");
        const auto start = offset_;
        skip(static_cast<std::size_t>(size));
        return {bytes_.begin() + start, bytes_.begin() + offset_};
    }
    float real() {
        const auto bits = static_cast<std::uint32_t>(word(4));
        float value;
        std::memcpy(&value, &bits, sizeof(value));
        return value;
    }
};

struct StageVertex {
    float x, y, z, u, v;
    unsigned rgba;
};

// Row-major affine UV transform, with translation in the last column.
using StageUv = std::array<float, 6>;
inline constexpr StageUv identity_stage_uv{1, 0, 0, 0, 1, 0};

struct StageUvClip {
    struct Sample { float sx, sy, rotation, u, v; };
    float seconds = 0;
    std::uint32_t discrete_frames = 0;
    std::vector<Sample> samples;

    static StageUv transform(const Sample& frame) {
        const float c = std::cos(frame.rotation), s = std::sin(frame.rotation);
        return {c * frame.sx, -s * frame.sy, frame.u, s * frame.sx, c * frame.sy, frame.v};
    }

    StageUv sample(double elapsed) const {
        double phase = std::clamp(elapsed / seconds, 0.0, 1.0);
        if (discrete_frames > 1)
            phase = std::min(1.0, std::floor(phase * discrete_frames) / (discrete_frames - 1));
        const double frame = phase * (samples.size() - 1);
        const auto i = static_cast<std::size_t>(frame);
        const auto& a = samples[i];
        const auto& b = samples[std::min(i + 1, samples.size() - 1)];
        const auto lerp = [t = static_cast<float>(frame - i)](float start, float end) {
            return start + t * (end - start);
        };
        return transform({lerp(a.sx, b.sx), lerp(a.sy, b.sy), lerp(a.rotation, b.rotation),
                          lerp(a.u, b.u), lerp(a.v, b.v)});
    }

    bool scrolls(unsigned axis) const {
        if (discrete_frames > 1 || samples.empty()) return false;
        const auto& first = samples.front();
        const auto& last = samples.back();
        const float span = axis == 0 ? last.u - first.u : last.v - first.v;
        return std::abs(span) >= 0.999f;
    }

    bool repeats_atlas(const std::vector<StageVertex>& vertices, unsigned axis) const {
        if (discrete_frames <= 1 || vertices.empty()) return false;
        // Some sprite frames move the entire mesh into a neighboring copy of the atlas.
        return std::any_of(samples.begin(), samples.end(), [&](const Sample& frame) {
            const auto uv = transform(frame);
            const auto row = axis * 3;
            const auto coordinate = [&](const StageVertex& vertex) {
                return uv[row] * vertex.u + uv[row + 1] * vertex.v + uv[row + 2];
            };
            float low = coordinate(vertices.front()), high = low;
            for (const auto& vertex : vertices) {
                const auto value = coordinate(vertex);
                low = std::min(low, value);
                high = std::max(high, value);
            }
            return (low >= 1.0f && high > 1.0f) || (high <= 0.0f && low < 0.0f);
        });
    }
};

struct StageJointPose {
    std::array<float, 3> scale, translation;
    std::array<float, 4> rotation;
    void apply(StageVertex& vertex) const {
        const float x = vertex.x * scale[0], y = vertex.y * scale[1], z = vertex.z * scale[2];
        const auto [w, qx, qy, qz] = rotation;
        const float tx = 2 * (qy * z - qz * y);
        const float ty = 2 * (qz * x - qx * z);
        const float tz = 2 * (qx * y - qy * x);
        vertex.x = x + w * tx + qy * tz - qz * ty + translation[0];
        vertex.y = y + w * ty + qz * tx - qx * tz + translation[1];
        vertex.z = z + w * tz + qx * ty - qy * tx + translation[2];
    }
};

using StageMatrix = std::array<float,16>;

inline StageVertex stage_transform(StageVertex v, const StageMatrix& m) {
    return {v.x*m[0]+v.y*m[4]+v.z*m[8]+m[12], v.x*m[1]+v.y*m[5]+v.z*m[9]+m[13],
            v.x*m[2]+v.y*m[6]+v.z*m[10]+m[14],v.u,v.v,v.rgba};
}

struct StageAlignment {
    float x0=0, y0=0, z0=0, sx=1, sy=1, floor=0, width=0;
    bool mirror_x=false;
    StageVertex apply(StageVertex v) const {
        v.x=(v.x-x0)*sx;
        v.y=(v.y-y0)*sy+floor;
        v.z=(v.z-z0)*sx;
        if (mirror_x) v.x=width-v.x;
        return v;
    }
};

// Keep SGA samples per joint. Boardwalk's seven wheel layers share a 4,000
// sample clip, and baking every cabin vertex would cost over 230 MiB.
struct StageMotion {
    struct Track {
        std::string name;
        std::vector<StageJointPose> poses;
    };
    std::vector<Track> tracks;
    float seconds=0;
    unsigned steps=0;
    std::size_t frames=0;
};

// FUN_004a64b0 reads local time once for the scene. Keep the input outside
// simulation state so captures can supply a fixed time without changing play.
struct StageClock {
    int hour=0, minute=0, second=0;
    static StageClock local() {
        const auto now=std::time(nullptr);
        std::tm tm{};
#ifdef _WIN32
        if (localtime_s(&tm,&now)!=0) return {};
#else
        if (!localtime_r(&now,&tm)) return {};
#endif
        return {tm.tm_hour,tm.tm_min,tm.tm_sec};
    }
    float day_fraction() const {
        return (float(minute)/60.f)/24.f + float(hour)/24.f + ((float(second)/60.f)/60.f)/24.f;
    }
};

enum class StageTime { elapsed, minute, hour12 };

struct StageMesh {
    std::string material;
    std::vector<StageVertex> vertices;
    std::vector<unsigned> indices;
    StageUvClip idle_uv, intro_uv;
    StageTime time_source=StageTime::elapsed;
    double animation_seconds(double elapsed,const StageClock& clock) const {
        if (time_source==StageTime::minute) return clock.day_fraction()*24.f;
        if (time_source==StageTime::hour12) return clock.day_fraction()*2.f;
        return elapsed;
    }
    bool wrap_u = false, wrap_v = false;

    struct Joint {
        unsigned parent;
        StageMatrix inverse;
    };
    std::shared_ptr<const StageMotion> motion, intro_motion;
    std::vector<Joint> joints;
    std::vector<StageVertex> bind_vertices;
    std::vector<std::array<unsigned char,8>> skin;
    StageMatrix world{};
    StageAlignment alignment;
    double last_frame = -1;
    bool last_intro = false;

    struct EventClip {
        TrainCue cue;
        std::shared_ptr<const StageMotion> motion;
        StageUvClip uv;
        unsigned ticks=0;
    };
    std::size_t event_slot=std::size_t(-1);
    std::vector<EventClip> events;
    TrainCue last_event=TrainCue::idle;

    StageVertex sample_vertex(const StageMotion& clip, std::size_t i, std::size_t frame) const {
        StageVertex blended{};
        unsigned total=0;
        for (unsigned n=0;n<4;++n) {
            const unsigned weight=skin[i][4+n];
            if (!weight) continue;
            unsigned index=skin[i][n];
            auto point=stage_transform(bind_vertices[i],joints[index].inverse);
            while (index!=0xffffffffu) {
                clip.tracks[index].poses[frame].apply(point);
                index=joints[index].parent;
            }
            blended.x+=weight*point.x; blended.y+=weight*point.y; blended.z+=weight*point.z;
            total+=weight;
        }
        blended.x/=total; blended.y/=total; blended.z/=total;
        return alignment.apply(stage_transform(blended,world));
    }

    // 004a64b0 adds one float step per tick. Recreate the 120-second
    // elevator clock once so UVs, joints and seeks all use the same time.
    double clip_seconds(double elapsed) const {
        if (!intro_motion || intro_motion->seconds!=120 || elapsed<=0 || elapsed>=intro_motion->seconds) return elapsed;
        static const auto samples=[] {
            std::array<float,120*60+1> times{};
            for (std::size_t i=1;i<times.size();++i) times[i]=std::min(120.f,times[i-1]+1.f/60.f);
            return times;
        }();
        const auto tick=elapsed*60;
        const auto i=std::min(std::size_t(tick),samples.size()-2);
        return samples[i]+(samples[i+1]-samples[i])*(tick-i);
    }

    bool update_positions(double seconds, const EventClip* event=nullptr) {
        if (!motion) return false;
        if (!event) seconds=clip_seconds(seconds);
        // Use the same one-shot intro and looping idle timeline as uv_at.
        // A seek can jump between two distinct clips at the same sample index.
        const bool intro=!event && intro_motion && seconds<intro_motion->seconds;
        const auto& clip=event?*event->motion:intro?*intro_motion:*motion;
        if (!event && !intro && intro_motion) seconds-=intro_motion->seconds;
        double phase=std::fmod(seconds,clip.seconds)/clip.seconds;
        if (clip.steps>1) phase=std::floor(phase*clip.steps)/(clip.steps-1);
        const double frame=std::clamp(phase,0.0,1.0)*(clip.frames-1);
        const auto cue=event?event->cue:TrainCue::idle;
        if (last_frame==frame && last_intro==intro && last_event==cue) return false;
        last_event=cue;
        last_frame=frame;
        last_intro=intro;
        const auto i=std::size_t(frame);
        const float fraction=float(frame-i);
        for (std::size_t j=0;j<vertices.size();++j) {
            auto& v=vertices[j];
            const auto a=sample_vertex(clip,j,i);
            // Preserve position interpolation for clips sampled between keys.
            if (fraction==0) {
                v.x=a.x; v.y=a.y; v.z=a.z;
            } else {
                const auto b=sample_vertex(clip,j,i+1);
                v.x=a.x+(b.x-a.x)*fraction;
                v.y=a.y+(b.y-a.y)*fraction;
                v.z=a.z+(b.z-a.z)*fraction;
            }
        }
        return true;
    }

    // Longest supplied shake is 13 seconds. Accumulate the same float
    // increments as the scene clock, also when seeking directly to a tick.
    static const auto& shake_clock() {
        static const auto times=[] {
            std::array<float,16*60+1> samples{};
            for (std::size_t i=1;i<samples.size();++i) samples[i]=samples[i-1]+1.f/60.f;
            return samples;
        }();
        return times;
    }
    static double shake_seconds(unsigned tick) {
        const auto& clock=shake_clock();
        return clock[std::min<std::size_t>(tick,clock.size()-1)];
    }

    // A single draw sample drives the joints and atlas, including seeks
    // across a saved event and the restart of its ordinary idle animation.
    bool sample_scene(double time,std::uint64_t tick,const TrainEvents& train,StageUv& uv) {
        if (event_slot!=std::size_t(-1)) {
            if (event_slot<train.scenery.size()) {
                const auto& state=train.scenery[event_slot];
                if (state.active(tick)) {
                    const auto clip=std::find_if(events.begin(),events.end(),
                        [&](const auto& e){return e.cue==state.cue;});
                    if (clip!=events.end()) {
                        const double elapsed=shake_seconds(unsigned(tick-state.start));
                        uv=clip->uv.sample(elapsed);
                        return update_positions(elapsed,&*clip);
                    }
                } else if (state.duration && tick>=state.start) {
                    // End on idle frame zero, without replaying the stage entrance.
                    time=intro_uv.seconds+double(tick-state.start-state.duration)/60.;
                }
            }
        } else if (!events.empty()) {
            const auto& group=events.front().cue==TrainCue::special?train.passing:train.car;
            if (group.active(tick)) {
                const auto found=std::find_if(events.begin(),events.end(),
                    [&](const auto& event){return event.cue==group.cue;});
                if (found!=events.end()) {
                    static const auto clock=[] {
                        std::array<float,181> t{};
                        for (std::size_t i=1;i<t.size();++i) t[i]=t[i-1]+1.f/60.f;
                        return t;
                    }();
                    const auto seconds=clock[tick-group.start];
                    uv=found->uv.sample(seconds);
                    return update_positions(seconds,&*found);
                }
            } else if (tick>=group.start && group.cue!=TrainCue::idle) {
                time=double(tick-group.start-group.ticks())/60.;
            }
        }
        uv=uv_at(time);
        return update_positions(time);
    }

    bool animates_uv() const { return !idle_uv.samples.empty() || !intro_uv.samples.empty() || !events.empty(); }
    StageUv uv_at(double seconds) const {
        seconds=clip_seconds(seconds);
        if (seconds < intro_uv.seconds) return intro_uv.sample(seconds);
        if (idle_uv.samples.empty())
            return intro_uv.samples.empty() ? identity_stage_uv : intro_uv.sample(intro_uv.seconds);
        return idle_uv.sample(std::fmod(seconds - intro_uv.seconds, idle_uv.seconds));
    }
};

inline StageUvClip read_stage_uv_clip(const SpriteBytes& bytes) {
    StageReader reader(bytes);
    if (reader.string() != "3.0") return {};
    StageUvClip clip;
    clip.discrete_frames = static_cast<std::uint32_t>(reader.word(4));
    const auto joints = reader.word(8);
    const auto uv_tracks = reader.word(8);
    clip.seconds = reader.real();
    if (!uv_tracks) return {};
    if (!std::isfinite(clip.seconds) || clip.seconds <= 0)
        throw std::runtime_error("Invalid stage UV clip duration");
    // A clip can animate both the skeleton and the texture.
    for (std::uint64_t i = 0; i < joints; ++i) {
        reader.string();
        for (unsigned stride : {12u, 16u, 12u})
            reader.skip(reader.count(stride) * stride);
    }
    for (std::uint64_t i = 0; i < uv_tracks; ++i) {
        const auto name = reader.string();
        const auto frames = reader.count(8);
        clip.samples.resize(frames);
        for (auto& frame : clip.samples) {
            frame.sx = reader.real();
            frame.sy = reader.real();
        }
        if (reader.count(4) != frames) throw std::runtime_error("Invalid stage rotation track");
        for (auto& frame : clip.samples) frame.rotation = reader.real();
        if (reader.count(8) != frames) throw std::runtime_error("Invalid stage translation track");
        for (auto& frame : clip.samples) {
            frame.u = reader.real();
            frame.v = reader.real();
            if (!std::isfinite(frame.u) || !std::isfinite(frame.v) ||
                !std::isfinite(frame.rotation) || !std::isfinite(frame.sx) || !std::isfinite(frame.sy))
                throw std::runtime_error("Invalid stage UV sample");
        }
        if (name == "uv_track" && !clip.samples.empty()) return clip;
    }
    return {};
}

inline std::shared_ptr<const StageMotion> read_stage_motion(const SpriteBytes& clip) {
    StageReader animation(clip);
    if (animation.string()!="3.0") throw std::runtime_error("Invalid stage animation version");
    auto motion=std::make_shared<StageMotion>();
    motion->steps=unsigned(animation.word(4));
    const auto count=animation.word(8);
    if (!count || count>256) throw std::runtime_error("Invalid stage animation joint count");
    animation.skip(8);
    motion->seconds=animation.real();
    if (!std::isfinite(motion->seconds) || motion->seconds<=0)
        throw std::runtime_error("Invalid stage motion duration");
    motion->tracks.resize(static_cast<std::size_t>(count));
    for (auto& joint : motion->tracks) {
        joint.name=animation.string();
        const auto samples=animation.count(12);
        if (!samples || (motion->frames && motion->frames!=samples) || samples>8000000/count)
            throw std::runtime_error("Invalid stage motion samples");
        motion->frames=samples;
        joint.poses.resize(samples);
        const auto track=[&](auto field) {
            for (auto& pose : joint.poses) for (auto& v : pose.*field) {
                v=animation.real();
                if (!std::isfinite(v)) throw std::runtime_error("Invalid stage joint sample");
            }
        };
        track(&StageJointPose::scale);
        if (animation.count(16)!=samples) throw std::runtime_error("Invalid joint rotations");
        track(&StageJointPose::rotation);
        if (animation.count(12)!=samples) throw std::runtime_error("Invalid joint positions");
        track(&StageJointPose::translation);
    }
    return motion;
}

// SGM inverse binds and SGS ancestry belong to each mesh, even when the
// animation is shared. Validate all chains before sampling any vertices.
inline void read_stage_bindings(StageMesh& mesh, StageReader& geometry,
                                std::uint64_t count, const SpriteBytes& skeleton) {
    StageReader rig(skeleton);
    if (rig.string()!="2.0" || rig.word(8)!=count || mesh.motion->tracks.size()!=count)
        throw std::runtime_error("Invalid stage skeleton");
    mesh.joints.resize(static_cast<std::size_t>(count));
    geometry.skip(24); // axis-aligned mesh bounds
    for (std::size_t i=0;i<count;++i) {
        const auto name=geometry.string();
        if (rig.string()!=name || mesh.motion->tracks[i].name!=name)
            throw std::runtime_error("Stage joint order differs");
        mesh.joints[i].parent=unsigned(rig.word(4));
        rig.skip(64);
    }
    for (auto& joint : mesh.joints) {
        for (auto& v : joint.inverse) v=geometry.real();
        auto index=joint.parent;
        for (std::size_t depth=1;index!=0xffffffffu;++depth) {
            if (depth>=count || index>=count) throw std::runtime_error("Invalid stage joint hierarchy");
            index=mesh.joints[index].parent;
        }
    }
    for (const auto& row : mesh.skin) {
        unsigned total=0;
        for (unsigned n=0;n<4;++n) {
            if (row[4+n] && row[n]>=count) throw std::runtime_error("Invalid stage vertex joint");
            total+=row[4+n];
        }
        if (!total) throw std::runtime_error("Unweighted stage vertex");
    }
}

inline StageMesh read_stage_mesh(const SpriteBytes& bytes, const StageMatrix& transform,
                                 const SpriteBytes& skeleton={}, std::shared_ptr<const StageMotion> motion={},
                                 bool require_skinning=false) {
    StageReader reader(bytes);
    if (reader.string() != "2.0") throw std::runtime_error("Unsupported stage mesh version");
    StageMesh mesh;
    mesh.material = reader.string();
    reader.skip(52);
    const auto layout = reader.string();
    const auto stride = reader.word(8);
    const bool rigid = layout == "float p[3],n[3],uv[2]; uchar4 c;" && stride == 36;
    const bool skinned = layout == "float p[3],n[3],uv[2]; uchar4 c; uchar4 j[4],jw[4];" && stride == 44;
    if (!rigid && !skinned)
        throw std::runtime_error("Unsupported stage vertex layout");
    const auto vertices = reader.word(8);
    const auto triangles = reader.word(8);
    const auto joint_count = reader.word(8);
    const bool animated = skinned && !skeleton.empty() && motion;
    if (skinned && require_skinning && !animated)
        throw std::runtime_error("Stage mesh is missing its animation or skeleton");
    if (vertices > bytes.size() / stride || triangles > bytes.size() / 6)
        throw std::runtime_error("Invalid stage mesh size");
    for (std::uint64_t i = 0; i < vertices; ++i) {
        const float x = reader.real(), y = reader.real(), z = reader.real();
        reader.skip(12);
        const StageVertex v{x,y,z,reader.real(),reader.real(),static_cast<unsigned>(reader.word(4))};
        mesh.vertices.push_back(animated ? v : stage_transform(v,transform));
        if (animated) {
            for (auto& byte : mesh.skin.emplace_back()) byte=static_cast<unsigned char>(reader.word(1));
        } else if (skinned) reader.skip(8);
    }
    for (std::uint64_t i = 0; i < triangles * 3; ++i) {
        const auto index = reader.word(2);
        if (index >= vertices) throw std::runtime_error("Invalid stage mesh index");
        mesh.indices.push_back(static_cast<unsigned>(index));
    }
    if (animated) {
        mesh.motion=std::move(motion);
        mesh.world=transform;
        mesh.bind_vertices=mesh.vertices;
        read_stage_bindings(mesh,reader,joint_count,skeleton);
    }
    return mesh;
}

// Result and super-flash cues have their own entry transitions. A new
// transition can replace a shake on the same mesh (004a8260).
inline void trigger_stage_transition(const std::vector<StageMesh>& meshes,TrainEvents& state,
                                     std::uint64_t tick,TrainCue cue) {
    for (const auto& mesh:meshes) {
        if (mesh.event_slot==std::size_t(-1)) continue;
        for (const auto& clip:mesh.events) {
            if (clip.cue!=cue) continue;
            if (state.scenery.size()<=mesh.event_slot) state.scenery.resize(mesh.event_slot+1);
            state.scenery[mesh.event_slot]={tick,clip.ticks,cue};
            break;
        }
    }
}

// Dispatch the strongest shake on this simulation tick. Each object can
// finish its own reaction before accepting another, even across skipped draws.
inline void trigger_stage_shake(const std::vector<StageMesh>& meshes,TrainEvents& state,std::uint64_t tick) {
    const auto& hit=state.pending;
    if (!hit.strongest && !hit.special) return;
    TrainCue cue=TrainCue::idle;
    switch (hit.strongest) {
    case 1: cue=TrainCue::light; break;
    case 2: cue=TrainCue::medium; break;
    case 3: case 5: case 6: case 8: cue=TrainCue::hard; break;
    }
    for (const auto& mesh:meshes) {
        if (mesh.event_slot==std::size_t(-1) || mesh.clip_seconds(tick/60.)<mesh.intro_uv.seconds) continue;
        if (state.scenery.size()<=mesh.event_slot) state.scenery.resize(mesh.event_slot+1);
        auto& slot=state.scenery[mesh.event_slot];
        if (slot.active(tick)) continue;
        // 005a5510 dispatches SuperHard first, then Hard. Only idle meshes
        // without the more specific animation can accept the second event.
        if (hit.strongest==5) {
            const auto special=std::find_if(mesh.events.begin(),mesh.events.end(),
                [](const auto& clip){return clip.cue==TrainCue::super_hard;});
            if (special!=mesh.events.end()) {
                slot={tick,special->ticks,special->cue};
                continue;
            }
        }
        for (const auto& clip:mesh.events) {
            if (clip.cue!=cue && !(hit.special && clip.cue==TrainCue::special)) continue;
            slot={tick,clip.ticks,clip.cue};
            break;
        }
    }
}

inline std::vector<StageMesh> read_stage_scene(SpriteArchive& assets,
                                              const std::string& level, float width,
                                              float height, float floor,
                                              const StageVisibility& visibility={}) {
    const auto prefix = "stages/" + level + "/";
    // The airships and suspended buildings are detached in the bind pose.
    // If their rig data is unavailable, use the level's authored flat fallback.
    const bool rooftops=level=="rooftops_day_3d" || level=="rooftops_night_3d";
    const bool medici=level=="medici_office_3d";
    const bool train=level=="training_3d";
    const auto bytes = assets.read(prefix + "background.sgi.msb");
    StageReader reader(bytes);
    const auto version = reader.string();
    if (version != "2.0" && version != "2.1") throw std::runtime_error("Unsupported stage scene version");
    const auto count = reader.word(8);
    std::vector<StageMesh> meshes;
    StageMesh plane;
    const bool street=level=="new_meridian_3d";
    std::size_t floor_index=std::size_t(-1),event_slots=0;
    bool train_floor=false;
    std::unordered_map<std::string,std::shared_ptr<const StageMotion>> motions;
    for (std::uint64_t i = 0; i < count; ++i) {
        const auto node = reader.string(), shape = reader.string();
        std::array<float, 16> transform;
        for (auto& value : transform) value = reader.real();
        reader.skip(version == "2.1" ? 6 : 2);
        const auto tracks = reader.word(8);
        std::string idle, intro, clock_clip;
        std::vector<std::pair<TrainCue,std::string>> cues;
        auto time_source=StageTime::elapsed;
        for (std::uint64_t track = 0; track < tracks; ++track) {
            const auto event = reader.string(), clip = reader.string();
            if (event == "idle" || event == "Idle") idle = clip;
            if (event == "intro") intro = clip;
            if (event=="CamShakeLight") cues.emplace_back(TrainCue::light,clip);
            if (event=="CamShakeMed") cues.emplace_back(TrainCue::medium,clip);
            if (event=="CamShakeHard") cues.emplace_back(TrainCue::hard,clip);
            if (event=="CamShakeSuperHard") cues.emplace_back(TrainCue::super_hard,clip);
            if (event=="win") cues.emplace_back(TrainCue::win,clip);
            if (event=="superfreeze") cues.emplace_back(TrainCue::super_freeze,clip);
            if (event=="CamShakeOncePerGame") cues.emplace_back(TrainCue::special,clip);
            if (level=="boardwalk_3d" && (event=="time_min" || event=="time_12hour")) {
                time_source=event=="time_min" ? StageTime::minute : StageTime::hour12;
                clock_clip=clip;
            }
        }
        if (!clock_clip.empty()) idle=clock_clip;
        SpriteBytes skeleton, clip;
        std::shared_ptr<const StageMotion> motion;
        if (!idle.empty()) {
            clip=assets.read(prefix+idle+".sga.msb");
            const auto name=prefix+shape+".sgs.msb";
            if (assets.find_entry(name)) {
                skeleton=assets.read(name);
                auto& cached=motions[idle];
                if (!cached) cached=read_stage_motion(clip);
                motion=cached;
            }
        }
        auto mesh = read_stage_mesh(assets.read(prefix + shape + ".sgm.msb"), transform,skeleton,motion,rooftops || medici || train);
        mesh.time_source=time_source;
        if (node == "FightPlane") {
            plane = std::move(mesh);
        } else if (!mesh.indices.empty() && visibility.visible(shape)) {
            if (!idle.empty()) mesh.idle_uv = read_stage_uv_clip(clip);
            if (medici && mesh.motion && intro.empty() && shape!="lightlocShape")
                throw std::runtime_error("Missing Medici elevator intro");
            if (!intro.empty()) {
                const auto intro_clip=assets.read(prefix + intro + ".sga.msb");
                mesh.intro_uv=read_stage_uv_clip(intro_clip);
                if (mesh.motion) {
                    auto& cached=motions[intro];
                    if (!cached) cached=read_stage_motion(intro_clip);
                    if ((medici && cached->seconds!=120) || mesh.intro_uv.seconds!=cached->seconds ||
                        cached->tracks.size()!=mesh.joints.size())
                        throw std::runtime_error("Invalid stage intro skeleton");
                    for (std::size_t j=0;j<mesh.joints.size();++j) {
                        if (cached->tracks[j].name!=mesh.motion->tracks[j].name)
                            throw std::runtime_error("Stage intro joint order differs");
                    }
                    mesh.intro_motion=cached;
                }
            }
            for (const auto& [cue,name]:cues) {
                const auto bytes=assets.read(prefix+name+".sga.msb");
                auto& motion=motions[name];
                if (mesh.motion && !motion) motion=read_stage_motion(bytes);
                auto uv=read_stage_uv_clip(bytes);
                const auto duration=cue==TrainCue::light?.9f:cue==TrainCue::medium?1.1f:
                    cue==TrainCue::hard?2.f:3.f;
                if (train && (!mesh.motion || uv.seconds!=duration || !motion->steps))
                    throw std::runtime_error("Invalid train event clip");
                if (uv.samples.empty() || uv.seconds>StageMesh::shake_clock().back() ||
                    (mesh.motion && (motion->tracks.size()!=mesh.joints.size() ||
                    motion->seconds!=uv.seconds || motion->steps!=uv.discrete_frames ||
                    (train && uv.samples.size()!=motion->frames))))
                    throw std::runtime_error("Invalid stage shake clip");
                for (std::size_t j=0;j<mesh.joints.size();++j)
                    if (motion->tracks[j].name!=mesh.motion->tracks[j].name)
                        throw std::runtime_error("Stage shake joint order differs");
                const auto& clock=StageMesh::shake_clock();
                const auto ticks=unsigned(std::lower_bound(clock.begin(),clock.end(),uv.seconds)-clock.begin());
                mesh.events.push_back({cue,mesh.motion?motion:nullptr,std::move(uv),ticks});
            }
            // Texture wrapping can come from scrolling or from a UV track that repeats part of the
            // atlas.
            const auto wraps = [&](unsigned axis) {
                for (const auto& clip:mesh.events)
                    if (clip.uv.scrolls(axis) || clip.uv.repeats_atlas(mesh.vertices,axis)) return true;
                return mesh.idle_uv.scrolls(axis) || mesh.intro_uv.scrolls(axis) ||
                    mesh.idle_uv.repeats_atlas(mesh.vertices, axis) || mesh.intro_uv.repeats_atlas(mesh.vertices, axis);
            };
            mesh.wrap_u = wraps(0);
            mesh.wrap_v = wraps(1);
            if (train && shape=="stageStageShape") train_floor=bool(mesh.motion);
            if (!train && !mesh.events.empty()) mesh.event_slot=event_slots++;
            if ((medici && shape=="fg_floorshape") || (street && shape=="mesh_BackDrop0001_geo2Shape"))
                floor_index=meshes.size();
            meshes.push_back(std::move(mesh));
        }
    }
    if (train && !train_floor) throw std::runtime_error("Missing animated train floor");
    // Draw translucent pavement or elevator flooring after the reflected
    // scenery. Otherwise the dark reflection plane cuts through the street.
    if (medici || street) {
        if (floor_index>=meshes.size()) throw std::runtime_error("Missing reflective stage floor");
        std::rotate(meshes.begin()+floor_index,meshes.begin()+floor_index+1,meshes.end());
    }
    // Use the FightPlane bounds to align the scenery with Training coordinates.
    if (plane.vertices.empty()) throw std::runtime_error("Stage has no FightPlane");
    auto lo = plane.vertices.front(), hi = lo;
    for (const auto& v : plane.vertices) {
        lo.x = std::min(lo.x, v.x);
        lo.y = std::min(lo.y, v.y);
        lo.z = std::min(lo.z, v.z);
        hi.x = std::max(hi.x, v.x);
        hi.y = std::max(hi.y, v.y);
        hi.z = std::max(hi.z, v.z);
    }
    if (hi.x <= lo.x || hi.y <= lo.y) throw std::runtime_error("Invalid FightPlane bounds");
    const float sx = width / (hi.x - lo.x), sy = height / (hi.y - lo.y);
    // Boardwalk is authored with the opposite horizontal axis.
    const StageAlignment alignment{lo.x,lo.y,(lo.z+hi.z)*0.5f,sx,sy,floor,width,level=="boardwalk_3d"};
    for (auto& mesh : meshes) {
        if (mesh.motion) {
            mesh.alignment=alignment;
            mesh.update_positions(0);
        } else {
            for (auto& v : mesh.vertices) v=alignment.apply(v);
        }
    }
    return meshes;
}

inline std::vector<StageMesh> read_stage_scene(const std::filesystem::path& archive,
                                              const std::string& level, float width,
                                              float height, float floor) {
    SpriteArchive assets(archive);
    return read_stage_scene(assets, level, width, height, floor);
}
}
