#pragma once
#include "netplay_tcp.hpp"
#include <deque>
#include <filesystem>
#include <optional>

namespace skullgirls {
std::uint32_t online_milliseconds();
struct OnlineTeam {
    unsigned count=1;
    std::array<unsigned,3> fighters{9,9,9},colors{};
    std::array<unsigned,3> assists{2,4,6};
};
struct OnlineSelection {
    OnlineTeam team;
    std::string stage;
    unsigned time=99,rounds=3,team_rounds=1;
};
struct OnlineMatch {
    std::uint32_t epoch=0,seed=0;
    std::array<int,2> delay{};
    unsigned time=99,rounds=3,team_rounds=1;
    std::string stage;
    std::array<OnlineTeam,2> teams;
};
struct OnlineLobbyState {
    std::uint32_t epoch=0;
    unsigned side=255,role=0,phase=0,spectators=0,queue_position=0,players=0;
    std::array<bool,2> ready{};
    std::array<int,2> delays{};
    std::array<unsigned,2> wins{};
    std::array<std::string,2> names;
};
struct OnlineRoom {std::string key;unsigned players=0,spectators=0,phase=0;};
struct OnlineResult {unsigned frame=0;int winner=-1;bool match_over=false;};
struct OnlineConfirmedInput {unsigned frame=0;std::array<NetInput,2> inputs;};

// Lobby v3 provides match agreement and spectators around the recovered packet layer.
// poll() must run before the session's idle/step; all subsequent use is single-threaded.
class OnlineLobby final:public NetplayPacketTransport {
public:
    explicit OnlineLobby(std::shared_ptr<NetplayPacketTransport>);
    void poll();
    void name(const std::string&);
    void select(const OnlineSelection&);
    void ready(bool);
    void loaded();
    void local_input(const NetFrame&);
    void checksum(unsigned frame,std::uint32_t value);
    void result(unsigned frame,int winner,bool match_over);
    void return_to_lobby();
    void chat(const std::string&);
    void request_rooms();
    void voice_preferences(const NetPacket&);
    void send_packet(const NetPacket&) override;
    bool receive_packet(NetPacket&) override;
    const OnlineLobbyState& state() const{return lobby;}
    const std::optional<OnlineMatch>& match() const{return agreement;}
    const std::array<std::optional<OnlineSelection>,2>& selections() const{return selection;}
    const std::vector<OnlineRoom>& rooms()const{return room_list;}
    const std::array<std::optional<NetPacket>,2>& voices()const{return player_voices;}
    bool running()const{return go;}
    bool take_stopped();
    bool take_confirmed(OnlineConfirmedInput&);
    unsigned confirmed_backlog()const{return unsigned(confirmed.size());}
    const std::optional<OnlineResult>& final_result()const{return final;}
    const std::string& notice()const{return message;}
    const std::deque<std::string>& chat_log()const{return chat_lines;}
    unsigned ping_ms()const{return ping;}
private:
    void send(unsigned,const NetPacket& = {});
    std::shared_ptr<NetplayPacketTransport> wire;
    OnlineLobbyState lobby;
    std::optional<OnlineMatch> agreement;
    std::array<std::optional<OnlineSelection>,2> selection;
    std::array<std::optional<NetPacket>,2> player_voices;
    std::optional<OnlineResult> final;
    std::vector<OnlineRoom> room_list;
    std::deque<NetPacket> packets;
    std::deque<OnlineConfirmedInput> confirmed;
    std::deque<std::string> chat_lines;
    std::string message;
    bool go=false,stopped=false;
    unsigned next_confirmed=0,ping=0;
    std::uint32_t last_ping=0,last_receive=online_milliseconds();
};

// Taps each real delayed input for the server's confirmed spectator stream.
class OnlineInputTransport final:public NetplayTransport {
public:
    OnlineInputTransport(std::shared_ptr<OriginalNetplayProtocol> p,std::shared_ptr<OnlineLobby> l):protocol(std::move(p)),lobby(std::move(l)){}
    void send_input(const NetFrame& f)override{protocol->send_input(f);lobby->local_input(f);}
    bool receive_input(NetFrame& f)override{return protocol->receive_input(f);}
private:
    std::shared_ptr<OriginalNetplayProtocol> protocol;
    std::shared_ptr<OnlineLobby> lobby;
};

// Versioned, explicit recomp input semantics in the original 21-byte storage.
// Raw devices never enter the rollback state or the packet transport.
NetInput online_input(unsigned held,unsigned edges,unsigned commands=0);
struct OnlineInput {unsigned held=0,edges=0,commands=0;};
OnlineInput online_input(const NetInput&);
// Shared source digest used by the replay sidecar and online build check.
std::string game_source_digest();
std::string online_asset_fingerprint(const std::filesystem::path&);
}
