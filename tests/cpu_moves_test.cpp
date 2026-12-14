#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
void check(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc<2)return 2;
    Gdiplus::GdiplusStartupInput init;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&init,nullptr);
    int result=0;
    try {
        auto m=std::make_unique<Menu>();m->load(argv[1]);m->load_movement_frames();m->load_practice_effects();
        m->local_versus=false;m->network_mode=false;m->training=Menu::TrainingView::practice;
        const auto filia=int(std::find(roster.begin(),roster.end(),std::string_view("filia"))-roster.begin());
        m->fighters[0]=m->fighters[1]={filia};m->locked_colors[0]=m->locked_colors[1]={0};
        m->practice_width=3750;m->practice_height=2000;m->practice_floor=64;m->practice_starts={1000,1250};
        auto cpu_option=std::find_if(m->training_options.begin(),m->training_options.end(),[](const auto& option){return option.keyword=="OPT_STR_TRAINING_CPU_DIFFICULTY";});
        check(cpu_option!=m->training_options.end(),"Native training menu has CPU difficulty");cpu_option->choice=5;
        m->reset_practice();m->practice_presentation={};
        for(unsigned side=0;side<2;++side) {
            auto& actor=m->practice_players[side];
            const auto has=[&](const char* tag) {
                const auto frame=m->original_ai_frame(3);
                const auto& tags=frame.characters[3*side].value().tags;
                return std::find(tags.begin(),tags.end(),skullgirls::OriginalAi::hash(tag))!=tags.end();
            };
            actor.dash_direction=1;
            check(has("Dash"),"CPU sees grounded dash outside lessons");
            actor.dash_direction=0;
            actor.jump_height=100;actor.super_jump=true;actor.air_dash_direction=-1;
            check(has("AirDash")&&has("SuperJump"),"CPU sees airborne movement");
            actor.air_dash_direction=0;actor.active_normal=12;
            check(has("j.WP")&&has("Normal")&&has("Jumping"),"CPU identifies airborne light punch");
            m->reset_practice();m->practice_presentation={};
        }
        auto manual=m->training_dummy_input({1,16});check(manual.held==1&&manual.attack_edges==16&&!m->original_cpu,"Manual dummy control retains priority over CPU");
        unsigned attacks=0,movement=0;
        for(int i=0;i<600;++i){m->practice_tick();auto input=m->practice_keys_previous[1];attacks+=bool(input&0x3f0);movement+=bool(input&15);}
        check(m->original_cpu&&m->original_cpu->error().empty(),"Live training CPU executes original scripts: "+(m->original_cpu?m->original_cpu->error():"not initialized"));
        check(attacks&&movement,"Original training CPU moves and attacks: attacks="+std::to_string(attacks)+" movement="+std::to_string(movement)+" x="+std::to_string(m->practice_players[1].practice_x)+" "+m->original_cpu->diagnostic());
        check(m->hud_stats[1].hits>0,"Original CPU inputs connect against a live opponent");
        const auto saved=m->capture_practice_state();std::vector<unsigned> inputs;
        for(int i=0;i<180;++i){m->practice_tick();inputs.push_back(m->practice_keys_previous[1]);}
        const auto final_x=m->practice_players[1].practice_x;const auto final_life=m->hud_stats[0].life;
        m->load_practice_state(saved);m->practice_keys_previous={};
        for(auto wanted:inputs){m->practice_tick();check(m->practice_keys_previous[1]==wanted,"Combat save/load restores original CPU coroutine inputs");}
        check(m->practice_players[1].practice_x==final_x&&m->hud_stats[0].life==final_life,"Restored bot fight reproduces positions and damage");
        m->local_versus=true;m->practice_keys_held={1,2};m->sample_practice_keys();
        check(m->practice_keys_previous==std::array<unsigned,2>{1,2},"Local versus uses human input on both sides");
        std::cout<<"Original training CPU movement, attacks, damage, manual priority and snapshot replay passed\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
