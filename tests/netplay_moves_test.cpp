#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include "netplay_protocol.hpp"
#include <deque>
#include <iostream>
#include <sstream>
#include <thread>
#include <cstdlib>

namespace {
void require(bool b,const char* text){if(!b)throw std::runtime_error(text);}
void prepare(Menu& m,const std::filesystem::path& data){
    m.game_data=data;m.load_movement_frames();m.load_robofortune();m.load_practice_effects();
    const auto id=[](std::string_view n){return int(std::find(roster.begin(),roster.end(),n)-roster.begin());};
    m.fighters[0]={id("filia")};m.fighters[1]={id("robofortune")};
    m.locked_colors[0]=m.locked_colors[1]={0};
    m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={400,1250};
    m.begin_netplay_match(1234);
    m.practice_presentation={}; // Begin at the same post-intro simulation boundary.
}
// Test observation of logical values, never padding, heap addresses or resource pointers.
// This is not a production cross-process desync checksum.
std::string observe(const Menu::NetplayState& state){
    const auto& s=state.simulation;std::ostringstream o;o<<std::hexfloat;
    const auto add=[&](auto v){o<<v<<',';};
    add(s.stage_tick);add(s.camera_center);add(s.camera_bottom);add(s.camera_zoom);
    add(s.training_rng);o<<s.cpu_rng<<',';add(state.next_entity);add(state.paused);
    add(int(s.presentation.phase));add(s.presentation.tick);add(s.combat.tick);add(s.flash_amount);
    for(unsigned side=0;side<2;++side){
        const auto& f=s.fighters[side];const auto& h=s.stats[side];
        add(f.practice_x);add(f.jump_height);add(f.jump_velocity);add(f.active_normal);add(f.movement_sprite);
        add(f.tension);add(f.hurt_group);add(f.fenrir_captured);add(f.visual.freeze);add(f.visual.next_record);
        add(f.script_move_age);add(f.next_script_record);add(h.life);add(h.hits);add(h.damage);add(h.combo);
        add(state.held[side]);add(state.previous[side]);add(state.edges[side]);
        for(auto v:s.inputs[side].entries)add(v);
        for(auto v:f.script_state.variables){add(v.has_value());if(v)add(*v);}
        if(f.blockbuster_playback){add(f.blockbuster_playback->record);add(f.blockbuster_playback->ticks);}
        if(const auto* scripted=f.scripted()){add(scripted->move);add(scripted->record);add(scripted->ticks);}
        add(s.teams[side].active_slot);for(auto& life:s.teams[side].health)add(life.life);
    }
    add(s.effects.size());for(const auto& e:s.effects){add(e.entity_id);add(e.record);add(e.ticks);add(e.x);add(e.y);}
    return o.str();
}
std::uint32_t checksum(const Menu::NetplayState& s){std::uint32_t h=2166136261u;for(unsigned char b:observe(s))h=(h^b)*16777619u;return h;}
// Keep large snapshot temporaries out of the test driver's stack frame.
#ifdef _MSC_VER
__declspec(noinline)
#else
__attribute__((noinline))
#endif
std::string observe_menu(const Menu& menu){return observe(menu.capture_netplay_state());}
// Fixture-only encoding. The original record fields remain opaque until traced;
// this test mapping must not become the shipping game's wire input layout.
skullgirls::NetInput fixture(unsigned mask){skullgirls::NetInput n;n.auxiliary=std::uint16_t(mask);return n;}
std::array<Menu::PracticeInput,2> decode(const std::array<skullgirls::NetInput,2>& in){return {{{in[0].auxiliary,0},{in[1].auxiliary,0}}};}
struct Pipe:skullgirls::NetplayTransport {
    struct Packet{unsigned due;skullgirls::NetFrame frame;};
    unsigned clock=0;Pipe* other=nullptr;std::deque<Packet> pending;std::deque<skullgirls::NetFrame> arrived;
    void send_input(const skullgirls::NetFrame& f)override{other->pending.push_back({clock+unsigned(f.frame%7+2),f});}
    bool receive_input(skullgirls::NetFrame& out)override{
        for(auto i=pending.begin();i!=pending.end();)if(i->due<=clock){arrived.push_back(i->frame);i=pending.erase(i);}else ++i;
        if(arrived.empty())return false;out=arrived.front();arrived.pop_front();return true;
    }
};
struct PacketPipe:skullgirls::NetplayPacketTransport {
    struct Delivery {unsigned due;skullgirls::NetPacket data;};
    unsigned* clock=nullptr;PacketPipe* other=nullptr;unsigned sent=0;std::deque<Delivery> incoming;
    void send_packet(const skullgirls::NetPacket& data)override{
        ++sent;if(sent%7==0)return; // Actual dropped packet; protocol must retransmit.
        other->incoming.push_back({*clock+(sent%5)*16,data});
        if(sent%11==0)other->incoming.push_back({*clock+96,data});
    }
    bool receive_packet(skullgirls::NetPacket& data)override{
        for(auto i=incoming.begin();i!=incoming.end();++i)if(i->due<=*clock){data=std::move(i->data);incoming.erase(i);return true;}
        return false;
    }
};
void connection_menu(){
    auto m=std::make_unique<Menu>();
    m->open_online();
    m->online_fields[1]="4294991813";
    m->connect_online(1);
    require(!m->online_connection.valid() && m->online_error.find("port")!=std::string::npos,"Reject overflowing ports before connecting");
    m->online_fields[1]="24517";m->online_fields[3]="   ";
    m->connect_online(1);
    require(!m->online_connection.valid() && m->online_error.find("name")!=std::string::npos,"Reject blank names");
    std::promise<Menu::OnlineConnection> pending;
    m->online_connection=pending.get_future();
    m->online_input(VK_ESCAPE,false);
    pending.set_exception(std::make_exception_ptr(std::runtime_error("Delayed failure")));
    m->online_tick();
    require(!m->online_open && !m->online_connection.valid(),"A cancelled connection cannot reopen the menu");
    m->online_chatting=true;m->online_chat_draft="HELLO";
    m->fail_online(std::runtime_error("Lost connection"));
    require(!m->online_chatting && m->online_chat_draft.empty(),"Disconnect clears the chat editor");
}
void run(const std::filesystem::path& data){
    connection_menu();
    auto baseline=std::make_unique<Menu>();prepare(*baseline,data);
    std::vector<std::array<unsigned,2>> inputs;
    const auto tick=[&](unsigned p1,unsigned p2=0){inputs.push_back({p1,p2});baseline->advance_netplay_frame(decode({fixture(p1),fixture(p2)}),false);};
    tick(4);tick(5);tick(1|128|256);
    require(baseline->practice_players[0].active_normal==skullgirls::gregor_start,"Netplay fixture starts Gregor");
    // Same 850-unit rebound link as the reference test. Record the wait as neutral input.
    bool second=false;unsigned max_hits=0,recovery=0;
    while(inputs.size()<700){
        auto& f=baseline->practice_players[0];
        if(!second && f.active_normal<0 && baseline->hud_stats[0].hits && recovery++==19){
            const auto forward=f.practice_x<baseline->practice_players[1].practice_x?2u:1u;
            tick(forward);tick(4);tick(4|forward|16|32);second=true;
        }
        tick(0);max_hits=std::max(max_hits,baseline->hud_stats[0].hits);
    }
    require(second && max_hits==15,"Confirmed-input baseline completes the 15-hit double Blockbuster combo");
    require(baseline->hud_stats[1].life<15500,"Network match applies damage without Training invulnerability");
    // Exercise both human sides after the combo, including jumps and Robo's beam.
    for(unsigned f=0;f<300;++f){
        const unsigned phase=f%80;
        unsigned robo=phase<10?1u:phase==12?4u:phase==13?5u:phase==14?1u|16u:phase==40?8u:0u;
        tick(f%90<12?2u:0u,robo);
    }
    auto a=std::make_unique<Menu>(),b=std::make_unique<Menu>();prepare(*a,data);prepare(*b,data);
    auto p0=std::make_shared<Pipe>(),p1=std::make_shared<Pipe>();p0->other=p1.get();p1->other=p0.get();
    skullgirls::NetplaySession s0(0,a->netplay_callbacks(decode,checksum),p0),s1(1,b->netplay_callbacks(decode,checksum),p1);
    s0.notify(skullgirls::NetplaySession::Event::running);s1.notify(skullgirls::NetplaySession::Event::running);
    for(unsigned t=0;t<2000 && (s0.stats().frame<int(inputs.size()) || s1.stats().frame<int(inputs.size()));++t){
        p0->clock=p1->clock=t;s0.idle();s1.idle();
        if(s0.stats().frame<int(inputs.size()))s0.step(fixture(inputs[s0.stats().frame][0]));
        if(s1.stats().frame<int(inputs.size()))s1.step(fixture(inputs[s1.stats().frame][1]));
    }
    for(unsigned i=0;i<20;++i){++p0->clock;++p1->clock;s0.idle();s1.idle();}
    require(s0.stats().frame==int(inputs.size()) && s1.stats().frame==int(inputs.size()),"Both combat peers advance all frames");
    const auto expected=observe_menu(*baseline);
    require(observe_menu(*a)==expected,"Peer one combat state matches confirmed-input execution");
    require(observe_menu(*b)==expected,"Peer two combat state matches confirmed-input execution");
    require(s0.stats().rollbacks && s1.stats().rollbacks,"Both combat peers actually roll back");
    std::cout<<inputs.size()<<" combat frames, 15-hit Gregor/Fenrir, damage, two-sided input, presentation and entity replay converged; rollbacks "<<s0.stats().rollbacks<<'/'<<s1.stats().rollbacks<<'\n';
    // Exercise the recovered packet functions through the same real combat fixture.
    prepare(*a,data);prepare(*b,data);unsigned clock=0,random=100;
    auto w0=std::make_shared<PacketPipe>(),w1=std::make_shared<PacketPipe>();
    w0->clock=w1->clock=&clock;w0->other=w1.get();w1->other=w0.get();
    skullgirls::NetplaySession* live[2]{};
    auto protocol0=std::make_shared<skullgirls::OriginalNetplayProtocol>(w0,skullgirls::OriginalNetplayProtocol::Config{100,0,0},
        [&](){return clock;},[&](){return ++random;},[&](auto e,int n){if(live[0])live[0]->notify(e,n);});
    auto protocol1=std::make_shared<skullgirls::OriginalNetplayProtocol>(w1,skullgirls::OriginalNetplayProtocol::Config{200,0,0},
        [&](){return clock;},[&](){return ++random;},[&](auto e,int n){if(live[1])live[1]->notify(e,n);});
    skullgirls::NetplaySession original0(0,a->netplay_callbacks(decode,checksum),protocol0),original1(1,b->netplay_callbacks(decode,checksum),protocol1);
    live[0]=&original0;live[1]=&original1;protocol0->start();protocol1->start();
    for(unsigned t=0;t<5000;++t){
        clock=t*16;original0.idle();original1.idle();
        if(original0.stats().frame<int(inputs.size()))original0.step(fixture(inputs[original0.stats().frame][0]));
        if(original1.stats().frame<int(inputs.size()))original1.step(fixture(inputs[original1.stats().frame][1]));
        if(original0.stats().frame==int(inputs.size()) && original1.stats().frame==int(inputs.size()) &&
            original0.stats().confirmed>=int(inputs.size()-1) && original1.stats().confirmed>=int(inputs.size()-1))break;
    }
    require(original0.stats().confirmed>=int(inputs.size()-1) && original1.stats().confirmed>=int(inputs.size()-1),"Original packet peers confirm all combat frames after packet loss");
    require(observe_menu(*a)==expected && observe_menu(*b)==expected,"Original compressed packets converge to confirmed combat state");
    require(original0.stats().rollbacks && original1.stats().rollbacks,"Both original packet combat peers roll back");
    std::cout<<"Recovered original handshake/compression/ack/retransmission: "<<inputs.size()<<" combat frames converged through packet loss, reorder and duplicates\n";
}

void online_preview(const Menu& menu,const std::string& name){
#ifdef _WIN32
    const auto directory=std::filesystem::current_path()/"online-preview";std::filesystem::create_directories(directory);
    CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
    Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color(255,0,0,0));menu.paint(dc);}
    require(image.Save((directory/(name+".png")).c_str(),&png)==Gdiplus::Ok,"Render online interface");
#else
    (void)menu;(void)name;
#endif
}
void online_peer(const std::filesystem::path& data,unsigned port,unsigned role,bool rematch){
    auto menu=std::make_unique<Menu>();menu->load(data);menu->title_visible=false;
    const auto* test_room=std::getenv("ROUGH_CUT_TEST_ROOM");
    const std::string room=test_room?test_room:"ONLINE-TEST-ROOM-01";
    menu->online_fields[1]=std::to_string(port);
    if(const auto* host=std::getenv("ROUGH_CUT_TEST_TLS"))menu->online_fields[0]=host;
    if(test_room){
        // Let the Internet driver start all three archive scans together, then
        // release each peer when the room is ready for that role.
        menu->online_security=skullgirls::NetSecurity::tls;
        menu->online_compatibility=skullgirls::online_asset_fingerprint(data);
        std::cout<<"ONLINE_PREPARED "<<menu->online_compatibility<<std::endl;
        require(std::cin.get()=='\n',"Internet test cancelled");
    }else menu->online_compatibility="online-fixture-3";
    menu->online_fields[2]=room;menu->online_fields[3]="PEER-"+std::to_string(role);
    menu->online_spectator_budget=1;
    menu->online_local_selection.team.fighters[0]=role==2?17:9;
    if(rematch && role==1){menu->online_local_selection.team.count=2;menu->online_local_selection.team.fighters[1]=17;}
    menu->open_online();if(role==1)online_preview(*menu,"connection");
    if(role==1 && !rematch){
        menu->connect_online(2);
        require(menu->online_connection.wait_for(std::chrono::seconds(8))==std::future_status::ready,"Missing lobby should respond promptly");
        menu->online_tick();
        require(menu->online_open && !menu->online_lobby && menu->online_error.find("Lobby not found")!=std::string::npos,
            "Report missing room and keep the connection menu available for retry");
    }
    if(role==3){
        menu->online_fields[2].clear();
        menu->connect_online(5);
    }else menu->connect_online(role);
    bool ready=false,changed_rules=false,second_ready=false,finished=false,devices_checked=false;
    std::uint32_t first_epoch=0;
    const unsigned checksum_frame=rematch?120:300;
    bool joined=false,started=false;
    auto next_tick=std::chrono::steady_clock::now();
    const auto deadline=next_tick+std::chrono::seconds(75);
    for(;;){
        if(std::chrono::steady_clock::now()>deadline)throw std::runtime_error("Online combat peer timed out: "+menu->online_error);
        menu->online_tick();
        if(menu->online_screen==Menu::OnlineScreen::browser && !menu->online_lobby->rooms().empty()){
            const auto& rooms=menu->online_lobby->rooms();
            const auto found=std::find_if(rooms.begin(),rooms.end(),[&](const auto& r){return r.key==room;});
            require(found!=rooms.end(),"Test room missing from compatible room listing");
            menu->online_cursor=unsigned(found-rooms.begin());
            online_preview(*menu,"browser");
            menu->online_input('S',false);
            require(menu->online_connection.valid() && menu->online_fields[2]==room,"Spectate directly from compatible room listing");
        }
        if(!menu->online_error.empty() && !menu->online_lobby && !menu->online_connection.valid())throw std::runtime_error(menu->online_error);
        if(menu->online_lobby && !menu->online_lobby->notice().empty())throw std::runtime_error(menu->online_lobby->notice());
        if(test_room && !joined && menu->online_lobby && menu->online_lobby->state().role==role){
            joined=true;std::cout<<"ONLINE_JOINED"<<std::endl;
        }
        if(test_room && !started && role==1 && menu->online_session && menu->online_session->stats().frame>=60){
            started=true;std::cout<<"ONLINE_RUNNING"<<std::endl;
        }
        if(menu->online_rules && !first_epoch)first_epoch=menu->online_rules->epoch;
        if(menu->online_lobby && menu->online_lobby->final_result() && !menu->online_rules && !finished){
            finished=true;
            if(role==3 && rematch)menu->online_lobby->chat("REPLAY COMPLETE");
        }
        if(menu->online_lobby && role!=3 && menu->online_lobby->selections()[0] && menu->online_lobby->selections()[1]){
            if(rematch && role==1 && !changed_rules){
                menu->online_local_selection.time=1;menu->online_local_selection.rounds=menu->online_local_selection.team_rounds=1;
                menu->online_lobby->select(menu->online_local_selection);changed_rules=true;
            }else if(!ready && (!rematch || menu->online_lobby->selections()[0]->time==1)){
                if(role==1)online_preview(*menu,rematch?"lobby-rematch":"lobby");
                menu->online_lobby->ready(true);ready=true;
            }else if(rematch && finished && !second_ready && menu->online_lobby->state().phase==3 &&
                     !menu->online_lobby->chat_log().empty() && menu->online_lobby->chat_log().back()=="PEER-3: REPLAY COMPLETE"){
                menu->online_lobby->ready(true);second_ready=true;
            }
        }
        if(menu->practice_load.valid() && menu->practice_load.wait_for(std::chrono::seconds(0))==std::future_status::ready){
            // Same loaded assets and simulation initialization as the window callback;
            // headless peers do not create a renderer or native window.
            menu->practice_load.get();menu->training=Menu::TrainingView::practice;menu->finish_online_loading();
        }
        if(menu->online_session){
            if(!devices_checked){
                std::array<skullgirls::ControllerSample,2> pads{};pads[0].connected=true;
                const auto held=menu->practice_keys_held;
                menu->controller_frame(pads,true,[](WPARAM){});pads[0].buttons=1u<<2;
                menu->controller_frame(pads,true,[](WPARAM){});
                require(menu->online_controller==16 && menu->practice_keys_held==held,"Assigned online player receives normalized first-controller input without modifying simulation");
                pads[0].buttons=0;menu->controller_frame(pads,true,[](WPARAM){});menu->online_edges=0;
                menu->online_input('A',false);menu->online_key_up('A');
                require(menu->online_held==0 && menu->online_edges==16 && menu->practice_keys_held==held,"Online keyboard preserves a short attack tap outside rollback state");
                menu->online_edges=0;menu->online_input(0x71,false);menu->online_input(VK_ESCAPE,false);
                require(!menu->online_command_list && menu->online_lobby,"Closing command lists retains the online room");devices_checked=true;
            }
            const auto frame=menu->online_session->stats().frame;
            const auto side=menu->online_lobby->state().side;
            menu->online_held=frame<180?(side?1u:2u):0;
            if(side==0 && (frame==200 || frame==220))menu->online_commands|=1;
            if((!rematch || (finished && menu->online_epoch!=first_epoch)) && menu->online_session->confirmed_checksum(int(checksum_frame))){
                const auto checksum=menu->online_session->confirmed_checksum(int(checksum_frame));
                if(role==1)online_preview(*menu,rematch?"match-rematch":"match");
                std::cout<<"ONLINE_PASS "<<role<<' '<<*checksum;
                if(test_room)std::cout<<" peer_ms="<<menu->online_protocol->stats().round_trip_ms
                                      <<" rollbacks="<<menu->online_session->stats().rollbacks;
                std::cout<<std::endl;std::cin.get();return;
            }
        }else if(role==3 && menu->online_spectator_frame==checksum_frame && (!rematch || (finished && menu->online_epoch!=first_epoch))){
            online_preview(*menu,rematch?"spectator-rematch":"spectator");
            std::cout<<"ONLINE_PASS "<<role<<' '<<Menu::online_state_checksum(menu->capture_netplay_state())<<std::endl;std::cin.get();return;
        }
        if(test_room){
            next_tick=std::max(next_tick+std::chrono::duration_cast<std::chrono::steady_clock::duration>(
                std::chrono::duration<double>(1.0/60)),std::chrono::steady_clock::now());
            std::this_thread::sleep_until(next_tick);
        }else std::this_thread::sleep_for(std::chrono::milliseconds(2));
    }
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc!=2 && argc!=5 && argc!=6)return 2;Gdiplus::GdiplusStartupInput startup;ULONG_PTR graphics=0;
if(Gdiplus::GdiplusStartup(&graphics,&startup,nullptr)!=Gdiplus::Ok)return 2;
int result=0;try{if(argc>=5)online_peer(argv[1],unsigned(std::stoul(argv[3])),unsigned(std::stoul(argv[4])),argc==6);else run(argv[1]);}catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
Gdiplus::GdiplusShutdown(graphics);return result;}
