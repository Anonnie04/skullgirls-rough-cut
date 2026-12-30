#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <vector>

namespace skullgirls {

// The actor's transient 0x3f is sampled on executed records. Code 10
// dispatches separately. The other actors compete by numeric value.
struct StageShakeRequest {
    unsigned strongest=0;
    bool special=false;

    void add(float value) {
        if (!(value>0 && value<11)) return;
        const auto code=static_cast<unsigned>(value);
        if (code==10) special=true;
        else strongest=std::max(strongest,code);
    }
    void take(StageShakeRequest& other) {
        strongest=std::max(strongest,other.strongest);
        special|=other.special;
        other={};
    }
};

enum class TrainCue { idle, light, medium, hard, special, super_hard, win, super_freeze };

// 004a81a0 starts each mapped mesh only when its current clip is idle.
// The passengers/car and the passing train use disjoint groups of meshes.
struct TrainEvents {
    struct Group {
        TrainCue cue=TrainCue::idle;
        std::uint64_t start=0;

        // The original float clock crosses 0.9, 1.1, 2 and 3 seconds on
        // ticks 55, 67, 121 and 181. Keep the last discrete pose until then.
        unsigned ticks() const {
            switch (cue) {
            case TrainCue::light: return 55;
            case TrainCue::medium: return 67;
            case TrainCue::hard: return 121;
            case TrainCue::special: return 181;
            default: return 0;
            }
        }
        bool active(std::uint64_t tick) const {
            return tick>=start && tick-start<ticks();
        }
    };
    Group car, passing;
    // Unlike the two train groups, scenery in other stages has independent
    // clip lengths. Save the clocks with the match, including during rollback.
    struct Scenery {
        std::uint64_t start=0;
        unsigned duration=0;
        TrainCue cue=TrainCue::idle;
        bool active(std::uint64_t tick) const { return tick>=start && tick-start<duration; }
    };
    std::vector<Scenery> scenery;
    StageShakeRequest pending;

    void commit(std::uint64_t tick) {
        if (pending.special && !passing.active(tick)) passing={TrainCue::special,tick};
        if (!car.active(tick)) {
            // 005a5510 also emits CamShakeHard for SuperHard/UltraHard.
            switch (pending.strongest) {
            case 1: car={TrainCue::light,tick}; break;
            case 2: car={TrainCue::medium,tick}; break;
            case 3: case 5: case 6: case 8: car={TrainCue::hard,tick}; break;
            }
        }
        pending={};
    }
};

} // namespace skullgirls
