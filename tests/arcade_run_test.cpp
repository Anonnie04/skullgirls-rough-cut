#include "arcade_run.hpp"
#include <cmath>
#include <iostream>
#include <set>

int main(int argc,char** argv) try {
    if(argc!=2)return 2;
    const auto check=[](bool ok,const char* what){if(!ok)throw std::runtime_error(what);};
    skullgirls::SpriteArchive core(std::filesystem::path(argv[1])/"core.gfs");
    const auto read=[&](const auto& path){return core.read(path);};
    // The Win32 loader reads compressed layers in slices. A slice must never
    // spill into the next archive entry, even if the archive has more bytes.
    const auto& entry=core.entries().at(0);
    const auto full=read(entry.name);
    const auto middle=full.size()/2;
    check(core.read_range(entry.name,middle,full.size()-middle)==
          skullgirls::SpriteBytes(full.begin()+middle,full.end()),"Archive slice differs from full read");
    check(core.read_range(entry.name,full.size(),0).empty(),"Empty slice at end");
    bool rejected=false;
    try { core.read_range(entry.name,full.size(),1); }
    catch(const std::runtime_error&) { rejected=true; }
    check(rejected,"Archive slice exceeded entry");
    skullgirls::ArcadeRun run;run.load(read,skullgirls::ArcadeRun::Mode::arcade,1);
    check(run.route.size()==9,"Arcade must have eight fights and Boss Marie");
    check(run.route.back().fighter=="BossMarie"&&run.route.back().world=="Falling_Wreckage","Wrong Arcade boss");
    for(unsigned i=0;i<8;++i)check(run.route[i].random_team,"Arcade regular team rule");
    for(unsigned i=0;i<9;++i)run.won({{0,0,0}},{{15500,15500,15500}},0,125);
    check(run.complete&&run.wins==9,"Arcade did not complete at the boss");
    run.load(read,skullgirls::ArcadeRun::Mode::endless,1);
    check(run.route.size()==18,"Survival route length");
    check(run.route[9].health==1.5f&&run.route[9].meter==5,"Tenth encounter modifiers");
    check(run.route.back().fighter=="BossMarie","Survival Boss Marie handoff");
    for(unsigned i=0;i<36;++i)run.won({{0,7750,15500}},{{15500,15500,15500}},0,125);
    check(!run.complete&&run.encounter==0&&run.loops==2&&run.wins==36,"Survival must repeat indefinitely");
    check(std::abs(run.health[0]-(0.05f+0.1f/15500))<0.00001f,"KO teammate must revive by native rule");
    check(std::abs(run.health[1]-0.55f)<0.00001f&&run.health[2]==1,"Survival health floor/cap");
    check(std::abs(skullgirls::ArcadeRun::restored_health(7750,15500,50*250,250,10)-0.9f)<0.00001f,"Native remaining time formula");
    check(skullgirls::ArcadeRun::restored_health(7750,15500,50*125,125,10)==skullgirls::ArcadeRun::restored_health(7750,15500,50*250,250,10),"Host/native timer normalization");
    skullgirls::ArcadeRandom rng;check(rng.next()==16838&&rng.next()==5758&&rng.next()==10113,"Native LCG sequence");
    std::cout<<"Arcade/Survival native routes, modifiers, looping, health recovery and RNG passed\n";
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
