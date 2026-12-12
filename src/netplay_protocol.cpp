#include "netplay_protocol.hpp"
#include <algorithm>
#include <climits>
#include <deque>
#include <stdexcept>

namespace skullgirls {
namespace {
struct PacketError:std::runtime_error {using std::runtime_error::runtime_error;};
std::uint16_t get16(const NetPacket& p,unsigned i){return std::uint16_t((unsigned(p[i])<<8)|p[i+1]);}
std::uint32_t get32(const NetPacket& p,unsigned i){return (std::uint32_t(get16(p,i))<<16)|get16(p,i+2);}
void put16(NetPacket& p,unsigned i,std::uint16_t v){p[i]=std::uint8_t(v>>8);p[i+1]=std::uint8_t(v);}
void put32(NetPacket& p,unsigned i,std::uint32_t v){put16(p,i,std::uint16_t(v>>16));put16(p,i+2,std::uint16_t(v));}
int frame_value(std::uint32_t v){if(v==0xffffffffu)return -1;if(v>=unsigned(INT_MAX))throw PacketError("Invalid original protocol frame");return int(v);}
constexpr unsigned header_size=7,input_header=39,max_payload_bits=32768;
struct Bits {
    NetPacket bytes;unsigned count=0;
    void bit(bool v){if(count/8==bytes.size())bytes.push_back(0);if(v)bytes[count/8]|=std::uint8_t(1u<<(count%8));++count;}
    void index(unsigned v){for(unsigned i=0;i<9;++i)bit((v&(1u<<i))!=0);}
};
struct Reader {
    const NetPacket& bytes;unsigned count,offset=0;
    bool bit(){if(offset>=count)throw PacketError("Truncated original input delta");bool v=(bytes[input_header+offset/8]&(1u<<(offset%8)))!=0;++offset;return v;}
    unsigned index(){unsigned v=0;for(unsigned i=0;i<9;++i)if(bit())v|=1u<<i;return v;}
};
}
// FUN_006a50b0: Fletcher-style checksum, including the original 16-bit folds.
std::uint16_t OriginalNetplayProtocol::checksum(const NetPacket& p){
    std::uint16_t a=255,b=255;
    for(unsigned i=2;i<p.size();){
        const unsigned end=std::min(unsigned(p.size()),i+20);
        std::uint32_t sum=b;
        while(i<end){a=std::uint16_t(a+p[i++]);sum+=a;}
        a=std::uint16_t((a&255)+(a>>8));b=std::uint16_t((sum&255)+((sum>>8)&255));
    }
    return std::uint16_t(std::uint16_t((b&0xff00)+(b<<8))|((a&255)+(a>>8)));
}
struct OriginalNetplayProtocol::Impl {
    std::shared_ptr<NetplayPacketTransport> wire;Config config;Clock clock;Random random;EventHandler event;
    Stats status;bool started=false,connected=false,interrupted=false,have_sequence=false;
    unsigned remaining=5;std::uint16_t remote_magic=0,sequence=0,remote_sequence=0;
    std::uint32_t request=0,created=0,last_sync=0,last_receive=0,last_send=0,last_input=0,last_quality=0;
    int next_send=0,advantage=0;
    NetInput::Bytes received_input{},acked_input{};
    std::deque<NetFrame> pending,arrived;
    Impl(std::shared_ptr<NetplayPacketTransport> t,Config c,Clock k,Random r,EventHandler e):
        wire(std::move(t)),config(c),clock(std::move(k)),random(std::move(r)),event(std::move(e)),next_send(c.local_delay){
        if(!wire || !clock || !random || !config.magic || c.local_delay<0 || c.local_delay>=36 || c.remote_delay<0 || c.remote_delay>=36 ||
            (c.disconnect_timeout && c.disconnect_timeout>0x7fffffffu) || c.notify_after>0x7fffffffu || (c.local_side>1 && c.local_side!=255))
            throw std::invalid_argument("Invalid original protocol configuration");
    }
    void emit(NetplaySession::Event e,int n=0){if(event)event(e,n);}
    void send(NetPacket p){put16(p,2,config.magic);put16(p,4,sequence++);put16(p,0,OriginalNetplayProtocol::checksum(p));wire->send_packet(p);last_send=clock();++status.sent;status.bytes_sent+=p.size();}
    NetPacket packet(unsigned type,unsigned size){NetPacket p(size);p[6]=std::uint8_t(type);return p;}
    void sync_request(){request=random()&65535;auto p=packet(1,11);put32(p,7,request);send(std::move(p));last_sync=clock();}
    void close(){if(!status.disconnected){status.disconnected=true;emit(NetplaySession::Event::disconnected);}}
    void acknowledge(int ack){
        // Original retires strictly older frames, retaining the acknowledged baseline.
        if(ack>=next_send)throw PacketError("Original protocol acknowledges unsent input");
        while(!pending.empty() && pending.front().frame<ack){acked_input=pending.front().input.encode();pending.pop_front();}
        status.acknowledged_frame=std::max(status.acknowledged_frame,ack);
    }
    void send_ack(){auto p=packet(7,11);put32(p,7,std::uint32_t(status.received_frame));send(std::move(p));}
    void send_pending(bool disconnecting=false){
        auto p=packet(3,input_header);Bits bits;auto previous=acked_input;
        if(!pending.empty()){
            put32(p,27,unsigned(pending.front().frame));p[38]=21;
            for(const auto& f:pending){
                const auto bytes=f.input.encode();unsigned changes=0;
                for(unsigned i=0;i<168;++i)if(((bytes[i/8]^previous[i/8])&(1u<<(i%8)))!=0)++changes;
                if(bits.count+changes*11+1>max_payload_bits)break;
                for(unsigned i=0;i<168;++i)if(((bytes[i/8]^previous[i/8])&(1u<<(i%8)))!=0){
                    bits.bit(true);bits.bit((bytes[i/8]&(1u<<(i%8)))!=0);bits.index(i);
                }
                bits.bit(false);previous=bytes;
            }
        }
        p[31]=disconnecting?1:0;put32(p,32,std::uint32_t(status.received_frame));put16(p,36,std::uint16_t(bits.count));
        // Four five-byte statuses, with the active two-player connection frames.
        for(unsigned i=0;i<4;++i){
            int frame=-1;if(config.local_side<2 && i<2)frame=i==config.local_side?next_send-1:status.received_frame;
            put32(p,8+i*5,std::uint32_t(frame));
        }
        p.insert(p.end(),bits.bytes.begin(),bits.bytes.end());send(std::move(p));
    }
    bool on_input(const NetPacket& p){
        if(!status.synchronized)return false;
        const auto count=get16(p,36);const auto input_size=p[38];
        if(p[31]>1 || (count && input_size!=21))throw PacketError("Invalid original input metadata");
        int frame=frame_value(get32(p,27)),last=status.received_frame;
        auto value=received_input;std::deque<NetFrame> decoded;
        Reader bits{p,count};
        if(count && last<0){if(frame!=config.remote_delay)throw PacketError("Original input delay mismatch");last=frame-1;}
        while(bits.offset<count){
            if(frame<0 || frame>=INT_MAX-1)throw PacketError("Invalid original input start frame");
            const bool apply=frame==last+1;
            if(frame>last+1)throw PacketError("Gap in original input packet");
            while(bits.bit()){
                bool set=bits.bit();unsigned index=bits.index();
                if(index>=168)throw PacketError("Original input delta index outside record");
                if(apply){auto mask=std::uint8_t(1u<<(index%8));if(set)value[index/8]|=mask;else value[index/8]&=std::uint8_t(~mask);}
            }
            if(apply){
                if(value[20]>1)throw PacketError("Invalid original input boolean");
                last=frame;decoded.push_back({frame,NetInput::decode(value)});
            }
            ++frame;
        }
        if(arrived.size()+decoded.size()>1024)throw PacketError("Original receive queue full");
        auto peer_frames=status.peer_frames;auto peer_disconnected=status.peer_disconnected;
        if(!decoded.empty() && !p[31])for(unsigned i=0;i<4;++i){
            if(p[7+i*5]>1)throw PacketError("Invalid peer connection status");
            const auto frame=frame_value(get32(p,8+i*5));
            peer_frames[i]=std::max(peer_frames[i],frame);
            peer_disconnected[i]=peer_disconnected[i]||p[7+i*5]!=0;
        }
        const auto ack=frame_value(get32(p,32));acknowledge(ack);
        status.peer_frames=peer_frames;status.peer_disconnected=peer_disconnected;
        received_input=value;status.received_frame=last;arrived.insert(arrived.end(),decoded.begin(),decoded.end());
        if(!decoded.empty()){last_input=clock();send_ack();}
        if(p[31])close();
        return true;
    }
    bool valid_size(const NetPacket& p){
        if(p.size()<header_size || p.size()>input_header+4096)return false;
        switch(p[6]){
        case 1:case 2:case 5:case 7:return p.size()==11;
        case 3:return p.size()>=input_header && p.size()==input_header+(get16(p,36)+7u)/8;
        case 4:return p.size()==12;
        case 6:return p.size()==7;
        default:return false;
        }
    }
    void receive(const NetPacket& p){
        status.bytes_received+=p.size();
        if(!valid_size(p) || get16(p,0)!=OriginalNetplayProtocol::checksum(p)){++status.rejected;return;}
        const unsigned type=p[6];const auto magic=get16(p,2),seq=get16(p,4);
        if(type!=1 && type!=2 && (magic!=remote_magic || (have_sequence && std::uint16_t(seq-remote_sequence)>0x8000))){++status.rejected;return;}
        bool accepted=false;
        try{
            switch(type){
            case 1:
                if(remote_magic && magic!=remote_magic)break;
                {auto reply=packet(2,11);put32(reply,7,get32(p,7));send(std::move(reply));accepted=true;}break;
            case 2:
                if(status.synchronized){accepted=magic==remote_magic;break;}
                if(!magic || get32(p,7)!=request)break;
                if(!connected){connected=true;emit(NetplaySession::Event::connected);}
                if(--remaining==0){
                    remote_magic=magic;status.synchronized=true;
                    emit(NetplaySession::Event::synchronized);emit(NetplaySession::Event::running);
                }else{emit(NetplaySession::Event::synchronizing,int(5-remaining));sync_request();}
                accepted=true;break;
            case 3:accepted=on_input(p);break;
            case 4:{auto reply=packet(5,11);put32(reply,7,get32(p,8));send(std::move(reply));status.remote_advantage=p[7]<128?int(p[7]):int(p[7])-256;accepted=true;break;}
            case 5:status.round_trip_ms=clock()-get32(p,7);accepted=true;break;
            case 6:accepted=true;break;
            case 7:acknowledge(frame_value(get32(p,7)));accepted=true;break;
            }
        }catch(const PacketError&){++status.rejected;return;}
        if(accepted){
            remote_sequence=seq;have_sequence=true;last_receive=clock();++status.received;
            if(interrupted && status.synchronized && !status.disconnected){interrupted=false;emit(NetplaySession::Event::resumed);}
        }else ++status.rejected;
    }
    void poll(){
        if(!started || status.disconnected)return;
        NetPacket p;for(unsigned i=0;i<256 && wire->receive_packet(p);++i){receive(p);if(status.disconnected)return;}
        const auto now=clock();
        if(!status.synchronized){
            if(now-created>30000){close();return;}
            if(now-last_sync>(remaining==5?500u:2000u))sync_request();
            return;
        }
        if(config.disconnect_timeout && now-last_receive>config.disconnect_timeout){close();return;}
        if(config.disconnect_timeout && config.notify_after && !interrupted && now-last_receive>config.notify_after){interrupted=true;emit(NetplaySession::Event::interrupted,int(config.disconnect_timeout));}
        if(now-last_input>200){send_pending();last_input=now;}
        if(now-last_quality>1000){auto report=packet(4,12);report[7]=std::uint8_t(advantage);put32(report,8,now);send(std::move(report));last_quality=now;}
        if(now-last_send>200)send(packet(6,7));
    }
};
OriginalNetplayProtocol::OriginalNetplayProtocol(std::shared_ptr<NetplayPacketTransport> t,Config c,Clock k,Random r,EventHandler e):impl(std::make_unique<Impl>(std::move(t),c,std::move(k),std::move(r),std::move(e))){}
OriginalNetplayProtocol::~OriginalNetplayProtocol()=default;
void OriginalNetplayProtocol::start(){if(impl->started)throw std::runtime_error("Original protocol already started");impl->started=true;impl->created=impl->last_receive=impl->last_input=impl->last_quality=impl->clock();impl->sync_request();}
void OriginalNetplayProtocol::poll(){impl->poll();}
void OriginalNetplayProtocol::disconnect(){if(impl->started && !impl->status.disconnected){if(impl->status.synchronized)impl->send_pending(true);impl->close();}}
void OriginalNetplayProtocol::set_frame_advantage(int v){impl->advantage=std::clamp(v,-128,127);}
OriginalNetplayProtocol::Stats OriginalNetplayProtocol::stats()const{auto out=impl->status;out.pending=unsigned(impl->pending.size());const auto elapsed=impl->clock()-impl->created;if(elapsed)out.send_kib_per_second=double(out.bytes_sent)*1000.0/(double(elapsed)*1024.0);return out;}
void OriginalNetplayProtocol::send_input(const NetFrame& f){
    if(!impl->status.synchronized || impl->status.disconnected)throw std::runtime_error("Original protocol is not running");
    if(f.frame!=impl->next_send || f.frame==INT_MAX)throw std::runtime_error("Nonconsecutive original local input");
    if(impl->pending.size()>=599){disconnect();throw std::runtime_error("Original pending input buffer full");}
    impl->pending.push_back(f);++impl->next_send;impl->send_pending();
}
bool OriginalNetplayProtocol::receive_input(NetFrame& out){impl->poll();if(impl->arrived.empty())return false;out=impl->arrived.front();impl->arrived.pop_front();return true;}
}
