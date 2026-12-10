#include "cerebella.hpp"
#include <iostream>
#include <cstring>
#include <stdexcept>
namespace {
float number(std::uint32_t bits){float v;std::memcpy(&v,&bits,4);return v;}
std::uint32_t bits(float v){std::uint32_t b;std::memcpy(&b,&v,4);return b;}
void evaluate() {
    unsigned opcode,left_flags,right_flags,destination_flags;std::uint32_t left,right,initial;
    while(std::cin>>opcode>>left_flags>>right_flags>>destination_flags>>left>>right>>initial) {
        skullgirls::FoitScriptState state;
        state.variables[0x7d]=number(left);state.variables[0x7e]=number(right);state.variables[0x7f]=number(initial);
        state.team_variables=state.variables;
        state.opponent_variables=std::make_shared<const decltype(state.variables)>(state.variables);
        skullgirls::FoitExpression expression{std::uint8_t(opcode),false,{std::uint8_t(left_flags),0x7d},
            {std::uint8_t(right_flags),0x7e},{std::uint8_t(destination_flags),0x7f}};
        skullgirls::apply_foit_assignment(expression,state);
        std::cout<<bits(destination_flags==0x19?*state.team_variables[0x7f]:*state.variables[0x7f])<<'\n';
    }
    if(!std::cin.eof())throw std::runtime_error("Invalid meter comparison input");
}
}
int main(int argc,char** argv) {
    try {
        if(argc==2&&std::string(argv[1])=="--evaluate"){evaluate();return 0;}
        skullgirls::CerebellaPlayback actor;unsigned stocks=1;actor.meter_remainder=99.75f;
        actor.sample(8,0,0,true,stocks);
        actor.state.team_variables[0x42]=*actor.state.team_variables[0x42]+0.5f;actor.publish_meter(stocks);
        if(stocks!=2||actor.meter_remainder!=0.25f)throw std::runtime_error("Fractional gain must cross stock boundaries");
        actor.sample(8,0,0,true,stocks);actor.publish_meter(stocks);
        if(stocks!=2||actor.meter_remainder!=0.25f)throw std::runtime_error("Sampling must preserve the fractional remainder");
        std::cout<<"Shared meter sampling and stock boundaries passed\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
