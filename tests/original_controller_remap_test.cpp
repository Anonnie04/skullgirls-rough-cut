#include "original_controller_remap.hpp"
#include <cstring>
#include <iostream>
#include <stdexcept>

using namespace skullgirls;
namespace {
void check(bool value,const char* text) {if(!value)throw std::runtime_error(text);}
void print(const OriginalControllerRemapState& s,const OriginalControllerRemapResult& r) {
    for(const auto* assignment:{&s.live,&s.saved,&s.staged}) {
        for(auto v:assignment->pads)std::cout<<v<<' ';
        for(auto v:assignment->keyboards)std::cout<<v<<' ';
    }
    std::cout<<s.mode<<' '<<s.transition<<' '<<s.entering<<' '<<s.initialized<<' '
        <<r.initialized<<' '<<r.accepted<<' '<<r.cancelled<<' '<<r.rejected<<' '<<r.automatic<<' '
        <<r.confirm[0]<<' '<<r.confirm[1]<<' '<<r.changes.size();
    for(const auto& c:r.changes)std::cout<<' '<<c.keyboard<<' '<<c.device<<' '<<c.side;
    std::cout<<'\n';
}
}
int main(int argc,char**) try {
    if(argc>1) {
        char kind;
        while(std::cin>>kind) {
            OriginalControllerRemapState s;
            for(auto* a:{&s.live,&s.saved,&s.staged}) {
                for(auto& v:a->pads)std::cin>>v;
                for(auto& v:a->keyboards)std::cin>>v;
            }
            if(kind=='f') {original_controller_remap_finalize(s.staged,s.saved);print(s,{});continue;}
            std::cin>>s.mode>>s.transition>>s.entering>>s.initialized>>s.cancel_locked;
            OriginalControlBindingTables tables;OriginalControlsKeyboard keys;
            for(auto& bank:tables.keyboard)for(auto& b:bank)std::cin>>b.code;
            for(auto& v:keys.current)std::cin>>v;
            for(auto& v:keys.previous)std::cin>>v;
            std::array<OriginalControlsPad,5> pads{};
            for(auto& pad:pads) {
                std::cin>>pad.connected;
                for(auto* values:{&pad.current,&pad.previous})for(auto& v:*values) {
                    unsigned bits;std::cin>>bits;std::memcpy(&v,&bits,sizeof(v));
                }
            }
            if(!std::cin)throw std::runtime_error("Incomplete remap fixture");
            auto result=original_controller_remap_step(s,tables,keys,pads);print(s,result);
        }
        return 0;
    }
    OriginalControllerRemapState s;OriginalControlBindingTables tables;
    for(auto& bank:tables.keyboard)for(auto& b:bank)b.code=223;
    tables.keyboard[0][2].code=37;tables.keyboard[0][3].code=39;
    tables.keyboard[0][8].code=65;
    OriginalControlsKeyboard keys;std::array<OriginalControlsPad,5> pads{};
    keys.current[37]=1;
    auto r=original_controller_remap_step(s,tables,keys,pads);
    check(s.staged.keyboards[0]==0&&r.changes.size()==1,"Keyboard can choose P1");
    keys.previous=keys.current;
    check(original_controller_remap_step(s,tables,keys,pads).changes.empty(),"Held direction cannot repeat");
    keys={};keys.current[65]=1;
    r=original_controller_remap_step(s,tables,keys,pads);
    check(r.accepted&&s.mode==21&&s.live.keyboards[0]==0&&s.live.keyboards[1]==1,"Confirm fills original defaults");
    s={};s.mode=18;keys={};keys.current[37]=1;
    original_controller_remap_step(s,tables,keys,pads);
    keys={};keys.current[65]=1;r=original_controller_remap_step(s,tables,keys,pads);
    check(r.rejected&&!r.accepted&&s.mode==18,"Two-player choice requires both sides");
    keys={};keys.current[27]=1;r=original_controller_remap_step(s,tables,keys,pads);
    check(r.cancelled&&s.live.pads==std::array<int,2>{0,1},"Cancel preserves live assignment");
    std::cout<<"Original Controller Remap state checks passed\n";
    return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
