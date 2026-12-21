#include "netplay_tcp.hpp"
#include <chrono>
#include <cstdlib>
#include <iostream>
#include <optional>
#include <stdexcept>
#include <thread>

using namespace skullgirls;
struct Model {unsigned frame=0;std::uint32_t hash=2166136261u;};
// Even a perfectly paced loopback pair must exercise prediction and recovery.
// Hold one real remote input until after its simulation step, independent of
// process scheduling, TLS buffering and the order of connection acceptance.
struct LateInput final:NetplayTransport {
    std::shared_ptr<NetplayTransport> wire;
    const Model& model;
    std::optional<NetFrame> held;
    LateInput(std::shared_ptr<NetplayTransport> transport,const Model& state)
        :wire(std::move(transport)),model(state){}
    void send_input(const NetFrame& f)override{wire->send_input(f);}
    bool receive_input(NetFrame& f)override{
        if(held){
            if(model.frame<=32)return false;
            f=*held;held.reset();return true;
        }
        if(!wire->receive_input(f))return false;
        if(f.frame==32 && model.frame<=32){held=f;return false;}
        return true;
    }
};
NetInput sample(unsigned frame,unsigned side){NetInput n;n.auxiliary=std::uint16_t(frame*31+side*9);n.start=frame%17==0;return n;}
void advance(Model& m,const std::array<NetInput,2>& inputs){for(auto& n:inputs)for(auto b:n.encode())m.hash=(m.hash^b)*16777619u;++m.frame;}
int main(int argc,char** argv){try{
    if(argc!=4 && argc!=5)throw std::runtime_error("Usage: netplay-tcp-peer PORT ROOM DELAY [original]");
    const bool original=argc==5;
    const char* host=std::getenv("ROUGH_CUT_TEST_TLS");
    auto transport=std::make_shared<TcpNetplayTransport>(host?host:"127.0.0.1",std::uint16_t(std::stoi(argv[1])),
        argv[2],"fixture-v1",std::stoi(argv[3]),10000,original,0,host?NetSecurity::tls:NetSecurity::automatic);
    const auto agreed=transport->agreement();Model model,expected;model.hash^=agreed.seed;expected.hash=model.hash;
    NetplaySession* live=nullptr;std::shared_ptr<OriginalNetplayProtocol> protocol;
    if(original){
        OriginalNetplayProtocol::Config config;config.magic=std::uint16_t(100+agreed.side);config.local_delay=agreed.local_delay;config.remote_delay=agreed.remote_delay;
        // Wall-clock fixture tolerates a loaded build machine; virtual-clock tests
        // independently verify the original connection timer behavior.
        config.notify_after=3000;config.disconnect_timeout=15000;
        std::uint32_t random=agreed.seed^agreed.side;
        protocol=std::make_shared<OriginalNetplayProtocol>(transport,config,
            [](){return std::uint32_t(std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now().time_since_epoch()).count());},
            [random]()mutable{random=random*1664525u+1013904223u;return random;},
            [&](auto e,int n){if(live)live->notify(e,n);});
    }
    std::shared_ptr<NetplayTransport> wire=transport;
    if(original)wire=protocol;
    NetplaySession session(agreed.side,{
        [&](){return std::make_shared<Model>(model);},
        [&](const auto& saved){model=*std::static_pointer_cast<const Model>(saved);},
        [&](const auto& inputs,bool){advance(model,inputs);},
        [](const auto& saved){return std::static_pointer_cast<const Model>(saved)->hash;},{}},
        std::make_shared<LateInput>(wire,model),agreed.local_delay,agreed.remote_delay);
    live=&session;
    if(original)protocol->start();
    else {session.notify(NetplaySession::Event::connected);session.notify(NetplaySession::Event::synchronized);session.notify(NetplaySession::Event::running);}
    constexpr unsigned frames=180;const auto deadline=std::chrono::steady_clock::now()+std::chrono::seconds(15);
    while(model.frame<frames || session.stats().confirmed<int(frames-1)){
        if(std::chrono::steady_clock::now()>deadline)throw std::runtime_error("Live GGPO test timed out");
        if(model.frame<frames)session.step(sample(model.frame,agreed.side));else session.idle();
        std::this_thread::sleep_for(std::chrono::milliseconds(agreed.side?3:1));
    }
    const int delays[2]={agreed.side?agreed.remote_delay:agreed.local_delay,agreed.side?agreed.local_delay:agreed.remote_delay};
    for(unsigned f=0;f<frames;++f)advance(expected,{f<unsigned(delays[0])?NetInput{}:sample(f-delays[0],0),f<unsigned(delays[1])?NetInput{}:sample(f-delays[1],1)});
    if(model.hash!=expected.hash)throw std::runtime_error("Live peers diverged from confirmed input baseline");
    std::cout<<"PASS "<<agreed.side<<' '<<model.hash<<' '<<session.stats().rollbacks<<std::endl;
    std::cin.get(); // Test runner keeps both peers connected until both confirm convergence.
}catch(const std::exception& e){std::cerr<<e.what()<<std::endl;return 1;}}
