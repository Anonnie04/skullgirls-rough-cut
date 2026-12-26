// Independent legal-input observer compiled against a pinned source snapshot.
#define SKULLGIRLS_NO_MAIN
#include "../src/main_menu.cpp"
#include <iostream>
#include <sstream>
#include <iomanip>

namespace {
#include "combat_fixture.inc"

std::string observe(Menu& m,unsigned side,unsigned tick) {
    const auto& team=m.practice_teams[side];
    const auto& point=m.practice_players[side];
    std::ostringstream out;out<<std::setprecision(std::numeric_limits<float>::max_digits10);
    out<<tick<<' '<<team.active_slot<<' '<<bool(team.tag)<<' '<<bool(team.departing)<<' '
       <<team.assist_cooldown<<' '<<point.tag_entry_ticks<<' '<<point.exact_meter()<<' '
       <<(point.marie?int(point.marie->move):-1)<<' '<<point.practice_x<<' '<<point.jump_height<<' '
       <<m.hud_stats[1-side].exact_life();
    if(tick>=190 && tick<=200) {
        const auto& target=m.practice_players[1-side];
        const auto facing=!target.mirror(m.practice_facing_right(1-side));
        const auto scale=m.fighter_scale(target);
        std::cerr<<"TARGET "<<tick<<' '<<target.sprite()<<' '<<target.practice_x<<' '<<target.jump_height<<' '<<facing<<' '<<scale[0]<<' '<<scale[1]<<'\n';
        const auto& art=m.practice_metadata(target);
        if(target.sprite() && target.sprite()<=art.size())
            for(const auto& box:art[target.sprite()-1].box_groups[1]) {
                std::cerr<<"HURT "<<tick;for(auto n:box)std::cerr<<' '<<n;std::cerr<<'\n';
            }
        for(const auto& e:m.practice_effects)
            if(e.alive&&e.side==side&&e.palette_slot==0&&e.root==&m.marie_assets&&e.table==&m.marie_assets.children[33]) {
                std::cerr<<"CHILD "<<tick<<' '<<e.move<<' '<<e.pose<<' '<<e.x<<' '<<e.y<<' '<<e.facing_right<<' '<<e.value(1)<<' '<<e.hit_resolved<<' '<<e.value(0x34)<<' '<<bool(e.hit)<<'\n';
                if(e.pose&&e.pose<=m.marie_assets.sprites.size())
                    for(const auto& box:m.marie_assets.sprites[e.pose-1].box_groups[0]) {
                        std::cerr<<"ATTACK "<<tick;for(auto n:box)std::cerr<<' '<<n;std::cerr<<'\n';
                    }
                if(e.hit)std::cerr<<"DESCRIPTOR "<<tick<<' '<<e.hit->damage<<' '<<e.hit->stop<<' '<<e.hit->height<<' '<<e.hit->reaction<<'\n';
            }
    }
    unsigned count=0;for(const auto& e:m.practice_effects)
        if(e.alive&&e.side==side&&e.palette_slot==0&&e.root==&m.marie_assets&&
           e.table==&m.marie_assets.children[33])++count;
    out<<' '<<count;
    for(const auto& e:m.practice_effects)
        if(e.alive&&e.side==side&&e.palette_slot==0&&e.root==&m.marie_assets&&
           e.table==&m.marie_assets.children[33])
            out<<' '<<e.entity_id<<' '<<e.move<<' '<<int(e.record)-1<<' '<<e.ticks<<' '
               <<e.pose<<' '<<e.x<<' '<<e.y<<' '<<e.value(0x9e)<<' '<<e.value(0x9f);
    out<<' '<<Menu::online_state_checksum(m.capture_netplay_state());
    return out.str();
}

int run(Menu& m) {
    load_combat_data(m,"filia");load_combat_data(m,"marie");
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;m.training_options.clear();
    std::string id,opponent;unsigned player,right,length,restore_tick;
    while(std::cin>>id>>player>>right>>opponent>>length>>restore_tick) {
        if(player<1||player>2||right>1||length>3000||restore_tick>=length)
            throw std::runtime_error("Invalid Marie team request");
        std::vector<unsigned> keys(length);for(auto& key:keys)
            if(!(std::cin>>key)||key>1023)throw std::runtime_error("Invalid Marie input mask");
        const unsigned side=player-1;
        m.fighters[side]={character("marie"),character("filia")};
        m.fighters[1-side]={character(opponent)};
        m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};
        m.practice_starts[side]=right?1200.f:2550.f;
        m.practice_starts[1-side]=m.practice_starts[side]+(right?1300.f:-1300.f);
        m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};
        m.training_rng_state=1;m.training_random.seed(1);
        m.reset_practice();m.practice_presentation={};
        for(auto& point:m.practice_players)point.set_meter(500);
        const auto step=[&](unsigned key){m.practice_keys_held={};m.practice_keys_held[side]=key;m.practice_tick();};
        std::vector<std::string> forward;
        std::unique_ptr<Menu::NetplayState> saved;
        for(unsigned tick=0;tick<length;++tick) {
            if(tick==restore_tick)saved=std::make_unique<Menu::NetplayState>(m.capture_netplay_state());
            step(keys[tick]);forward.push_back(observe(m,side,tick));
        }
        m.load_netplay_state(*saved);
        for(unsigned tick=0;tick<6;++tick)step(tick&1?16u:4u);
        m.load_netplay_state(*saved);
        unsigned differences=0;
        for(unsigned tick=restore_tick;tick<length;++tick) {
            step(keys[tick]);differences+=observe(m,side,tick)!=forward[tick];
        }
        std::cout<<"MARIE_BEGIN "<<id<<' '<<length<<' '<<restore_tick<<' '<<differences<<'\n';
        for(const auto& row:forward)std::cout<<row<<'\n';
        std::cout<<"MARIE_END "<<id<<'\n';
        if(differences)return 1;
    }
    return 0;
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc!=2)return 2;try{auto m=std::make_unique<Menu>();m->game_data=argv[1];return run(*m);}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}}
