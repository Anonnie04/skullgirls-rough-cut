#include "netplay_tcp.hpp"
#include <algorithm>
#include <chrono>
#include <climits>
#include <cstring>
#include <stdexcept>
#include <vector>
#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#else
#include <arpa/inet.h>
#include <cerrno>
#include <fcntl.h>
#include <netinet/tcp.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <unistd.h>
#endif

namespace skullgirls {
namespace {
#ifdef _WIN32
using Socket=SOCKET;
constexpr Socket invalid=INVALID_SOCKET;
void close_socket(Socket s){closesocket(s);}
bool would_block(){return WSAGetLastError()==WSAEWOULDBLOCK;}
void init_sockets(){static const bool initialized=[](){WSADATA w{};if(WSAStartup(MAKEWORD(2,2),&w))throw std::runtime_error("WSAStartup failed");return true;}();(void)initialized;}
#else
using Socket=int;
constexpr Socket invalid=-1;
void close_socket(Socket s){close(s);}
bool would_block(){return errno==EAGAIN || errno==EWOULDBLOCK || errno==EINPROGRESS;}
void init_sockets(){}
#endif
std::uint32_t read32(const unsigned char* p){return std::uint32_t(p[0])|(std::uint32_t(p[1])<<8)|(std::uint32_t(p[2])<<16)|(std::uint32_t(p[3])<<24);}
void write32(unsigned char* p,std::uint32_t v){for(unsigned i=0;i<4;++i)p[i]=std::uint8_t(v>>(8*i));}
using Clock=std::chrono::steady_clock;
void wait_socket(Socket s,bool writing,Clock::time_point deadline){
    auto us=std::chrono::duration_cast<std::chrono::microseconds>(deadline-Clock::now()).count();
    if(us<=0)throw std::runtime_error("Temporary netplay connection timed out");
    timeval timeout{long(us/1000000),long(us%1000000)};fd_set fds;FD_ZERO(&fds);FD_SET(s,&fds);
    if(select(int(s+1),writing?nullptr:&fds,writing?&fds:nullptr,nullptr,&timeout)<=0)
        throw std::runtime_error("Temporary netplay connection timed out or failed");
}
int send_bytes(Socket s,const unsigned char* p,int n){
#ifdef MSG_NOSIGNAL
    return int(send(s,reinterpret_cast<const char*>(p),n,MSG_NOSIGNAL));
#else
    return send(s,reinterpret_cast<const char*>(p),n,0);
#endif
}
}
struct TcpNetplayTransport::Impl {
    Socket socket=invalid;Agreement agreed{};std::vector<unsigned char> pending,received;
    int next_send=0,next_receive=0;
    bool packet_mode=false;
    bool lobby_mode=false;
    ~Impl(){if(socket!=invalid)close_socket(socket);}
    void flush(){
        while(!pending.empty()){
            int n=send_bytes(socket,pending.data(),int(pending.size()));
            if(n<0 && would_block())return;
            if(n<=0)throw std::runtime_error("Temporary netplay peer disconnected during send");
            pending.erase(pending.begin(),pending.begin()+n);
        }
    }
    bool read_to(unsigned size){
        while(received.size()<size){
            unsigned char data[4096];const int count=int((std::min)(size-unsigned(received.size()),unsigned(sizeof(data))));
            int n=recv(socket,reinterpret_cast<char*>(data),count,0);
            if(n<0 && would_block())return false;
            if(n<=0)throw std::runtime_error("Temporary netplay peer disconnected");
            received.insert(received.end(),data,data+n);
        }
        return true;
    }
};
TcpNetplayTransport::TcpNetplayTransport(const std::string& ip,std::uint16_t port,const std::string& room,
    const std::string& compatibility,int delay,int timeout_ms,bool packet_mode,unsigned lobby_role):impl(std::make_unique<Impl>()) {
    if(room.size()<16 || room.size()>32 || room.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")!=std::string::npos ||
       compatibility.empty() || compatibility.size()>16 || compatibility.find('\0')!=std::string::npos || delay<0 || delay>=36 || timeout_ms<=0 || lobby_role>5)
        throw std::invalid_argument("Invalid temporary netplay agreement");
    init_sockets();impl->socket=::socket(AF_INET,SOCK_STREAM,IPPROTO_TCP);
    if(impl->socket==invalid)throw std::runtime_error("Cannot create netplay socket");
    auto s=impl->socket;
#ifdef _WIN32
    u_long nonblocking=1;if(ioctlsocket(s,FIONBIO,&nonblocking))throw std::runtime_error("Cannot configure netplay socket");
#else
    if(fcntl(s,F_SETFL,O_NONBLOCK)<0)throw std::runtime_error("Cannot configure netplay socket");
#endif
    int yes=1;setsockopt(s,IPPROTO_TCP,TCP_NODELAY,reinterpret_cast<const char*>(&yes),sizeof(yes));
    sockaddr_in address{};address.sin_family=AF_INET;address.sin_port=htons(port);
    if(inet_pton(AF_INET,ip.c_str(),&address.sin_addr)!=1)throw std::invalid_argument("Use a numeric IPv4 host address");
    const auto deadline=Clock::now()+std::chrono::milliseconds(timeout_ms);
    if(connect(s,reinterpret_cast<sockaddr*>(&address),sizeof(address))!=0){
        if(!would_block())throw std::runtime_error("Cannot connect to temporary netplay host");
        wait_socket(s,true,deadline);int error=0;
#ifdef _WIN32
        int length=sizeof(error);
#else
        socklen_t length=sizeof(error);
#endif
        if(getsockopt(s,SOL_SOCKET,SO_ERROR,reinterpret_cast<char*>(&error),&length)!=0 || error)
            throw std::runtime_error("Temporary netplay connection refused");
    }
    impl->pending.resize(64);auto& hello=impl->pending;
    impl->lobby_mode=lobby_role!=0;impl->packet_mode=packet_mode||impl->lobby_mode;const unsigned version=lobby_role?3:packet_mode?2:1;
    std::memcpy(hello.data(),"SGTH",4);hello[4]=std::uint8_t(version);hello[5]=std::uint8_t(delay);
    hello[6]=std::uint8_t(lobby_role);
    std::copy(room.begin(),room.end(),hello.begin()+8);std::copy(compatibility.begin(),compatibility.end(),hello.begin()+40);
    while(!impl->pending.empty()){impl->flush();if(!impl->pending.empty())wait_socket(s,true,deadline);}
    unsigned char welcome[16]{};unsigned count=0;
    while(count<16){
        int n=recv(s,reinterpret_cast<char*>(welcome+count),16-count,0);
        if(n<0 && would_block()){wait_socket(s,false,deadline);continue;}
        if(n<=0)throw std::runtime_error("Temporary netplay handshake rejected or peer disconnected");
        count+=n;
    }
    if(std::memcmp(welcome,"SGOK",4) || (welcome[4]>1 && !(lobby_role && welcome[4]==255)) || welcome[5]!=delay || welcome[6]>=36 || welcome[7] || read32(welcome+12)!=version)
        throw std::runtime_error("Invalid temporary netplay host agreement");
    impl->agreed={welcome[4],welcome[5],welcome[6],read32(welcome+8)};
    impl->next_send=delay;impl->next_receive=welcome[6];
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
