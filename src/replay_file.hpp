#pragma once
#include "original_replay.hpp"
#include "encounter.hpp"
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <sstream>
#include <string>
#include <utility>

namespace skullgirls {

struct ReplayMetadata {
    FightDefinition fight;
    std::string version;
    std::array<std::string,2> names;
    std::array<std::uint32_t,2> random{};
    // 005AB1F0 stores the assist-header ordinal, not the FOIT move number.
    std::array<std::array<std::optional<unsigned>,3>,2> transitions{};
    std::array<std::array<bool,3>,2> invalid_transitions{};
    // Native selection byte: AltVO=1, ENVO=128, JPVO=129; zero uses settings.
    std::array<std::array<std::uint8_t,3>,2> voices{};
};

// 005C01C0 replaces '#' with byte 7 before writing player names; 00593AD0
// reverses that replacement after reading them. Both use 0057ACE0.
inline std::string replay_name_escape(std::string value,bool writing) {
    std::replace(value.begin(),value.end(),writing?'#':'\7',writing?'\7':'#');return value;
}

inline std::string replay_trim(const std::string& value) {
    const auto first=value.find_first_not_of(" \t\r\n\v\f");
    return first==value.npos?"":value.substr(first,value.find_last_not_of(" \t\r\n\v\f")-first+1);
}
inline std::uint32_t replay_word(const std::string& value) {
    std::size_t end=0;const auto number=std::stoll(value,&end,10);
    if(end!=value.size()||number<std::numeric_limits<std::int32_t>::min()||number>std::numeric_limits<std::uint32_t>::max())
        throw std::runtime_error("Invalid replay integer");
    return std::uint32_t(number);
}
inline ReplayMetadata read_replay_metadata(const std::string& text) {
    if(text.size()>262144||text.find('\0')!=text.npos)throw std::runtime_error("Invalid replay setup file");
    std::vector<std::pair<std::string,std::string>> commands;
    std::istringstream input(text);
    for(std::string line;std::getline(input,line);) {
        line=replay_trim(line.substr(0,line.find('#')));if(line.empty())continue;
        const auto split=line.find_first_of(" \t\r\n\v\f");
        commands.emplace_back(line.substr(0,split),split==line.npos?"":replay_trim(line.substr(split+1)));
    }
    // FightDefinition is shared with authored encounters; constrain untrusted
    // replay integers here before its more permissive stoi/stoul calls.
    for(const auto& [key,value]:commands)if(key=="Color"||key=="NumRounds"||key=="MatchLength") {
        std::size_t end=0;const auto number=std::stoll(value,&end,10);
        if(end!=value.size()||(key=="Color"&&(number<1||number>65535))||
           (key=="NumRounds"&&(number<1||number>999))||
           (key=="MatchLength"&&(number<-2||number>999)))throw std::runtime_error("Invalid replay match integer");
    }
    ReplayMetadata result;result.fight=FightDefinition::read(commands);
    unsigned side=0;std::array<unsigned,2> members{};
    for(const auto& [key,value]:commands) {
        if(key=="Player")side=value=="2"?1:0; // FightDefinition already validates this.
        else if(key=="Fighter")++members[side];
        else if(key=="Version")result.version=value;
        else if(key=="P1Name"||key=="P2Name")result.names[key=="P2Name"]=replay_name_escape(value,false);
        else if(key=="RNG0"||key=="RNG1")result.random[key=="RNG1"]=replay_word(value);
        else if(key=="TransitionNum"||key=="AltVO"||key=="ENVO"||key=="JPVO") {
            if(!members[side])throw std::runtime_error("Replay option has no fighter");
            const auto number=replay_word(value);const auto slot=members[side]-1;
            if(key=="TransitionNum") {
                // 005AB1F0 clears both ordinal and move on an invalid index.
                // Retain that distinction until the installed assists bind it.
                result.invalid_transitions[side][slot]=number>std::uint32_t(std::numeric_limits<std::int32_t>::max());
                result.transitions[side][slot]=result.invalid_transitions[side][slot]?0:number;
            }else result.voices[side][slot]=number?(key=="AltVO"?1:key=="ENVO"?128:129):0;
        }
    }
    return result;
}

inline void validate_replay_text(const std::string& value,bool token=false) {
    if(value.size()>4096||value.find_first_of("\r\n\0#",0,4)!=value.npos||
       (token&&value.find_first_of(" \t\v\f")!=value.npos))throw std::runtime_error("Invalid replay setup value");
}
// Text emitted by 005C01C0. Storage/version provenance remain host concerns.
inline std::string write_replay_metadata(const ReplayMetadata& metadata) {
    validate_replay_text(metadata.version);validate_replay_text(metadata.fight.world,true);
    // The original round sidecar describes ordinary versus rules. Do not
    // silently discard encounter-only overrides when asked to save one.
    if(!metadata.fight.ai.empty()||metadata.fight.difficulty!=-1||metadata.fight.meter!=std::array<float,2>{{100,100}})
        throw std::runtime_error("Replay setup contains encounter-only rules");
    std::ostringstream out;out<<"Version "<<metadata.version<<"\nWorld "<<metadata.fight.world
        <<"\nNumRounds "<<metadata.fight.rounds<<"\nMatchLength ";
    if(metadata.fight.seconds)out<<*metadata.fight.seconds;else out<<-1;
    out<<'\n';
    for(unsigned side=0;side<2;++side) {
        if(metadata.fight.teams[side].empty()||metadata.fight.teams[side].size()>3)throw std::runtime_error("Invalid replay team");
        out<<"Player "<<side+1<<'\n';
        for(unsigned slot=0;slot<metadata.fight.teams[side].size();++slot) {
            const auto& member=metadata.fight.teams[side][slot];validate_replay_text(member.name,true);
            if(member.health!=1||!member.assist.empty())throw std::runtime_error("Replay setup contains encounter-only fighter rules");
            out<<"Fighter "<<member.name<<"\nColor "<<member.color<<'\n';
            if(metadata.transitions[side][slot]) {
                if(metadata.invalid_transitions[side][slot])out<<"TransitionNum -1\n";
                else out<<"TransitionNum "<<*metadata.transitions[side][slot]<<'\n';
            }
            const auto voice=metadata.voices[side][slot];
            if(voice==1)out<<"AltVO 1\n";else if(voice==129)out<<"JPVO 1\n";else if(voice==128)out<<"ENVO 1\n";
            else if(voice)throw std::runtime_error("Invalid replay voice selection");
        }
    }
    for(unsigned side=0;side<2;++side)if(!metadata.names[side].empty()){
        const auto name=replay_name_escape(metadata.names[side],true);
        validate_replay_text(name);out<<'P'<<side+1<<"Name "<<name<<'\n';
    }
    for(unsigned side=0;side<2;++side) {
        const auto value=metadata.random[side];
        out<<"RNG"<<side<<' '<<(value>0x7fffffffu?std::int64_t(value)-0x100000000ll:std::int64_t(value))<<'\n';
    }
    const auto text=out.str();read_replay_metadata(text);return text;
}

inline std::string replay_basename(unsigned number) {
    if(number<1||number>9999)throw std::runtime_error("Invalid replay number");
    std::ostringstream out;out<<"round_"<<std::setfill('0')<<std::setw(4)<<number;return out.str();
}
inline std::vector<std::uint8_t> read_replay_bytes(const std::filesystem::path& file,std::size_t limit) {
    if(std::filesystem::is_symlink(file)||!std::filesystem::is_regular_file(file))throw std::runtime_error("Missing replay file");
    const auto size=std::filesystem::file_size(file);if(size>limit)throw std::runtime_error("Replay file is too large");
    std::ifstream input(file,std::ios::binary);input.exceptions(std::ios::badbit|std::ios::failbit);
    std::vector<std::uint8_t> bytes(static_cast<std::size_t>(size));if(size)input.read(reinterpret_cast<char*>(bytes.data()),std::streamsize(size));
    return bytes;
}
struct ReplayFile {
    ReplayMetadata metadata;
    OriginalReplayRound round;
};
inline ReplayFile read_replay_file(const std::filesystem::path& directory,unsigned number) {
    const auto base=replay_basename(number);
    auto metadata=read_replay_bytes(directory/(base+".ini"),262144);
    return {read_replay_metadata(std::string(metadata.begin(),metadata.end())),
        read_original_replay(read_replay_bytes(directory/(base+".rnd"),64*1024*1024))};
}
inline std::vector<unsigned> list_replays(const std::filesystem::path& directory) {
    std::vector<unsigned> result;if(!std::filesystem::exists(directory))return result;
    if(std::filesystem::is_symlink(directory)||!std::filesystem::is_directory(directory))throw std::runtime_error("Invalid replay folder");
    for(const auto& entry:std::filesystem::directory_iterator(directory)) {
        const auto name=entry.path().filename().string();
        if(name.size()!=14||name.substr(0,6)!="round_"||name.substr(10)!=".rnd"||
           name.substr(6,4).find_first_not_of("0123456789")!=std::string::npos)continue;
        const auto number=unsigned(std::stoul(name.substr(6,4)));if(!number||entry.is_symlink()||!entry.is_regular_file())continue;
        const auto setup=directory/(replay_basename(number)+".ini");
        if(!std::filesystem::is_symlink(setup)&&std::filesystem::is_regular_file(setup))result.push_back(number);
    }
    std::sort(result.begin(),result.end());return result;
}

// Use a host-owned folder. Reserve the number and finish both files in a
// staging directory before publishing; the binary is published last. Missing
// pairs are not offered for playback and existing recordings are never chosen.
inline unsigned save_replay_file(const std::filesystem::path& directory,const ReplayFile& replay) {
    if(replay.round.frames.empty())throw std::runtime_error("Cannot save an empty replay");
    if(replay.round.frames.size()>1000000||replay.round.trailer.size()>64*1024*1024||
       7+18*replay.round.frames.size()+replay.round.trailer.size()>64*1024*1024)throw std::runtime_error("Replay exceeds storage limit");
    const auto setup=write_replay_metadata(replay.metadata);const auto binary=write_original_replay(replay.round);
    if(std::filesystem::is_symlink(directory))throw std::runtime_error("Invalid replay destination");
    std::filesystem::create_directories(directory);
    for(unsigned number=1;number<=9999;++number) {
        const auto base=replay_basename(number);const auto ini=directory/(base+".ini"),rnd=directory/(base+".rnd"),pending=directory/(base+".pending");
        if(std::filesystem::exists(ini)||std::filesystem::exists(rnd)||std::filesystem::exists(pending))continue;
        if(!std::filesystem::create_directory(pending))continue;
        struct Cleanup {std::filesystem::path directory;~Cleanup(){std::error_code e;std::filesystem::remove(directory/"setup.ini",e);std::filesystem::remove(directory/"input.rnd",e);std::filesystem::remove(directory,e);}} cleanup{pending};
        const auto write=[](const auto& file,const char* data,std::size_t size){std::ofstream stream;stream.exceptions(std::ios::failbit|std::ios::badbit);stream.open(file,std::ios::binary);stream.write(data,std::streamsize(size));stream.close();};
        write(pending/"setup.ini",setup.data(),setup.size());write(pending/"input.rnd",reinterpret_cast<const char*>(binary.data()),binary.size());
        // copy_options::none preserves a destination created by another writer.
        // An interrupted/incomplete copy is explicitly rejected by the readers.
        std::filesystem::copy_file(pending/"setup.ini",ini,std::filesystem::copy_options::none);
        std::filesystem::copy_file(pending/"input.rnd",rnd,std::filesystem::copy_options::none);
        return number;
    }
    throw std::runtime_error("Replay folder has no free round number");
}
} // namespace skullgirls
