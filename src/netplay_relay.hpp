#pragma once
#include "netplay_tcp.hpp"

namespace skullgirls::detail {
// Internal connection and agreement shared by the packet transport and the
// legacy host test. Record framing belongs to each client.
struct RelayStream {
    RelayStream(const std::string& host,std::uint16_t port,const std::string& room,
        const std::string& compatibility,int delay,int timeout_ms,NetSecurity security,
        unsigned version,unsigned lobby_role);
    ~RelayStream();
    void flush();
    bool read_to(unsigned size);
    TcpNetplayTransport::Agreement agreed{};
    std::vector<unsigned char> pending,received;
    const bool lobby_mode;
private:
    struct Connection;
    std::unique_ptr<Connection> connection;
    std::size_t retry_size=0;
};
inline std::uint32_t read32(const unsigned char* p){return std::uint32_t(p[0])|(std::uint32_t(p[1])<<8)|(std::uint32_t(p[2])<<16)|(std::uint32_t(p[3])<<24);}
inline void write32(unsigned char* p,std::uint32_t v){for(unsigned i=0;i<4;++i)p[i]=std::uint8_t(v>>(8*i));}
}
