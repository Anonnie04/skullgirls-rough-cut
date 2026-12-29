#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>

namespace {
void check(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
int character(std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());}
void setup(Menu& m,std::string_view name){
    m.fighters[0]=m.fighters[1]={character(name)};
    m.locked_colors[0]=m.locked_colors[1]={0};
    m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={700,1000};
    m.reset_practice();m.practice_presentation={};
}
void handoffs(Menu& m){
    for(const float undizzy:{0.f,47.f}) {
        setup(m,"filia");
        auto& owner=m.practice_players[0];auto& victim=m.practice_players[1];
        owner.script_state.variables[0x26]=13.f;
        owner.script_state.variables[0x53]=0.8f;
        victim.script_state.variables[0x26]=undizzy;
        victim.script_state.variables[0x53]=0.625f;
        victim.set_meter(470.f);
        // The contact dispatcher marks the victim before transferring its
        // bank. Publishing an empty controller here used to reset undizzy
        // to the table's 240 limit and reduce the first throw's damage.
        victim.throw_phase=Menu::PracticeFighter::ThrowPhase::grabbed;
        m.start_authored_grab(0,owner,123);
        auto& grab=*owner.throw_playback;
        check(grab.state.variables[0x26]==13.f && grab.state.variables[0x53]==0.8f,
            "Throw handoff must retain the owner's live combo state");
        check(grab.capture_state.variables[0x26]==undizzy &&
            grab.capture_state.variables[0x53]==0.625f && grab.capture_state.variables[0x42]==470.f,
            "Throw handoff must retain the victim's live undizzy, scaling and meter");
        check(&m.related_fighter_state(victim)==&grab.capture_state,
            "Related-actor lookup must use the initialized capture bank");
        const auto& table=m.practice_move_table(victim);
        const auto entry=unsigned(std::find(table.names.begin(),table.names.end(),"Throw_Stun")-table.names.begin());
        auto& first=m.start_victim_reaction(victim,grab.capture_state,entry);
        first.state.variables[0x26]=31.f;
        // Replacing a controller must also be safe when its own bank is
        // the source of the next reaction.
        auto& next=m.start_victim_reaction(victim,first.state,entry);
        check(next.state.variables[0x26]==31.f && next.state.variables[0x53]==0.625f,
            "Reaction replacement must snapshot its outgoing state before destruction");
    }
}
void reactions(Menu& m,std::string_view name){
    struct Case{unsigned exit,reaction;const char* expected;};
    for(const auto test:{Case{1,10,"Hit_Crumple"},Case{1,9,"Sliding_Loop"},
        Case{3,8,"Hit_Wallbounce_ImmediateBounceOK"},Case{4,0,"OnFloor_Back_Impact_ForReal"},
        Case{5,0,"OnFloor_Front_Impact_ForReal"},Case{3,0,"j.HitMid1"}})for(bool facing:{false,true}){
        setup(m,name);auto& victim=m.practice_players[1];
        const auto entry=m.capture_state_for(victim);
        check(entry.variables[0x9e]==0 && entry.variables[0x9f]==0 && entry.bits[20]==true,
            "Capture entry must execute the victim's Throw_Stun script and retain character identity");
        auto presentation=entry;
        m.prepare_captured_pose(victim,presentation,4);
        check(presentation.variables[0xa4]==0,"The fourth native throw pose must hide the victim");
        m.prepare_captured_pose(victim,presentation,1);
        check(presentation.variables[0xa4]==1,"A later visible pose must restore the native scale");
        if(test.exit==3)victim.jump_height=200;
        auto state=m.effect_parent_state(victim);state.variables[0x0a]=1.0f;
        state.variables[0xb0]=float(test.exit);state.variables[0x5d]=float(test.reaction);
        state.variables[0x35]=60.0f;state.variables[0x38]=facing?1.0f:-1.0f;
        state.variables[0x9e]=-3.0f;state.variables[0x9f]=17.5f;
        m.release_scripted_victim(victim,state);
        check(bool(victim.reaction_playback),"Release must create the victim's original dispatcher");
        bool selected=false;std::string trace;
        for(unsigned tick=0;tick<8&&victim.reaction_playback;++tick){
            m.advance_reaction_playback(victim,1,0,1700);
            if(victim.reaction_playback){const auto& playback=*victim.reaction_playback;
                const auto related=m.effect_parent_state(victim,true);
                check(related.move_categories==playback.state.move_categories && related.variables[0x35]==playback.state.variables[0x35],
                    "Related-entity queries must observe active throw-exit categories and stun, not suspended idle state");
                trace+=playback.table->names[playback.move]+",";
                selected|=playback.table->names[playback.move]==test.expected;}
        }
        check(selected,std::string(name)+": authored release did not select "+test.expected+"; got "+trace);
        const auto saved=victim;
        const auto observe=[&](){std::ostringstream out;out<<victim.practice_x<<','<<victim.jump_height<<','<<victim.jump_velocity<<','<<victim.hurt_group;
            if(victim.reaction_playback){const auto& r=*victim.reaction_playback;out<<','<<r.move<<','<<r.record<<','<<r.ticks<<','<<r.value(0x35);}
            return out.str();};
        for(unsigned n=0;n<90;++n)m.advance_reaction_playback(victim,1,0,1700);
        const auto expected=observe();victim=saved;
        for(unsigned n=0;n<90;++n)m.advance_reaction_playback(victim,1,0,1700);
        check(observe()==expected,"Save state must restore the release clock and victim physics");
        for(unsigned n=0;n<1200&&victim.reaction_playback;++n)m.advance_reaction_playback(victim,1,0,1700);
        check(!victim.reaction_playback,std::string(name)+": throw release must return control after "+test.expected+
            (victim.reaction_playback?"; stuck in "+victim.reaction_playback->table->names[victim.reaction_playback->move]:""));
        m.release_scripted_victim(victim,state);
        victim.take_hit({0,20,0,3},true,-1);
        check(!victim.reaction_playback,"A new hit must interrupt the old throw release");
    }
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc<2)return 2;
    Gdiplus::GdiplusStartupInput input;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&input,nullptr);
    int result=0;try{
        auto menu=std::make_unique<Menu>();menu->game_data=argv[1];
        menu->load_movement_frames();menu->load_squigly();menu->load_parasoul();
        handoffs(*menu);
        for(auto name:{"filia","squigly","parasoul"})reactions(*menu,name);
        std::cout<<"Original throw exit dispatch, both facings, interruption and state restore passed\n";
    }catch(const std::exception& error){std::cerr<<error.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
