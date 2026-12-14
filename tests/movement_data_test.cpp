#include "cerebella.hpp"
#include "peacock.hpp"
#include "parasoul.hpp"
#include "msfortune.hpp"
#include "painwheel.hpp"
#include "robofortune.hpp"
#include "valentine.hpp"
#include "squigly.hpp"
#include "fukua.hpp"
#include "double.hpp"
#include "bigband.hpp"
#include "eliza.hpp"
#include "beowulf.hpp"
#include "annie.hpp"
#include "umbrella.hpp"
#include "marie.hpp"
#include "blackdahlia.hpp"
#include "sprite_asset.hpp"
#include <iostream>
#include <stdexcept>


#include <iomanip>
using namespace skullgirls;
namespace {
void check(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
std::uint32_t bits(float value){std::uint32_t result;std::memcpy(&result,&value,4);return result;}
float number(std::uint32_t value){float result;std::memcpy(&result,&value,4);return result;}
void integrate(bool floor=false) {
    std::array<std::uint32_t,11> input{};
    while (std::cin >> input[0]) {
        const unsigned count=floor?11:8;
        for (unsigned i=1; i<count; ++i)
            if (!(std::cin >> input[i])) throw std::runtime_error("Invalid physics case");
        CerebellaPlayback actor;
        actor.state.variables[0x36]=number(input[0]);
        actor.state.variables[0x37]=number(input[1]);
        actor.state.variables[0x3b]=number(input[2]);
        actor.facing_right=number(input[3])==1;
        actor.state.variables[0x9e]=number(input[4]);
        actor.state.variables[0x9f]=number(input[5]);
        float x=number(input[6]),y=number(input[7]),velocity=number(input[5]);
        actor.state.variables[0x8e]=number(input[8]);
        actor.state.variables[5]=number(input[9]);
        actor.integrate(x,y,velocity,-100000,100000,number(input[10]));
        std::cout<<bits(x)<<' '<<bits(y)<<' '<<bits(actor.value(0x9e))<<' '
                 <<bits(actor.value(0x9f));
        if (floor) std::cout<<' '<<int(actor.value(5));
        std::cout<<'\n';
    }
}
template<class Playback> void verify(const std::filesystem::path& data,const char* name,bool profile){
    auto table=CharacterAssets(data,name).read_animations_for_preview(false);
    Playback actor;const float inherited=actor.gravity;
    actor.bind_defaults(table);
    for(unsigned slot:{0x36u,0x37u,0x7cu,0x7du,0x80u,0x81u,0x82u})
        check(actor.value(slot)==table.initial_variables[slot],std::string(name)+" own initial movement slot "+std::to_string(slot));
    if(profile){
        std::cout<<name<<' '<<bits(table.initial_variables[0x36])<<' '<<bits(table.initial_variables[0x37]);
        for(unsigned slot:{0x7cu,0x7du,0x80u,0x81u,0x82u})std::cout<<' '<<table.initial_variables[slot];
        std::cout<<'\n';return;
    }
    // Each derived start must honor the loaded definition, even when its
    // constructor's fallback and the shared template have different values.
    auto changed=table;changed.initial_variables[0x36]=0.875f;changed.initial_variables[0x37]=0.625f;
    Playback rebound;rebound.bind_defaults(changed);
    rebound.state.variables[0x8e]=20.f;
    rebound.start(Playback::stand);
    check(rebound.value(0x8e)==0,std::string(name)+" ground offset reset on move entry");
    check(rebound.value(0x36)==0.875f&&rebound.value(0x37)==0.625f,std::string(name)+" derived move entry must restore loaded physics");
    // A live record writes after the move script, on every tick unless its
    // native entry-only flag is set. Old adapters applied it once, before it.
    for(bool entry_only:{false,true}) {
        auto fixture=changed;const auto move=Playback::stand;
        fixture.transitions[move].clear();fixture.successors[move]=move;fixture.tick_overrides[move].reset();
        fixture.scripts[move]={{1,false,{0,bits(2)},{0,0},{1,0x3b}}, {1,false,{0,bits(10)},{0,0},{1,0x9e}}};
        FoitAnimationFrame frame{};frame.ticks=3;frame.sprites[1]=2;frame.script_flags=entry_only?1:0;
        frame.script={{2,false,{1,0x9e},{0,bits(2)},{1,0x9e}}};fixture.animations[move]={frame};
        Playback live;live.bind_defaults(fixture);live.start(move);live.state.variables[0x9f]=5.0f;
        live.visual.freeze=1;live.visual.super_mode=2;
        float x=1000,y=1000,vy=5;
        for(unsigned t=0;t<6;++t) {
            live.state.variables[0xa0]=x;live.state.variables[0xa1]=y;
            live.animate(fixture);
            check(live.visual.freeze==1&&live.visual.super_mode==2,std::string(name)+" locomotion preserves host presentation controls");
            const float expected=entry_only&&t%3?10.0f:12.0f;
            check(live.value(0x9e)==expected,std::string(name)+" movement record priority/continuation at tick "+std::to_string(t));
            live.integrate(x,y,vy,-100000,100000);
            check(vy==5-0.875f*float(t+1),std::string(name)+" own gravity during a live movement record");
        }
    }
    std::cout<<name<<": gravity="<<table.initial_variables[0x36]<<" (template member="<<inherited<<") jumps="<<table.initial_variables[0x7c]
        <<" air-dashes="<<table.initial_variables[0x7d]<<" lockout="<<table.initial_variables[0x80]<<"; native records/defaults passed\n";
}
void filia(const std::filesystem::path& data,bool profile){
    const auto table=CharacterAssets(data,"filia").read_animations_for_preview(false);
    check(table.initial_variables[0x36]==filia_gravity&&table.initial_variables[0x80]==filia_air_dash_lockout,"Filia constants match her original defaults");
    if(profile){std::cout<<"filia "<<bits(table.initial_variables[0x36])<<' '<<bits(table.initial_variables[0x37]);
        for(unsigned slot:{0x7cu,0x7du,0x80u,0x81u,0x82u})std::cout<<' '<<table.initial_variables[slot];std::cout<<'\n';return;}
    auto state=CerebellaPlayback::defaults();FoitScriptState defaults;
    for(unsigned i=0;i<table.initial_variables.size();++i)state.variables[i]=defaults.variables[i]=table.initial_variables[i];
    apply_foit_script(table.scripts[27],state,defaults);check(state.variables[0x9e]==walk_forward[0].velocity,"Filia forward walk comes from her table");
    apply_foit_script(table.scripts[29],state,defaults);check(state.variables[0x9e]==walk_backward[0].velocity,"Filia backward walk comes from her table");
    apply_foit_script(table.scripts[38],state,defaults);
    for(const auto& f:dash_forward_loop)check(state.variables[0x9e]==f.velocity,"Filia run loop agrees with original RunFwd, not DashToRun");
    std::cout<<"filia: native defaults, walk speeds and running loop passed\n";
}
}
int main(int argc,char** argv){try{
    if(argc==2&&std::string(argv[1])=="--integrate"){integrate();return 0;}
    if(argc==2&&std::string(argv[1])=="--floor"){integrate(true);return 0;}
    if(argc<2)return 2;const bool profiles=argc>2&&std::string(argv[2])=="--profiles";
    std::cout<<std::setprecision(9);filia(argv[1],profiles);
    verify<CerebellaPlayback>(argv[1],"cerebella",profiles);
    verify<PeacockPlayback>(argv[1],"peacock",profiles);
    verify<ParasoulPlayback>(argv[1],"parasoul",profiles);
    verify<MsFortunePlayback>(argv[1],"msfortune",profiles);
    verify<PainwheelPlayback>(argv[1],"painwheel",profiles);
    verify<RoboFortunePlayback>(argv[1],"robofortune",profiles);
    verify<ValentinePlayback>(argv[1],"valentine",profiles);
    verify<SquiglyPlayback>(argv[1],"squigly",profiles);
    verify<FukuaPlayback>(argv[1],"fukua",profiles);
    verify<DoublePlayback>(argv[1],"double",profiles);
    verify<BigBandPlayback>(argv[1],"bigband",profiles);
    verify<ElizaPlayback>(argv[1],"eliza",profiles);
    verify<BeowulfPlayback>(argv[1],"beowulf",profiles);
    verify<AnniePlayback>(argv[1],"annie",profiles);
    verify<UmbrellaPlayback>(argv[1],"umbrella",profiles);
    verify<MariePlayback>(argv[1],"marie",profiles);
    verify<BlackDahliaPlayback>(argv[1],"blackdahlia",profiles);
}catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 1;}}
