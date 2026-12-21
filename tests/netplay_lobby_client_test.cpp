#include "netplay_lobby.hpp"
#include "netplay_hash.hpp"
#include <fstream>
#include <iostream>
#include <stdexcept>
using namespace skullgirls;
namespace {
void check(bool value,const char* reason){if(!value)throw std::runtime_error(reason);}
struct Wire:NetplayPacketTransport {
    std::deque<NetPacket> incoming;std::vector<NetPacket> outgoing;
    void send_packet(const NetPacket& p)override{outgoing.push_back(p);}
    bool receive_packet(NetPacket& p)override{if(incoming.empty())return false;p=std::move(incoming.front());incoming.pop_front();return true;}
};
struct Bytes {
    NetPacket p;
    void b(unsigned n){p.push_back(std::uint8_t(n));}
    void s(unsigned n){b(n);b(n>>8);}
    void i(unsigned n){s(n);s(n>>16);}
    void text(const std::string& value,unsigned size){p.insert(p.end(),value.begin(),value.end());p.resize(p.size()+size-value.size());}
    void team(){b(1);b(9);b(9);b(9);s(0);s(0);s(0);b(2);b(4);b(6);}
};
void lobby(){
    auto wire=std::make_shared<Wire>();OnlineLobby client(wire);
    Bytes state;state.b(1);state.i(42);for(auto v:{0,1,0,0,0,2,3,0,0,2})state.b(v);state.s(0);state.s(0);state.text("A",24);state.text("B",24);
    wire->incoming.push_back(state.p);client.poll();check(client.state().side==0 && client.state().names[1]=="B","Lobby agreement parses players");
    OnlineSelection select;select.stage="TEST_STAGE";select.team.assists={8,4,0};client.select(select);
    check(wire->outgoing.back().size()==82 && wire->outgoing.back()[11]==8,"Selection carries agreed assist choices");
    NetPacket team=wire->outgoing.back();
    Bytes match;match.b(5);match.i(42);match.i(99);match.b(2);match.b(3);match.s(99);match.b(3);match.b(1);match.text("TEST_STAGE",64);match.team();match.team();
    wire->incoming.push_back(match.p);wire->incoming.push_back({7,42,0,0,0});client.poll();
    check(client.running()&&client.match()->teams[1].assists[2]==6,"Match starts only after load barrier");
    client.send_packet({1,2,3,4,5,6,7});check(wire->outgoing.back()[0]==8 && wire->outgoing.back()[1]==42,"Recovered packets carry match epoch");
    NetPacket voice(42);voice[0]=1;client.voice_preferences(voice);check(wire->outgoing.back().size()==43,"Voice choices use a separate control message");
    wire->incoming.push_back({17,'D','e','s','y','n','c'});client.poll();check(client.take_stopped()&&!client.running()&&!client.match(),"Desync tears down packet queues and match");
    wire->incoming.push_back({7,42,0,0,0});client.poll();
    check(!client.running(),"Late start after a stop is harmless");
    team.insert(team.begin()+1,1);
    voice.insert(voice.begin(),{21,1});
    wire->incoming.push_back(team);wire->incoming.push_back(voice);client.poll();
    check(client.selections()[1] && client.voices()[1],"Seat has a team and voice preferences");
    state.p[14]=1;
    wire->incoming.push_back(state.p);client.poll();
    check(!client.selections()[1] && !client.voices()[1],"Vacant seat forgets the previous player");
}
void inputs(){
    for(unsigned held:{0u,1u,3u,255u,1023u}){
        auto packet=online_input(held,held&0x3f0,1);const auto value=online_input(NetInput::decode(packet.encode()));
        check(value.held==held && value.edges==(held&0x3f0) && value.commands==1,"Normalized hardware input roundtrip");
    }
    NetInput invalid;invalid.leading[1]=255;bool rejected=false;try{online_input(invalid);}catch(const std::runtime_error&){rejected=true;}check(rejected,"Invalid normalized buttons rejected");
    FoitScriptState a,b;a.variables[3]=b.variables[3]=1;a.last_contact=std::make_shared<FoitScriptState>();b.last_contact=std::make_shared<FoitScriptState>();
    LogicalNetHash ha,hb;ha.script(a);hb.script(b);check(ha.value==hb.value,"State checksum ignores heap addresses");
    b.variables[3]=2;LogicalNetHash changed;changed.script(b);check(changed.value!=ha.value,"Logical script changes alter checksum");
}
void assets(){
    const auto directory=std::filesystem::current_path()/("online-assets-test-"+std::to_string(online_milliseconds()));
    std::filesystem::create_directory(directory);
    const auto write=[&](const char* name,const char* value){std::ofstream out(directory/name,std::ios::binary);out<<value;};
    try{
        write("characters-foits.gfs","moves");write("stages.gfs","stage-a");write("music.gfs","music-a");
        auto hash=online_asset_fingerprint(directory);check(hash==online_asset_fingerprint(directory),"Asset fingerprint stable");
        write("music.gfs","music-b");check(hash==online_asset_fingerprint(directory),"Audio-only preferences do not block compatible matches");
        write("stages.gfs","stage-b");check(hash!=online_asset_fingerprint(directory),"Changed stage data blocks match agreement");
    }catch(...){for(const auto* name:{"characters-foits.gfs","stages.gfs","music.gfs"})std::filesystem::remove(directory/name);std::filesystem::remove(directory);throw;}
    for(const auto* name:{"characters-foits.gfs","stages.gfs","music.gfs"})std::filesystem::remove(directory/name);std::filesystem::remove(directory);
}
}
int main(){try{lobby();inputs();assets();std::cout<<"Lobby agreement, assists, epochs, normalized inputs, logical checksums and asset compatibility passed\n";return 0;}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
