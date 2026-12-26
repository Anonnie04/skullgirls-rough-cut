// Reuse the existing point observer without changing its protocol or engine.
#define main beowulf_hype_legacy_trace_main
#include "filia_trace.cpp"
#undef main

int main(int argc,char** argv) try {
    if(argc!=2&&argc!=3)throw std::runtime_error("Expected data directory and optional --restore");
    const bool restore=argc==3&&std::string(argv[2])=="--restore";
    if(argc==3&&!restore)throw std::runtime_error("Unknown Hype observer option");
    auto storage=std::make_unique<Menu>();auto& m=*storage;m.game_data=argv[1];
    load_combat_data(m,"filia");load_combat_data(m,"beowulf");
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;m.training_options.clear();m.locked_colors[0]=m.locked_colors[1]={0};
    std::cout<<std::setprecision(std::numeric_limits<float>::max_digits10)<<"id\ttick";
    for(const auto prefix:{"","p2_"})for(const auto field:{"move","record","ticks_left","pose","x","y",
        "vx","vy","facing","stop","life","meter","hits","blocked","hype","chair"})
        std::cout<<'\t'<<prefix<<field;
    std::cout<<"\tchecksum\n";
    for(std::string id;std::cin>>id;) {
        std::string first,second;unsigned right,gap,count,meter1,meter2;
        if(!(std::cin>>first>>right>>gap>>second>>count>>meter1>>meter2)||right>1||gap!=1300||
            !count||count>1000||meter1||meter2||
            (first!="beowulf"&&second!="beowulf")||
            (first!="beowulf"&&first!="filia")||(second!="beowulf"&&second!="filia"))
            throw std::runtime_error("Invalid legal Hype input "+id);
        const float x=right?1200.f:2550.f;
        m.fighters[0]={character(first)};m.fighters[1]={character(second)};
        m.practice_starts={x,x+(right?1300.f:-1300.f)};
        m.practice_keys_held={};m.practice_stage_tick=0;m.next_effect_id=1;
        m.training_rng_state=1;m.training_random.seed(1);m.versus_match={};
        m.reset_practice();m.practice_players[0].set_meter(0);m.practice_players[1].set_meter(0);
        std::array<Observation,2> observations{};
        for(unsigned tick=0;tick<count;++tick) {
            if(restore&&(tick==3||tick==19||tick==20||tick==21||tick==124||tick==125||
                tick==count/3||tick==count-81||tick==count-80)) {
                const auto saved=m.capture_netplay_state();
                for(unsigned i=0;i<6;++i){m.practice_keys_held={i?2u:18u,i?5u:129u};m.practice_tick();}
                m.load_netplay_state(saved);
            }
            std::array<float,2> before{};std::array<bool,2> frozen{};
            for(unsigned side=0;side<2;++side){
                unsigned keys;if(!(std::cin>>keys)||keys>65535)throw std::runtime_error("Missing Hype mask");
                m.practice_keys_held[side]=keys;const auto& point=m.practice_players[side];
                before[side]=point.practice_x;frozen[side]=point.hit_stop||m.practice_super_frozen();
            }
            m.practice_tick();std::cout<<id<<'\t'<<tick;
            for(unsigned side=0;side<2;++side){
                const auto& point=m.practice_players[side];auto& obs=observations[side];
                obs.sample(point,m.filia_move_table,before[side],frozen[side]);
                const auto& stats=m.hud_stats[side];
                std::cout<<'\t'<<obs.cursor.move<<'\t'<<obs.cursor.record<<'\t'<<obs.cursor.left
                    <<'\t'<<point.sprite()<<'\t'<<point.practice_x<<'\t'<<point.jump_height
                    <<'\t'<<obs.vx<<'\t'<<point.jump_velocity<<'\t'<<!point.mirror(m.practice_facing_right(side))
                    <<'\t'<<point.hit_stop<<'\t'<<stats.life<<'\t'<<point.exact_meter()
                    <<'\t'<<stats.total_hits<<'\t'<<stats.total_blocks
                    <<'\t'<<(point.beowulf?point.beowulf->value(0x64):0.f)
                    <<'\t'<<(point.beowulf?point.beowulf->value(0x8b):0.f);
            }
            std::cout<<'\t'<<Menu::online_state_checksum(m.capture_netplay_state())<<'\n';
        }
    }
    return 0;
}catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 1;}
