#include "replay_file.hpp"
#include "replay_identity.hpp"
#include "original_replay_controls.hpp"
#include "original_replay_playback.hpp"
#include "original_replay_selection.hpp"
#include "replay_checkpoints.hpp"
#include "replay_host.hpp"
#include <chrono>
#include <iostream>
#include <string>

using namespace skullgirls;
namespace {
void check(bool value,const char* message){if(!value)throw std::runtime_error(message);}
template<class F> void rejected(F&& f,const char* message){try{f();}catch(const std::exception&){return;}throw std::runtime_error(message);}
void identity_test(const std::filesystem::path& root,const ReplayMetadata& metadata) {
    using Status=ReplayCompatibility;
    const auto a=root/"first",b=root/"relocated";
    std::filesystem::create_directory(a);std::filesystem::create_directory(b);
    for(const auto& directory:{a,b})for(const auto* file:{"core.gfs","characters-foits.gfs","sprites.gfs","stages.gfs","ui.gfs"})
        std::ofstream(directory/file,std::ios::binary)<<"data";
    ReplayIdentity identity("0123456789abcdef");
    identity.prepare(a);identity.resolve(a);
    const auto saved=identity.version();
    check(compare_replay_version(saved,saved)==Status::same,"A complete identity matches");
    auto tagged=metadata;tagged.version=saved;
    check(read_replay_metadata(write_replay_metadata(tagged)).version==saved,"Version survives sidecar round trip");
    std::ofstream(b/"music-win.gfs")<<"ignored";
    identity.resolve(b);
    check(saved==identity.version(),"Paths, timestamps and music do not change the data ID");
    ReplayIdentity other("1123456789abcdef");
    other.resolve(b);
    check(compare_replay_version(saved,other.version())==Status::build,"Source-only mismatch");
    const auto stage=b/"stages.gfs";
    const auto stamp=std::filesystem::last_write_time(stage);
    std::ofstream(stage,std::ios::binary)<<"edit";
    std::filesystem::last_write_time(stage,stamp+std::chrono::seconds(5));
    identity.resolve(b);other.resolve(b);
    check(compare_replay_version(saved,identity.version())==Status::data,"Same-size edits invalidate cached content");
    check(compare_replay_version(saved,other.version())==Status::both,"Build and data mismatches remain distinct");
    std::filesystem::remove(stage);identity.resolve(b);
    check(compare_replay_version(identity.version(),identity.version())==Status::unknown,"Unavailable data never matches itself");
    identity.resolve(a);check(identity.version()==saved,"A missing archive does not poison a later load");
    ReplayIdentity missing("");missing.resolve(a);
    check(compare_replay_version(saved,missing.version())==Status::unknown,"Missing source stamp cannot claim compatibility");
    check(compare_replay_version("rough-cut-replay-1",saved)==Status::legacy,"Legacy host recording");
    check(compare_replay_version("external-version",saved)==Status::external,"Other game version");
    auto invalid=saved;invalid.back()='x';
    for(const auto& version:{std::string{},invalid,saved+"0",saved.substr(0,saved.size()-1)})
        check(compare_replay_version(version,version)==Status::unknown,"Malformed identities never match");
}
void protocol() {
    char kind;
    while(std::cin>>kind) {
        unsigned value;
        if(kind=='N') {
            bool writing;unsigned count;std::cin>>writing>>count;std::string value;
            for(unsigned i=0,byte;i<count;++i){std::cin>>byte;value+=char(byte);}
            for(unsigned char byte:replay_name_escape(value,writing))std::cout<<unsigned(byte)<<' ';
        }else if(kind=='S') {
            unsigned previous,direction;int held;std::cin>>previous>>held>>direction;
            const auto delta=original_replay_selection(previous,held,direction);
            std::cout<<previous<<' '<<held<<' '<<delta;
        }else if(kind=='F') {
            int speed,frame;std::cin>>speed>>frame;std::cout<<original_replay_skip_presentation(speed,frame);
        }else if(kind=='T') {
            bool enabled,offline;unsigned simulation_frame,count;int cursor;OriginalReplayControls controls;
            std::array<std::uint32_t,2> random;OriginalReplayInput live;
            std::cin>>enabled>>offline>>simulation_frame>>cursor>>controls.has_takeover>>controls.takeover_ticks>>controls.takeover_side>>random[0]>>random[1]>>count;
            const auto packet=[&](auto& input){std::cin>>value;input.direction=std::uint8_t(value);for(auto& b:input.buttons){std::cin>>value;b=std::uint8_t(value);}};
            packet(live);OriginalReplayRound round;round.frames.resize(count);
            for(auto& frame:round.frames){for(auto& input:frame.inputs)packet(input);std::cin>>frame.random[0]>>frame.random[1];}
            const auto step=original_replay_step(cursor,controls,enabled,offline,simulation_frame,round,random,live);
            std::cout<<step.applied<<' '<<cursor<<' '<<controls.takeover_ticks<<' '<<random[0]<<' '<<random[1]<<' '<<step.diagnostic_update<<' ';
            for(const auto& input:step.inputs){std::cout<<unsigned(input.direction)<<' ';for(auto b:input.buttons)std::cout<<unsigned(b)<<' ';}
        }else if(kind=='C') {
            bool active,tick,present;OriginalReplayControls s;OriginalReplayInput in;
            std::cin>>active>>tick>>present>>s.hitbox_display>>s.input_display>>s.hide_hud>>s.checkpoint_ticks>>s.checkpoint_action
                >>s.slow_motion>>s.takeover_action>>s.takeover_hold>>s.takeover_ticks>>s.takeover_side>>s.speed>>s.has_takeover;
            std::cin>>value;in.direction=std::uint8_t(value);for(auto& b:in.buttons){std::cin>>value;b=std::uint8_t(value);}
            const auto e=original_replay_controls(s,active,tick,present?&in:nullptr);
            std::cout<<s.hitbox_display<<' '<<s.input_display<<' '<<s.hide_hud<<' '<<s.checkpoint_ticks<<' '<<s.checkpoint_action<<' '
                <<s.slow_motion<<' '<<s.takeover_action<<' '<<s.takeover_hold<<' '<<s.takeover_ticks<<' '<<s.takeover_side<<' '<<s.speed<<' '
                <<s.has_takeover<<' '<<e.clear_checkpoints<<' '<<(e.hud_message?int(*e.hud_message):-1)<<' ';
        }else if(kind=='P') {
            OriginalReplayInput input;std::cin>>value;input.direction=std::uint8_t(value);
            for(auto& button:input.buttons){std::cin>>value;button=std::uint8_t(value);}
            for(auto byte:original_replay_pack(input))std::cout<<unsigned(byte)<<' ';
        }else if(kind=='U') {
            OriginalReplayInput input;std::cin>>value;input.direction=std::uint8_t(value);
            OriginalReplayInputBytes bytes;for(auto& byte:bytes){std::cin>>value;byte=std::uint8_t(value);}
            const auto result=original_replay_unpack(bytes,input);std::cout<<unsigned(result.direction)<<' ';
            for(auto button:result.buttons)std::cout<<unsigned(button)<<' ';
        }else if(kind=='W') {
            unsigned count;std::cin>>count;OriginalReplayRound round;round.frames.resize(count);
            for(auto& frame:round.frames){for(auto& input:frame.inputs){std::cin>>value;input.direction=std::uint8_t(value);for(auto& button:input.buttons){std::cin>>value;button=std::uint8_t(value);}}for(auto& random:frame.random)std::cin>>random;}
            for(auto byte:write_original_replay(round))std::cout<<unsigned(byte)<<' ';
        }else if(kind=='R') {
            unsigned size;std::cin>>size;std::vector<std::uint8_t> bytes(size);
            for(auto& byte:bytes){std::cin>>value;byte=std::uint8_t(value);}
            auto round=read_original_replay(bytes);std::cout<<round.frames.size()<<' ';
            for(const auto& frame:round.frames){for(const auto& input:frame.inputs){std::cout<<unsigned(input.direction)<<' ';for(auto button:input.buttons)std::cout<<unsigned(button)<<' ';}for(auto random:frame.random)std::cout<<random<<' ';}
        }else throw std::runtime_error("Unknown replay protocol command");
        if(!std::cin)throw std::runtime_error("Incomplete replay protocol input");
        std::cout<<'\n';
    }
}
void setup_protocol() {
    std::string hex;
    while(std::cin>>hex) {
        std::string text;for(std::size_t i=0;i<hex.size();i+=2)text.push_back(char(std::stoul(hex.substr(i,2),nullptr,16)));
        text=write_replay_metadata(read_replay_metadata(text));
        constexpr char digits[]="0123456789abcdef";
        for(unsigned char c:text)std::cout<<digits[c>>4]<<digits[c&15];
        std::cout<<'\n';
    }
}
void unit() {
    OriginalReplayInput in;in.direction=2;in.buttons={0,1,3,4,4,3,1,0,0,1,3,4,3,0,0};
    check(original_replay_pack(in)==OriginalReplayInputBytes{2,0x1b,0xe4,0x1b,2},"Native packed byte order");
    const auto unpacked=original_replay_unpack({255,0x1b,0xe4,0x1b,255});
    check(unpacked.direction==9&&unpacked.buttons[0]==0&&unpacked.buttons[1]==1&&unpacked.buttons[2]==3&&unpacked.buttons[3]==4&&unpacked.buttons[12]==4,"Native invalid direction and forced final slots");
    OriginalReplayRound round;round.frames.push_back({{in,{}},{0x12345678,0xabcdef01}});round.trailer={'\n','G','G','P','O','\n'};
    const auto encoded=write_original_replay(round);check(encoded.size()==31&&encoded[3]==1,"Original round header and trailer");
    const auto decoded=read_original_replay(encoded);check(decoded.frames.size()==1&&decoded.frames[0].random==round.frames[0].random&&decoded.trailer==round.trailer,"Read both RNG streams and optional trailer");
    auto big=encoded;std::swap(big[0],big[1]);for(auto offset:{3,17,21}){std::swap(big[offset],big[offset+3]);std::swap(big[offset+1],big[offset+2]);}
    check(read_original_replay(big).frames[0].random==round.frames[0].random,"Per-word opposite-endian input");
    for(std::size_t size=0;size<25;++size){auto short_file=encoded;short_file.resize(size);rejected([&]{read_original_replay(short_file);},"Truncated replay rejected");}
    for(unsigned byte=0;byte<3;++byte){auto bad=encoded;bad[byte]=255;rejected([&]{read_original_replay(bad);},"Invalid header rejected");}
    rejected([&]{read_original_replay(encoded,0);},"Explicit allocation limit enforced");
    auto oversized=encoded;for(unsigned i=3;i<7;++i)oversized[i]=255;rejected([&]{read_original_replay(oversized);},"Oversized count rejected before allocation");
    check(read_original_replay(write_original_replay({})).frames.empty(),"Native zero-frame file retained for caller validation");
    OriginalReplayControls controls;OriginalReplayInput control_input;
    check(original_replay_controls(controls,true,true,&control_input).clear_checkpoints&&controls.checkpoint_action==1&&controls.checkpoint_ticks==125,"Playback begins with a checkpoint request");
    controls.checkpoint_action=0;
    for(unsigned tick=0;tick<124;++tick)original_replay_controls(controls,true,true,&control_input);
    check(controls.checkpoint_ticks==1&&!controls.checkpoint_action,"Checkpoint interval advances on simulation ticks");
    original_replay_controls(controls,true,false,&control_input);check(controls.checkpoint_ticks==1,"Polling controls does not advance checkpoint time");
    original_replay_controls(controls,true,true,&control_input);check(controls.checkpoint_ticks==125&&controls.checkpoint_action==1,"Next checkpoint requested at 125 ticks");
    control_input.buttons[14]=0;control_input.direction=0;original_replay_controls(controls,true,false,&control_input);
    check(controls.takeover_action==1&&controls.takeover_side&&controls.takeover_hold==1,"Fresh takeover chooses right-side fighter");
    controls.has_takeover=true;controls.takeover_ticks=2232;controls.takeover_action=0;control_input.buttons[14]=3;
    control_input.buttons[0]=control_input.buttons[1]=control_input.buttons[3]=0;
    for(unsigned tick=0;tick<53;++tick)original_replay_controls(controls,true,false,&control_input);
    check(!controls.takeover_action&&!controls.hitbox_display&&!controls.input_display&&!controls.hide_hud,"Active takeover locks display toggles and waits before clearing");
    original_replay_controls(controls,true,false,&control_input);check(controls.takeover_action==2,"Holding takeover for 55 updates requests clearing");
    OriginalReplayControls playback;std::array<std::uint32_t,2> random{{7,11}};int cursor=0;
    auto step=original_replay_step(cursor,playback,true,true,1,round,random);
    check(step.applied&&step.random_restored&&step.diagnostic_update&&cursor==1&&random==round.frames[0].random,"Playback restores both random streams with recorded input");
    step=original_replay_step(cursor,playback,true,true,2,round,random);
    check(step.applied&&!step.random_restored&&!step.diagnostic_update&&cursor==1&&step.inputs[0].direction==8&&step.inputs[1].buttons[0]==4,"Playback exhaustion supplies neutral without advancing");
    cursor=0;playback.has_takeover=true;playback.takeover_ticks=2232;playback.takeover_side=true;
    auto live=OriginalReplayInput{};live.direction=0;live.buttons[0]=0;random={13,17};
    for(unsigned tick=0;tick<71;++tick){step=original_replay_step(cursor,playback,true,true,1,round,random,live);check(cursor==0&&!step.diagnostic_update,"Takeover lead-in holds recorded cursor");}
    step=original_replay_step(cursor,playback,true,true,1,round,random,live);
    check(cursor==1&&playback.takeover_ticks==2160&&step.inputs[1].buttons[0]==0&&step.inputs[0].direction==in.direction&&random==std::array<std::uint32_t,2>{{13,17}},"Takeover begins recorded advance, preserves RNG and replaces one side");
    playback={};cursor=0;rejected([&]{original_replay_step(cursor,playback,true,true,0,round,random);},"Invalid frame zero rejected before indexed read");
    ReplayCheckpoints<int> snapshots;int simulation=10;
    const auto capture=[&]{return std::make_shared<const int>(simulation);};
    const auto restore=[&](int state){simulation=state;};
    for(unsigned tick=0;tick<7;++tick){cursor=int(tick)*125;simulation=int(tick)+10;random={tick+1,tick+2};playback.checkpoint_ticks=125;playback.checkpoint_action=1;snapshots.apply(cursor,random,playback,capture,restore);}
    check(snapshots.checkpoints.size()==7&&snapshots.next_checkpoint==7,"Checkpoint capture appends complete simulation snapshots");
    playback.checkpoint_action=2;snapshots.apply(cursor,random,playback,capture,restore);
    check(cursor==625&&simulation==15&&random==std::array<std::uint32_t,2>{{6,7}}&&snapshots.next_checkpoint==6,"Short rewind restores input cursor, simulation and RNG together");
    playback.checkpoint_action=3;snapshots.apply(cursor,random,playback,capture,restore);
    check(cursor==0&&simulation==10&&snapshots.next_checkpoint==1,"Long rewind reaches original checkpoint index");
    simulation=42;cursor=88;playback.checkpoint_action=1;snapshots.apply(cursor,random,playback,capture,restore);
    check(snapshots.checkpoints.size()==7&&*snapshots.checkpoints[1].state==42&&snapshots.next_checkpoint==2,"Capturing after rewind replaces the next slot without deleting later history");
    playback.takeover_action=1;auto notice=snapshots.apply(cursor,random,playback,capture,restore);
    check(notice==ReplayCheckpoints<int>::Notice::begin_takeover&&playback.takeover_ticks==2232&&playback.has_takeover,"Takeover saves its own restart state");
    simulation=99;cursor=500;playback.takeover_action=1;notice=snapshots.apply(cursor,random,playback,capture,restore);
    check(notice==ReplayCheckpoints<int>::Notice::restart_takeover&&simulation==42&&cursor==88,"Takeover restart restores the original branch point");
    simulation=999;cursor=700;playback.takeover_action=2;notice=snapshots.apply(cursor,random,playback,capture,restore);
    check(notice==ReplayCheckpoints<int>::Notice::clear_takeover&&simulation==42&&cursor==88&&!playback.has_takeover&&!playback.takeover_ticks,"Clearing takeover first restores recorded state");
    const auto failed=[](){return std::shared_ptr<const int>{};};const auto checkpoint_count=snapshots.next_checkpoint;
    check(!snapshots.capture(false,cursor,random,playback,failed)&&snapshots.next_checkpoint==checkpoint_count,"Failed snapshot capture retains prior checkpoints");
    snapshots.clear();check(snapshots.checkpoints.empty()&&!snapshots.takeover&&!snapshots.next_checkpoint,"Replay exit releases all snapshots");
    ReplayHostData host;host.initial.stage_tick=0x123456789abull;host.initial.next_entity=0x987654321ull;
    host.initial.intro_cycle=9;host.initial.wins={1,2};host.initial.assists[1][2]=7;
    host.frames.push_back({{{{3,16},{12,32}}},{{0x12345678,0xfedcba98}}});
    const auto trailer=write_replay_host(host);const auto reloaded=read_replay_host(trailer,1);
    check(reloaded&&write_replay_host(*reloaded)==trailer&&reloaded->initial.stage_tick==host.initial.stage_tick,"Host extension preserves exact opposite directions, released edges, initial state and both RNG streams");
    check(!read_replay_host(round.trailer,1),"Original GGPO trailer is not mistaken for a host extension");
    for(std::size_t length=8;length<trailer.size();++length){auto short_trailer=trailer;short_trailer.resize(length);rejected([&]{read_replay_host(short_trailer,1);},"Truncated host extension rejected before allocating");}
    rejected([&]{read_replay_host(trailer,2);},"Host/native frame counts must agree");
    auto invalid_trailer=trailer;invalid_trailer[8]=2;rejected([&]{read_replay_host(invalid_trailer,1);},"Unknown host adapter version rejected");
    const auto native_input=replay_original_input({0,16},0);check(native_input.direction==8&&native_input.buttons[0]==0&&replay_host_input(native_input).held==16,"Original packet has native press semantics; trailer retains distinct host edge semantics");
    const std::string setup="Version original-test\nWorld Streets\nNumRounds 2\nMatchLength -2\nPlayer 1\nFighter Filia\nColor 7\nTransitionNum 13\nJPVO 1\nFighter Cerebella\nAltVO 1\nPlayer 2\nFighter Marie\nENVO 1\nRNG0 -2147483648\nRNG1 4294967295\nP1Name Local player\n";
    const auto metadata=read_replay_metadata(setup);
    check(metadata.fight.teams[0].size()==2&&metadata.fight.seconds==99&&metadata.fight.rounds==2&&
        metadata.transitions[0][0]==13&&metadata.voices[0][0]==129&&metadata.voices[0][1]==1&&metadata.voices[1][0]==128&&
        metadata.random==std::array<std::uint32_t,2>{{0x80000000u,0xffffffffu}}&&metadata.names[0]=="Local player","Sidecar preserves teams, assist ordinal, voices and signed RNG words");
    const auto canonical=write_replay_metadata(metadata);
    check(write_replay_metadata(read_replay_metadata(canonical))==canonical,"Sidecar round trip preserves supported setup");
    auto named=metadata;named.names={"P#1##","###Team #2#"};
    const auto escaped=write_replay_metadata(named);
    check(escaped.find('#')==escaped.npos&&read_replay_metadata(escaped).names==named.names,"Original byte-7 name escaping preserves hash characters without starting a comment");
    const auto invalid_assist=read_replay_metadata(setup+"TransitionNum -1\n");
    check(invalid_assist.invalid_transitions[1][0]&&invalid_assist.transitions[1][0]==0&&
        read_replay_metadata(write_replay_metadata(invalid_assist)).invalid_transitions[1][0],
        "Invalid assist remains a zero move after metadata round trip, rather than selecting the first assist");
    for(const auto& suffix:{"\nRNG0 4294967296", "\nRNG1 -2147483649", "\nColor -1", "\nColor 2junk", "\nNumRounds 0", "\nNumRounds 2x", "\nMatchLength 1000"})
        rejected([&]{read_replay_metadata(setup+suffix);},"Malformed numeric setup rejected");
    rejected([&]{read_replay_metadata(std::string("AltVO 1\n")+setup);},"Fighter option before fighter rejected");
    rejected([&]{read_replay_metadata(setup+std::string(1,'\0'));},"NUL setup rejected");
    auto invalid=metadata;invalid.names[0]="Player\nRNG0 0";rejected([&]{write_replay_metadata(invalid);},"Setup line injection rejected");
    invalid=metadata;invalid.fight.teams[0][0].health=2;rejected([&]{write_replay_metadata(invalid);},"Unserialized encounter overrides rejected");
    const auto directory=std::filesystem::temp_directory_path()/("rough-cut-replay-test-"+std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    check(std::filesystem::create_directory(directory),"Isolated replay directory created");
    // This directory is exclusively created above and contains only this test's
    // fixture files. Never clean a caller-supplied path.
    struct Cleanup {std::filesystem::path path;~Cleanup(){std::error_code e;std::filesystem::remove_all(path,e);}} cleanup{directory};
    identity_test(directory,metadata);
    ReplayFile replay{metadata,round};
    check(list_replays(directory).empty()&&save_replay_file(directory,replay)==1,"First round saved to an empty folder");
    const auto first_ini=read_replay_bytes(directory/"round_0001.ini",262144),first_rnd=read_replay_bytes(directory/"round_0001.rnd",1024);
    std::ofstream(directory/"round_0002.ini")<<"interrupted setup";
    std::filesystem::create_directory(directory/"round_0003.pending");
    std::ofstream(directory/"round_0005.rnd")<<"orphan binary";
    check(save_replay_file(directory,replay)==4&&list_replays(directory)==std::vector<unsigned>{1,4},"Sparse pairs, orphan files and reserved numbers preserved");
    check(read_replay_bytes(directory/"round_0001.ini",262144)==first_ini&&read_replay_bytes(directory/"round_0001.rnd",1024)==first_rnd,"Saving never overwrites an existing round");
    const auto loaded=read_replay_file(directory,4);
    check(write_replay_metadata(loaded.metadata)==canonical&&write_original_replay(loaded.round)==write_original_replay(read_original_replay(encoded)),"Saved pair restores metadata and decoded round");
    rejected([&]{read_replay_file(directory,2);},"Incomplete pair cannot load");
    std::ofstream(directory/"round_0004.rnd",std::ios::binary|std::ios::trunc)<<"10";
    rejected([&]{read_replay_file(directory,4);},"Damaged pair cannot load");
    const auto blocked=directory/"blocked";std::ofstream(blocked)<<"preserve";
    rejected([&]{save_replay_file(blocked,replay);},"Unwritable destination reports failure");
    check(save_replay_file(directory,replay)==6,"The retained round can be retried after save failure");
    for(unsigned number:{0u,10000u})rejected([&]{read_replay_file(directory,number);},"Invalid replay number rejected");
    replay.round.frames.clear();rejected([&]{save_replay_file(directory,replay);},"Empty recording cannot publish");
    std::cout<<"Original replay codec, byte order, bounds and trailer checks passed\n";
    std::cout<<"Replay metadata, paired storage, sparse discovery and failed-save retry checks passed\n";
}
}
int main(int argc,char** argv){try{if(argc==2&&std::string(argv[1])=="--protocol")protocol();else if(argc==2&&std::string(argv[1])=="--setup-protocol")setup_protocol();else if(argc==3&&std::string(argv[1])=="--metadata") {const auto bytes=read_replay_bytes(argv[2],262144);std::cout<<write_replay_metadata(read_replay_metadata(std::string(bytes.begin(),bytes.end())));}else unit();return 0;}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
