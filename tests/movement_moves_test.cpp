#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
void check(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
int character(std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());}
void load(Menu& m,const std::string& name) {
    m.load_movement_frames();
    if(name=="cerebella")m.load_cerebella();else if(name=="peacock")m.load_peacock();
    else if(name=="parasoul")m.load_parasoul();else if(name=="msfortune")m.load_msfortune();
    else if(name=="painwheel")m.load_painwheel();else if(name=="valentine")m.load_valentine();
    else if(name=="squigly")m.load_squigly();else if(name=="fukua")m.load_fukua();
    else if(name=="double")m.load_double_actor();else if(name=="bigband")m.load_bigband();
    else if(name=="eliza")m.load_eliza();else if(name=="beowulf")m.load_beowulf();
    else if(name=="annie")m.load_annie();else if(name=="umbrella")m.load_umbrella();
    else if(name=="marie"){m.load_bigband();m.load_marie();}else if(name=="blackdahlia")m.load_blackdahlia();
    else if(name=="robofortune")m.load_robofortune();
    m.fighters[0]=m.fighters[1]={character(name)};m.locked_colors[0]=m.locked_colors[1]={0};
    m.practice_width=1700;m.practice_height=900;m.practice_floor=145;m.practice_starts={400,1300};
    m.reset_practice();
}

void tick(Menu& m,Menu::PracticeFighter& f,bool facing,int horizontal=0,bool up=false){
    f.practice_left=horizontal<0;f.practice_right=horizontal>0;f.practice_up=up;f.practice_down=false;
    const float opponent=facing?3900.0f:100.0f;
    if(f.cerebella){m.tick_cerebella(f,opponent,0,4000,facing);return;}
    if(f.peacock){m.tick_peacock(f,opponent,0,4000,facing);return;}
    if(f.parasoul){m.tick_parasoul(f,opponent,0,4000,facing);return;}
    if(f.msfortune){m.tick_msfortune(f,opponent,0,4000,facing);return;}
    if(f.painwheel){m.tick_painwheel(f,opponent,0,4000,facing);return;}
    if(f.valentine){m.tick_valentine(f,opponent,0,4000,facing);return;}
    if(f.squigly){m.tick_squigly(f,opponent,0,4000,facing);return;}
    if(f.fukua){m.tick_fukua(f,opponent,0,4000,facing);return;}
    if(f.double_actor){m.tick_double_actor(f,opponent,0,4000,facing);return;}
    if(f.bigband){m.tick_bigband(f,opponent,0,4000,facing);return;}
    if(f.eliza){m.tick_eliza(f,opponent,0,4000,facing);return;}
    if(f.beowulf){m.tick_beowulf(f,opponent,0,4000,facing);return;}
    if(f.annie){m.tick_annie(f,opponent,0,4000,facing);return;}
    if(f.umbrella){m.tick_umbrella(f,opponent,0,4000,facing);return;}
    if(f.marie){m.tick_marie(f,opponent,0,4000,facing);return;}
    if(f.blackdahlia){m.tick_blackdahlia(f,opponent,0,4000,facing);return;}
    if(f.robofortune){m.tick_robofortune(f,opponent,0,4000,facing);return;}
    f.tick(opponent,0,4000,facing,2000,&m.filia_move_table);
}
void verify(Menu& m,const std::string& name,float forward,float backward){
    const auto& original=m.practice_move_table(m.practice_players[0]);
    for(bool facing:{false,true}){
        const auto ready=[&](){
            m.reset_practice();auto f=m.practice_players[0];f.practice_x=2000;
            if(auto* actor=f.scripted())actor->facing_right=facing;
            tick(m,f,facing);return f;
        };
        for(int relative:{-1,1}){
            auto f=ready();const int direction=facing?relative:-relative;
            const float origin=f.practice_x;
            for(unsigned t=0;t<32;++t)tick(m,f,facing,direction);
            const float before=f.practice_x;tick(m,f,facing,direction);
            const float delta=(f.practice_x-before)*(facing?1.0f:-1.0f);
            // Parasoul can pause within her stride; Big Band has a speed curve.
            // Profile expectations below describe this sampled loop tick.
            if(name=="parasoul")check(relative*delta>=0 && relative*(f.practice_x-origin)*(facing?1.0f:-1.0f)>0,name+" authored stride direction");
            else {
                const float expected=relative>0?forward:backward;
                check(std::abs(delta-expected)<0.001f,name+" own walking speed expected "+std::to_string(expected)+" got "+std::to_string(delta));
            }
            const auto snapshot=f;
            for(unsigned t=0;t<30;++t)tick(m,f,facing,direction);
            const auto expected=f;f=snapshot;
            for(unsigned t=0;t<30;++t)tick(m,f,facing,direction);
            check(f.practice_x==expected.practice_x && f.jump_height==expected.jump_height,name+" movement snapshot replay");
        }
        auto jumping=ready();
        for(unsigned t=0;t<20&&!jumping.jump_height;++t)tick(m,jumping,facing,0,true);
        check(jumping.jump_height>0,name+" jump starts from its own table");
        tick(m,jumping,facing);
        const float previous=jumping.jump_velocity;
        tick(m,jumping,facing);
        check(std::abs(jumping.jump_velocity-(previous-(name=="eliza"?original.initial_variables[0x52]:original.initial_variables[0x36])))<0.001f,name+" ordinary jump gravity");
        for(unsigned t=0;t<240&&jumping.jump_height;++t)tick(m,jumping,facing);
        check(jumping.jump_height==0,name+" jump returns to floor");
        if(jumping.scripted()) {
            auto airborne=ready();
            for(unsigned t=0;t<20&&!airborne.jump_height;++t)tick(m,airborne,facing,0,true);
            for(unsigned t=0;t<12;++t)tick(m,airborne,facing);
            const float budget=original.initial_variables[0x7c];
            const bool double_jump=std::find(original.names.begin(),original.names.end(),"DoubleJump_ForReal")!=original.names.end();
            for(unsigned t=0;t<8;++t)tick(m,airborne,facing,0,true);
            check(airborne.scripted()->value(0x7c)==(double_jump?std::max(0.0f,budget-1):budget),name+" own double-jump budget");
            for(unsigned t=0;t<3;++t)tick(m,airborne,facing);
            for(unsigned t=0;t<8;++t)tick(m,airborne,facing,0,true);
            check(airborne.scripted()->value(0x7c)==(double_jump?0:budget),name+" cannot exceed double-jump budget");
            auto dashing=ready();
            for(unsigned t=0;t<20&&!dashing.jump_height;++t)tick(m,dashing,facing,0,true);
            for(unsigned t=0;t<12;++t)tick(m,dashing,facing);
            const int direction=facing?1:-1;
            tick(m,dashing,facing,direction);tick(m,dashing,facing);tick(m,dashing,facing,direction);
            for(unsigned t=0;t<6;++t)tick(m,dashing,facing);
            const auto& moves=m.practice_move_table(dashing);
            const auto label=moves.names[dashing.scripted()->move];
            const bool air_dash=label.find("AirDash")!=std::string::npos;
            const bool native_dash=original.initial_variables[0x7d]>0 && name!="marie" && name!="umbrella" && name!="robofortune" && name!="blackdahlia";
            if(name=="blackdahlia")check(label.find("CommandJump")!=std::string::npos,"Dahlia selects her authored command hop");
            check(air_dash==native_dash,name+" own air-dash availability; got "+label);
        }
        if(name=="filia") {
            auto run=ready();const int direction=facing?1:-1;
            run.pressed_punches=3;tick(m,run,facing,direction);
            for(unsigned t=0;t<40;++t)tick(m,run,facing,direction);
            const float x=run.practice_x;tick(m,run,facing,direction);
            check(std::abs((run.practice_x-x)*(facing?1.0f:-1.0f)-13)<0.001f,"Filia native running speed is 13");
            const float stop=run.practice_x;
            for(unsigned t=0;t<12;++t)tick(m,run,facing);
            check(std::abs((run.practice_x-stop)*(facing?1.0f:-1.0f)-50)<0.001f,"Filia stop inherits running velocity and applies friction");
        }
        auto hurt=ready();hurt.jump_height=300;hurt.jump_velocity=10;
        hurt.take_hit({0,40,0,3},!facing,-1);hurt.hit_stop=0;
        const float vy=hurt.jump_velocity;
        tick(m,hurt,facing);
        check(hurt.jump_height>0 && std::abs(hurt.jump_velocity-(vy-original.initial_variables[0x36]))<0.001f,name+" hurt fall uses victim gravity");
        if(hurt.scripted()) {
            auto special=ready();special.jump_height=300;special.jump_velocity=10;
            special.scripted()->state.variables[0x5d]=18.0f;
            special.take_hit({0,40,0,3},!facing,-1);special.hit_stop=0;
            const float before=special.jump_velocity;tick(m,special,facing);
            check(std::abs(special.jump_velocity-(before-1.5f))<0.001f,name+" conditional hitstun gravity applies before physics");
        }
        // Hit-script default-query opcode 8 must read the victim, including when
        // it differs from Cerebella's inherited fallback.
        skullgirls::FoitHit hit{};hit.stun=30;
        hit.scripts[0]={{8,false,{1,0x36},{0,0},{1,0x9f}}};
        check(m.cerebella_hit_reaction(hit,hurt).upward==original.initial_variables[0x36],name+" launch expression uses victim defaults");
    }
    std::cout<<name<<": walking, jump/hurt gravity, floor return, launch defaults and snapshot replay passed\n";
}

void verify_air_exits(Menu& m,const std::string& name)
{
    for(bool facing:{false,true}) {
        m.reset_practice();auto f=m.practice_players[0];f.practice_x=2000;
        if(auto* actor=f.scripted())actor->facing_right=facing;
        for(int relative:{1,-1,1,-1,0}) {
            const int direction=relative*(facing?1:-1);
            const float origin=f.practice_x;
            for(unsigned t=0;t<25&&!f.jump_height;++t)tick(m,f,facing,direction,true);
            check(f.jump_height>0,name+" consecutive jump takes off");
            const float delta=(f.practice_x-origin)*(facing?1:-1);
            check(relative?delta*relative>0:std::abs(delta)<0.001f,name+" consecutive jump follows the new input direction");
            for(unsigned t=0;t<300&&f.jump_height>0;++t)tick(m,f,facing);
            for(unsigned t=0;t<80;++t)tick(m,f,facing);
            const float settled=f.practice_x;
            for(unsigned t=0;t<5;++t)tick(m,f,facing);
            check(f.jump_height==0&&f.practice_x==settled,name+" jump lands without sliding");
        }
        for(unsigned button=0;button<6;++button) {
            m.reset_practice();auto air=m.practice_players[0];air.practice_x=2000;
            if(auto* actor=air.scripted())actor->facing_right=facing;
            for(unsigned t=0;t<15;++t)tick(m,air,facing,facing?1:-1,true);
            check(air.jump_height>0,name+" air-normal fixture takes off");
            air.pressed_punches=(1u<<button)&7;air.pressed_kicks=(1u<<button)>>3;
            air.held_attack_buttons=1u<<button;tick(m,air,facing);
            air.held_attack_buttons=0;
            for(unsigned t=0;t<300;++t)tick(m,air,facing);
            const float settled=air.practice_x;
            for(unsigned t=0;t<5;++t)tick(m,air,facing);
            check(air.jump_height==0&&air.practice_x==settled,name+" air normal "+std::to_string(button)+" lands without skiing");
            if(auto* actor=air.scripted())check(!actor->attacking(),name+" air normal leaves attack state after landing");
        }
    }
    std::cout<<name<<": consecutive jump directions and six air-normal landings passed in both facings\n";
}
}
int main(int argc,char** argv){if(argc<2)return 2;std::cout<<std::unitbuf;
    unsigned failures=0;try{
        struct Profile{const char* name;float forward,backward;};
        for(const auto p:{Profile{"filia",6,-4.5f},Profile{"cerebella",4,-3.5f},Profile{"peacock",5.5f,-4},
            Profile{"parasoul",0,0},Profile{"msfortune",6,-4.5f},Profile{"painwheel",5.5f,-4},
            Profile{"valentine",5.5f,-4.5f},Profile{"squigly",3,-3},Profile{"fukua",6,-4.5f},
            Profile{"double",4.125f,-4},Profile{"bigband",8.55f,-4.5f},Profile{"eliza",4.5f,-4},
            Profile{"beowulf",7.5f,-4.5f},Profile{"annie",5.5f,-4},Profile{"umbrella",3,-2.5f},
            Profile{"marie",4.5f,-4},Profile{"blackdahlia",3.75f,-4},Profile{"robofortune",7.5f,-6}}){
            if(argc>2&&std::string_view(argv[2])!=p.name)continue;
            try{auto menu=std::make_unique<Menu>();menu->game_data=argv[1];load(*menu,p.name);verify(*menu,p.name,p.forward,p.backward);verify_air_exits(*menu,p.name);}
            catch(const std::exception& error){++failures;std::cerr<<error.what()<<'\n';}
        }
    }catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 1;}
    return failures?1:0;
}
