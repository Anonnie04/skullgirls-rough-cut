#include "netplay_lobby.hpp"
#include <algorithm>
#include <chrono>
#include <fstream>
#include <iomanip>
#include <sstream>
#include <stdexcept>
#include <utility>

namespace skullgirls {
namespace {
struct Writer {
    NetPacket data;
    void u8(unsigned v){if(v>255)throw std::invalid_argument("Lobby byte overflow");data.push_back(std::uint8_t(v));}
    void u16(unsigned v){if(v>65535)throw std::invalid_argument("Lobby short overflow");u8(v&255);u8(v>>8);}
    void u32(std::uint32_t v){u16(v&65535);u16(v>>16);}
    void text(const std::string& s,unsigned n){if(s.size()>n || s.find('\0')!=s.npos)throw std::invalid_argument("Lobby text too long");data.insert(data.end(),s.begin(),s.end());data.resize(data.size()+n-s.size());}
    void team(const OnlineTeam& t){if(t.count<1 || t.count>3)throw std::invalid_argument("Invalid team size");u8(t.count);for(auto f:t.fighters)u8(f);for(auto c:t.colors)u16(c);for(auto a:t.assists)u8(a);}
};
struct Reader {
    const NetPacket& data;unsigned at=0;
    unsigned u8(){if(at>=data.size())throw std::runtime_error("Truncated lobby message");return data[at++];}
    unsigned u16(){unsigned v=u8();return v|(u8()<<8);}
    std::uint32_t u32(){std::uint32_t v=u16();return v|(std::uint32_t(u16())<<16);}
    std::string text(unsigned n){std::string s;bool end=false;for(unsigned i=0;i<n;++i){const auto c=u8();if(!c)end=true;else if(!end){if(c<32||c>126)throw std::runtime_error("Invalid lobby text");s.push_back(char(c));}}return s;}
    OnlineTeam team(){OnlineTeam t;t.count=u8();if(t.count<1||t.count>3)throw std::runtime_error("Invalid agreed team");for(auto& f:t.fighters)f=u8();for(auto& c:t.colors)c=u16();for(auto& a:t.assists){a=u8();if(a>8)throw std::runtime_error("Invalid assist");}return t;}
    void done(){if(at!=data.size())throw std::runtime_error("Unexpected lobby message bytes");}
};
OnlineSelection read_selection(Reader& r){OnlineSelection s;s.team=r.team();s.stage=r.text(64);s.time=r.u16();s.rounds=r.u8();s.team_rounds=r.u8();return s;}
}
std::uint32_t online_milliseconds(){return std::uint32_t(std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now().time_since_epoch()).count());}
OnlineLobby::OnlineLobby(std::shared_ptr<NetplayPacketTransport> t):wire(std::move(t)){if(!wire)throw std::invalid_argument("Missing lobby transport");}
void OnlineLobby::send(unsigned kind,const NetPacket& body){NetPacket p{std::uint8_t(kind)};p.insert(p.end(),body.begin(),body.end());wire->send_packet(p);}
void OnlineLobby::name(const std::string& s){send(2,NetPacket(s.begin(),s.end()));}
void OnlineLobby::select(const OnlineSelection& s){Writer w;w.team(s.team);w.text(s.stage,64);w.u16(s.time);w.u8(s.rounds);w.u8(s.team_rounds);send(3,w.data);}
void OnlineLobby::ready(bool v){send(4,{std::uint8_t(v)});}
void OnlineLobby::loaded(){if(!agreement)throw std::logic_error("No online match");Writer w;w.u32(agreement->epoch);send(6,w.data);}
void OnlineLobby::send_packet(const NetPacket& p){if(!agreement || !go)throw std::logic_error("Match is not running");Writer w;w.u32(agreement->epoch);w.data.insert(w.data.end(),p.begin(),p.end());send(8,w.data);}
bool OnlineLobby::receive_packet(NetPacket& p){if(packets.empty())return false;p=std::move(packets.front());packets.pop_front();return true;}
void OnlineLobby::local_input(const NetFrame& f){Writer w;w.u32(agreement.value().epoch);w.u32(unsigned(f.frame));auto bytes=f.input.encode();w.data.insert(w.data.end(),bytes.begin(),bytes.end());send(9,w.data);}
void OnlineLobby::checksum(unsigned frame,std::uint32_t hash){Writer w;w.u32(agreement.value().epoch);w.u32(frame);w.u32(hash);send(11,w.data);}
void OnlineLobby::result(unsigned frame,int winner,bool over){Writer w;w.u32(agreement.value().epoch);w.u32(frame);w.u8(winner<0?255:unsigned(winner));w.u8(over?1:0);send(12,w.data);}
void OnlineLobby::return_to_lobby(){
    // The host sends the agreement before the updated lobby state. Escape
    // can arrive between those packets, when lobby.epoch is still stale.
    Writer w;w.u32(agreement?agreement->epoch:lobby.epoch);send(13,w.data);
}
void OnlineLobby::chat(const std::string& s){send(14,NetPacket(s.begin(),s.end()));}
void OnlineLobby::request_rooms(){send(19);}
void OnlineLobby::voice_preferences(const NetPacket& data){if(data.size()!=42)throw std::invalid_argument("Invalid voice preferences");send(21,data);}
bool OnlineLobby::take_stopped(){return std::exchange(stopped,false);}
bool OnlineLobby::take_confirmed(OnlineConfirmedInput& f){if(confirmed.empty())return false;f=std::move(confirmed.front());confirmed.pop_front();return true;}
void OnlineLobby::poll(){
    const auto now=online_milliseconds();if(now-last_ping>=3000){Writer w;w.u32(now);send(15,w.data);last_ping=now;}
    NetPacket p;
    for(unsigned i=0;i<512 && confirmed.size()<720 && wire->receive_packet(p);++i){
        last_receive=now;
        Reader r{p};const auto kind=r.u8();
        switch(kind){
        case 1:{
            lobby.epoch=r.u32();lobby.side=r.u8();lobby.role=r.u8();lobby.phase=r.u8();
            for(auto& v:lobby.ready)v=r.u8()!=0;for(auto& v:lobby.delays)v=int(r.u8());
            lobby.spectators=r.u8();lobby.queue_position=r.u8();lobby.players=r.u8();
            for(auto& v:lobby.wins)v=r.u16();for(auto& v:lobby.names)v=r.text(24);r.done();
            if(lobby.players>2 || (lobby.side!=255 && lobby.side>=lobby.players) || lobby.phase>3)
                throw std::runtime_error("Invalid lobby seat assignment");
            for(unsigned side=lobby.players;side<2;++side){selection[side].reset();player_voices[side].reset();}
            break;
        }
        case 3:{const auto side=r.u8();if(side>1)throw std::runtime_error("Invalid selection side");selection[side]=read_selection(r);r.done();break;}
        case 5:{OnlineMatch m;m.epoch=r.u32();m.seed=r.u32();for(auto& d:m.delay)d=int(r.u8());m.time=r.u16();m.rounds=r.u8();m.team_rounds=r.u8();m.stage=r.text(64);for(auto& team:m.teams)team=r.team();r.done();agreement=m;go=false;stopped=false;final.reset();packets.clear();confirmed.clear();next_confirmed=0;break;}
        case 7:{const auto epoch=r.u32();r.done();if(agreement && epoch==agreement->epoch)go=true;break;}
        case 8:{const auto epoch=r.u32();if(agreement && epoch==agreement->epoch){if(packets.size()>=512)throw std::runtime_error("Peer packet queue full");packets.emplace_back(p.begin()+r.at,p.end());}break;}
        case 10:{
            const auto epoch=r.u32(),first=r.u32(),count=r.u16();
            if(!agreement || epoch!=agreement->epoch)break;
            if(first!=next_confirmed || count>120)throw std::runtime_error("Spectator stream has a gap");
            for(unsigned n=0;n<count;++n){OnlineConfirmedInput f;f.frame=next_confirmed++;for(auto& input:f.inputs){NetInput::Bytes bytes{};for(auto& b:bytes)b=std::uint8_t(r.u8());input=NetInput::decode(bytes);}confirmed.push_back(f);}r.done();break;
        }
        case 12:{const auto epoch=r.u32();OnlineResult result;result.frame=r.u32();auto winner=r.u8();result.winner=winner==255?-1:int(winner);result.match_over=r.u8()!=0;r.done();if(agreement && epoch==agreement->epoch)final=result;break;}
        case 14:chat_lines.emplace_back(p.begin()+1,p.end());while(chat_lines.size()>8)chat_lines.pop_front();break;
        case 15:ping=now-r.u32();r.done();break;
        case 16:message.assign(p.begin()+1,p.end());break;
        case 17:
            message.assign(p.begin()+1,p.end());go=false;stopped=true;agreement.reset();
            packets.clear();confirmed.clear();final.reset();
            selection={};player_voices={};
            break;
        case 19:{room_list.clear();const auto count=r.u8();for(unsigned j=0;j<count;++j){OnlineRoom room;room.key=r.text(32);room.players=r.u8();room.spectators=r.u8();room.phase=r.u8();room_list.push_back(room);}r.done();break;}
        case 21:{const auto side=r.u8();if(side>1||p.size()!=44)throw std::runtime_error("Invalid peer voice preferences");player_voices[side]=NetPacket(p.begin()+2,p.end());break;}
        default:throw std::runtime_error("Unknown server lobby message");
        }
    }
    if(confirmed.size()<720 && now-last_receive>30000)
        throw std::runtime_error("Host stopped responding. Check your connection and reconnect.");
}
NetInput online_input(unsigned held,unsigned edges,unsigned commands){
    NetInput n;n.leading={std::uint8_t(held&15),std::uint8_t((held>>4)&63),std::uint8_t((edges>>4)&63)};
    // Basic physical states use the original FOIT state values (fresh/held/up).
    for(unsigned i=0;i<6;++i)n.fields[i]=(edges&(16u<<i))?0:(held&(16u<<i))?3:4;
    n.auxiliary=std::uint16_t(commands&7);n.start=(commands&1)!=0;return n;
}
OnlineInput online_input(const NetInput& n){
    if(n.leading[0]>15 || n.leading[1]>63 || n.leading[2]>63 || n.auxiliary>7)throw std::runtime_error("Invalid agreed online input");
    return {unsigned(n.leading[0])|(unsigned(n.leading[1])<<4),unsigned(n.leading[2])<<4,n.auxiliary};
}
std::string game_source_digest(){
#ifdef SKULLGIRLS_NETPLAY_BUILD_ID
    return SKULLGIRLS_NETPLAY_BUILD_ID;
#else
    return {};
#endif
}
std::string online_asset_fingerprint(const std::filesystem::path& directory){
    std::uint64_t h=14695981039346656037ull;
    const auto add=[&](unsigned char b){h=(h^b)*1099511628211ull;};
    for(auto c:std::string("rough-cut-online-v3-input1-state2"))add(static_cast<unsigned char>(c));
    for(auto c:game_source_digest())add(static_cast<unsigned char>(c));
    std::vector<std::filesystem::path> files;
    for(const auto& file:std::filesystem::directory_iterator(directory)){
        const auto name=file.path().filename().string();
        if(file.is_regular_file() && file.path().extension()==".gfs" &&
            (name=="core.gfs" || name=="characters.gfs" || name=="stages.gfs" || name=="characters-foits.gfs" || name.rfind("characters-",0)==0 || name.rfind("stages-",0)==0))files.push_back(file.path());
    }
    std::sort(files.begin(),files.end());if(files.empty())throw std::runtime_error("No gameplay archives for online verification");
    std::vector<char> buffer(1024*1024);
    for(const auto& file:files){for(auto c:file.filename().string())add(static_cast<unsigned char>(c));std::ifstream in(file,std::ios::binary);if(!in)throw std::runtime_error("Cannot verify online game data");while(in){in.read(buffer.data(),std::streamsize(buffer.size()));for(std::streamsize i=0;i<in.gcount();++i)add(static_cast<unsigned char>(buffer[std::size_t(i)]));}if(!in.eof())throw std::runtime_error("Failed reading online game data");}
    std::ostringstream out;out<<std::hex<<std::setw(16)<<std::setfill('0')<<h;return out.str();
}
}
