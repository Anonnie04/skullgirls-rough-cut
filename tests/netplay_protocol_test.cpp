#include "netplay_protocol.hpp"
#include "timesync.h"
#include <deque>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace skullgirls;
namespace {
void check(bool condition,const char* message){if(!condition)throw std::runtime_error(message);}
struct Bus;
struct Wire:NetplayPacketTransport {
    Bus& bus;unsigned side,count=0;std::deque<NetPacket> arrived;std::vector<NetPacket> sent;
    Wire(Bus& b,unsigned s):bus(b),side(s){}
    void send_packet(const NetPacket&) override;
    bool receive_packet(NetPacket& p)override{if(arrived.empty())return false;p=std::move(arrived.front());arrived.pop_front();return true;}
};
struct Bus {
    struct Delivery {unsigned due,target;NetPacket packet;};
    unsigned now=0;bool lossy=false,mute=false;std::vector<Delivery> waiting;
    std::shared_ptr<Wire> wire[2]={std::make_shared<Wire>(*this,0),std::make_shared<Wire>(*this,1)};
    void pump(){for(auto i=waiting.begin();i!=waiting.end();)if(i->due<=now){wire[i->target]->arrived.push_back(i->packet);i=waiting.erase(i);}else ++i;}
};
void Wire::send_packet(const NetPacket& p){
    sent.push_back(p);++count;if(bus.mute || (bus.lossy && count%7==0))return;
    const unsigned latency=bus.lossy?(count%5)*16:0;
    bus.waiting.push_back({bus.now+latency,1-side,p});
    if(bus.lossy && count%11==0)bus.waiting.push_back({bus.now+latency+32,1-side,p});
}
NetInput input(unsigned f,unsigned side){NetInput n;for(unsigned i=0;i<3;++i)n.leading[i]=std::uint8_t(f+side*17+i);for(unsigned i=0;i<15;++i)n.fields[i]=std::uint8_t(f*3+side+i);n.auxiliary=std::uint16_t(f*137+side);n.start=f%19==0;return n;}
struct Model {unsigned frame=0;std::uint32_t hash=2166136261u;};
void advance(Model& m,const std::array<NetInput,2>& inputs){for(auto& n:inputs)for(auto b:n.encode())m.hash=(m.hash^b)*16777619u;++m.frame;}
NetplaySession::Callbacks callbacks(Model& m){return {
    [&](){return std::make_shared<Model>(m);},[&](const auto& state){m=*std::static_pointer_cast<const Model>(state);},
    [&](const auto& inputs,bool){advance(m,inputs);},[](const auto& state){return std::static_pointer_cast<const Model>(state)->hash;},{}};}
void seal(NetPacket& p){const auto c=OriginalNetplayProtocol::checksum(p);p[0]=std::uint8_t(c>>8);p[1]=std::uint8_t(c);}
void codec(){
    Bus bus;unsigned random=10;
    OriginalNetplayProtocol a(bus.wire[0],{0x1234,0,0},[&](){return bus.now;},[&](){return ++random;},{});
    OriginalNetplayProtocol b(bus.wire[1],{0x4321,0,0},[&](){return bus.now;},[&](){return ++random;},{});
    a.start();b.start();
    for(unsigned i=0;i<20;++i){bus.pump();a.poll();b.poll();}
    check(a.stats().synchronized && b.stats().synchronized,"Codec fixture synchronizes");
    NetInput value;value.leading[0]=1;a.send_input({0,value});
    const auto packet=bus.wire[0]->sent.back();
    check(packet.size()==41 && packet[6]==3 && packet[36]==0 && packet[37]==12 && packet[38]==21 && packet[39]==3 && packet[40]==0,
        "Original delta golden vector: change bit, value, nine-bit index, frame terminator");
    bus.pump();b.poll();NetFrame frame;
    check(b.receive_input(frame) && frame.frame==0 && frame.input.encode()==value.encode(),"Original delta decoded");
    bus.pump();a.poll();check(a.stats().pending==1,"Original ack retains the acknowledged frame");
    a.send_input({1,value});bus.pump();b.poll();bus.pump();a.poll();
    check(a.stats().pending==1 && a.stats().acknowledged_frame==1,"Original ack retires strictly older frames");
    a.disconnect();bus.pump();b.poll();check(b.stats().disconnected,"Original disconnect request reaches peer");
}
void run(){
    codec();
    Bus bus;std::uint32_t random=0x5677;std::vector<NetplaySession::Event> events[2];
    NetplaySession* sessions[2]{};
    auto a=std::make_shared<OriginalNetplayProtocol>(bus.wire[0],OriginalNetplayProtocol::Config{0x1234,0,3},[&](){return bus.now;},[&](){return ++random;},
        [&](auto e,int n){events[0].push_back(e);if(sessions[0])sessions[0]->notify(e,n);});
    auto b=std::make_shared<OriginalNetplayProtocol>(bus.wire[1],OriginalNetplayProtocol::Config{0x4321,3,0},[&](){return bus.now;},[&](){return ++random;},
        [&](auto e,int n){events[1].push_back(e);if(sessions[1])sessions[1]->notify(e,n);});
    Model m[2],expected;NetplaySession s0(0,callbacks(m[0]),a,0,3),s1(1,callbacks(m[1]),b,3,0);sessions[0]=&s0;sessions[1]=&s1;
    check(s0.step({})==NetplaySession::Result::not_synchronized,"Must wait for real protocol handshake");
    a->start();
    const NetPacket golden={0x6e,0x16,0x12,0x34,0,0,1,0,0,0x56,0x78};
    check(bus.wire[0]->sent.front()==golden,"Original big-endian sync request and checksum golden vector");
    b->start();bus.lossy=true;
    constexpr unsigned frames=600;
    for(unsigned t=0;t<10000;++t){
        bus.now+=16;bus.pump();a->poll();b->poll();
        if(m[0].frame<frames)s0.step(input(m[0].frame,0));else s0.idle();
        if(m[1].frame<frames)s1.step(input(m[1].frame,1));else s1.idle();
        if(m[0].frame==frames && m[1].frame==frames && s0.stats().confirmed>=int(frames-1) && s1.stats().confirmed>=int(frames-1))break;
    }
    for(unsigned f=0;f<frames;++f)advance(expected,{input(f,0),f<3?NetInput{}:input(f-3,1)});
    check(m[0].frame==frames && m[1].frame==frames,"Original protocol recovers actual packet loss");
    check(m[0].hash==expected.hash && m[1].hash==expected.hash,"Compressed inputs and retransmissions converge with GGPO");
    check(s0.stats().rollbacks+s1.stats().rollbacks>0,"Live protocol inputs trigger rollback");
    for(auto& list:events){
        check(std::count(list.begin(),list.end(),NetplaySession::Event::connected)==1,"One connected event");
        check(std::count(list.begin(),list.end(),NetplaySession::Event::synchronizing)==4,"Five synchronization round trips");
        check(std::count(list.begin(),list.end(),NetplaySession::Event::running)==1,"One running event after synchronization");
    }
    // Validate malformed records transactionally, with a correct checksum where needed.
    bus.lossy=false;bus.waiting.clear();bus.wire[1]->arrived.clear();
    auto bad=bus.wire[0]->sent.front();bad[0]^=1;bus.wire[1]->arrived.push_back(bad);
    bad={0,0,0x12,0x34,0x7f,0xff,3};bad.resize(40);bad[36]=0;bad[37]=1;bad[38]=21;bad[39]=1;seal(bad);bus.wire[1]->arrived.push_back(bad);
    const auto before=b->stats();b->poll();check(b->stats().rejected>=before.rejected+2,"Bad checksum and truncated delta rejected");
    check(b->stats().received_frame==before.received_frame,"Malformed delta cannot mutate received state");
    // Sequence rollover is accepted; packets older by more than half the range drop.
    NetPacket keep={0,0,0x12,0x34,0x7f,0xff,6};seal(keep);bus.wire[1]->arrived.push_back(keep);b->poll();
    keep[4]=0xff;keep[5]=0xfe;seal(keep);bus.wire[1]->arrived.push_back(keep);b->poll();
    keep[4]=0;keep[5]=0;seal(keep);bus.wire[1]->arrived.push_back(keep);const auto received=b->stats().received;b->poll();
    check(b->stats().received==received+1,"16-bit original packet sequence wraps");
    bus.waiting.clear();bus.wire[0]->arrived.clear();bus.wire[1]->arrived.clear();bus.mute=true;
    bus.now+=800;a->poll();b->poll();
    check(std::count(events[0].begin(),events[0].end(),NetplaySession::Event::interrupted)==1,"Original interruption timer");
    bus.mute=false;bus.now+=300;a->poll();b->poll();bus.pump();a->poll();b->poll();
    check(std::count(events[0].begin(),events[0].end(),NetplaySession::Event::resumed)==1,"Original resume on valid traffic");
    bus.mute=true;bus.waiting.clear();bus.now+=6000;a->poll();b->poll();
    check(a->stats().disconnected && b->stats().disconnected,"Original disconnect timeout");
    check(s0.step({})==NetplaySession::Result::disconnected,"Timeout closes GGPO session");
    // Recovered time-sync allows a one-frame wait and caps at 75, not upstream 3/9.
    TimeSync timing;GameInput timed{};
    for(int f=0;f<40;++f){timed.frame=f;timing.advance_frame(timed,0,2);}
    check(timing.recommend_frame_wait_duration(false)==1,"Original time-sync one-frame threshold");
    for(int f=0;f<40;++f){timed.frame=f;timing.advance_frame(timed,-100,100);}
    check(timing.recommend_frame_wait_duration(true)==75,"Original time-sync 75-frame cap and no idle gate");
    std::cout<<"Original packet checksum/header, five-round handshake, delta inputs, loss/reorder/duplicates, GGPO convergence, lifecycle and time sync passed\n";
}
}
int main(){try{run();return 0;}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
