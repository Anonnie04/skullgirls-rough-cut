#include "../src/foit_script.hpp"
#include <cstring>
#include <iostream>
#include <string_view>

int main(int argc,char** argv) {
    using skullgirls::FoitScriptState;
    if(argc>1 && std::string_view(argv[1])=="--availability") {
        int type;unsigned flags_raw,chain_raw,locked;
        while(std::cin>>type>>flags_raw>>chain_raw>>locked) {
            FoitScriptState state;
            float flags,chain;
            std::memcpy(&flags,&flags_raw,4);std::memcpy(&chain,&chain_raw,4);
            state.variables[0x8f]=flags;state.variables[0x7e]=chain;
            std::cout<<skullgirls::foit_assist_availability(type<0?std::nullopt:
                std::optional<std::uint8_t>(type),state,bool(locked))<<'\n';
        }
        return 0;
    }
    if(argc>1 && std::string_view(argv[1])=="--evaluate") {
        unsigned target,outgoing,flags;
        while(std::cin>>target>>outgoing>>flags) {
            FoitScriptState state,defaults;
            state.move_entry_latch=bool(flags&(1u<<30));
            for(unsigned word=0;word<3;++word) {
                unsigned script_flags;if(!(std::cin>>script_flags))return 2;
                for(unsigned i=0;i<32;++i)state.bits[word*32+i]=bool(script_flags&(1u<<i));
            }
            for(auto* values:{&state.variables,&defaults.variables})for(auto& value:*values) {
                std::uint32_t raw; if(!(std::cin>>raw))return 2;
                float number;std::memcpy(&number,&raw,sizeof(number));value=number;
            }
            state.enter_move(target,defaults,outgoing);
            unsigned result=(flags&~(1u<<30))|(unsigned(state.move_entry_latch)<<30);
            std::cout<<result;
            for(const auto& value:state.variables) {
                std::uint32_t raw;const auto number=value.value();std::memcpy(&raw,&number,sizeof(raw));
                std::cout<<' '<<raw;
            }
            for(unsigned word=0;word<3;++word) {
                unsigned script_flags=0;
                for(unsigned i=0;i<32;++i)if(state.bits[word*32+i].value_or(false))script_flags|=1u<<i;
                std::cout<<' '<<script_flags;
            }
            std::cout<<'\n';
        }
        return 0;
    }
    FoitScriptState state,defaults;
    state.variables[0x27]=144;state.variables[0x29]=7;state.bits[30]=true;
    state.move_entry_latch=true;
    defaults.variables[0x36]=.75f;defaults.variables[0x50]=1;
    state.added_categories[110]={123};state.added_categories[144]={456};
    state.enter_move(110,defaults,144);
    if(state.variables[0x27]!=110 || state.variables[0x28]!=144 || state.variables[0x29]!=144 ||
       state.bits[30]!=true || state.move_entry_latch || state.variables[0x36]!=.75f || state.variables[0x50]!=1 ||
       state.added_categories.count(110) || !state.added_categories.count(144))return 1;
    state.enter_move(111,defaults,110);
    if(state.variables[0x27]!=111 || state.variables[0x28]!=110 || state.variables[0x29]!=144)return 1;
    state.enter_move(111,defaults,111);
    return state.variables[0x28]!=111;
}
