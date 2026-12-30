#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <deque>
#include <iostream>

void check(bool value,const std::string& message){if(!value)throw std::runtime_error(message);}
#ifdef _MSC_VER
__declspec(noinline)
#else
__attribute__((noinline))
#endif
std::uint32_t replay_hash(const Menu& m){
    auto s=m.capture_netplay_state();s.held=s.edges=s.commands={};s.simulation_frame=s.end_frame=0;s.paused=false;
    return Menu::online_state_checksum(s);
}
void prepare(Menu& m,const std::filesystem::path& data,const std::filesystem::path& preferences){
    m.load(data,preferences);m.load_movement_frames();m.load_robofortune();m.load_practice_effects();
    const auto id=[](std::string_view n){return int(std::find(roster.begin(),roster.end(),n)-roster.begin());};
    m.fighters[0]={id("filia")};m.fighters[1]={id("robofortune")};m.locked_colors[0]=m.locked_colors[1]={0};
    m.stage_selection.resolved=0;m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={700,760};
    m.online_rules.emplace();m.online_rules->time=1;m.online_rules->rounds=3;m.online_rules->stage=m.stages[0].id;
    m.online_competitive=true;m.enable_replay_recording();m.training=Menu::TrainingView::practice;
    m.begin_netplay_match(1234);m.start_practice_intro();
    check(m.replay_timeline.active()!=nullptr,"Online intro starts recording");
}
struct Pipe:skullgirls::NetplayTransport {
    struct Delivery{unsigned due;skullgirls::NetFrame frame;};
    unsigned clock=0;Pipe* other=nullptr;std::deque<Delivery> pending;
    void send_input(const skullgirls::NetFrame& frame)override{other->pending.push_back({clock+unsigned(frame.frame%7+2),frame});}
    bool receive_input(skullgirls::NetFrame& frame)override{
        for(auto i=pending.begin();i!=pending.end();++i)if(i->due<=clock){frame=i->frame;pending.erase(i);return true;}return false;
    }
};
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc!=2)return 2;
    Gdiplus::GdiplusStartupInput init;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&init,nullptr);int result=0;
    try{
        const auto root=std::filesystem::absolute("replay-online-test")/std::to_string(Menu::Clock::now().time_since_epoch().count());
        std::filesystem::create_directories(root);
        auto base=std::make_unique<Menu>();prepare(*base,argv[1],root/"baseline.ini");
        std::vector<std::array<skullgirls::NetInput,2>> inputs;std::map<std::int64_t,std::vector<std::uint32_t>> hashes;
        for(unsigned frame=0;frame<10000&&base->replay_last_saved<2;++frame){
            const auto prior=base->replay_timeline.cursor();
            std::array<skullgirls::NetInput,2> pair{
                skullgirls::online_input(0,frame%31==0?16:0,frame==160||frame==185?1:0),
                skullgirls::online_input(frame%40<20?1:0,0,0)};
            inputs.push_back(pair);base->advance_online_frame(pair,false);
            const auto now=base->replay_timeline.cursor();
            if(now.round==prior.round&&now.frames>prior.frames)hashes[now.round].push_back(replay_hash(*base));
            base->replay_confirm_online(base->online_simulation_frame);
        }
        check(base->replay_last_saved==2&&hashes.size()==2,"Two confirmed baseline rounds settle and save");
        auto a=std::make_unique<Menu>(),b=std::make_unique<Menu>();
        std::filesystem::create_directories(root/"a");std::filesystem::create_directories(root/"b");
        prepare(*a,argv[1],root/"a/preferences.ini");prepare(*b,argv[1],root/"b/preferences.ini");
        std::ofstream(b->replay_directory())<<"save obstruction";
        check(std::filesystem::is_regular_file(b->replay_directory()),"Save failure fixture installed");
        auto p0=std::make_shared<Pipe>(),p1=std::make_shared<Pipe>();p0->other=p1.get();p1->other=p0.get();
        skullgirls::NetplaySession s0(0,a->online_callbacks(),p0),s1(1,b->online_callbacks(),p1);
        s0.notify(skullgirls::NetplaySession::Event::running);s1.notify(skullgirls::NetplaySession::Event::running);
        for(unsigned clock=0;clock<20000&&(s0.stats().confirmed<int(inputs.size()-1)||s1.stats().confirmed<int(inputs.size()-1));++clock){
            p0->clock=p1->clock=clock;s0.idle();s1.idle();
            if(s0.stats().frame<int(inputs.size()))s0.step(inputs[s0.stats().frame][0]);
            if(s1.stats().frame<int(inputs.size()))s1.step(inputs[s1.stats().frame][1]);
            a->replay_confirm_online(unsigned(std::max(0,s0.stats().confirmed+1)));b->replay_confirm_online(unsigned(std::max(0,s1.stats().confirmed+1)));
            check(!a->replay_online_failed&&!b->replay_online_failed,"Rollback recorder: "+a->replay_save_error+" / "+b->replay_save_error);
        }
        check(s0.stats().rollbacks&&s1.stats().rollbacks,"Both peers actually roll back");
        check(s0.stats().confirmed>=int(inputs.size()-1)&&s1.stats().confirmed>=int(inputs.size()-1),"Both peers confirm the complete timeline");
        check(a->replay_last_saved==2&&b->replay_last_saved==0&&b->replay_pending.size()==2&&!b->replay_save_error.empty(),"Failed storage retains exactly the two confirmed rounds");
        std::filesystem::remove(b->replay_directory());b->replay_retry_saves();
        check(b->replay_last_saved==2&&b->replay_pending.empty()&&b->replay_save_error.empty(),"Confirmed online recordings retry without duplicate files");
        unsigned number=0,total=0;
        for(const auto& [start,expected]:hashes){
            ++number;const auto file=skullgirls::read_replay_file(base->replay_directory(),number);
            check(skullgirls::compare_replay_version(file.metadata.version,base->replay_identity.version())==skullgirls::ReplayCompatibility::same,
                "Online baseline records the build and data identity");
            for(Menu* peer:{a.get(),b.get()}){
                const auto actual=skullgirls::read_replay_file(peer->replay_directory(),number);
                check(skullgirls::write_original_replay(actual.round)==skullgirls::write_original_replay(file.round),"Predicted peer recording equals confirmed baseline");
                check(skullgirls::write_replay_metadata(actual.metadata)==skullgirls::write_replay_metadata(file.metadata),"Rollback preserves round setup");
            }
            check(expected.size()==file.round.frames.size(),"Pause and inter-round transport ticks are excluded");
            a->replay_install(file);a->reset_practice();a->start_practice_intro();
            for(unsigned frame=0;frame<expected.size();++frame){a->practice_tick();check(replay_hash(*a)==expected[frame],"Online replay diverged at round "+std::to_string(number)+" frame "+std::to_string(frame));}
            check(a->replay_finished,"Online round plays to its recorded end");total+=unsigned(expected.size());
        }
        auto spectator=std::make_unique<Menu>();std::filesystem::create_directories(root/"spectator");
        prepare(*spectator,argv[1],root/"spectator/preferences.ini");
        for(const auto& pair:inputs){spectator->advance_online_frame(pair,true);spectator->online_spectator_frame=spectator->online_simulation_frame;spectator->replay_confirm_online(spectator->online_spectator_frame);}
        check(spectator->replay_last_saved==2,"Confirmed spectator catch-up saves both rounds");
        for(unsigned n=1;n<=2;++n){
            const auto actual=skullgirls::read_replay_file(spectator->replay_directory(),n),expected=skullgirls::read_replay_file(base->replay_directory(),n);
            check(actual.metadata.version==expected.metadata.version,"Spectator and peer replay identities match");
            check(skullgirls::write_original_replay(actual.round)==skullgirls::write_original_replay(expected.round),"Spectator catch-up recording matches the confirmed baseline");
        }
        spectator->stop_online_match();check(skullgirls::list_replays(spectator->replay_directory()).size()==2,"Leaving a completed stream does not save duplicates");
        std::filesystem::create_directories(root/"abandoned");prepare(*spectator,argv[1],root/"abandoned/preferences.ini");
        for(unsigned i=0;i<32;++i)spectator->advance_online_frame(inputs.at(i),false);
        spectator->replay_confirm_online(spectator->online_simulation_frame);spectator->stop_online_match();
        check(skullgirls::list_replays(spectator->replay_directory()).empty(),"An abandoned unfinished online round is not saved");
        std::cout<<"Two online rounds: "<<inputs.size()<<" transport frames, "<<total<<" recorded frames; peer rollbacks "<<s0.stats().rollbacks<<'/'<<s1.stats().rollbacks<<"; confirmed files and offline playback match\n";
        std::cout<<"Confirmed-save failure/retry, spectator catch-up and abandoned-round checks pass\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
