// Standalone legal-input resource observer. Build from a pinned source/lib snapshot.
#define SKULLGIRLS_NO_MAIN
#include "../src/main_menu.cpp"
#include <iostream>
#include <sstream>

namespace {
#include "combat_fixture.inc"

struct Row {
    unsigned active{}, complete{};
    int move{-1};
    float free{-1};
    unsigned heads{}, branches{};
    bool rotation{};
    std::uint64_t checksum{};
};

int run(Menu& menu,std::istream& input) {
    load_combat_data(menu,"filia");load_combat_data(menu,"robofortune");
    menu.practice_width=3750;menu.practice_height=2000;menu.practice_floor=64;
    menu.local_versus=true;menu.training_options.clear();
    std::string id,opponent;
    unsigned player,right,count,restore_tick,length;
    while(input>>id>>player>>right>>opponent>>count>>restore_tick>>length) {
        if(player<1||player>2||right>1||count>3||restore_tick>=length||length>5000)
            throw std::runtime_error("Invalid head round-trip request");
        std::vector<unsigned> keys(length);
        for(auto& key:keys)if(!(input>>key))throw std::runtime_error("Short head round-trip request");
        const unsigned side=player-1;
        const bool beam_probe=id.rfind("beam162.",0)==0;
        menu.practice_width=beam_probe?1700.f:3750.f;
        menu.fighters[side]={character("robofortune"),character("filia")};
        menu.fighters[1-side]={character(opponent)};
        menu.locked_colors[side]={0,0};menu.locked_colors[1-side]={0};
        menu.practice_starts[side]=beam_probe?(right?700.f:1000.f):(right?1200.f:2550.f);
        menu.practice_starts[1-side]=menu.practice_starts[side]+(right?1.f:-1.f)*(beam_probe?300.f:1300.f);
        menu.practice_keys_held=menu.practice_keys_previous=menu.practice_attack_edges={};
        menu.reset_practice();menu.practice_presentation={};
        for(auto& point:menu.practice_players)point.set_meter(500.f);
        const auto step=[&](unsigned key) {
            menu.practice_keys_held={};menu.practice_keys_held[side]=key;menu.practice_tick();
            const auto& team=menu.practice_teams[side];
            const auto& point=menu.practice_players[side];
            Row row;
            row.active=team.active_slot;
            row.complete=!team.tag&&!team.departing&&!team.assist_cooldown&&!point.tag_entry_ticks&&!point.sequel_entry;
            if(point.robofortune) {
                row.move=int(point.robofortune->move);row.free=point.robofortune->value(0x6a);
                row.rotation=point.robofortune->state.bits[23].value_or(false);
            }else if(team.effect_owners[0])row.free=team.effect_owners[0]->variables[0x6a].value_or(-1.f);
            for(const auto& effect:menu.practice_effects)
                if(effect.alive&&effect.side==side&&effect.palette_slot==0&&
                   effect.root==&menu.robofortune_assets&&effect.table==&menu.robofortune_assets.children[2]) {
                    ++row.heads;
                    if(effect.move<32)row.branches|=1u<<effect.move;
                }
            row.checksum=Menu::online_state_checksum(menu.capture_netplay_state());
            return row;
        };
        std::vector<Row> ordinary;ordinary.reserve(length);
        std::unique_ptr<Menu::NetplayState> saved;
        unsigned damage=0,hits=0,first_hit=UINT_MAX;
        for(unsigned tick=0;tick<length;++tick) {
            if(tick==restore_tick)saved=std::make_unique<Menu::NetplayState>(menu.capture_netplay_state());
            ordinary.push_back(step(keys[tick]));
            if(!beam_probe&&tick==restore_tick+400) {
                const auto [free,rotation]=menu.practice_robo_head_state(side,0);
                const auto cpu=menu.original_ai_frame(3);
                const auto& reserve=cpu.characters[side*3+1];
                if(!reserve||reserve->state.variables[0x6a]!=free||
                   reserve->state.bits[23].value_or(false)!=rotation)
                    throw std::runtime_error("Original AI reserve predicates must receive the retained head counter and rotation");
                // Child names may be empty. The authored head table uniquely
                // initializes 7C to 3; its live value identifies the earned slot.
                const auto& tables=menu.robofortune_assets.children;
                if(tables.size()<=2||tables[2].initial_variables[0x7c]!=3.f||
                   std::count_if(tables.begin(),tables.end(),[](const auto& table) {
                       return table.initial_variables[0x7c]==3.f;
                   })!=1)
                    throw std::runtime_error("Headrone table identity must remain unique in the original assets");
                std::vector<float> ordinals;
                for(const auto& child:reserve->children)
                    if(child.defaults[0x7c]==3.f)
                        ordinals.push_back(child.state.variables[0x7c].value_or(child.defaults[0x7c]));
                std::sort(ordinals.begin(),ordinals.end());
                std::vector<float> expected;
                for(unsigned ordinal=4-count;ordinal<=3;++ordinal)expected.push_back(float(ordinal));
                if(ordinals!=expected) {
                    std::cerr<<"HEAD_QUERY "<<id<<" tick="<<tick<<" active="<<menu.practice_teams[side].active_slot
                        <<" live="<<ordinary.back().heads<<" actual=";
                    for(float v:ordinals)std::cerr<<v<<',';
                    std::cerr<<" expected=";for(float v:expected)std::cerr<<v<<',';std::cerr<<'\n';
                    throw std::runtime_error("Original AI reserve predicates must retain all living Headrone children");
                }
            }
            if(id=="robofortune.vs-robofortune.p1.heads-3.l"&&tick>=400&&tick<=940&&
                (tick%20==0||(tick>=858&&tick<=862))) {
                const auto& team=menu.practice_teams[side];
                std::cerr<<"RBENCH "<<tick<<' '<<team.active_slot;
                if(team.effect_owners[0])std::cerr<<" OWNER "<<team.effect_owners[0]->variables[0xa0].value_or(-9999)<<' '
                    <<team.effect_owners[0]->variables[0xa1].value_or(-9999)<<' '<<team.effect_owners[0]->variables[0x40].value_or(-1)<<' '
                    <<team.effect_owners[0]->bits[23].value_or(false);
                for(const auto& e:menu.practice_effects)if(e.side==side&&e.palette_slot==0&&e.table==&menu.robofortune_assets.children[2])
                    std::cerr<<" CHILD "<<e.move<<' '<<e.value(0x7c)<<' '<<e.x<<' '<<e.y<<' '<<e.state.bits[23].value_or(false);
                std::cerr<<'\n';
            }
            if(!beam_probe&&id=="robofortune.vs-robofortune.p1.heads-1.l"&&tick>=restore_tick+898&&tick<=restore_tick+912) {
                const auto& actor=*menu.practice_players[side].robofortune;
                std::cerr<<"RHEAD_STATE "<<tick<<' '<<actor.move<<' '<<actor.record<<' '<<actor.value(0x68)<<' '
                    <<actor.value(0x69)<<' '<<actor.value(0x6a)<<' '<<actor.value(0xa8)<<' '<<actor.value(0xa9);
                for(const auto& e:menu.practice_effects)if(e.side==side&&e.palette_slot==0&&e.table==&menu.robofortune_assets.children[2])
                    std::cerr<<" CHILD "<<e.move<<' '<<e.value(0x7c);
                std::cerr<<'\n';
            }
            if(beam_probe) {
                damage=std::max(damage,menu.hud_stats[side].damage);
                hits=std::max(hits,menu.hud_stats[side].hits);
                if(damage&&first_hit==UINT_MAX)first_hit=tick;
            }
        }
        // Restore before the actual outgoing tag input after divergent predictions.
        menu.load_netplay_state(*saved);
        for(unsigned tick=0;tick<6;++tick)step(tick&1?16u:4u);
        menu.load_netplay_state(*saved);
        unsigned differences=0;
        for(unsigned tick=restore_tick;tick<length;++tick)
            differences+=step(keys[tick]).checksum!=ordinary[tick].checksum;
        if(!beam_probe) {
            const auto& loaded=ordinary.at(restore_tick-1);
            const auto& returned=ordinary.at(restore_tick+899);
            const auto& final=ordinary.back();
            const auto retained=[&](const Row& row) {
                return row.active==0&&row.complete&&row.move==21&&row.free==4.f-count&&row.heads==count&&
                    row.rotation==bool(count&1u);
            };
            if(!retained(loaded)||!retained(returned))
                throw std::runtime_error("Earned head slots and rotation must survive the complete tag round trip");
            const unsigned remaining=count?count-1:0;
            if(final.active||!final.complete||final.move!=21||final.free!=4.f-remaining||final.heads!=remaining)
                throw std::runtime_error("Post-return Ram must spend one earned head and recover completely");
        }
        std::cout<<"RHEAD_BEGIN "<<id<<' '<<length<<' '<<restore_tick<<' '<<differences<<'\n';
        for(unsigned tick=0;tick<length;++tick) {
            const auto& row=ordinary[tick];
            std::cout<<"RHEAD "<<tick<<' '<<row.active<<' '<<row.complete<<' '<<row.move<<' '
                     <<row.free<<' '<<row.heads<<' '<<row.branches<<' '<<row.checksum<<'\n';
        }
        std::cout<<"RHEAD_END "<<id<<'\n';
        if(beam_probe)std::cout<<"RBEAM "<<id<<' '<<damage<<' '<<hits<<' '<<first_hit<<' '
            <<menu.hud_stats[1-side].exact_life()<<'\n';
        if(differences)return 1;
    }
    return 0;
}

std::string self_requests() {
    std::ostringstream requests;
    for(unsigned player:{1u,2u})for(bool right:{false,true})for(unsigned count:{1u,3u}) {
        std::vector<unsigned> keys(4,0);
        for(unsigned head=0;head<count;++head){keys.push_back(4|512);keys.insert(keys.end(),139,0);}
        const auto restore=keys.size();
        keys.push_back(32|256);keys.insert(keys.end(),499,0);
        keys.push_back(32|256);keys.insert(keys.end(),399,0);
        keys.insert(keys.end(),{4,5,1|128});keys.insert(keys.end(),899,0);
        requests<<"self-"<<player<<'-'<<right<<'-'<<count<<' '<<player<<' '<<right<<" filia "<<count<<' '
            <<restore<<' '<<keys.size();
        for(auto key:keys){if(!right)key=(key&~3u)|((key&1u)<<1)|((key&2u)>>1);requests<<' '<<key;}
        requests<<'\n';
    }
    return requests.str();
}
}

#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    const bool self=argc==3&&std::filesystem::path(argv[2])=="--roundtrip";
    if(argc!=2&&!self)return 2;
    try {auto menu=std::make_unique<Menu>();menu->game_data=argv[1];
        if(self){std::istringstream requests(self_requests());return run(*menu,requests);}
        return run(*menu,std::cin);}
    catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}
}
