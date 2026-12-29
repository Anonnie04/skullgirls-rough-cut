#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <vector>

namespace skullgirls {

// The ordinary .rnd path uses 0046CAA0 / 0046CEC0, not the online wire
// encoder. Only the direction and button fields carried by that codec live
// here. Reader-owned auxiliary fields/pointers are cleared by the original.
struct OriginalReplayInput {
    std::uint8_t direction=9;
    std::array<std::uint8_t,15> buttons{{4,4,4,4,4,4,4,4,4,4,4,4,4,4,4}};
};
using OriginalReplayInputBytes=std::array<std::uint8_t,5>;

// 0046CAA0: twelve states occupy the high-to-low pairs in three bytes.
// The thirteenth is written in the LOW pair of a separate final byte.
inline OriginalReplayInputBytes original_replay_pack(const OriginalReplayInput& input) {
    OriginalReplayInputBytes bytes{};bytes[0]=input.direction;
    const auto packed=[](std::uint8_t state)->std::uint8_t {
        return state==1?1:state==3?2:state==4?3:0;
    };
    for(unsigned i=0;i<12;++i)bytes[1+i/4]|=std::uint8_t(packed(input.buttons[i])<<(6-2*(i%4)));
    bytes[4]=packed(input.buttons[12]);
    return bytes;
}

// 0046CEC0 consumes five bytes but forces button slots 12..14 to released.
// Invalid directions leave the caller's prior direction unchanged. A round
// record starts with 9 (0057B1F0), whereas an existing packet may differ.
inline OriginalReplayInput original_replay_unpack(const OriginalReplayInputBytes& bytes,
        OriginalReplayInput input={}) {
    if(bytes[0]<10)input.direction=bytes[0];
    constexpr std::array<std::uint8_t,4> states{{0,1,3,4}};
    for(unsigned i=0;i<12;++i)input.buttons[i]=states[(bytes[1+i/4]>>(6-2*(i%4)))&3];
    input.buttons[12]=input.buttons[13]=input.buttons[14]=4;
    return input;
}

struct OriginalReplayFrame {
    std::array<OriginalReplayInput,2> inputs{};
    std::array<std::uint32_t,2> random{};
};
struct OriginalReplayRound {
    std::vector<OriginalReplayFrame> frames;
    // 005C01C0 may append a GGPO text log. 005BEFA0 ignores it for playback.
    std::vector<std::uint8_t> trailer;
};

// 005BEFA0's ordinary round format: endian marker, version 2, count, then
// two packed inputs and two RNG words per frame. Malformed-file rejection is
// a host boundary: the native loader does not reliably reject short reads.
inline OriginalReplayRound read_original_replay(const std::vector<std::uint8_t>& bytes,
        std::size_t frame_limit=1000000) {
    if(bytes.size()<7)throw std::runtime_error("Truncated replay header");
    const bool swapped=bytes[0]=='0'&&bytes[1]=='1';
    if(!swapped&&(bytes[0]!='1'||bytes[1]!='0'))throw std::runtime_error("Invalid replay endian marker");
    if(bytes[2]!=2)throw std::runtime_error("Unsupported replay input version");
    const auto word=[&](std::size_t offset) {
        std::uint32_t value=0;
        for(unsigned i=0;i<4;++i)value|=std::uint32_t(bytes[offset+i])<<(8*(swapped?3-i:i));
        return value;
    };
    const auto count=word(3);
    if(count>frame_limit)throw std::runtime_error("Replay exceeds frame limit");
    if(count>(bytes.size()-7)/18)throw std::runtime_error("Truncated replay frames");
    OriginalReplayRound round;round.frames.resize(count);
    std::size_t offset=7;
    for(auto& frame:round.frames) {
        for(auto& input:frame.inputs) {
            OriginalReplayInputBytes packed{};
            for(auto& byte:packed)byte=bytes[offset++];
            input=original_replay_unpack(packed);
        }
        for(auto& random:frame.random){random=word(offset);offset+=4;}
    }
    round.trailer.assign(bytes.begin()+offset,bytes.end());
    return round;
}

inline std::vector<std::uint8_t> write_original_replay(const OriginalReplayRound& round) {
    if(round.frames.size()>std::numeric_limits<std::uint32_t>::max() ||
       round.trailer.size()>std::numeric_limits<std::size_t>::max()-7 ||
       round.frames.size()>(std::numeric_limits<std::size_t>::max()-7-round.trailer.size())/18)
        throw std::runtime_error("Replay is too large to encode");
    std::vector<std::uint8_t> bytes;bytes.reserve(7+round.frames.size()*18+round.trailer.size());
    bytes.insert(bytes.end(),{'1','0',2});
    const auto word=[&](std::uint32_t value){for(unsigned i=0;i<4;++i)bytes.push_back(std::uint8_t(value>>(i*8)));};
    word(std::uint32_t(round.frames.size()));
    for(const auto& frame:round.frames) {
        for(const auto& input:frame.inputs){const auto packed=original_replay_pack(input);bytes.insert(bytes.end(),packed.begin(),packed.end());}
        for(auto random:frame.random)word(random);
    }
    bytes.insert(bytes.end(),round.trailer.begin(),round.trailer.end());
    return bytes;
}

} // namespace skullgirls
