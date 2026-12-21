#include "netplay_tcp.hpp"
#include <algorithm>
#include <chrono>
#include <climits>
#include <cstring>
#include <stdexcept>
#include <cstdlib>
#include <thread>
#include <vector>
#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#else
#include <arpa/inet.h>
#endif
#include <curl/curl.h>

namespace skullgirls {
bool netplay_uses_tls(const std::string& host,NetSecurity mode){
    if(mode==NetSecurity::automatic)return host!="127.0.0.1";
    return mode==NetSecurity::tls;
}
namespace {
void check(CURLcode result){
    if(result==CURLE_OK)return;
    if(result==CURLE_PEER_FAILED_VERIFICATION || result==CURLE_SSL_CACERT_BADFILE)
        throw std::runtime_error("Host certificate verification failed. Check the server name and trusted CA.");
    if(result==CURLE_SSL_CONNECT_ERROR)
        throw std::runtime_error("TLS handshake failed. Check the server's TLS settings and port.");
    throw std::runtime_error(std::string("Netplay connection failed. ")+curl_easy_strerror(result));
}
CURL* new_connection(){
    static const auto initialized=curl_global_init(CURL_GLOBAL_DEFAULT);
    check(initialized);
    auto* handle=curl_easy_init();
    if(!handle)throw std::runtime_error("Cannot initialize netplay.");
    return handle;
}
bool private_ipv4(const std::string& host){
    in_addr address{};
    if(inet_pton(AF_INET,host.c_str(),&address)!=1)return false;
    const auto ip=ntohl(address.s_addr);
    return (ip>>24)==127 || (ip>>24)==10 || (ip>>20)==0xac1 || (ip>>16)==0xc0a8;
}
std::uint32_t read32(const unsigned char* p){return std::uint32_t(p[0])|(std::uint32_t(p[1])<<8)|(std::uint32_t(p[2])<<16)|(std::uint32_t(p[3])<<24);}
void write32(unsigned char* p,std::uint32_t v){for(unsigned i=0;i<4;++i)p[i]=std::uint8_t(v>>(8*i));}
using Clock=std::chrono::steady_clock;
void wait_handshake(Clock::time_point deadline){
    if(Clock::now()>=deadline)throw std::runtime_error("Netplay handshake timed out.");
    // Only used during setup on the connection worker. Match I/O never waits.
    std::this_thread::sleep_for(std::chrono::milliseconds(1));
}
}
struct TcpNetplayTransport::Impl {
    std::unique_ptr<CURL,decltype(&curl_easy_cleanup)> wire{new_connection(),curl_easy_cleanup};
    Agreement agreed{};
    std::vector<unsigned char> pending,received;
    std::size_t retry_size=0;
    int next_send=0,next_receive=0;
    bool packet_mode=false,lobby_mode=false;

    void connect(const std::string& host,std::uint16_t port,int timeout_ms,bool tls){
        if(!port || host.empty() || host.size()>253 ||
           host.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-")!=host.npos)
            throw std::invalid_argument("Enter a DNS name or IPv4 address without a URL or port.");
        if(!tls && !private_ipv4(host))
            throw std::invalid_argument("LAN mode requires a private IPv4 address. Use TLS for Internet hosts.");
        // CONNECT_ONLY negotiates the connection, then hands the raw stream
        // to the existing relay protocol. Never send an HTTP request or use
        // a proxy from the environment for the game connection.
        const auto url=std::string(tls?"https://":"http://")+host+":"+std::to_string(port)+"/";
        auto* c=wire.get();
        check(curl_easy_setopt(c,CURLOPT_URL,url.c_str()));
        check(curl_easy_setopt(c,CURLOPT_CONNECT_ONLY,1L));
        check(curl_easy_setopt(c,CURLOPT_PROXY,""));
        check(curl_easy_setopt(c,CURLOPT_NOSIGNAL,1L));
        check(curl_easy_setopt(c,CURLOPT_TCP_NODELAY,1L));
        check(curl_easy_setopt(c,CURLOPT_TIMEOUT_MS,long(timeout_ms)));
        if(tls){
            check(curl_easy_setopt(c,CURLOPT_SSL_VERIFYPEER,1L));
            check(curl_easy_setopt(c,CURLOPT_SSL_VERIFYHOST,2L));
            check(curl_easy_setopt(c,CURLOPT_SSLVERSION,long(CURL_SSLVERSION_TLSv1_2)));
            check(curl_easy_setopt(c,CURLOPT_SSL_ENABLE_ALPN,0L));
            const char* ca=std::getenv("ROUGH_CUT_CA_FILE");
            if(ca && *ca)check(curl_easy_setopt(c,CURLOPT_CAINFO,ca));
        }
        check(curl_easy_perform(c));
    }
    void flush(){
        while(!pending.empty()){
            // Preserve the attempted TLS write across would-block retries,
            // even when another game packet has since been queued.
            if(!retry_size)retry_size=(std::min)(pending.size(),std::size_t(16384));
            std::size_t n=0;
            auto result=curl_easy_send(wire.get(),pending.data(),retry_size,&n);
            if(result==CURLE_AGAIN)return;
            check(result);
            if(!n)throw std::runtime_error("Netplay peer disconnected during send.");
            retry_size=0;
            pending.erase(pending.begin(),pending.begin()+n);
        }
    }
    bool read_to(unsigned size){
        while(received.size()<size){
            unsigned char data[4096];
            std::size_t n=0;
            const auto count=(std::min)(size-received.size(),sizeof(data));
            auto result=curl_easy_recv(wire.get(),data,count,&n);
            if(result==CURLE_AGAIN)return false;
            check(result);
            if(!n)throw std::runtime_error("Netplay host disconnected. Check the connection mode and host settings.");
            received.insert(received.end(),data,data+n);
        }
        return true;
    }
};
TcpNetplayTransport::TcpNetplayTransport(const std::string& host,std::uint16_t port,const std::string& room,
    const std::string& compatibility,int delay,int timeout_ms,bool packet_mode,unsigned lobby_role,NetSecurity security):impl(std::make_unique<Impl>()) {
    if(room.size()<16 || room.size()>32 || room.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")!=std::string::npos)
        throw std::invalid_argument("Room code must be 16-32 letters, digits, hyphens or underscores.");
    if(compatibility.empty() || compatibility.size()>16 || compatibility.find('\0')!=std::string::npos || delay<0 || delay>=36 || timeout_ms<=0 || lobby_role>5)
        throw std::invalid_argument("Invalid temporary netplay agreement");
    const auto deadline=Clock::now()+std::chrono::milliseconds(timeout_ms);
    impl->connect(host,port,timeout_ms,netplay_uses_tls(host,security));
    impl->pending.resize(64);auto& hello=impl->pending;
    impl->lobby_mode=lobby_role!=0;impl->packet_mode=packet_mode||impl->lobby_mode;const unsigned version=lobby_role?3:packet_mode?2:1;
    std::memcpy(hello.data(),"SGTH",4);hello[4]=std::uint8_t(version);hello[5]=std::uint8_t(delay);
    hello[6]=std::uint8_t(lobby_role);
    std::copy(room.begin(),room.end(),hello.begin()+8);std::copy(compatibility.begin(),compatibility.end(),hello.begin()+40);
    while(!impl->pending.empty()){impl->flush();if(!impl->pending.empty())wait_handshake(deadline);}
    while(!impl->read_to(16))wait_handshake(deadline);
    const auto* welcome=impl->received.data();
    if(lobby_role && !std::memcmp(welcome,"SGNO",4) && read32(welcome+12)==3){
        switch(welcome[4]){
        case 1:throw std::runtime_error("Lobby not found. Check the room code or browse lobbies.");
        case 2:throw std::runtime_error("Host has reached its room limit. Join an existing lobby or try later.");
        case 3:throw std::runtime_error("Room code already in use. Join that lobby or choose another code.");
        case 4:throw std::runtime_error("Incompatible game build or data. Both players need the same version and archives.");
        case 5:throw std::runtime_error("Lobby full. Choose another room or try again later.");
        default:throw std::runtime_error("Host declined the lobby request.");
        }
    }
    if(std::memcmp(welcome,"SGOK",4) || (welcome[4]>1 && !(lobby_role && welcome[4]==255)) || welcome[5]!=delay || welcome[6]>=36 || welcome[7] || read32(welcome+12)!=version)
        throw std::runtime_error("Invalid temporary netplay host agreement");
    impl->agreed={welcome[4],welcome[5],welcome[6],read32(welcome+8)};
    impl->next_send=delay;impl->next_receive=welcome[6];impl->received.clear();
}
TcpNetplayTransport::~TcpNetplayTransport()=default;
const TcpNetplayTransport::Agreement& TcpNetplayTransport::agreement()const{return impl->agreed;}
void TcpNetplayTransport::send_input(const NetFrame& f){
    if(impl->packet_mode)throw std::logic_error("Packet-mode transport requires OriginalNetplayProtocol");
    if(f.frame!=impl->next_send || f.frame==INT_MAX)throw std::runtime_error("Nonconsecutive temporary netplay input");
    impl->flush();if(impl->pending.size()+25>65536)throw std::runtime_error("Temporary netplay send queue full");
    auto offset=impl->pending.size();impl->pending.resize(offset+25);write32(impl->pending.data()+offset,std::uint32_t(f.frame));
    auto bytes=f.input.encode();std::copy(bytes.begin(),bytes.end(),impl->pending.begin()+offset+4);++impl->next_send;impl->flush();
}
bool TcpNetplayTransport::receive_input(NetFrame& out){
    if(impl->packet_mode)throw std::logic_error("Packet-mode transport requires OriginalNetplayProtocol");
    impl->flush();auto& buffer=impl->received;
    if(!impl->read_to(25))return false;
    auto frame=read32(buffer.data());
    if(frame!=unsigned(impl->next_receive) || frame>=INT_MAX || buffer[24]>1)throw std::runtime_error("Invalid temporary netplay frame");
    NetInput::Bytes bytes{};std::copy_n(buffer.begin()+4,21,bytes.begin());out={int(frame),NetInput::decode(bytes)};
    ++impl->next_receive;buffer.clear();return true;
}
void TcpNetplayTransport::send_packet(const NetPacket& packet){
    if(!impl->packet_mode)throw std::logic_error("Frame-mode transport does not carry protocol packets");
    if(packet.size()<(impl->lobby_mode?1u:7u) || packet.size()>(impl->lobby_mode?65536u:4135u))throw std::invalid_argument("Invalid network packet length");
    impl->flush();if(impl->pending.size()+packet.size()+4>262144)throw std::runtime_error("Temporary netplay send queue full");
    auto offset=impl->pending.size();impl->pending.resize(offset+4);write32(impl->pending.data()+offset,unsigned(packet.size()));
    impl->pending.insert(impl->pending.end(),packet.begin(),packet.end());impl->flush();
}
bool TcpNetplayTransport::receive_packet(NetPacket& out){
    if(!impl->packet_mode)throw std::logic_error("Frame-mode transport does not carry protocol packets");
    impl->flush();if(!impl->read_to(4))return false;
    const unsigned length=read32(impl->received.data());
    if(length<(impl->lobby_mode?1u:7u) || length>(impl->lobby_mode?65536u:4135u))throw std::runtime_error("Invalid relayed protocol packet length");
    if(!impl->read_to(4+length))return false;
    out.assign(impl->received.begin()+4,impl->received.end());impl->received.clear();return true;
}
}
