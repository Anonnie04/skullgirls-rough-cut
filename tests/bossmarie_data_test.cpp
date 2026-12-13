#include "bossmarie.hpp"
#include "sprite_asset.hpp"
#include <iostream>

int main(int argc,char** argv) try {
    if(argc!=2)return 2;
    skullgirls::CharacterAssets assets(argv[1],"bossmarie");const auto table=assets.read_animations(true);
    skullgirls::BossMariePlayback boss;boss.initialize(table);
    skullgirls::FoitEffectPlayback helper;helper.root=&table;helper.initialize(table.children.at(1));helper.authored_timeline=true;helper.initialize_before_links=true;
    for(const unsigned hp:{25000u,14000u,4000u}) {
        boss.state.variables[0x40]=float(hp);
        for(unsigned n=0;n<700;++n) {
            boss.sample(8,0,0,true,1);boss.state.variables[0xa0]=1200;boss.state.variables[0xa1]=0;
            boss.animate(table);helper.advance_authored(boss.state,false);
            for(const auto& expression:helper.parent_writes)skullgirls::apply_foit_assignment(expression,boss.state);
            helper.parent_writes.clear();
        }
        std::cout<<"HP "<<hp<<" move "<<boss.move<<" flags ";
        for(unsigned i=21;i<=25;++i)std::cout<<boss.state.bits[i].value_or(false);
        std::cout<<" thresholds "<<helper.value(0xa8)<<','<<helper.value(0xa9)<<','<<helper.value(0xaa)<<'\n';
        if(hp==14000&&!boss.state.bits[23].value_or(false))throw std::runtime_error("Native phase 2 did not settle");
        if(hp==4000&&!boss.state.bits[25].value_or(false))throw std::runtime_error("Native phase 3 did not settle");
    }
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
