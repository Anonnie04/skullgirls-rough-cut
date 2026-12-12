#pragma once
#include "netplay_session.hpp"
#include <vector>

namespace skullgirls {
using NetPacket=std::vector<std::uint8_t>;
// Message boundaries supplied by Steam in the original, or relay v2 in development.
class NetplayPacketTransport {
public:
    virtual ~NetplayPacketTransport()=default;
    virtual void send_packet(const NetPacket&)=0;
    virtual bool receive_packet(NetPacket&)=0;
};

// Portable port of the original UdpProtocol functions at 006a3870..006a6360.
// Two-player path only; lobby/Steam identity and spectator backend stay separate.
class OriginalNetplayProtocol final: public NetplayTransport {
public:
    struct Config {
        std::uint16_t magic=0;
        int local_delay=0,remote_delay=0;
        std::uint32_t disconnect_timeout=5000,notify_after=750;
        unsigned local_side=255;
    };
    struct Stats {
        bool synchronized=false,disconnected=false;
        int received_frame=-1,acknowledged_frame=-1;
        unsigned pending=0,round_trip_ms=0;
        int remote_advantage=0;
        unsigned sent=0,received=0,rejected=0;
        std::uint64_t bytes_sent=0,bytes_received=0;
        std::array<int,4> peer_frames{-1,-1,-1,-1};
        std::array<bool,4> peer_disconnected{};
        double send_kib_per_second=0;
    };
    using Clock=std::function<std::uint32_t()>;
    using Random=std::function<std::uint32_t()>;
    using EventHandler=std::function<void(NetplaySession::Event,int)>;
    OriginalNetplayProtocol(std::shared_ptr<NetplayPacketTransport>,Config,Clock,Random,EventHandler);
    ~OriginalNetplayProtocol();
    void start();
    void poll();
    void disconnect();
    void set_frame_advantage(int);
    Stats stats() const;
    void send_input(const NetFrame&) override;
    bool receive_input(NetFrame&) override;
    // Original checksum excludes bytes 0..1. Exposed for captured-packet validation.
    static std::uint16_t checksum(const NetPacket&);
private:
    struct Impl;
    std::unique_ptr<Impl> impl;
};
}
