#pragma once
#include "original_replay.hpp"
#include <algorithm>
#include <optional>

namespace skullgirls {
struct ReplayHostInput {std::uint32_t held=0,edges=0;};
struct ReplayHostFrame {
    std::array<ReplayHostInput,2> inputs{};
    std::array<std::uint32_t,2> before_random{};
};
struct ReplayHostInitial {
    std::uint64_t stage_tick=0,next_entity=1;
    std::uint32_t intro_cycle=0,win_cycle=0;
    std::array<std::uint32_t,2> wins{},held{},previous{},intro_buttons{};
    std::array<std::array<std::uint32_t,3>,2> assists{};
};
struct ReplayHostData {ReplayHostInitial initial;std::vector<ReplayHostFrame> frames;};

// Host input has a separate queued-edge field and can retain simultaneous
// opposite directions. The original packet cannot encode those tuples exactly.
// Preserve them in a versioned trailer, which 005BEFA0 ignores. This extension
// describes the host adapter; it is not claimed to be an original file format.
inline std::vector<std::uint8_t> write_replay_host(const ReplayHostData& data) {
    if(data.frames.size()>1000000)throw std::runtime_error("Host replay exceeds frame limit");
    std::vector<std::uint8_t> out{'R','C','R','E','P','L','A','Y',1};
    const auto word=[&](std::uint32_t v){for(unsigned n=0;n<4;++n)out.push_back(std::uint8_t(v>>(8*n)));};
    const auto wide=[&](std::uint64_t v){word(std::uint32_t(v));word(std::uint32_t(v>>32));};
    word(std::uint32_t(data.frames.size()));wide(data.initial.stage_tick);wide(data.initial.next_entity);
    word(data.initial.intro_cycle);word(data.initial.win_cycle);
    for(const auto& values:{data.initial.wins,data.initial.held,data.initial.previous,data.initial.intro_buttons})for(auto v:values)word(v);
    for(const auto& side:data.initial.assists)for(auto v:side)word(v);
    for(const auto& frame:data.frames) {
        for(const auto& input:frame.inputs){if((input.held&~1023u)||(input.edges&~1008u))throw std::runtime_error("Invalid host replay input");word(input.held);word(input.edges);}
        for(auto v:frame.before_random)word(v);
    }
    return out;
}
inline std::optional<ReplayHostData> read_replay_host(const std::vector<std::uint8_t>& bytes,std::size_t frames) {
    constexpr char marker[]="RCREPLAY";
    if(bytes.size()<8||!std::equal(bytes.begin(),bytes.begin()+8,marker))return {};
    constexpr std::size_t header=93;
    if(bytes.size()<header||bytes[8]!=1)throw std::runtime_error("Unsupported or truncated host replay trailer");
    std::size_t at=9;
    const auto word=[&](){std::uint32_t v=0;for(unsigned n=0;n<4;++n)v|=std::uint32_t(bytes[at++])<<(8*n);return v;};
    const auto wide=[&](){const std::uint64_t lo=word();return lo|(std::uint64_t(word())<<32);};
    const auto count=word();
    if(count!=frames||count>1000000||bytes.size()!=header+std::size_t(count)*24)throw std::runtime_error("Host replay frame count differs");
    ReplayHostData data;data.initial.stage_tick=wide();data.initial.next_entity=wide();data.initial.intro_cycle=word();data.initial.win_cycle=word();
    for(auto* values:{&data.initial.wins,&data.initial.held,&data.initial.previous,&data.initial.intro_buttons})for(auto& v:*values)v=word();
    for(auto& side:data.initial.assists)for(auto& v:side)v=word();
    data.frames.resize(count);
    for(auto& frame:data.frames) {
        for(auto& input:frame.inputs){input.held=word();input.edges=word();if((input.held&~1023u)||(input.edges&~1008u))throw std::runtime_error("Invalid host replay input");}
        for(auto& v:frame.before_random)v=word();
    }
    return data;
}

inline OriginalReplayInput replay_original_input(const ReplayHostInput& input,unsigned previous) {
    OriginalReplayInput result;const int x=int(bool(input.held&2))-int(bool(input.held&1));
    const int y=int((input.held&12)==4)-int((input.held&12)==8);
    result.direction=std::uint8_t(y>0?(x>0?1:x<0?3:2):y<0?(x>0?7:x<0?5:6):x>0?0:x<0?4:8);
    for(unsigned b=0;b<6;++b){const unsigned bit=16u<<b;result.buttons[b]=(input.edges&bit)||((input.held&bit)&&!(previous&bit))?0:(input.held&bit)?3:(previous&bit)?1:4;}
    return result;
}
inline ReplayHostInput replay_host_input(const OriginalReplayInput& input) {
    constexpr std::array<unsigned,10> directions{{2,6,4,5,1,9,8,10,0,0}};
    ReplayHostInput result;result.held=input.direction<10?directions[input.direction]:0;
    for(unsigned b=0;b<6;++b){if(input.buttons[b]==0||input.buttons[b]==3)result.held|=16u<<b;if(input.buttons[b]==0)result.edges|=16u<<b;}
    return result;
}
} // namespace skullgirls
