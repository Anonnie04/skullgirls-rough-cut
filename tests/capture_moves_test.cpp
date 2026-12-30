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
void scripted_roll_recovery(Menu& m) {
    m.load_peacock();
    // A sweep in Peacock's opening Story fight can roll straight through
    // Filia and land in a walk or attack, without a Stand record in between.
    // Last three samples relative to the incoming facing, then button
    // bits LP, MP, HP, LK, MK, HK on the final sample.
    struct Case {const char* direction;unsigned buttons;const char* move;unsigned record,ticks;bool attack;};
    const Case cases[]{
        {"666",0,"WalkFwd",2,2,false}, {"444",0,"WalkBack",2,1,false},
        {"888",0,"Jump_Start_N",2,0,false}, {"222",0,"Crouch",2,3,false},
        {"656",0,"DashFwd",1,0,false}, {"454",0,"DashBack",1,0,false},
        {"555",3,"DashFwd",1,0,false}, {"555",4,"s.HP",2,0,true},
        {"222",4,"c.HP",2,0,true}, {"555",9,"s.ThrowAttempt",2,3,true},
        {"236",4,"s.BangBullet",3,1,true}, {"214",32,"Teleport_ForReal",2,2,true},
        {"555",0,"Tech_Recovery_ForReal",2,4,false}
    };
    for(bool bounce:{false,true})for(bool right:{false,true})for(const auto& test:cases) {
        setup(m,"peacock");
        auto& p=m.practice_players[0];
        auto& actor=*p.peacock;
        const auto& moves=m.practice_move_table(p);
        p.practice_x=right?700.f:1000.f;
        m.practice_players[1].practice_x=right?1000.f:700.f;
        p.hurt_facing_right=right;
        p.hurt_group=skullgirls::filia_ground_hurt(p.hurt_height,false);
        p.heavy_reaction=bounce?skullgirls::HeavyReaction::ground_bounce:skullgirls::HeavyReaction::sweep;
        p.reaction_code=bounce?7:1;
        const auto entry=m.named_record(moves,"Tech_Facedown_Fwd");
        check(entry<moves.animations.size(),"Peacock forward tech missing");
        auto& roll=m.start_victim_reaction(p,actor.state,entry);
        // A pending hitstop cancel belongs to the interrupted move, even
        // when the next record is a walk instead of an attack.
        actor.frozen_command=m.named_record(moves,"s.HP");
        roll.rescan_immediate_links=true;
        roll.state.variables[0x1b]=1.f;
        roll.state.variables[0x38]=right?1.f:-1.f;
        roll.state.variables[0x3e]=1.f; // Airborne support from Tripped_Fall.
        const auto attacks=p.attack_instance;
        for(unsigned frame=0;frame<40;++frame) {
            check(bool(p.reaction_playback),"Roll must consume its full authored duration");
            const int key=frame<37?5:test.direction[frame-37]-'0';
            const int x=((key-1)%3-1)*(right?1:-1);
            p.practice_right=x>0;p.practice_left=x<0;
            p.practice_up=key>=7;p.practice_down=key<=3;
            if(frame==39) {
                p.held_attack_buttons=test.buttons;
                p.pressed_punches=test.buttons&7;p.pressed_kicks=test.buttons>>3;
            }
            m.advance_reaction_playback(p,0,0,1700);
        }
        check(moves.names.at(actor.move)==test.move && actor.value(0x3e)==2.f &&
              actor.record==test.record && actor.ticks==test.ticks,
              std::string("Roll exit must retain the consumed grounded record for ")+test.move);
        if(std::string_view(test.move)=="Tech_Recovery_ForReal") {
            check(p.reaction_playback && p.ground_tech_direction && p.hurt_group>=0,
                  "Neutral roll must retain its recovery");
            continue;
        }
        check(!p.reaction_playback && p.hurt_group<0 && !actor.reacting && !p.waking_up && !p.ground_tech_direction,
              std::string("Peacock must regain control on entering ")+test.move);
        check(!actor.frozen_command,std::string("Stale cancel after roll into ")+test.move);
        check(actor.age==unsigned(test.attack) && p.active_normal==(test.attack?int(actor.move):-1) &&
              p.attack_instance==attacks+unsigned(test.attack),
              "Only a direct attack starts an attack instance after recovery");
    }
}
void scripted_hit_recovery(Menu& m) {
    m.load_bigband();
    for(bool right:{false,true})for(bool punch:{false,true}) {
        setup(m,"bigband");
        auto& p=m.practice_players[0];
        auto& actor=*p.bigband;
        const auto& moves=m.practice_move_table(p);
        p.practice_x=right?700.f:1000.f;
        m.practice_players[1].practice_x=right?1000.f:700.f;
        p.hurt_facing_right=right;
        p.hurt_group=skullgirls::filia_ground_hurt(p.hurt_height,false);
        const auto entry=m.named_record(moves,"s.HitHigh3");
        check(entry<moves.animations.size(),"Big Band standing recovery missing");
        auto& hit=m.start_victim_reaction(p,actor.state,entry);
        hit.rescan_immediate_links=true;
        hit.state.variables[0x1b]=1.f;
        hit.state.variables[0x38]=right?1.f:-1.f;
        hit.state.variables[0x3e]=1.f; // Stale airborne support from the preceding launch.
        hit.state.variables[0x35]=4.f;
        p.hurt_hold=4;
        p.practice_right=right;p.practice_left=!right;
        for(unsigned frame=0;frame<5;++frame) {
            check(bool(p.reaction_playback),"Big Band must retain the last hitstun record before recovery");
            if(frame==4&&punch)p.pressed_punches=p.held_attack_buttons=4;
            m.advance_reaction_playback(p,0,0,1700);
        }
        check(!p.reaction_playback && p.hurt_group<0 && !actor.reacting && !p.waking_up && !p.ground_tech_direction,
              "Ordinary hitstun must return control even without a wake-up or roll");
        check(moves.names.at(actor.move)==(punch?"s.HP":"WalkFwd") && actor.value(0x3e)==2.f &&
              actor.record==2 && actor.ticks==(punch?0u:2u) && actor.age==unsigned(punch) &&
              p.active_normal==(punch?int(actor.move):-1),
              "An ordinary recovery must honor current support and retain its first action tick");
    }
}
void scripted_slide_recovery(Menu& m) {
    // Eliza can exit a slide through Wakeup_Faceup_Recovery without
    // the immediate rescan used by a regular impact or a tech roll.
    m.load_eliza();
    // Recovery starts on tick 1, HK on tick 2. Negative delays hold
    // the button (-2) or release it without tapping again (-1).
    struct Tap { int delay, follow; };
    const Tap taps[]{{-2,0},{-1,0},{2,0},{17,0},{20,27},{24,27},{26,28}};
    for(bool right:{false,true})for(const auto& tap:taps) {
        setup(m,"eliza");
        auto& p=m.practice_players[0];
        auto& actor=*p.eliza;
        const auto& moves=m.practice_move_table(p);
        p.practice_x=right?500.f:1200.f;
        m.practice_players[1].practice_x=right?1500.f:200.f;
        actor.facing_right=right;
        p.hurt_facing_right=right;
        p.hurt_group=skullgirls::filia_ground_hurt(p.hurt_height,false);
        p.heavy_reaction=skullgirls::HeavyReaction::sliding;
        p.reaction_code=9;
        const auto entry=m.named_record(moves,"Wakeup_Faceup_Recovery");
        check(entry<moves.animations.size(),"Eliza face-up recovery missing");
        auto& hit=m.start_victim_reaction(p,actor.state,entry);
        // In Challenge 23 a hitstop cancel can survive the attack being interrupted.
        actor.frozen_command=m.named_record(moves,"s.HK_2nd");
        hit.rescan_immediate_links=false;
        hit.state.variables[0x1b]=1.f;
        hit.state.variables[0x38]=right?1.f:-1.f;
        hit.state.variables[0x3e]=2.f;
        m.advance_reaction_playback(p,0,0,1700);
        check(p.reaction_playback && p.waking_up && actor.move==entry,
              "Slide must stay in wake-up before the command");
        const auto attacks=p.attack_instance;
        p.practice_right=right;p.practice_left=!right;
        p.pressed_kicks=4;p.held_attack_buttons=32;
        m.advance_reaction_playback(p,0,0,1700);
        check(!p.reaction_playback && p.hurt_group<0 && !p.waking_up &&
              moves.names.at(actor.move)=="s.HK" && p.active_normal==int(actor.move) &&
              !actor.frozen_command && actor.age==1 && p.attack_instance==attacks+1 &&
              actor.record==2 && actor.ticks==2,
              "Eliza must control her standing heavy kick on the first tick after a slide");
        int follow=0;
        for(int tick=3;tick<=30;++tick) {
            const unsigned held=(tap.delay==-2 || tick==2+tap.delay)?32u:0u;
            p.pressed_kicks=(held&~p.held_attack_buttons)>>3;
            p.held_attack_buttons=held;
            m.tick_eliza(p,m.practice_players[1].practice_x,0,1700,true);
            if(tick==3)
                check(moves.names.at(actor.move)=="s.HK" && actor.age==2 && actor.record==2 && actor.ticks==1,
                      "Eliza must continue her whiff without replaying an interrupted cancel");
            if(moves.names.at(actor.move)=="s.HK_2nd") { follow=tick;break; }
        }
        check(follow==tap.follow,"Unexpected standing HK follow-up for tap delay "+std::to_string(tap.delay));
    }
}
void opera_after_throw(Menu& m) {
    for(bool right:{false,true})for(bool active:{false,true}) {
        setup(m,"squigly");
        auto& victim=m.practice_players[1];
        victim.set_meter(200);
        victim.squigly->state.bits[20]=active;
        auto captured=m.capture_state_for(victim);
        captured.variables[0xb0]=3;captured.variables[0x5d]=8;
        captured.variables[0x35]=60;captured.variables[0x38]=right?1.f:-1.f;
        victim.jump_height=20;
        m.release_scripted_victim(victim,captured);
        for(unsigned n=0;n<1200&&victim.reaction_playback;++n)
            m.advance_reaction_playback(victim,1,0,1700);
        check(!victim.reaction_playback,"Squigly must recover from the throw exit");
        const auto step=[&](bool down,bool back,unsigned kicks) {
            victim.practice_down=down;
            victim.practice_left=back&&right;victim.practice_right=back&&!right;
            victim.pressed_kicks=kicks;victim.held_attack_buttons=kicks<<3;
            m.tick_squigly(victim,right?1600.f:100.f,0,1700,right);
        };
        for(unsigned i=0;i<8;++i)step(false,false,0);
        step(true,false,0);step(true,true,0);step(false,true,6);
        const auto move=victim.squigly->move;
        check((move>=282&&move<=285)==!active,
            "After a throw only an active Battle Opera note prevents another Opera. Got "+m.squigly_assets.names.at(move));
    }
}
void reactions(Menu& m,std::string_view name){
    struct Case{unsigned exit,reaction;const char* expected;};
    for(const auto test:{Case{1,10,"Hit_Crumple"},Case{1,9,"Sliding_Loop"},
        Case{3,8,"Hit_Wallbounce_ImmediateBounceOK"},Case{4,0,"OnFloor_Back_Impact_ForReal"},
        Case{5,0,"OnFloor_Front_Impact_ForReal"},Case{3,0,"j.HitMid1"}})for(bool facing:{false,true}){
        setup(m,name);auto& victim=m.practice_players[1];
        const auto entry=m.capture_state_for(victim);
        check(entry.variables[0x9e]==0 && entry.variables[0x9f]==0 && entry.bits[20]==(name!="squigly"),
            "Capture entry must execute the victim's Throw_Stun script and preserve the character's flags");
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
        scripted_roll_recovery(*menu);
        scripted_hit_recovery(*menu);
        scripted_slide_recovery(*menu);
        handoffs(*menu);
        opera_after_throw(*menu);
        for(auto name:{"filia","squigly","parasoul"})reactions(*menu,name);
        std::cout<<"Original throw exit dispatch, both facings, interruption and state restore passed\n";
    }catch(const std::exception& error){std::cerr<<error.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
