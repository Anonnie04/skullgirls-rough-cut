#pragma once
#include "netplay_protocol.hpp"

namespace skullgirls {
// Only the local development host and explicitly selected private LAN addresses
// may use cleartext. A TLS connection is never retried as plaintext.
enum class NetSecurity { automatic, tls, lan };
bool netplay_uses_tls(const std::string& host, NetSecurity mode);
// Construct off the UI thread: connect/room agreement can wait up to timeout_ms.
class TcpNetplayTransport final: public NetplayTransport,public NetplayPacketTransport {
public:
    struct Agreement {unsigned side;int local_delay,remote_delay;std::uint32_t seed;};
    TcpNetplayTransport(const std::string& host,std::uint16_t port,
        const std::string& room,const std::string& compatibility,int delay=2,int timeout_ms=30000,
        bool packet_mode=false,unsigned lobby_role=0,NetSecurity security=NetSecurity::automatic);
    ~TcpNetplayTransport();
    void send_input(const NetFrame&) override;
    bool receive_input(NetFrame&) override;
    void send_packet(const NetPacket&) override;
    bool receive_packet(NetPacket&) override;
    const Agreement& agreement() const;
private:
    struct Impl;
    std::unique_ptr<Impl> impl;
};
}
