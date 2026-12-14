#pragma once

#include "sprite_asset.hpp"
#include <algorithm>
#include <array>
#include <stdexcept>
#include <cstring>
#include <cmath>

namespace skullgirls {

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

struct StageMesh {
    std::string material;
    std::vector<StageVertex> vertices;
    std::vector<unsigned> indices;
    StageUvClip idle_uv, intro_uv;
    bool wrap_u = false, wrap_v = false;
    // Sampled vertex positions share the mesh's immutable UVs and colors.
    using Position = std::array<float,3>;
    std::vector<std::vector<Position>> idle_positions;
    float motion_seconds = 0;
    unsigned motion_steps = 0;
    double last_frame = -1;

    bool update_positions(double seconds) {
        if (idle_positions.empty()) return false;
        double phase = std::fmod(seconds,motion_seconds)/motion_seconds;
        if (motion_steps>1) phase=std::floor(phase*motion_steps)/(motion_steps-1);
        const double frame = std::clamp(phase,0.0,1.0)*(idle_positions.size()-1);
        if (last_frame==frame) return false;
        last_frame=frame;
        const auto i=std::size_t(frame);
        const auto& a=idle_positions[i];
        const auto& b=idle_positions[std::min(i+1,idle_positions.size()-1)];
        const float fraction=float(frame-i);
        for (unsigned j=0;j<vertices.size();++j) {
            auto& v=vertices[j];
            v.x=a[j][0]+(b[j][0]-a[j][0])*fraction;
            v.y=a[j][1]+(b[j][1]-a[j][1])*fraction;
            v.z=a[j][2]+(b[j][2]-a[j][2])*fraction;
        }
        return true;
    }

    bool animates_uv() const { return !idle_uv.samples.empty() || !intro_uv.samples.empty(); }
    StageUv uv_at(double seconds) const {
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

// Place the Ferris wheel using its two shared parent joints in the first idle pose.
inline void place_boardwalk_wheel(StageMesh& mesh, const SpriteBytes& bytes) {
    StageReader reader(bytes);
    if (reader.string() != "3.0") throw std::runtime_error("Unsupported stage clip version");
    reader.skip(4);
    const auto joints = reader.word(8);
    reader.skip(12);
    if (joints < 2) throw std::runtime_error("Missing Ferris wheel placement tracks");
    const auto first_sample = [&](auto& values) {
        const auto stride = sizeof(float) * values.size();
        const auto count = reader.count(static_cast<unsigned>(stride));
        if (!count) throw std::runtime_error("Missing Ferris wheel placement sample");
        for (auto& value : values) value = reader.real();
        reader.skip((count - 1) * stride);
    };
    const auto read_pose = [&](const char* joint) {
        if (reader.string() != joint) throw std::runtime_error("Missing Ferris wheel placement track");
        StageJointPose pose;
        first_sample(pose.scale);
        first_sample(pose.rotation);
        first_sample(pose.translation);
        return pose;
    };
    const auto root = read_pose("FerrisWheel_root_jnt");
    const auto wheel = read_pose("FerrisWheel_scale_jnt");
    for (auto& vertex : mesh.vertices) {
        wheel.apply(vertex);
        root.apply(vertex);
    }
}

using StageMatrix = std::array<float,16>;

inline StageVertex stage_transform(StageVertex v, const StageMatrix& m) {
    return {v.x*m[0]+v.y*m[4]+v.z*m[8]+m[12], v.x*m[1]+v.y*m[5]+v.z*m[9]+m[13],
            v.x*m[2]+v.y*m[6]+v.z*m[10]+m[14],v.u,v.v,v.rgba};
}

// SGM stores an inverse bind matrix per joint. SGS supplies the parent
// indices (not necessarily in traversal order), SGA the local animation.
inline void read_stage_motion(StageMesh& mesh, StageReader& geometry, const StageMatrix& world,
                              const std::vector<std::array<unsigned char,8>>& skin,
                              std::size_t count, const SpriteBytes& skeleton, const SpriteBytes& clip) {
    StageReader rig(skeleton), animation(clip);
    if (rig.string()!="2.0" || rig.word(8)!=count || !count || count>256 || animation.string()!="3.0")
        throw std::runtime_error("Invalid stage skeleton");
    mesh.motion_steps=unsigned(animation.word(4));
    if (animation.word(8)!=count) throw std::runtime_error("Stage animation joint count differs");
    animation.skip(8);
    mesh.motion_seconds=animation.real();
    if (!std::isfinite(mesh.motion_seconds) || mesh.motion_seconds<=0)
        throw std::runtime_error("Invalid stage motion duration");
    struct Joint {
        unsigned parent;
        StageMatrix inverse;
        std::vector<StageJointPose> poses;
    };
    std::vector<Joint> joints(count);
    geometry.skip(24); // axis-aligned mesh bounds
    std::size_t frames=0;
    for (auto& joint : joints) {
        const auto name=geometry.string();
        if (rig.string()!=name || animation.string()!=name)
            throw std::runtime_error("Stage joint order differs");
        joint.parent=unsigned(rig.word(4));
        rig.skip(64);
        const auto samples=animation.count(12);
        if (!samples || (frames && frames!=samples) || samples>8000000/std::max<std::size_t>(1,mesh.vertices.size()))
            throw std::runtime_error("Invalid stage motion samples");
        frames=samples;
        joint.poses.resize(frames);
        const auto track=[&](auto field) {
            for (auto& pose : joint.poses) for (auto& v : pose.*field) {
                v=animation.real();
                if (!std::isfinite(v)) throw std::runtime_error("Invalid stage joint sample");
            }
        };
        track(&StageJointPose::scale);
        if (animation.count(16)!=frames) throw std::runtime_error("Invalid joint rotations");
        track(&StageJointPose::rotation);
        if (animation.count(12)!=frames) throw std::runtime_error("Invalid joint positions");
        track(&StageJointPose::translation);
    }
    for (auto& joint : joints) for (auto& v : joint.inverse) v=geometry.real();
    mesh.idle_positions.resize(frames);
    for (std::size_t t=0;t<frames;++t) {
        auto& positions=mesh.idle_positions[t];
        positions.reserve(mesh.vertices.size());
        for (std::size_t i=0;i<mesh.vertices.size();++i) {
            StageVertex blended{};
            unsigned total=0;
            for (unsigned n=0;n<4;++n) {
                const unsigned weight=skin[i][4+n];
                if (!weight) continue;
                unsigned index=skin[i][n];
                if (index>=count) throw std::runtime_error("Invalid stage vertex joint");
                auto point=stage_transform(mesh.vertices[i],joints[index].inverse);
                for (std::size_t depth=0; index!=0xffffffffu; ++depth) {
                    if (depth>=count || index>=count) throw std::runtime_error("Invalid stage joint hierarchy");
                    joints[index].poses[t].apply(point);
                    index=joints[index].parent;
                }
                blended.x+=weight*point.x; blended.y+=weight*point.y; blended.z+=weight*point.z;
                total+=weight;
            }
            if (!total) throw std::runtime_error("Unweighted stage vertex");
            blended.x/=total; blended.y/=total; blended.z/=total;
            const auto p=stage_transform(blended,world);
            positions.push_back({p.x,p.y,p.z});
        }
    }
}

inline StageMesh read_stage_mesh(const SpriteBytes& bytes, const StageMatrix& transform,
                                 const SpriteBytes& skeleton={}, const SpriteBytes& clip={}) {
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
    const bool animated = skinned && !skeleton.empty() && !clip.empty();
    std::vector<std::array<unsigned char,8>> skin;
    if (vertices > bytes.size() / stride || triangles > bytes.size() / 6)
        throw std::runtime_error("Invalid stage mesh size");
    for (std::uint64_t i = 0; i < vertices; ++i) {
        const float x = reader.real(), y = reader.real(), z = reader.real();
        reader.skip(12);
        const StageVertex v{x,y,z,reader.real(),reader.real(),static_cast<unsigned>(reader.word(4))};
        mesh.vertices.push_back(animated ? v : stage_transform(v,transform));
        if (animated) {
            for (auto& byte : skin.emplace_back()) byte=static_cast<unsigned char>(reader.word(1));
        } else if (skinned) reader.skip(8);
    }
    for (std::uint64_t i = 0; i < triangles * 3; ++i) {
        const auto index = reader.word(2);
        if (index >= vertices) throw std::runtime_error("Invalid stage mesh index");
        mesh.indices.push_back(static_cast<unsigned>(index));
    }
    if (animated) read_stage_motion(mesh,reader,transform,skin,joint_count,skeleton,clip);
    return mesh;
}

inline std::vector<StageMesh> read_stage_scene(SpriteArchive& assets,
                                              const std::string& level, float width,
                                              float height, float floor) {
    const auto prefix = "stages/" + level + "/";
    const auto bytes = assets.read(prefix + "background.sgi.msb");
    StageReader reader(bytes);
    const auto version = reader.string();
    if (version != "2.0" && version != "2.1") throw std::runtime_error("Unsupported stage scene version");
    const auto count = reader.word(8);
    std::vector<StageMesh> meshes;
    StageMesh plane;
    for (std::uint64_t i = 0; i < count; ++i) {
        const auto node = reader.string(), shape = reader.string();
        std::array<float, 16> transform;
        for (auto& value : transform) value = reader.real();
        reader.skip(version == "2.1" ? 6 : 2);
        const auto tracks = reader.word(8);
        std::string idle, intro;
        for (std::uint64_t track = 0; track < tracks; ++track) {
            const auto event = reader.string(), clip = reader.string();
            if (event == "idle" || event == "Idle") idle = clip;
            if (event == "intro") intro = clip;
        }
        SpriteBytes skeleton, clip;
        if (!idle.empty()) {
            clip=assets.read(prefix+idle+".sga.msb");
            const auto name=prefix+shape+".sgs.msb";
            const auto& entries=assets.entries();
            if (level=="innsmouth_night_3d" && std::any_of(entries.begin(),entries.end(),
                    [&](const auto& entry){return entry.name==name;})) skeleton=assets.read(name);
        }
        auto mesh = read_stage_mesh(assets.read(prefix + shape + ".sgm.msb"), transform,skeleton,clip);
        if (node == "FightPlane") {
            plane = std::move(mesh);
        } else if (!mesh.indices.empty()) {
            if (!idle.empty()) {
                if (level == "boardwalk_3d" && idle == "ferrisWheel_idle")
                    place_boardwalk_wheel(mesh, clip);
                mesh.idle_uv = read_stage_uv_clip(clip);
            }
            if (!intro.empty())
                mesh.intro_uv = read_stage_uv_clip(assets.read(prefix + intro + ".sga.msb"));
            // Texture wrapping can come from scrolling or from a UV track that repeats part of the
            // atlas.
            const auto wraps = [&](unsigned axis) {
                return mesh.idle_uv.scrolls(axis) || mesh.intro_uv.scrolls(axis) ||
                    mesh.idle_uv.repeats_atlas(mesh.vertices, axis) || mesh.intro_uv.repeats_atlas(mesh.vertices, axis);
            };
            mesh.wrap_u = wraps(0);
            mesh.wrap_v = wraps(1);
            meshes.push_back(std::move(mesh));
        }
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
    const bool mirror_x = level == "boardwalk_3d";
    for (auto& mesh : meshes) {
        const auto align=[&](float& x,float& y,float& z) {
            x=(x-lo.x)*sx;
            y=(y-lo.y)*sy+floor;
            z=(z-(lo.z+hi.z)*0.5f)*sx;
            if (mirror_x) x=width-x;
        };
        if (mesh.idle_positions.empty()) {
            for (auto& v : mesh.vertices) align(v.x,v.y,v.z);
        } else {
            for (auto& sample : mesh.idle_positions) for (auto& v : sample) align(v[0],v[1],v[2]);
            mesh.update_positions(0);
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
