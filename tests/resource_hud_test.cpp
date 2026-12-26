#include "resource_hud.hpp"
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string_view>

void check(bool value,const char* message) { if(!value)throw std::runtime_error(message); }
int main(int argc,char** argv) {
    using namespace skullgirls;
    try {
        if(argc==2 && std::string_view(argv[1])=="--reserve-ammo") {
            float packed;bool alive,dahlia;
            while(std::cin>>packed>>alive>>dahlia)
                std::cout<<dahlia_reserve_hud_ammo(packed,alive,dahlia)<<'\n';
            if(!std::cin.eof())throw std::runtime_error("Invalid reserve ammunition input");
            return 0;
        }
        check(dahlia_hud_ammo(6654321)==std::array<unsigned,6>{1,2,3,4,5,6},"Native ammunition type ordering");
        check(dahlia_hud_ammo(2111111)==std::array<unsigned,6>{1,1,0,0,0,0},"Count truncates stale chamber digits");
        for(float invalid:{-1.f,0.f,999999.f,10000000.f,std::numeric_limits<float>::infinity(),std::numeric_limits<float>::quiet_NaN()})
            check(dahlia_hud_ammo(invalid)==std::array<unsigned,6>{},"Invalid/empty magazine is safe to draw");
        check(dahlia_reserve_hud_ammo(6654321,true,true)==1 &&
              dahlia_reserve_hud_ammo(0,true,true)==0 &&
              dahlia_reserve_hud_ammo(6654321,false,true)==7 &&
              dahlia_reserve_hud_ammo(6654321,true,false)==7,
              "Reserve eyes select next small round or reset with the native big Empty texture");
        const auto low=hunger_hud(1,0,0),full=hunger_hud(1,1000,0),other=hunger_hud(2,1000,0);
        check(low.solid==1000&&!low.full&&full.solid==1000&&full.full&&other.solid==1&&!other.full,"Original full-gauge level exception");
        check(hunger_hud(3,110,0).transparent==1000&&hunger_hud(3,111,0).transparent==889,"Native transparent-cover boundary");
        check(hunger_hud(3,444,0).solid==556&&hunger_hud(3,444,0).transparent==556,"Native cover seeks at 444 gauge");
        CombatScene scene;CombatScene::Node root;root.id=1;root.children.emplace_back().id=2;
        root.transform.x=7;root.children[0].transform.opacity=0;
        auto moved=root.transform;moved.x=18;moved.pivot_x=9;
        scene.animations["bar"].tracks[1]={{0,moved}};
        auto shown=root.children[0].transform;shown.opacity=1;
        scene.animations["level"].tracks[2]={{0,shown}};
        apply_hud_animation(root,scene,"bar",0);apply_hud_animation(root,scene,"level",0);
        check(root.transform.x==18&&root.pivot_x==9&&root.children[0].transform.opacity==1,"Independent animations preserve earlier controls and animated pivots");
        apply_hud_animation(root,scene,"absent",0);
        check(root.transform.x==18,"An absent optional animation preserves the pose");
        std::cout<<"Native resource encodings, cover boundaries and layered UI animation writes passed\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
