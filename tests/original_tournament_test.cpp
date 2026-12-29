#include "original_tournament.hpp"
#include <iostream>
#include <stdexcept>
#include <string>
int main(int argc,char**) try {
    using namespace skullgirls;
    if(argc>1) {
        char kind;
        while(std::cin>>kind) {
            int mode,flag;std::cin>>mode>>flag;
            if(kind=='T')std::cout<<original_tournament(mode,flag!=0)<<'\n';
            else if(kind=='R') {unsigned a,b,c;std::cin>>a>>b>>c;std::cout<<original_tournament_rounds(mode,flag!=0,a,b,c)<<'\n';}
            else if(kind=='C') {int c;std::cin>>c;std::cout<<original_tournament_clock(mode,flag!=0,c)<<'\n';}
            else if(kind=='B') {int pending,a,b;std::cin>>pending>>a>>b;std::cout<<original_tournament_button_check(mode,flag!=0,pending!=0,a,b)<<'\n';}
            else if(kind=='P') {
                OriginalPauseHold p;int toggle,lobby,freeze;std::array<unsigned,2> start;
                std::cin>>toggle>>lobby>>freeze>>p.frames[0]>>p.frames[1]>>start[0]>>start[1];
                p.update(mode,flag!=0,toggle!=0,lobby!=0,freeze!=0,start);
                std::cout<<p.frames[0]<<' '<<p.frames[1]<<' '<<p.threshold<<'\n';
            }else throw std::runtime_error("Unknown tournament case");
        }return 0;
    }
    if(!original_tournament(0,true)||original_tournament(1,true))throw std::runtime_error("Tournament context");
    if(original_tournament_rounds(0,true,1,1,5)!=2||original_tournament_rounds(0,true,1,3,5)!=1||
       original_tournament_rounds(0,false,1,1,5)!=5)throw std::runtime_error("Tournament rounds");
    if(original_tournament_clock(0,true,-1)!=12375||original_tournament_clock(0,false,-1)!=-1)
        throw std::runtime_error("Tournament clock");
    OriginalPauseHold p;
    for(unsigned frame=1;frame<=20;++frame) {
        p.update(0,true,true,false,false,{3,4});
        if(p.frames[0]!=int(frame)||p.threshold!=20)throw std::runtime_error("Tournament Start hold");
    }
    p.frames[0]=-1;p.update(0,true,false,false,false,{3,4});
    if(p.frames[0]!=-1)throw std::runtime_error("Resume gate");
    p.update(0,true,false,false,false,{4,4});
    if(p.frames[0])throw std::runtime_error("Release rearms pause");
    std::cout<<"Original tournament decisions passed\n";
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
