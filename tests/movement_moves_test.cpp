#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iomanip>
#include <iostream>
#include <map>
namespace {
void check(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
#include "combat_fixture.inc"

void load(Menu& m,const std::string& name,bool simulation) {
    m.controls_profile.migrate_preview_layout(); // Guard fixtures use the preview P2 keyboard bindings.
    if(simulation) {
        load_combat_data(m,"filia");
        if(name=="marie")load_combat_data(m,"bigband");
        if(name!="filia")load_combat_data(m,name);
    } else {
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
    }
    m.fighters[0]=m.fighters[1]={character(name)};m.locked_colors[0]=m.locked_colors[1]={0};
    m.practice_width=1700;m.practice_height=900;m.practice_floor=145;m.practice_starts={400,1300};
    m.reset_practice();
}

// Visit the base record and conditional descriptors. The reference
// evaluator runs the same hit scripts and converts their position writes.
void positions(Menu& m,const std::string& name) {
    m.reset_practice();
    auto& a=m.practice_players[0];
    auto& d=m.practice_players[1];
    const auto& table=m.practice_move_table(a);
    for(unsigned move=0;move<table.animations.size();++move) {
        const auto& frames=table.animations[move];
        for(unsigned i=0;i<frames.size();++i) {
            const auto& frame=frames[i];
            for(unsigned v=0;v<=frame.variants.size();++v) {
                const auto& hit=v ? frame.variants[v-1].hit : frame.hit;
                if(!hit || (!Menu::positions_victim(hit->scripts[0]) && !Menu::positions_victim(hit->scripts[1])))continue;
                for(int sign:{1,-1})for(int j=0;j<5;++j) {
                    a.practice_x=1875.5f;a.jump_height=j==3?420.25f:j==4?201.5f:48.25f;
                    auto& owner=m.native_fighter_state(a);
                    owner.variables[0x38]=float(sign);owner.variables[0xa8]=float(j%2);
                    d.practice_x=a.practice_x+sign*(j==4?476.5f:208.75f);
                    d.jump_height=j==0?0.f:j==1?48.125f:j==2?352.f:92.5f;
                    d.jump_velocity=j?9.f:0.f;
                    const float x=d.practice_x,y=d.jump_height;
                    const auto reaction=m.point_hit_reaction(*hit,a,d);
                    std::cout<<"P "<<name<<' '<<move<<' '<<i<<' '<<v<<' '<<sign<<' '<<j<<' '
                             <<a.practice_x<<' '<<a.jump_height<<' '<<x<<' '<<y<<' '
                             <<d.practice_x<<' '<<d.jump_height<<' '<<reaction.horizontal<<' '
                             <<reaction.upward<<' '<<reaction.stop<<' '<<reaction.stun<<'\n';
                }
            }
        }
    }
}

// Run a real three-bar command from both slots. The detailed replay
// samples the target before contact can replace the attacker's relation.
void legion(Menu& m,const std::string& name) {
    m.local_versus=true;m.practice_width=4800;m.practice_height=2300;m.practice_floor=64;
    if(name!="double")load_combat_data(m,"double");
    m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    std::cout<<std::setprecision(9);
    for(int side:{0,1})for(bool right:{true,false})for(int setup=0;setup<5;++setup) {
        const int sign=right?1:-1;
        const bool block=setup==3,edge=setup==1,jumping=setup==2;
        const float x=edge?(right?4370.f:430.f):2300.f;
        m.fighters[side]={character("double")};m.fighters[1-side]={character(name)};
        m.practice_starts[side]=x;m.practice_starts[1-side]=x+sign*(setup==4?980:270);
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& f=m.practice_players[side];auto& a=*f.double_actor;auto& d=m.practice_players[1-side];
        f.tension=3;a.facing_right=right;
        for(int t=0;t<6;++t)m.practice_tick();
        int last=0,recovered=-1,free=-1,first=-1,tele=0,paid=-1;
        float peak=0;
        bool guarded=false,connected=false;
        unsigned forms=0;
        const bool detail=name=="parasoul" && side==0;
        std::cout<<"C "<<name<<' '<<side<<' '<<right<<' '<<setup<<'\n';
        for(int t=-2;t<1200;++t) {
            m.practice_keys_held[side]=t==-2?4:t==-1?(right?5:6):t==0?((3<<4)|(right?1:2)):0;
            m.practice_keys_held[1-side]=block?(right?2:1):jumping&&t==-2?8:0;
            const bool stopped=f.hit_stop!=0;
            const float x0=f.practice_x,y0=f.jump_height;
            const auto target=detail && a.morphing()?m.effect_parent_state(d,true):skullgirls::FoitScriptState{};
            m.practice_tick();
            if(t<0)continue;
            if(f.exact_meter()==0 && paid<0)paid=t;
            if(first<0)peak=std::max(peak,d.jump_height);
            if(a.morphing()&&!stopped) {
                last=std::max(int(a.move),last);
                if(first<0&&a.value(3)>0)first=t;
                if(a.move==189){connected|=a.value(1)>0;guarded|=a.value(2)>0;}
                if(a.move>=191 && (a.move%2))forms|=1u<<((a.move-191)/2);
                if(a.move>=192 && !(a.move%2))++tele;
                if(detail) {
                    std::cout<<"T "<<t<<' '<<x0<<' '<<y0<<' '<<a.move<<' '<<a.record<<' '<<a.ticks<<' '<<a.pose;
                    for(int slot:{1,2,0x38,0x9e,0x9f,0xa0,0xa1,0xa4,0xa8})std::cout<<' '<<a.value(slot);
                    if(a.move>=191)
                        for(int slot:{0x36,0x38,0x40,0x9e,0x9f,0xa0,0xa1})std::cout<<' '<<target.variables[slot].value_or(0);
                    std::cout<<'\n';
                }
            }
            if(t>4 && a.move==21 && recovered<0)recovered=t;
            if(recovered>=0 && d.hurt_group<0 && !d.blockstun && !d.reaction_playback){free=t;break;}
        }
        check(recovered>=0 && free>=recovered && paid==4,name+" morph payment or recovery");
        check(!jumping || peak>0,name+" jump was not active before the opening hit");
        check(guarded==block && (setup!=4 || first<0),name+" unexpected block or contact");
        if(connected) {
            check(last==217 && forms==0x3fff && tele==145 && m.hud_stats[side].damage>0,
                  name+" dropped Nightmare Legion at move "+std::to_string(last));
        } else {
            check((block || jumping || setup==4) && !forms && !tele && !m.hud_stats[side].damage,
                  name+" whiff or guard incorrectly started the morphs");
        }
        std::cout<<"F "<<last<<' '<<m.hud_stats[side].damage<<' '<<first<<' '<<recovered<<' '<<free
                 <<' '<<tele<<' '<<paid<<' '<<forms<<' '<<connected<<' '<<guarded<<' '<<peak<<'\n';
    }
}

// Slot 23 belongs to the entity, including while a direction is repeated.
// Check state across many turns, a side switch, idle gaps and rejected inputs.
void rotation_counter() {
    skullgirls::CerebellaPlayback actor;
    std::uint32_t seed=0x4a3810u;
    for(int i=0;i<4096;++i) {
        seed=seed*1664525u+1013904223u;
        const int direction=i<80 ? i%8 : i<160 ? 7-i%8 : int((seed>>16)%9);
        actor.facing_right=(i/37)%2==0;
        actor.sample(direction,0,0,true,5);
        check(std::abs(actor.value(0x23))<=48,"Rotation saturation");
        if(i==72 || i==159)check(std::abs(actor.value(0x23))==48,"Long rotation must saturate");
        std::cout<<"S "<<i<<' '<<direction<<' '<<actor.facing_right<<' '<<actor.rotation_time
                 <<' '<<actor.rotation_steps<<' '<<actor.rotation_direction<<' '<<actor.value(0x23)<<'\n';
    }
}

void rotation_commands(Menu& m, const std::string& name) {
    m.local_versus=true;
    const bool bella=name=="cerebella",umbrella=name=="umbrella";
    const unsigned source=bella?20:21;
    const unsigned target=bella?218:name=="beowulf"?254:umbrella?253:168;
    const unsigned cost=bella?1:name=="beowulf"?3:umbrella?0:5;
    const auto& table=m.practice_move_table(m.practice_players[0]);
    if(bella)rotation_counter();
    for(bool right:{false,true})for(bool reverse:{false,true})for(unsigned shortfall=0;shortfall<=(cost?1u:0u);++shortfall) {
        const unsigned meter=cost-shortfall;
        // Isolate the command predicates from competing normals, movement
        // and jumps. Tap the two buttons together or up to four ticks apart.
        for(int route=0;route<6;++route)for(int delay=0;delay<=10;++delay)for(int split=-4;split<=4;++split) {
            skullgirls::CerebellaPlayback actor;
            actor.facing_right=right;actor.start(source);
            std::string path=route==0?"0246":route==1?"0123456":route==2?"0245":
                             route==3?"02426":route==4?"046": "0246";
            if(reverse)for(char& key:path)key=char('0'+((4-(key-'0'))&7));
            path.append(delay,route==5?path.back():'8');
            if(path.size()<5)path.insert(0,5-path.size(),'8');
            for(int t=1-int(path.size());t<=0;++t) {
                const unsigned press=(t==std::min(0,split)?1u:0u)|(t==std::min(0,-split)?8u:0u);
                actor.sample(path[int(path.size())-1+t]-'0',press,press,true,meter);
            }
            const auto match=actor.transition(table,source,[&](unsigned id){return id==target;})==target;
            if(!split) {
                const bool expected=meter>=cost && (route<2?delay<9:route==5 && delay<6);
                check(match==expected,name+" rotation threshold, timeout or meter");
            }
            std::cout<<"R "<<name<<' '<<right<<' '<<reverse<<' '<<meter<<' '<<route<<' '<<delay
                     <<' '<<split<<' '<<actor.value(0x23)<<' '<<match<<'\n';
        }
        for(int side:{0,1})for(int gap:{0,1,9}) {
            m.practice_starts[side]=right?400.f:1300.f;
            m.practice_starts[1-side]=right?1300.f:400.f;
            m.practice_keys_held={};m.practice_attack_edges={};m.practice_keys_previous={};
            m.reset_practice();m.practice_presentation={};
            auto& f=m.practice_players[side];auto& a=*f.scripted();f.tension=meter;
            a.facing_right=right;for(int i=0;i<6;++i)m.practice_tick();
            for(int t=0;t<=3+gap;++t) {
                const unsigned keys=t>3?0u:t==1?4u:t==3?8u:(t==0)==(right!=reverse)?2u:1u;
                m.practice_keys_held[side]=keys|(t==3+gap?9u<<4:0u);m.practice_tick();
            }
            const bool accepted=!shortfall && gap<9;
            check((a.move==target)==accepted,name+" circular motion, live controls");
            if(!accepted || !cost)continue;
            bool freeze=false;
            for(int t=0;t<540 && f.scripted_attacking();++t) {
                m.practice_keys_held[side]=0;m.practice_tick();freeze|=m.practice_super_frozen();
            }
            check(freeze && f.exact_meter()==0 && !f.scripted_attacking() && !a.captured_target &&
                  !m.hud_stats[side].damage,name+" circular motion whiff spends meter and recovers");
        }
    }
}

void revival_trials(Menu& m,const std::string& name) {
    if(name!="valentine")load_combat_data(m,"valentine");
    m.local_versus=true;
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    for(int side:{0,1})for(bool right:{false,true})for(unsigned chord:{18u,36u})
    for(int layout=0;layout<4;++layout) {
        m.fighters[side]={character(name),character(name),character("valentine")};
        m.fighters[1-side]={character("filia")};
        m.locked_colors[side]={0,0,0};m.locked_colors[1-side]={0};
        const float sign=right?1.f:-1.f;
        m.practice_starts[side]=1875.f;m.practice_starts[1-side]=1875.f+sign*850;
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& team=m.practice_teams[side];auto& f=m.practice_players[side];
        // Make the first, second, both or neither teammate reachable. One
        // teammate fell face up and the other fell face down.
        for(unsigned slot=0;slot<2;++slot) {
            f.practice_x=1875.f+sign*((layout&(1<<slot))?100.f:-850.f);
            f.heavy_reaction=slot?skullgirls::HeavyReaction::sweep:skullgirls::HeavyReaction::back_knockdown;
            m.hud_stats[side].reset_life(0);
            m.tag_practice_fighter(side,slot+1,Menu::PracticeTag::Kind::knockout);
            check(team.fallen[slot]&&!team.fallen[slot]->hurt.empty(),name+" fallen hurt boxes");
        }
        f.practice_x=1875.f;f.tension=5;auto& a=*f.valentine;a.facing_right=right;
        for(int t=0;t<6;++t)m.practice_tick();
        int spent=-1,first=-1,saved=-1,restored=-1,done=-1,stop=-1;
        unsigned expected_life=0;
        std::ostringstream sample;
        const auto boxes=[&](float x,bool facing,unsigned pose,const auto& rects) {
            sample<<' '<<x<<' '<<facing<<' '<<pose<<' '<<rects.size();
            for(const auto& rect:rects)for(auto edge:rect)sample<<' '<<edge;
        };
        for(int t=-2;t<180;++t) {
            const unsigned back=right?1u:2u;
            m.practice_keys_held[side]=t==-2?4u:t==-1?4u|back:t==0?back|(chord<<4):0u;
            m.practice_tick();
            if(t==0)check(a.move==250 && a.value(0xa8)==float(chord==36),name+" AED command");
            if(t<0)continue;
            if(f.exact_meter()==0 && spent<0)spent=t;
            if(a.move==250 && a.hit && a.hit->height==16 && first<0) {
                first=t;
                boxes(f.practice_x,a.facing_right,a.pose,m.valentine_assets.sprites.at(a.pose-1).box_groups[0]);
                for(unsigned slot=0;slot<2;++slot) {
                    check(bool(team.fallen[slot]),name+" missing reserve");
                    const auto& p=team.fallen[slot]->playback;
                    boxes(p.x,p.facing_right,p.pose,team.fallen[slot]->hurt);
                }
            }
            if(saved<0 && (team.health[0].life || team.health[1].life)) {
                saved=team.health[0].life?0:1;restored=t;
                check(bool(team.fallen[saved]),name+" missing recovery state");
                stop=int(team.fallen[saved]->playback.hit_stop);
                expected_life=unsigned(team.fallen[saved]->playback.defaults.variables[0x40].value()/3.f);
            }
            if(!a.attacking()) {done=t;break;}
        }
        check(first==75 && spent>=0 && done>=0 && !team.tag && team.active_slot==2 &&
              f.exact_meter()==0 && !m.hud_stats[side].damage,name+" AED timing");
        const int preferred=chord==18?1:0;
        const int wanted=layout&(1<<preferred)?preferred:layout?1-preferred:-1;
        check(saved==wanted && (!team.health[0].life || !team.health[1].life) &&
              (saved<0 || (restored==first+(wanted!=preferred) && stop==25 &&
              team.health[saved].life==expected_life &&
              team.health[saved].recoverable_life==team.health[saved].life)),name+" AED target and health");
        std::cout<<"A "<<name<<' '<<side<<' '<<right<<' '<<chord<<' '<<layout<<' '<<spent<<' '<<first<<' '
                 <<restored<<' '<<saved<<' '<<stop<<' '<<done<<' '<<team.health[0].life<<' '<<team.health[1].life
                 <<sample.str()<<'\n';
    }
}

void fukua_throw(Menu& m,const std::string& name) {
    std::cout<<std::setprecision(9);
    if(name!="fukua")load_combat_data(m,"fukua");
    // Run both player slots with Fukua on either side of each grounded opponent.
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.training_options.clear();m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    for(int side:{0,1})for(bool right:{true,false}) {
        m.fighters[side]={character("fukua")};m.fighters[1-side]={character(name)};
        m.practice_starts[side]=1875.f;m.practice_starts[1-side]=1875.f+(right?120.f:-120.f);
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& f=m.practice_players[side];auto& a=*f.fukua;auto& d=m.practice_players[1-side];
        f.tension=5;d.tension=0;a.facing_right=right;
        const auto& stats=m.hud_stats[side];
        for(int i=0;i<6;++i)m.practice_tick();
        int grabbed=-1,released=-1,armed=-1,pop=-1,big=-1,done=-1,free=-1,debit=-1;
        float high=0,v=0,scale=0,dx=0,up=0;unsigned damage=0,hits=0,entry=0;
        bool frozen=false;
        int low=-1,restored=-1;float height=0;
        // Tick zero is up plus LP+LK, after forward, down, back.
        for(int t=-3;t<402;++t){
            m.practice_keys_held[side]=t==-3?right?2u:1u:t==-2?4u:t==-1?right?1u:2u:t==0?8u|(9u<<4):0u;
            m.practice_tick();
            if(t==0)entry=a.move;
            if(t<0)continue;
            if(f.exact_meter()==0 && debit<0)debit=t;
            if(m.practice_super_frozen())frozen=true;
            if(a.captured_target && grabbed<0)grabbed=t;
            if(grabbed>=0 && !a.captured_target && released<0){released=t;up=d.jump_height;}
            if(t>=released && released>=0 && pop<0){high=std::max(high,d.jump_height);v=std::max(v,d.jump_velocity);}
            for(const auto& e:m.practice_effects)if(e.side==side && e.root==&m.fukua_assets){
                if(e.table==&m.fukua_assets.children[0] && armed<0)armed=t;
                if(e.table==&m.fukua_assets.children[1] && e.hit_resolved && e.hit) {
                    if(e.hit->damage==0&&pop<0)pop=t;
                    if(e.hit->damage && big<0){big=t;dx=(d.practice_x-f.practice_x)*(right?1:-1);}
                }
            }
            if(f.jump_height<0) {if(low<0)low=t;height=std::min(height,f.jump_height);}
            else if(low>=0 && restored<0)restored=t;
            if(released>=0&&pop<0) {
                check(bool(d.reaction_playback),name+" missing throw reaction");
                std::cout<<"Y "<<t<<' '<<d.jump_height<<' '<<d.jump_velocity<<' '<<d.reaction_playback->x<<' '<<d.practice_x<<'\n';
            }
            if(stats.damage>damage){damage=stats.damage;hits=stats.hits;}
            if(damage)scale=std::max(scale,m.native_fighter_state(d).variables[0x53].value_or(0.f));
            if(grabbed>=0 && !a.attacking() && done<0)done=t;
            if(grabbed>=0 && !a.captured_target && d.hurt_group<0 && !d.reaction_playback && d.jump_height==0 && free<0)free=t;
        }
        check(entry==168 && frozen && debit==5 && grabbed==61 && low==84 && height==-38.f &&
              released==86 && armed==110 && restored==118 && done==222,name+" five-bar catch timing");
        check(pop>armed && big==pop+4 && damage==3000 && hits==2 && scale==2 && dx>0 &&
              d.exact_meter()==16.25f && free>done && !a.captured_target && !d.reaction_playback &&
              d.throw_phase==Menu::PracticeFighter::ThrowPhase::none,name+" landing and recovery");
        std::cout<<"T "<<name<<' '<<side<<' '<<right<<' '<<entry<<' '<<debit<<' '<<frozen<<' '<<grabbed<<' '
                 <<released<<' '<<up<<' '<<high<<' '<<v<<' '<<armed<<' '<<pop<<' '<<big<<' '<<damage<<' '
                 <<hits<<' '<<scale<<' '<<dx<<' '<<d.exact_meter()<<' '<<done<<' '<<free<<' '<<low<<' '
                 <<restored<<' '<<height<<'\n';
    }
}

// The first quarter-circle HP comes from live input. A fixed second HP
// on tick 30 lets the same sweep exercise the third shot independently.
void bang_controls(Menu& m) {
    m.local_versus=true;
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.training_options.clear();m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    for(int side:{0,1})for(bool right:{true,false})for(int defense=0;defense<3;++defense) {
        m.fighters[side]={character("peacock")};m.fighters[1-side]={character("filia")};
        m.locked_colors[0]=m.locked_colors[1]={0};
        m.practice_starts[side]=right?1615.f:2135.f;
        m.practice_starts[1-side]=right?2135.f:1615.f;
        const unsigned forward=right?2u:1u;
        for(int which=0;which<2;++which)for(bool hold:{false,true})for(int age=0;age<=52;++age) {
            m.practice_keys_held={};m.practice_attack_edges={};m.practice_keys_previous={};
            m.reset_practice();m.practice_presentation={};
            auto& f=m.practice_players[side];auto& a=*f.peacock;
            a.facing_right=right;
            for(int i=0;i<6;++i)m.practice_tick();
            std::array<int,3> moves{-1,-1,-1},shots{-1,-1,-1};
            std::uint64_t last=0;
            int count=0,done=-1,pulse=which*30+age;
            int open=-1,close=-1;
            const auto& stats=m.hud_stats[side];
            for(int t=-2;t<=which*30+55;++t) {
                unsigned keys=t==-2?4u:t==-1?4u|forward:t==0?forward:0;
                if(t==0 || (which && t==30) || t==pulse || (hold && t>pulse))keys|=64u;
                m.practice_keys_held[side]=keys;
                m.practice_keys_held[1-side]=defense==1?forward:defense==2&&t>=9&&t<14?8u:0;
                m.practice_tick();
                if(t<0)continue;
                if(t==33)check(stats.hits==unsigned(defense==0) && stats.blocked_hits==unsigned(defense==1),
                    "First Bang must hit, be guarded or miss the jumping opponent");
                if(t==0)check(a.move==167,"Quarter circle HP must start Bang");
                if(a.move>=167 && a.move<=169) {
                    if(moves[a.move-167]<0)moves[a.move-167]=t;
                    if(a.move==167+which) {
                        if(open<0 && a.value(0xa8))open=t;
                        if(open>=0 && !a.value(0xa8) && close<0)close=t;
                    }
                } else if(done<0)done=t;
                for(const auto& e:m.practice_effects) {
                    if(e.side!=side || e.table!=&m.peacock_assets.children[22] || e.move!=0 || e.entity_id<=last)continue;
                    check(count<3,"Extra Bang shot");last=e.entity_id;shots[count++]=t;
                }
            }
            // The native eight-tick buffer includes the opening marker.
            const bool accepted=age>=(which?8:20) && age<=(which?35:46);
            const int expected=accepted?std::max(pulse,which?46:28):-1;
            check(moves[1+which]==expected && shots[1+which]==(accepted?expected+6:-1),"Bang follow-up timing");
            std::cout<<"B "<<side<<' '<<right<<' '<<defense<<' '<<which<<' '<<hold<<' '<<age;
            for(int v:moves)std::cout<<' '<<v;
            for(int v:shots)std::cout<<' '<<v;
            std::cout<<' '<<done<<' '<<open<<' '<<close<<' '<<stats.hits<<' '<<stats.blocked_hits<<'\n';
        }
    }
}

// The target is out of range. Contact would open different links.
// Two fixed presses start the later links of Painwheel's f.HK string.
void normal_repeats(Menu& m,const std::string& name) {
    m.local_versus=true;
    m.training_options.clear();m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    const bool pain=name=="painwheel";
    const unsigned button=pain?512u:64u;
    const std::array<unsigned,4> order=pain?std::array<unsigned,4>{120,122,123,124}:std::array<unsigned,4>{122,123,0,0};
    for(int side:{0,1})for(bool right:{true,false}) {
        m.fighters[side]={character(name)};m.fighters[1-side]={character("filia")};
        m.practice_starts[side]=right?1375.f:2375.f;
        m.practice_starts[1-side]=right?2375.f:1375.f;
        const unsigned forward=right?2u:1u;
        for(int depth=0;depth<(pain?3:1);++depth)for(int age=0;age<=51;++age) {
            m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
            m.reset_practice();m.practice_presentation={};
            auto& f=m.practice_players[side];auto& a=*f.scripted();
            a.facing_right=right;
            for(int i=0;i<6;++i)m.practice_tick();
            const int start=depth==0?0:depth==1?24:36;
            int enter=-1,follow=-1,leave=-1,open=-1,close=-1;
            for(int t=0;t<=start+52;++t) {
                const bool tap=t==0 || (depth>=1 && t==24) || (depth==2 && t==36) || t==start+age;
                m.practice_keys_held[side]=(pain&&t==0?forward:0u)|(tap?button:0u);
                m.practice_tick();
                if(t==0)check(a.move==order[0],name+" expected first normal, found "+std::to_string(a.move));
                if(a.move==order[depth]) {
                    if(enter<0)enter=t;
                    if(a.value(0xa8)==1 && open<0)open=t;
                    if(a.value(0xa8)!=1 && open>=0 && close<0)close=t;
                } else if(enter>=0) {
                    leave=t;
                    if(a.move==order[depth+1])follow=t;
                    break;
                }
            }
            const int first=depth==0?20:8, last=pain?first+13:37;
            const bool accepted=age>=first-(pain?2:5) && age<=last;
            check(enter==start && follow==(accepted?start+std::max(first,age):-1),name+" normal follow-up timing");
            check(m.hud_stats[side].damage==0,name+" follow-up unexpectedly hit the idle target");
            std::cout<<"N "<<name<<' '<<side<<' '<<right<<' '<<depth<<' '<<age<<' '<<enter<<' '<<follow<<' '<<leave
                     <<' '<<open<<' '<<close<<'\n';
        }
    }
}

// Repeat normals that use an immediate flag or a per-move variable to
// open the next input window. Exercise all eleven Training Hunger levels.
void repeat_buttons(Menu& m,const std::string& name) {
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    const bool umbrella=name=="umbrella";
    m.local_versus=!umbrella;
    m.training_options.clear();
    m.fighters[0]={character(name)};m.fighters[1]={character("filia")};
    struct Route {unsigned move,button;bool crouch;int prior;};
    std::vector<Route> routes;
    if(name=="valentine")routes={{132,5,false,0},{133,5,false,23},{136,3,true,0}};
    if(name=="eliza")routes={{130,2,false,0},{131,2,false,26},{133,5,false,0}};
    if(name=="annie")routes={{128,2,false,0}};
    if(umbrella)routes={{132,1,false,0}};
    if(name=="marie")routes={{118,0,true,0}};
    for(const auto& route:routes)for(int level=0;level<(umbrella?11:1);++level)for(bool right:{false,true}) {
        m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"},
             {L"Hunger",{},2,"OPT_STR_TRAINING_UMBRELLA_HUNGER_MODE"},
             {L"Level",{},std::size_t(level),"OPT_STR_TRAINING_UMBRELLA_HUNGER_LEVEL"}};
        m.practice_starts=right?std::array<float,2>{1375.f,2375.f}:std::array<float,2>{2375.f,1375.f};
        int first=-1,last=-1;
        for(int age=0;age<=50;++age) {
            m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
            m.reset_practice();m.practice_presentation={};
            auto& a=*m.practice_players[0].scripted();
            a.facing_right=right;
            for(int i=0;i<12;++i)m.practice_tick();
            int enter=-1,exit=-1,next=-1,opened=-1,closed=-1,hunger=-1;
            for(int t=0;t<=route.prior+62;++t) {
                const bool press=t==0 || t==route.prior || t==route.prior+age;
                m.practice_keys_held[0]=(route.crouch?4u:0u)|(press?16u<<route.button:0u);
                m.practice_tick();
                if(a.move==route.move) {
                    if(enter<0) {
                        enter=t;hunger=umbrella?int(a.value(0xab)):0;
                    }
                    const bool ready=name=="annie"?a.value(0xab)>0:a.state.bits[0].value_or(false);
                    if(ready && opened<0)opened=t;
                    if(!ready && opened>=0 && closed<0)closed=t;
                } else if(enter>=0) {
                    exit=t;next=a.move;break;
                } else if(t==route.prior) {next=a.move;break;}
            }
            check(enter==route.prior && exit>=0 && m.hud_stats[0].damage==0,name+" repeated normal setup");
            // A control trial with no second edge gives the opening and
            // closing ticks. A buffered press must take the first one.
            if(age==0) {
                first=opened;
                last=closed<0?exit:closed;
                check(first>enter && last>=first,name+" missing repeat window");
            }
            const int press=route.prior+age;
            const bool chain=age>=2 && press<=last && (name=="marie" || press>=first-5);
            const int branch=umbrella?(hunger==4?135:134):int(route.move+1);
            check(chain?(next==branch && exit==std::max(press,first)):next!=branch,
                  name+" repeat input at "+std::to_string(age));
            std::cout<<"F "<<name<<' '<<route.move<<' '<<level<<' '<<right<<' '<<age<<' '<<hunger
                     <<' '<<enter<<' '<<exit<<' '<<next<<' '<<opened<<' '<<closed<<'\n';
        }
    }
}

// Scenarios 0..3 cover a launch, one jump, two jumps and pulling apart.
// Repeat the three rider paths with the owner on either side of the match.
void camera_trials(Menu& m,const std::string& name) {
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;
    m.training_options.clear();m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    if(name!="parasoul")load_combat_data(m,"parasoul");
    skullgirls::FoitEffectPlayback child;
    child.combat_entity=true;
    std::cout<<std::nounitbuf<<std::setprecision(9);
    for(bool right:{true,false})for(int trial=0;trial<10;++trial) {
        const unsigned side=trial>=7;
        const int scene=trial-side*3;
        const bool rider=scene>=4;
        m.fighters[side]={character(rider?"parasoul":"filia")};
        m.fighters[1-side]={character(name)};
        const float sign=right?1.f:-1.f;
        const float x0=scene==0?1800.f:scene==1?1590.f:scene==2?1615.f:scene==3?855.f:
                       scene==4?1600.f:scene==5?3100.f:225.f;
        const float x=right?x0:3750-x0;
        m.practice_starts={x,x+sign*(scene==0?120:scene==3?1100:400)};
        if(side)std::swap(m.practice_starts[0],m.practice_starts[1]);
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& f=m.practice_players[side];auto& target=m.practice_players[1-side];
        if(auto* a=f.scripted())a->facing_right=right;
        if(auto* a=target.scripted())a->facing_right=!right;
        for(int i=0;i<6;++i)m.practice_tick();
        m.update_practice_camera(true);
        std::cout<<"T "<<name<<' '<<right<<' '<<trial<<'\n';
        bool caught=false,released=false;
        if(rider){f.parasoul->start(217);++f.attack_instance;}
        for(int t=-1;t<(rider?155:100);++t){
            if(t>=0) {
                const float expected=m.practice_horizontal_motion(m.practice_move_table(f),f.practice_x,0,right,1).x;
                m.practice_keys_held[0]=scene==0&&t==0?64u:scene==2&&t<6?8u:scene==3?(right?1u:2u):0;
                m.practice_keys_held[1]=scene==1&&t<6?8u:scene==2&&t<4?8u:scene==3?(right?2u:1u):0;
                m.practice_tick();
                if(rider && !released)check(f.practice_x==expected,name+" Egret moved Parasoul beyond wall correction");
            }
            m.update_effect_view(child);
            const auto v=m.practice_viewport(false);
            check(child.value(0x0f)==v.left && child.value(0x10)==v.right &&
                child.value(0x11)==v.bottom+v.height-m.practice_floor &&
                child.value(0x12)==v.bottom-m.practice_floor,name+" camera edges available to projectile scripts");
            std::cout<<"C "<<t;
            for(int slot=0;slot<2;++slot) {
                const auto& body=m.practice_players[slot];
                std::cout<<' '<<body.practice_x<<' '<<body.jump_height<<' '<<!body.mirror(m.practice_facing_right(slot));
            }
            std::cout<<' '<<m.practice_camera_center<<' '<<m.practice_boundary_center<<' '<<m.practice_camera_zoom
                     <<' '<<m.practice_camera_bottom<<' '<<child.value(0x0f)<<' '<<child.value(0x10)
                     <<' '<<child.value(0x11)<<' '<<child.value(0x12);
            const auto [low,high]=m.practice_horizontal_limits();
            std::cout<<' '<<low<<' '<<high;
            if(rider && !released)for(const auto& e:m.practice_effects) {
                if(e.root!=&m.parasoul_assets || e.table!=&m.parasoul_assets.children[45] ||
                   (!e.captured_target && e.move!=6))continue;
                if(e.captured_target)caught=true;
                else {
                    check(caught && m.hud_stats[side].damage==500,name+" Egret releases after two contacts");
                    check(scene==5 || m.practice_camera_zoom>.9f,name+" Egret released before zoom");
                    released=true;
                }
                int ox=0,oy=0;
                auto pose=target.sprite();
                if(pose && pose<=m.practice_metadata(target).size()) {
                    const auto& sprite=m.practice_metadata(target)[pose-1];
                    for(auto& pt:sprite.points)if(pt.name==skullgirls::category_hash("Shoulder")) {
                        ox=pt.position[0]-sprite.origin[0];
                        oy=pt.position[1]-sprite.origin[1];
                    }
                }
                std::cout<<' '<<e.captured_target<<' '<<e.move<<' '<<e.x<<' '<<e.y<<' '<<e.value(0x72)<<' '<<e.value(0x75)<<' '<<e.value(0x76)
                         <<' '<<e.value(0xa3)<<' '<<ox<<' '<<oy<<' '<<e.capture_state.variables[0x38].value_or(1.f)
                         <<' '<<e.capture_state.variables[0xa4].value_or(1.f)<<' '<<e.capture_state.variables[0xa5].value_or(1.f);
                std::cout<<' '<<e.value(0x0d)<<' '<<e.capture_state.variables[0x0d].value_or(0.f)<<' '<<e.value(0xad);
                break;
            }
            std::cout<<'\n';
        }
        if(rider)check(caught && released,name+" missing Egret carry or release");
    }
}

void air_inputs(Menu& m,const std::string& name) {
    m.local_versus=true;
    m.fighters[1]={character("filia")};
    m.practice_width=3750;m.practice_height=1600;m.practice_floor=64;
    const auto& table=m.ai_character_table(name);
    for(bool right:{false,true})for(int direction:{0,1,-1}) {
        // Leave room for backward travel without reaching the camera edge.
        const float gap=direction<0 ? 300.f : 499.75f;
        m.practice_starts={1875.f+(right?-gap:gap),1875.f+(right?gap:-gap)};
        m.practice_keys_held={};m.practice_attack_edges={};m.practice_keys_previous={};
        m.reset_practice();m.practice_presentation={};
        auto& f=m.practice_players[0];
        const auto step=[&](unsigned key=0) {m.practice_keys_held[0]=key;m.practice_tick();};
        step();
        const unsigned horizontal=direction?((direction>0)==right?2u:1u):0u;
        for(unsigned t=0;t<18 && f.jump_height<=0;++t)step(8|horizontal);
        check(f.jump_height>0,name+" takeoff");
        for(int h:{130,40}) {
            for(unsigned t=0;t<120 && (f.jump_velocity>=0 || f.jump_height>h);++t)step();
            check(f.jump_height>0 && f.jump_velocity<0,name+" descending");
            const auto saved=std::make_unique<Menu::NetplayState>(m.capture_netplay_state());
            for(int b=0;b<6;++b) {
                m.load_netplay_state(*saved);
                int contact=-1;
                for(int t=0;t<125;++t) {
                    const auto* before=f.scripted();
                    const float x=f.practice_x,y=f.jump_height,vy=f.jump_velocity;
                    const float vx=before?(before->facing_right?1:-1)*before->value(0x9e):f.jump_horizontal;
                    step(t==0?(16u<<b):0);
                    const auto* a=f.scripted();
                    const int move=a?int(a->move):f.active_normal>=0?int(skullgirls::filia_foit_normals[f.active_normal]):-1;
                    if(t==0) {
                        check(move>=0 && table.names.at(move).find("j.")==0,name+" missing jumping attack");
                        if(name=="filia" && b==5)
                            check(f.jump_height==y+9.f && f.jump_velocity>0,"Filia heavy kick launch");
                    }
                    if(contact<0 && f.ground_clearance()<=0 && f.jump_velocity<=0)contact=t;
                    const int elapsed=contact<0?-1:t-contact;
                    const bool locked=a?table.names[move].find("JumpLand_NoBlocking")==0:f.attack_landing;
                    const bool recovery=a?table.names[move].find("JumpLand_Recovery")==0:f.landing && !f.attack_landing;
                    const int record=a?int(a->record):int(f.normal_frame);
                    int guard=-1;
                    if(elapsed>0) {
                        // Probe a high hit, then restore the unblocked sequence.
                        // Annie's heavy kick has its own landing. Her medium
                        // kick can reach the floor with its landing link closed.
                        const bool delayed=name=="annie" && b==4 && h==130;
                        const bool separate=delayed || (name=="annie" && b==5);
                        if(separate)check(move==(delayed?147:151),"Annie landing branch");
                        else {
                            check(locked==(elapsed<=2) && recovery==(elapsed==3),name+" landing window");
                            check(f.jump_height==0 && f.ground_offset()==0,name+" ground offset carried into recovery");
                        }
                        const auto resume=std::make_unique<Menu::NetplayState>(m.capture_netplay_state());
                        f.practice_left=right;f.practice_right=!right;
                        guard=int(m.practice_guard(1,{0,10,3,1},right));
                        m.load_netplay_state(*resume);
                        check(guard==int(recovery),name+" guard on landing tick "+std::to_string(elapsed));
                    }
                    std::cout<<std::setprecision(9)<<name<<' '<<right<<' '<<direction<<' '<<h<<' '<<b<<' '<<t
                        <<' '<<x<<' '<<y<<' '<<vx<<' '<<vy<<' '<<f.practice_x<<' '<<f.jump_height<<' '<<f.jump_velocity
                        <<' '<<f.ground_offset()<<' '<<move<<' '<<record<<' '<<f.sprite()
                        <<' '<<elapsed<<' '<<locked<<' '<<recovery<<' '<<guard<<'\n';
                    if(elapsed==3)break;
                }
                check(contact>=0,name+" eventual floor contact");
            }
            m.load_netplay_state(*saved);
        }
    }
}

void projectile_flights(Menu& m,const std::string& name) {
    m.fighters[0]={character(name)};m.fighters[1]={character("filia")};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;
    const bool peacock=name=="peacock";
    const auto& root=peacock?m.peacock_assets:m.parasoul_assets;
    std::cout<<std::setprecision(9);
    for(bool right:{true,false})for(int style:{0,1,2,3})for(unsigned move:{167u,189u,193u,197u,210u,211u,212u}) {
        if(peacock!=(move<210))continue;
        const unsigned child=move>=210?32:move==167?22:move==189?28:move==193?29:30;
        const float gap=style==0?520:style==1?1120:style==2?740:970;
        const float sign=right?1.f:-1.f;
        const float x0=style==0?1615.f:style==1?1281.25f:style==2?153.5f:2666.75f;
        const float start=right?x0:3750.f-x0;
        m.practice_starts={start,start+sign*gap};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        m.practice_stage_tick=49;
        auto& owner=m.practice_players[0];auto& target=m.practice_players[1];
        auto& actor=*owner.scripted();
        actor.facing_right=right;
        for(int t=0;t<6;++t)m.practice_tick();
        actor.start(move);++owner.attack_instance;
        bool launched=false;
        std::cout<<"T "<<move<<' '<<child<<' '<<right<<' '<<style<<'\n';
        for(int t=0;t<260;++t) {
            const float px=owner.practice_x,py=owner.jump_height,opponent=target.practice_x;
            m.practice_tick();
            auto it=std::find_if(m.practice_effects.begin(),m.practice_effects.end(),[&](const auto& e){
                return e.root==&root && e.table==&root.children.at(child);
            });
            if(it==m.practice_effects.end()) {
                if(launched)break;
                continue;
            }
            const auto& e=*it;
            if(!launched) {
                launched=true;
                std::cout<<"S "<<t<<' '<<actor.move<<' '<<px<<' '<<py<<' '<<actor.value(0xa4)<<' '<<actor.value(0xa5)<<'\n';
            }
            std::cout<<"E "<<t<<' '<<e.move<<' '<<e.record<<' '<<e.x<<' '<<e.y<<' '<<e.value(0x9e)<<' '<<e.value(0x9f)
                     <<' '<<e.value(0x36)<<' '<<e.value(0x37)<<' '<<e.value(0x8e)<<' '<<e.value(0x3b)<<' '<<e.value(0x38)
                     <<' '<<e.value(0x0f)<<' '<<e.value(0x10)<<' '<<opponent<<' '<<m.hud_stats[0].damage<<'\n';
            if(m.hud_stats[0].damage)break;
        }
        check(launched,name+" failed to shoot "+std::to_string(move));
    }
}

void george_reactions(Menu& m,const std::string& name) {
    if(name!="peacock")load_combat_data(m,"peacock");
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;m.training_options.clear();
    const auto& root=m.peacock_assets;
    for(int side:{0,1})for(bool right:{true,false})for(bool block:{false,true})
    for(int delay:{0,7,14,17,18,24}) {
        m.fighters[side]={character("peacock")};m.fighters[1-side]={character(name)};
        m.practice_starts[side]=right?1615.f:2135.f;m.practice_starts[1-side]=right?2135.f:1615.f;
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& point=m.practice_players[side];auto& target=m.practice_players[1-side];
        auto& owner=*point.peacock;
        owner.facing_right=right;
        if(auto* actor=target.scripted())actor->facing_right=!right;
        for(int i=0;i<6;++i)m.practice_tick();
        m.practice_keys_held[1-side]=block?(right?2u:1u):0u;
        // Both moves start directly. The real Bang contact supplies the
        // target's reaction, independent of the attacker's cancel windows.
        owner.start(167);++point.attack_instance;
        const auto& stats=m.hud_stats[side];
        for(int i=0;i<130 && !stats.hits && !stats.blocked_hits;++i)m.practice_tick();
        check(stats.hits==unsigned(!block) && stats.blocked_hits==unsigned(block),name+" Bang setup");
        for(int i=0;i<delay;++i)m.practice_tick();
        owner.start(189);++point.attack_instance;
        bool found=false;
        for(int i=0;i<110 && !found;++i) {
            m.practice_tick();
            const auto it=std::find_if(m.practice_effects.begin(),m.practice_effects.end(),[&](const auto& e){
                return e.side==side && e.root==&root && e.table==&root.children[28];
            });
            if(it==m.practice_effects.end())continue;
            const auto& e=*it;
            const auto& tags=e.opponent.move_categories;
            const bool hit=target.hurt_group>=0;
            const std::string_view defense=hit || target.blockstun ?
                m.defense_entry(target,target.hit_stop!=0) : "Stand";
            const bool marked=tags && std::find(tags->begin(),tags->end(),0x26dcc58cu)!=tags->end();
            std::cout<<"G "<<name<<' '<<side<<' '<<right<<' '<<block<<' '<<delay<<' '<<i<<' '<<defense
                     <<' '<<hit<<' '<<target.hurt_hold<<' '<<target.blockstun<<' '<<marked
                     <<' '<<e.y<<' '<<e.value(0x9f)<<' '<<e.value(0xa9)<<'\n';
            check(tags && marked==hit && e.y==(hit?101:93) && e.value(0x9f)==(hit?12.25f:4.25f) &&
                  e.value(0xa9)==float(!hit),name+" George arc or pose after Bang");
            found=true;
        }
        check(found,name+" George missing after Bang");
    }
}

void spawn_offsets(Menu& m,const std::string& name) {
    const bool peacock=name=="peacock";
    const auto& root=peacock?m.peacock_assets:m.parasoul_assets;
    const std::uint16_t child=peacock?22:33;
    m.practice_presentation={};
    std::cout<<std::setprecision(9);
    for(bool right:{false,true})for(float sx:{0.f,.375f,1.f,1.75f})
    for(float sy:{.5f,1.f,1.375f})for(int ox:{-41,113})for(int oy:{-177,53}) {
        const skullgirls::FoitSpawn spawn{child,ox,oy,2,{}};
        skullgirls::FoitVisualState visual;
        skullgirls::FoitScriptState source;
        const float x=right?1600.25f:2149.75f,y=430.875f;
        source.variables[0xa0]=x;source.variables[0xa1]=y;
        source.variables[0xa4]=sx;source.variables[0xa5]=sy;
        visual.pending.push_back({0,&spawn,0,0,1,false,source});
        m.practice_effects.clear();
        m.spawn_practice_visuals(visual,root,0,0,x+10,y+15,right,1);
        check(m.practice_effects.size()==1,name+" single spawn");
        const auto& e=m.practice_effects.front();
        check(e.x==std::trunc(x)+(right?1:-1)*std::trunc(sx*ox) &&
              e.y==std::trunc(y)-std::trunc(sy*oy),name+" scaled projectile origin");
        std::cout<<"S "<<name<<' '<<right<<' '<<ox<<' '<<oy<<' '<<x<<' '<<y<<' '<<sx<<' '<<sy
                 <<' '<<e.x<<' '<<e.y<<'\n';
    }
    m.practice_effects.clear();
}

void tear_cases(Menu& m) {
    m.fighters[1]={character("filia")};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;
    const auto& children=m.parasoul_assets.children;
    std::cout<<std::setprecision(9);
    for(bool fractional:{false,true})for(bool right:{true,false})for(bool air:{false,true})
    for(unsigned k=0;k<3;++k)for(int release:{0,23,80}) {
        const float center=right?(fractional?1600.25f:1600.f):(fractional?2149.75f:2150.f);
        const float sign=right?1.f:-1.f;
        const unsigned back=right?1:2;
        m.practice_starts={center,center+sign*400};
        m.practice_keys_held={};m.practice_attack_edges={};m.practice_keys_previous={};
        m.reset_practice();m.practice_presentation={};
        auto& point=m.practice_players[0];auto& a=*point.parasoul;
        a.facing_right=right;
        for(int i=0;i<6;++i)m.practice_tick();
        if(air){point.jump_height=fractional?450.5f:450.f;a.start(97);a.state.variables[0x3b]=2;}
        const unsigned kick=128u<<k;
        bool done=false;
        std::cout<<"T "<<fractional<<' '<<right<<' '<<air<<' '<<k<<' '<<release;
        for(int t=-2;t<90;++t) {
            if(t==0)std::cout<<' '<<point.practice_x<<' '<<point.jump_height<<' '<<a.value(0x9e)<<' '<<a.value(0x9f)<<'\n';
            m.practice_keys_held[0]=t==-2?4:t==-1?back|4:t==0?back|kick:t<release?kick:0;
            m.practice_tick();
            if(t>=0 && t<=36)
                std::cout<<"A "<<t<<' '<<a.move<<' '<<a.record<<' '<<a.pose<<' '<<point.practice_x
                         <<' '<<point.jump_height<<' '<<a.value(0x9e)<<' '<<a.value(0x9f)<<' '<<a.value(0x36)<<'\n';
            for(const auto& e:m.practice_effects) {
                if(done || (e.table!=&children[33] && e.table!=&children[34]))continue;
                const unsigned child=e.table==&children[33]?33:34;
                std::cout<<"E "<<t<<' '<<child<<' '<<e.move<<' '<<e.record
                     <<' '<<e.x<<' '<<e.y<<' '<<e.value(0x9e)<<' '<<e.value(0x9f)<<' '<<e.value(0x8e)<<' '<<e.value(0x36)
                     <<' '<<e.value(0xaf)<<' '<<e.value(0x0d)<<' '<<m.practice_boundary_center<<'\n';
                if(child==34) {
                    check(std::trunc(e.x)==e.x && std::trunc(e.y)==e.y,"Fractional set tear");
                    if(!air && k==1 && release==80)
                        check(t==66 && e.y==0 && e.x==std::trunc(center)+(right?754.f:-755.f),"Held medium landing");
                    done=true;
                }
            }
        }
        check(done,"No set tear");
        check(point.practice_x==center+sign*(air?0.f:52.f),"Unintended Napalm Toss recoil");
    }
}


void kick_window(Menu& m, const std::string& name) {
    if(name!="umbrella")load_combat_data(m,"umbrella");
    m.fighters[0]={character("umbrella")};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;
    m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    auto& hit=m.umbrella_assets.tick_overrides.at(143)->frame.variants.at(3).hit;
    check(bool(hit),"Missing s.HK capture");
    std::vector<float> distances{440,549,550,564,565,600};
    if(name=="filia") {
        distances={440,600,875};
        for(int i=548*4;i<=566*4;++i)distances.push_back(i*.25f);
    }
    std::cout<<std::setprecision(9);
    for(bool right:{true,false})for(float distance:distances) {
        const float x=right?1500.25f:2249.75f;
        const float sign=right?1.f:-1.f;
        m.practice_starts={x,x+sign*distance};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& f=m.practice_players[0];auto& target=m.practice_players[1];
        f.umbrella->facing_right=right;
        if(auto* actor=target.scripted())actor->facing_right=!right;
        for(int t=0;t<6;++t)m.practice_tick();
        const auto advance=[&](int t) {
            m.practice_keys_held[0]=t==0?512u:0u;
            m.practice_tick();
        };
        const auto snapshot=m.capture_netplay_state();
        // Capture replaces the pose and moves both fighters on the same
        // tick. Replay once without the descriptor to recover the input boxes.
        const auto saved=hit;
        hit.reset();
        int trigger=-1;
        std::ostringstream probe;
        probe<<std::setprecision(9);
        for(int t=0;t<=(distance==875?95:44);++t) {
            advance(t);
            const auto& a=*f.umbrella;
            if(distance==875)
                std::cout<<"P "<<right<<' '<<t<<' '<<a.move<<' '<<a.record<<' '<<a.pose<<' '<<f.practice_x
                         <<' '<<f.jump_height<<' '<<a.value(0x9e)<<' '<<a.value(0x9f)<<' '<<a.value(0x8e)<<'\n';
            if(a.move!=143 || a.value(0xaf)!=1 || trigger!=-1)continue;
            trigger=t;
            const auto boxes=[&](auto& body,int side,int group) {
                const auto [sx,sy]=Menu::fighter_scale(body);
                const auto& rects=m.practice_metadata(body).at(body.sprite()-1).box_groups[group];
                probe<<' '<<body.practice_x<<' '<<body.jump_height<<' '<<!body.mirror(m.practice_facing_right(side))
                     <<' '<<sx<<' '<<sy<<' '<<m.native_fighter_state(body).variables[0x3d].value_or(0.f)
                     <<' '<<rects.size();
                for(const auto& rect:rects)for(auto edge:rect)probe<<' '<<edge;
            };
            boxes(f,0,0);
            boxes(target,1,1);
        }
        hit=saved;
        m.load_netplay_state(snapshot);
        int caught=-1,impact=-1;
        for(int t=0;t<110;++t) {
            advance(t);
            if(caught<0 && f.umbrella->captured_target)caught=t;
            if(impact<0 && m.hud_stats[0].damage)impact=t;
        }
        const auto damage=m.hud_stats[0].damage;
        std::cout<<"C "<<name<<' '<<right<<' '<<distance<<' '<<trigger<<' '<<caught<<' '<<impact
                 <<' '<<damage<<probe.str()<<'\n';
        check(!f.umbrella->captured_target && (caught<0 ? impact==-1 : caught==trigger && impact>caught && damage==1200),
              name+" crossing, damage or release");
        if(name=="filia" && distance>=550 && distance<=564)check(caught==44,"Lost s.HK on floor contact");
        if(distance>=565)check(caught==-1,name+" s.HK exceeded its active window");
    }
}

void umbrella_kick_landing(Menu& m) {
    m.local_versus=false;
    m.fighters[1]={character("filia")};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    for(bool right:{true,false})for(int gap:{875,440,180}) {
        const float x=right?1500.25f:2249.75f;
        m.practice_starts={x,x+(right?gap:-gap)};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& f=m.practice_players[0];
        auto& actor=*f.umbrella;
        actor.facing_right=right;
        for(int t=0;t<6;++t)m.practice_tick();
        int capture=-1;
        for(int t=0;t<110;++t) {
            m.practice_keys_held[0]=t==0?512u:0u;
            m.practice_tick();
            if(actor.captured_target && capture<0) {
                capture=t;
                check(actor.move==144 && actor.value(0x8e)==0,"Umbrella offset on capture");
            }
            if(gap!=875)continue;
            if(t==43)
                check(actor.move==143 && f.jump_height==-13.5f && f.ground_clearance()==6.5f,
                      "Umbrella should still be in s.HK_Loop below the origin");
            if(t==44)
                check(actor.move==143 && f.jump_height==-20 && actor.value(0x8e)==20 && actor.value(0x9f)==-23 &&
                      f.practice_x==(right?2114.284912109375f:1635.715087890625f),
                      "Umbrella first floor intersection");
            if(t==45)check(actor.move==146 && actor.value(0x8e)==0 && f.jump_height==0,"Umbrella recovery height");
        }
        check(capture==(gap==875?-1:gap==440?36:32),"Umbrella crossing window");
        check(m.hud_stats[0].damage==(gap==875?0:1200) && f.jump_height==0 && actor.move==21,
              "Umbrella crossing damage and recovery");
    }
}

void landing_commands(Menu& m,const std::string& name) {
    m.local_versus=true;
    m.fighters[1]={character("filia")};
    m.practice_width=3750;
    m.practice_height=1600;
    const auto& moves=m.ai_character_table(name);
    const auto fwd=m.named_record(moves,"s.Throw_Fwd");
    const auto back=m.named_record(moves,"s.Throw_Back");
    for(bool right:{false,true})for(int relative:{-1,0,1}) {
        m.practice_starts={right?1500.f:2250.f,right?2250.f:1500.f};
        m.practice_keys_held={};m.practice_attack_edges={};m.practice_keys_previous={};
        m.reset_practice();m.practice_presentation={};
        auto& fighter=m.practice_players[0];
        const auto step=[&](unsigned key=0) {m.practice_keys_held[0]=key;m.practice_tick();};
        step();
        const unsigned forward=right?2:1;
        const unsigned direction=relative<0?3-forward:relative?forward:0;
        for(unsigned t=0;t<18 && fighter.jump_height<=0;++t)step(8|direction);
        check(fighter.jump_height>0,name+" landing input takeoff");
        for(unsigned t=0;t<120 && fighter.ground_clearance()>0;++t)step();
        check(fighter.ground_clearance()<=0,name+" landing input touchdown");
        if(relative==0) {
            // A press during the locked poses is still sampled. Holding
            // it or letting go later must not turn it into a fresh attack.
            const auto floor=std::make_unique<Menu::NetplayState>(m.capture_netplay_state());
            for(unsigned button=0;button<6;++button)for(unsigned start:{1u,2u}) {
                m.load_netplay_state(*floor);
                for(unsigned t=1;t<=6;++t) {
                    step(t>=start && t<=4?(16u<<button):0u);
                    check(!fighter.scripted_attacking() && fighter.active_normal<0 &&
                          fighter.throw_phase==Menu::PracticeFighter::ThrowPhase::none,name+" stale landing edge");
                }
            }
            m.load_netplay_state(*floor);
        }
        for(unsigned t=1;t<=5;++t) {
            const auto saved=std::make_unique<Menu::NetplayState>(m.capture_netplay_state());
            // The two neutral landing poses are absent on Parasoul's
            // forward and backward routes. Verify the ready tick even
            // when the offline x86 comparator isn't being run.
            const bool open=t>=3 || (name=="parasoul" && relative!=0);
            std::cout<<name<<' '<<right<<' '<<relative<<' '<<t;
            for(unsigned action=0;action<14;++action) {
                m.load_netplay_state(*saved);
                const unsigned button=action<12?1u<<(action%6):9u;
                const unsigned dir=action==13?3-forward:action>=6 && action<12?4u:0;
                step((button<<4)|dir);
                int selected=-1;
                if(auto* actor=fighter.scripted()) {
                    if(fighter.scripted_attacking() || fighter.throw_phase!=Menu::PracticeFighter::ThrowPhase::none)
                        selected=int(actor->move);
                } else if(fighter.throw_phase!=Menu::PracticeFighter::ThrowPhase::none)
                    selected=fighter.forward_ground_throw?118:117;
                else if(fighter.active_normal>=0 && fighter.active_normal<=skullgirls::rapid_crouch_lp)
                    selected=int(skullgirls::filia_foit_normals[fighter.active_normal]);
                if((selected>=0)!=open)std::cerr<<"LANDING_STATE move="<<fighter.scripted()->move<<" record="<<fighter.scripted()->record<<" ticks="<<fighter.scripted()->ticks<<" age="<<fighter.scripted()->age<<" grounded="<<fighter.scripted()->value(5)<<'\n';
                check((selected>=0)==open,name+" landing window "+std::to_string(t)+" action "+std::to_string(action));
                std::cout<<' '<<selected;
                if(action>=12) {
                    int direction=-1;
                    if(selected==int(fwd) || selected==int(back))direction=selected==int(back);
                    else if(auto* actor=fighter.scripted();actor && fighter.throw_phase==Menu::PracticeFighter::ThrowPhase::start)
                        direction=int(actor->value(0xb0));
                    check(direction==(open?int(action==13):-1),name+" landing throw direction");
                    std::cout<<' '<<direction;
                }
            }
            std::cout<<'\n';
            m.load_netplay_state(*saved);
            step();
        }
    }
}
void robo_throw_inputs(Menu& m) {
    m.local_versus=true;
    m.fighters[1]={character("filia")};
    m.practice_width=2400;m.practice_height=1500;
    for(bool right:{false,true})for(bool air:{false,true})for(bool back:{false,true}) {
        m.practice_starts={right?700.f:1700.f,right?1700.f:700.f};
        m.practice_keys_held={};m.practice_attack_edges={};m.practice_keys_previous={};
        m.reset_practice();m.practice_presentation={};
        auto& point=m.practice_players[0];
        const auto step=[&](unsigned key=0) {m.practice_keys_held[0]=key;m.practice_tick();};
        step();
        if(air)for(unsigned i=0;i<12;++i)step(i<6?8u:0u);
        check((point.jump_height>0)==air,"Robo-Fortune throw height");
        step((9u<<4)|(back?(right?1u:2u):0u));
        const auto& actor=*point.robofortune;
        check(actor.move==(air?153u:145u) && point.throw_phase==Menu::PracticeFighter::ThrowPhase::start,
              "Robo-Fortune throw became a light attack");
        if(!air)check(actor.value(0xa8)==float(back),"Robo-Fortune forward/back throw direction");
    }
}
void sequel_commands(Menu& m,const std::string& name) {
    const auto& table=m.ai_character_table(name);
    const unsigned offscreen=m.named_record(table,"Offscreen_Idle_Loop");
    check(offscreen<table.transitions.size(),name+" reserve command table");
    const unsigned mirror[]={4,3,2,1,0,7,6,5,8};
    constexpr unsigned motions[][3]={{2,1,0},{2,3,4},{0,2,1}};
    constexpr float costs[]={99.5f,100.f,199.5f,200.f,399.5f,400.f};
    unsigned accepted=0;
    for(bool right:{false,true})for(unsigned dir=0;dir<3;++dir)
    for(unsigned button:{3u,24u,40u,7u,9u})for(unsigned edge=0;edge<3;++edge) {
        skullgirls::FoitInputHistory history{};
        for(unsigned i=0;i<3;++i) {
            auto d=motions[dir][i];
            history[2-i]=skullgirls::foit_input_sample(right?d:mirror[d],
                edge==0 && i==2?button:0,edge==2 || (edge==1 && i<2)?button:0,
                edge==1 && i==2?button:0);
        }
        for(unsigned mode=0;mode<14;++mode) {
            if(mode>=6 && (edge || (button!=3 && button!=24)))continue;
            skullgirls::FoitScriptState reserve;
            for(auto& bit:reserve.bits)bit=false;
            reserve.variables[0x1a]=mode==6?2.f:1.f;
            reserve.variables[0x23]=reserve.variables[0x63]=0.f;
            reserve.variables[0x87]=mode==7?1.f:0.f;
            auto& point=reserve.team_variables;
            point[0x42]=mode<6?costs[mode]:400.f;
            point[0x48]=mode==8?0.f:1.f;
            point[6]=mode==9?1.f:0.f;
            point[10]=mode==10?1.f:0.f;
            point[0x86]=mode==11?3.f:1.f;
            point[0x87]=mode==12?1.f:0.f;
            point[0x89]=mode==13?-1.f:0.f;
            const auto selected=m.sequel_link(table,reserve,history,right);
            if(mode>=6||mode==0||edge==2)check(!selected,name+" invalid reserve super");
            accepted+=selected!=0;
            std::cout<<name<<' '<<right<<' '<<dir<<' '<<button<<' '<<edge<<' '<<mode<<' '<<selected<<'\n';
        }
    }
    check(accepted>0,name+" no matching reserve supers");
}

void sequel_replays(Menu& m,const std::string& name) {
    m.local_versus=true;
    const bool kicks=name=="filia" || name=="squigly";
    const std::string command=(name=="squigly" || name=="umbrella" || name=="annie" || name=="blackdahlia")?
        "DHC4":(name=="eliza" || name=="fukua")?"DHC2":"DHC1";
    const auto& moves=m.ai_character_table(name);
    const auto target=moves.successors.at(m.named_record(moves,command+"_ToSuper"));
    for(unsigned side:{0u,1u})for(bool right:{false,true}) {
        const auto label=name+" "+std::to_string(side)+" "+std::to_string(right);
        m.fighters[side]={character("filia"),character(name)};
        m.fighters[1-side]={character("filia")};
        m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};
        m.practice_starts[side]=side?(right?150.f:1550.f):(right?400.f:1300.f);
        m.practice_starts[1-side]=1700.f-m.practice_starts[side];
        m.practice_keys_held={};m.practice_attack_edges={};m.practice_keys_previous={};
        m.reset_practice();m.practice_presentation={};
        auto& point=m.practice_players[side];
        auto& team=m.practice_teams[side];
        team.health[1].reset_life(9275);
        const auto life=m.hud_stats[side].life;
        point.set_meter(200.5f);
        const auto step=[&](unsigned input=0) {
            m.practice_keys_held[side]=input;
            m.practice_tick();
        };
        const unsigned back=right?1:2,forward=3-back;
        step();step(4);step(4|back);step(back|(24<<4));
        check(point.active_normal==skullgirls::gregor_start,label+" Gregor startup");
        for(unsigned t=0;t<160 && (!m.fighter_visuals(point).super_mode || m.practice_super_frozen());++t)step();
        check(m.fighter_visuals(point).super_mode==1 && !m.practice_super_frozen() &&
              point.exact_meter()==100.5f,label+" point super");
        const auto d=kicks?back:forward;
        step(4);step(4|d);
        const auto x=point.practice_x;
        step(d|((kicks?24:3)<<4));
        check(team.active_slot==1 && point.sequel_entry && point.palette_slot==1 &&
            team.health[0].life==life && m.hud_stats[side].life==9275 && point.exact_meter()==100.5f,
            label+" handoff");
        check(m.sequel_super(*point.sequel_entry)==target,label+" reserve command");
        std::unique_ptr<Menu::NetplayState> saved;
        float peak=0,land=0;
        float low=0,high=0;
        unsigned t=0;
        std::cout<<"leap "<<name<<' '<<side<<' '<<right<<' '<<std::setprecision(9)<<x;
        while(point.sequel_entry && ++t<48) {
            const auto& entry=*point.sequel_entry;
            if(t==5) {
                low=entry.value(0xf);
                high=entry.value(0x10);
                std::cout<<' '<<low<<' '<<high;
            }
            if(t>=6 && t<=26)
                std::cout<<' '<<entry.x<<' '<<entry.y<<' '<<entry.value(0x9e)<<' '<<entry.value(0x9f);
            if(t==13)saved.reset(new Menu::NetplayState(m.capture_netplay_state()));
            peak=std::max(peak,point.jump_height);
            land=point.practice_x;
            step();
        }
        std::cout<<'\n';
        check(!point.sequel_entry && t==28 && peak>200.f && std::abs(land-std::clamp(x+(right?-30.f:30.f),low,high))<0.1f,
            label+" leap or landing");
        check(m.native_fighter_state(point).variables[0x86]==2.f,label+" second super ordinal");
        for(;t<128 && point.exact_meter()>=100;++t)step();
        check(point.exact_meter()==0.5f,label+" startup cost");
        check(saved!=nullptr,label+" missing leap snapshot");
        if(saved) {
            auto hash=Menu::online_state_checksum(m.capture_netplay_state());
            m.load_netplay_state(*saved);
            for(unsigned tick=12;tick<t;++tick)step();
            check(Menu::online_state_checksum(m.capture_netplay_state())==hash,label+" handoff replay");
        }
    }
}

void sequel_teams(Menu& m) {
    load_combat_data(m,"robofortune");
    m.local_versus=true;
    m.fighters[0]={character("filia"),character("robofortune"),character("parasoul")};
    m.fighters[1]={character("filia")};
    m.locked_colors[0]={0,0,0};m.locked_colors[1]={0};
    m.practice_starts={400,1300};
    auto& point=m.practice_players[0];
    auto& team=m.practice_teams[0];
    const auto step=[&](unsigned buttons=0) {m.practice_keys_held[0]=buttons;m.practice_tick();};
    const auto motion=[&](bool forward,unsigned buttons) {
        const unsigned d=m.practice_facing_right(0)==forward?2:1;
        step(4);step(4|d);step(d|(buttons<<4));
    };
    const auto ready=[&]() {
        for(unsigned t=0;t<320;++t) {
            if(!point.sequel_entry && !m.practice_super_frozen() && m.fighter_visuals(point).super_mode==1)return true;
            step();
        }
        return false;
    };
    const auto start=[&](float meter) {
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        point.set_meter(meter);step();motion(false,24);
        check(ready(),"Gregor did not reach the reserve window");
    };
    start(300.5f);
    motion(true,3);
    check(team.active_slot==1 && point.robofortune && ready(),"First handoff to Robo-Fortune");
    check(m.native_fighter_state(point).variables[0x86]==2.f,"Robo-Fortune chain number");
    motion(true,3);
    check(team.active_slot==2 && point.parasoul && point.sequel_entry,"Third slot must enter before the first");
    check(m.sequel_super(*point.sequel_entry)==220,"Third fighter selects Silent Scope");
    for(unsigned t=0;t<96 && (point.sequel_entry || point.exact_meter()>=100);++t)step();
    check(m.native_fighter_state(point).variables[0x86]==3.f && point.exact_meter()==0.5f,"Third fighter's cost");

    for(bool affordable:{false,true}) {
        start(affordable?300.5f:299.5f);
        team.health[1].reset_life(0);
        motion(false,3);
        if(!affordable) {
            check(!team.active_slot && !point.sequel_entry && point.exact_meter()==199.5f,
                "Rejected level three replaced the point or changed its meter");
        } else {
            check(team.active_slot==2 && point.parasoul && point.sequel_entry,"Skip a defeated reserve");
            check(m.sequel_super(*point.sequel_entry)==221,"Parasoul level three at the reduced cost");
            for(unsigned t=0;t<96 && (point.sequel_entry || point.exact_meter()>=100);++t)step();
            check(point.exact_meter()==0.5f,"Level three should deduct two bars during a handoff");
        }
    }
    // Tricobezoar's first two records run during Filia's own flash.
    // Silent Scope then freezes the existing projectile until release.
    m.fighters[0]={character("filia"),character("parasoul")};
    m.locked_colors[0]={0,0};
    for(bool right:{false,true}) {
        m.practice_starts={right?400.f:1300.f,right?1300.f:400.f};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        point.set_meter(400.5f);step();motion(false,3);
        check(ready() && point.tricobezoar && point.tricobezoar->age==2 &&
              point.tricobezoar->y==495.5f,"Tricobezoar before handoff");
        motion(true,3);
        check(point.parasoul && point.sequel_entry && point.tricobezoar &&
            point.tricobezoar->age==4 && !point.tricobezoar->palette_slot,"Preserve the outgoing projectile");
        const auto shot=*point.tricobezoar;
        for(unsigned t=0;t<180 && m.practice_super_frozen();++t)step();
        check(!m.practice_super_frozen() && point.tricobezoar && point.tricobezoar->age==shot.age,
            "Projectile must wait through both the leap and super flash");
        step();step();
        check(point.tricobezoar && point.tricobezoar->age==shot.age+2 &&
              std::abs(point.tricobezoar->x-shot.x-(right?1:-1)*200.f/3)<0.001f &&
              point.tricobezoar->y==shot.y+50 && point.tricobezoar->attack_instance==shot.attack_instance,
              "Outgoing projectile must resume flight under the new point");
        for(unsigned t=0;t<48 && point.tricobezoar;++t)step();
        check(!point.tricobezoar,"Outgoing projectile stuck after a team super");
    }
}

void charge_commands(Menu& m,const std::string& name) {
    // Each charge begins on Stand. Feed held samples into the fighter's
    // history, then deliver the last edge through its combat handler.
    const auto& moves=m.practice_move_table(m.practice_players[0]);
    const auto stand=unsigned(std::find(moves.names.begin(),moves.names.end(),"Stand")-moves.names.begin());
    std::map<unsigned,unsigned> targets;
    for(const auto& link:moves.transitions.at(stand)) {
        const auto& steps=link.condition.steps;
        if(steps.empty() || !steps.back().hold)continue;
        unsigned buttons=0;
        for(unsigned key=0;key<6;++key)if(steps.front().buttons[key]==2)buttons|=1u<<key;
        // Separate press+hold alternatives for Bite Grab lead to the
        // same target. Generate the primary two-button chord once.
        if(!buttons)continue;
        check(steps.back().hold==35,name+" unexpected hold length");
        targets.emplace(link.target,buttons);
    }
    check(targets.size()==(name=="parasoul"?9u:name=="bigband"?6u:3u),name+" charge count");
    const auto entered=[&](const skullgirls::CerebellaPlayback& actor,unsigned target) {
        // These one-record entries set a strength in b0 and immediately
        // enter the shared animation for that move.
        if(name=="cerebella")
            return actor.move==moves.successors[target] && actor.value(0xb0)==float(target-194);
        if(name=="bigband")
            return actor.move==moves.successors[target] && actor.value(0xb0)==float(target-(target<188?177:185));
        return actor.move==target || (name=="parasoul" && target==210 && actor.move==213);
    };
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;m.local_versus=true;
    std::cout<<std::nounitbuf<<std::noboolalpha;
    for(const auto& [target,button]:targets)for(bool right:{false,true}) {
        const bool vertical=(name=="parasoul" && target>=183 && target<=185) || (name=="umbrella" && target==209);
        const unsigned back=vertical?2:4,forward=vertical?6:0;
        unsigned successes=0;
        const auto world=[&](unsigned dir) {
            constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};
            return right?dir:mirror[dir];
        };
        for(unsigned kind:{0u,1u,2u,3u,4u,5u})for(unsigned edge:{0u,1u,2u})
        for(unsigned charge:{34u,35u,36u,37u,45u,60u})for(unsigned pause:{0u,1u,10u,11u,12u,17u,18u,21u,24u}) {
            Menu::PracticeFighter point;point.practice_x=800;
            if(name=="parasoul")point.parasoul.emplace();
            if(name=="bigband")point.bigband.emplace();
            if(name=="cerebella")point.cerebella.emplace();
            if(name=="umbrella")point.umbrella.emplace();
            auto& actor=*point.scripted();actor.facing_right=right;actor.bind_defaults(moves);
            // 004981D0 publishes the actual facing and opponent direction
            // before Stand's immediate turn scan, including release inputs.
            actor.state.variables[0x17]=actor.state.variables[0x38]=right?1.f:-1.f;
            actor.start(stand);actor.animate(moves);
            const unsigned hold=kind==1?3:back;
            const unsigned last=kind==2?8:kind==3?back:kind==4?(vertical?7:1):forward;
            const auto held=edge?button:0;
            for(unsigned t=0;t<charge;++t) {
                const auto dir=kind==5 && t==charge/2?8u:hold;
                actor.sample(world(dir),t?0:held,held,true,5);
            }
            for(unsigned t=0;t<pause;++t)actor.sample(8,0,held,true,5);
            if(kind==2 || kind==3)actor.sample(world(forward),0,held,true,5);
            const auto dir=world(last);
            point.practice_left=dir>=3 && dir<=5;
            point.practice_right=dir==0 || dir==1 || dir==7;
            point.practice_up=dir>=5 && dir<=7;
            point.practice_down=dir>=1 && dir<=3;
            point.held_attack_buttons=edge==1?0:button;
            point.pressed_punches=edge?0:button&7;
            point.pressed_kicks=edge?0:button>>3;
            const auto x=right?1500.f:100.f;
            if(name=="parasoul")m.tick_parasoul(point,x,0,1700,right);
            if(name=="bigband")m.tick_bigband(point,x,0,1700,right);
            if(name=="cerebella")m.tick_cerebella(point,x,0,1700,right);
            if(name=="umbrella")m.tick_umbrella(point,x,0,1700,right);
            const bool accepted=entered(actor,target);
            successes+=accepted;
            std::cout<<name<<' '<<target<<' '<<right<<' '<<kind<<' '<<edge<<' '<<charge<<' '<<pause<<' '
                     <<accepted<<' '<<actor.move<<'\n';
        }
        const unsigned expected=name=="parasoul" && !vertical?240u:name=="umbrella" && target==233?176u:200u;
        check(successes==expected,name+" incorrect charge count for "+moves.names[target]);
        // Replay real held inputs and releases around the boundary.
        // Press early enough for the initial normal to recover fully.
        const unsigned away=right?1:2,toward=3-away;
        const unsigned held_dir=vertical?4u:away;
        const unsigned finish_dir=vertical?8u:toward;
        for(bool release:{false,true})for(unsigned hold:{35u,36u})
        for(unsigned gap:{0u,12u,13u}) {
            m.practice_keys_held={};m.practice_attack_edges={};m.practice_keys_previous={};
            m.practice_starts={1875,1875+(right?700.f:-700.f)};
            m.reset_practice();m.practice_presentation={};
            const auto buttons=button<<4;
            auto& fighter=m.practice_players[0];
            for(int t=-90;t<int(hold+gap);++t) {
                m.practice_keys_held[0]=(t>=0 && t<int(hold)?held_dir:0u) | (release && t>=-80?buttons:0u);
                m.practice_tick();
            }
            m.practice_keys_held[0]=finish_dir | (release?0u:buttons);
            m.practice_tick();
            const auto& actor=*fighter.scripted();
            const auto label=name+" "+std::to_string(target)+" "+std::to_string(right)+" "+std::to_string(release)+" "+std::to_string(hold)+" "+std::to_string(gap);
            check(entered(actor,target)==(hold>=36 && gap<=12),label+" live charge input");
        }
    }
}

void wish_maker(Menu& m,const std::string& name) {
    if(name!="umbrella")load_combat_data(m,"umbrella");
    const auto& children=m.umbrella_assets.children;
    m.locked_colors[0]=m.locked_colors[1]={0};
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    std::cout<<std::setprecision(9)<<std::noboolalpha;
    for(unsigned side:{0u,1u})for(bool right:{false,true}) {
        const unsigned other=1-side,back=right?1u:2u,away=3-back;
        m.fighters[side]={character("umbrella")};m.fighters[other]={character(name)};
        for(unsigned mode:{0u,1u,2u}) {
            const bool block=mode==1,attack=mode==2;
            // Test standing guard at the wall. Free movement changes
            // the contact tick when holding back against a slow bubble.
            m.practice_starts[other]=block?(right?3655.f:95.f):1750+(right?250.f:-250.f);
            m.practice_starts[side]=m.practice_starts[other]+(right?-250.f:250.f);
            const auto label=name+" Wish Maker "+std::to_string(side)+" "+std::to_string(right)+" "+std::to_string(mode);
            m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
            m.reset_practice();m.practice_presentation={};
            auto& target=m.practice_players[other];
            int hit=-1,probe=-1,capture=-1,end=-1,interrupted=-1;
            float protection=0,scale=0,pose=0;
            unsigned old_stop=0,stop=0,stun=0;
            bool prior=false,loop=false,alternate_pose=false;
            std::unique_ptr<Menu::NetplayState> saved;
            const auto step=[&](int t) {
                m.practice_keys_held[side]=t==0?4:t==1?4|back:t==2?back|512:attack && t==100?32:0;
                m.practice_keys_held[other]=block && t>=28 && (hit<0 || t<=hit+2)?away:0;
                m.practice_tick();
            };
            for(int t=-6;t<280;++t) {
                const auto before=target.hit_stop;
                step(t);
                bool held=false;
                for(const auto& e:m.practice_effects) {
                    if(e.table==&children[68] && e.move<=3 && e.hit_resolved && hit<0) {
                        hit=t;
                    }
                    if(e.table!=&children[69] || e.move==3)continue;
                    if(e.hit_resolved && probe<0) {
                        probe=t;old_stop=before;
                        stop=target.hit_stop;
                        stun=e.captured_target?unsigned(e.capture_state.variables[0x35].value_or(0)):target.reaction_stun();
                    }
                    if(e.captured_target) {
                        held=true;
                        const auto& state=e.capture_state;
                        if(capture<0) {
                            capture=t;pose=e.value(0x6f);
                            alternate_pose=e.state.bits[8].value_or(false);
                            protection=state.variables[0x3d].value_or(-1);
                        }
                        if(e.move==4) {loop=true;scale=state.variables[0x53].value_or(1);}
                        check(target.throw_phase==Menu::PracticeFighter::ThrowPhase::grabbed &&
                              state.variables[10]==1.f && e.value(9)==1.f && !target.hit_stop,label+" attachment");
                    }
                    if(e.move==6 && interrupted<0)interrupted=t;
                }
                if(held && !prior)saved.reset(new Menu::NetplayState(m.capture_netplay_state()));
                if(!held && prior)end=t;
                prior=held;
            }
            const auto damage=m.hud_stats[side].damage;
            if(saved) {
                const auto hash=Menu::online_state_checksum(m.capture_netplay_state());
                m.load_netplay_state(*saved);
                for(int t=capture+1;t<280;++t)step(t);
                check(Menu::online_state_checksum(m.capture_netplay_state())==hash,label+" replay");
            }
            check(hit>=0 && probe==hit+1,label+" original bubble and follow-up probe");
            if(block) {
                check(capture<0 && !damage && m.hud_stats[side].blocked_hits==1 &&
                      stop+1==old_stop,label+" second hit or grab on block");
            } else {
                check(capture==probe && !stop && stun==16 && protection==4 && loop &&
                      scale==0.55f && end>capture,label+" capture, protection or loop");
                if(attack)check(interrupted==end && damage>0,label+" trapped opponent cannot be struck");
                else check(interrupted<0 && !damage && end==capture+98,label+" natural release");
            }
            check(target.throw_phase==Menu::PracticeFighter::ThrowPhase::none && !target.jump_height,
                  label+" failed to release and land");
            std::cout<<name<<' '<<side<<' '<<right<<' '<<mode<<' '<<hit<<' '<<probe<<' '<<capture<<' '<<end<<' '
                     <<interrupted<<' '<<old_stop<<' '<<stop<<' '<<stun<<' '<<protection<<' '<<scale<<' '
                     <<pose<<' '<<damage<<' '<<m.hud_stats[side].blocked_hits<<' '<<loop<<' '<<target.jump_height<<' '<<alternate_pose<<'\n';
        }
    }
}

void air_guard(Menu& m,const std::string& name) {
    m.practice_presentation={};
    m.training_options={{L"Block",{},2,"OPT_STR_BLOCKING"},{L"Block type",{},0,"OPT_STR_BLOCKTYPE"}};
    // Use the same world directions for both slots, also when facing
    // away from the other point. The last three inputs are automatic.
    for(unsigned side:{0u,1u})for(bool toward_right:{false,true})for(bool facing:{false,true})
    for(unsigned height:{1u,2u,3u})for(unsigned input=0;input<(side?9u:12u);++input) {
        const bool automatic=input>=9;
        m.local_versus=!automatic;
        m.training_options.back().choice=automatic?input-9:0;
        auto& defender=m.practice_players[1-side];
        defender.practice_x=850;m.practice_players[side].practice_x=toward_right?1200:500;
        defender.jump_height=200;defender.jump_velocity=-3;
        defender.normal_facing_right=facing;
        if(auto* actor=defender.scripted())actor->facing_right=facing;
        defender.hit_stop=defender.blockstun=0;
        defender.guard_phase=Menu::PracticeFighter::GuardPhase::none;
        defender.practice_left=input>=3 && input<=5;
        defender.practice_right=input==0 || input==1 || input==7;
        defender.practice_up=input>=5 && input<=7;
        defender.practice_down=input>=1 && input<=3;
        m.recent_dummy_contact=0;
        const bool blocked=m.practice_guard(side,{0,10,3,height},toward_right);
        const bool away=toward_right?defender.practice_left:defender.practice_right;
        check(blocked==(automatic||away) && (!blocked ||
              defender.guard_stance==Menu::PracticeFighter::GuardStance::airborne),name+" airborne guard input");
        std::cout<<name<<' '<<side<<' '<<toward_right<<' '<<facing<<' '<<height<<' '<<input<<' '<<blocked<<'\n';
    }
}

void followup_guard(Menu& m,const std::string& name) {
    // Synthetic attacks isolate the first height, freeze and source.
    // Play the intervening ticks normally before testing the next input.
    m.local_versus=true;
    m.training_options.clear();
    const auto snapshot=[&] {return std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(m.capture_netplay_state()));};
    for(bool right:{false,true})for(unsigned prior:{1u,2u,3u})for(bool first_child:{false,true})
    for(unsigned stop:{6u,14u}) {
        m.practice_starts=right?std::array<float,2>{450,1250}:std::array<float,2>{1250,450};
        m.practice_keys_previous={};m.practice_keys_held={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        for(int t=0;t<6;++t)m.practice_tick();
        auto& source=m.practice_players[0];auto& victim=m.practice_players[1];
        auto point=m.effect_parent_state(source,true),child=point;
        point.variables[0x1b]=1.f;child.variables[0x1b]=0.f;child.variables[0x90]=1.f;
        const auto attempt=[&](bool helper,unsigned height,unsigned freeze) {
            skullgirls::FoitHit f{};f.stun=20;f.stop=std::uint16_t(freeze);f.height=std::uint8_t(height);
            f.responses={1,2,1,2};
            m.bind_native_contact(m.native_fighter_state(victim),helper?child:point,
                                  m.practice_move_table(source),helper?0:m.point_entity_id(0));
            return m.practice_guard(0,{0,20,freeze,height},!right,&f,helper?&child:nullptr);
        };
        victim.practice_left=!right;victim.practice_right=right;victim.practice_down=prior==2;
        check(attempt(first_child,prior,stop),name+" first guard");
        m.show_defense_contact(victim);
        for(unsigned t=0;t<=14;++t) {
            if(t)m.practice_tick();
            if(t!=0 && t!=5 && t!=6 && t!=9 && t!=10 && t!=13 && t!=14)continue;
            const float remaining=m.native_fighter_state(victim).variables[0x2c].value_or(0);
            const unsigned freeze=victim.hit_stop;
            const auto duration=std::max(10u,stop);
            const float expected=prior==3 || t>=duration?0.f:(first_child?-1.f:1.f)*float(duration-t);
            const auto label=name+" guard "+std::to_string(prior)+" child "+std::to_string(first_child)+
                " stop "+std::to_string(stop)+" t "+std::to_string(t);
            check(remaining==expected && freeze==(stop>t?stop-t:0) && victim.blockstun,label+" timer");
            const auto saved=snapshot();
            unsigned results=0,index=0;
            // Neutral, down and forward all release back. Compare all three
            // heights from another point strike and from a non-point source.
            for(unsigned input:{0u,1u,2u})for(unsigned height:{1u,2u,3u})for(bool helper:{false,true}) {
                victim.practice_left=input==2 && right;victim.practice_right=input==2 && !right;
                victim.practice_down=input==1;
                const bool blocked=attempt(helper,height,4);
                const bool covered=(height & (input==1?2u:1u)) || (prior!=3 && freeze) ||
                    remaining<0 || (remaining>0 && helper);
                check(blocked==covered,label+" input "+std::to_string(input)+" height "+std::to_string(height));
                results|=unsigned(blocked)<<index++;
                m.load_netplay_state(*saved);
            }
            std::cout<<name<<' '<<right<<' '<<prior<<' '<<first_child<<' '<<stop<<' '<<t<<' '<<freeze<<' '
                     <<remaining<<' '<<results<<'\n';
        }
        victim.practice_left=victim.practice_right=victim.practice_down=false;
        for(unsigned t=0;t<50 && (victim.blockstun||victim.hit_stop);++t)m.practice_tick();
        check(!victim.blockstun && !victim.hit_stop && !attempt(false,3,5),name+" guard persisted after recovery");
    }
}

// Isolate both meter awards from startup, chip damage and whiff gain.
// The same five installed descriptors run against every defender's own
// standing, crouching and airborne hit and guard entries.
void contact_meter(Menu& m,const std::string& name) {
    static const auto shots=skullgirls::CharacterAssets(m.game_data,"peacock").read_animations(true);
    m.practice_presentation={};
    m.training_options={{L"Life",{},2,"OPT_STR_LIFEBAR_SETTING"}};
    auto& point=m.practice_players[0];auto& target=m.practice_players[1];
    auto& state=m.native_fighter_state(target);
    const auto first_hit=[](const auto& table,unsigned move)->const skullgirls::FoitHit& {
        for(const auto& frame:table.animations.at(move)) {
            if(frame.hit)return *frame.hit;
            for(const auto& variant:frame.variants)if(variant.hit)return *variant.hit;
        }
        throw std::runtime_error("No hit descriptor in meter fixture");
    };
    struct Setup {float point,target,scale;};
    std::cout<<std::setprecision(9)<<std::noboolalpha;
    for(unsigned child:{0u,22u,28u,33u,51u}) {
        const auto& hit=child?first_hit(shots.children.at(child),child==33?3:0):
                              first_hit(m.filia_move_table,97);
        for(char stance:{'s','c','j'})for(bool block:{false,true})
        for(auto setup:{Setup{0,0,1},Setup{98,99.75f,1},Setup{99.75f,42,1},
                        Setup{125.25f,160.75f,1},Setup{499.875f,499.875f,1},
                        Setup{0,95,.5f},Setup{150,70,.25f}}) {
            point.set_meter(setup.point);target.set_meter(setup.target);
            target.crouching=stance=='c';target.jump_height=stance=='j'?180.f:0.f;
            state.variables[0x53]=setup.scale;
            m.apply_contact_meter(0,hit,block,block?0:hit.damage);
            // Independent checks of the installed awards for the jab,
            // Bang, George, the small item and an Argus laser. The laser
            // sets 59 after a zero base award has disabled attacker gain.
            const float scale=child==33?std::min(.6f,setup.scale):setup.scale;
            const float direct=child==22?1.2f:child==28 || child==33?(block?2.f:3.f):0.f;
            const float base=child==51 && !block?.6f:hit.meter;
            const float gain=block?hit.meter*.75f:hit.meter*scale;
            float owner=setup.point+gain;
            if(!block && owner>100.f)owner+=gain*.8f;
            const float defender=setup.target+direct*setup.scale+
                base*(block?.1875f:(1.f-scale)*1.25f+.25f);
            check(point.exact_meter()==std::min(500.f,owner) && target.exact_meter()==std::min(500.f,defender),
                  name+" meter on child "+std::to_string(child)+" stance "+stance+
                  " guard "+std::to_string(block)+" start "+std::to_string(setup.point));
            std::cout<<name<<' '<<child<<' '<<stance<<' '<<block<<' '<<setup.point<<' '<<setup.target
                     <<' '<<setup.scale<<' '<<point.exact_meter()<<' '<<target.exact_meter()<<'\n';
        }
    }
}

// Super Laser's condition tests the target move's categories. Use each
// fighter's own state and collision boxes, then replay from the charge.
void beam_contacts(Menu& m,const std::string& name) {
    if(name!="robofortune")load_combat_data(m,"robofortune");
    m.fighters[0]={character("robofortune")};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    for(bool right:{true,false})for(unsigned level:{1u,3u,5u}) {
        const float x=right?1200.f:2550.f;
        m.practice_starts={x,x+(right?900.f:-900.f)};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& player=m.practice_players[0];auto& target=m.practice_players[1];
        if(auto* actor=target.scripted())actor->facing_right=!right;
        for(int t=0;t<6;++t)m.practice_tick();
        player.robofortune->facing_right=right;
        player.robofortune->start(180);++player.attack_instance;
        const auto tick=[&](unsigned t) {
            m.practice_keys_held[0]=t>=80?0u:level==3?48u:level==5?64u:0u;
            m.practice_tick();
        };
        for(unsigned t=0;t<20;++t)tick(t);
        const auto snapshot=m.capture_netplay_state();
        const auto run=[&] {
            std::array<unsigned,5> result{};
            for(unsigned t=20;t<400;++t) {
                tick(t);
                result[0]=std::max(result[0],unsigned(player.robofortune->value(0xa8)));
                const auto& stats=m.hud_stats[0];
                if(stats.damage && !result[1])result[1]=t;
                result[2]=std::max(result[2],stats.hits);
                result[3]=std::max(result[3],stats.damage);
                result[4]=std::max(result[4],target.hit_stop);
                if(result[1] && !player.robofortune->attacking() && target.hurt_group<0)break;
            }
            return result;
        };
        const auto expected=run();
        const auto label=name+" laser "+std::to_string(level)+(right?" right":" left");
        std::cout<<label;
        for(auto v:expected)std::cout<<' '<<v;
        std::cout<<'\n';
        // Contact tick and count are local regression expectations. The
        // amounts come from 0049dd80 followed by 0049ad31 on each hit.
        constexpr std::array<unsigned,5> reference[]={
            {0,137,30,3182,12},{1,159,45,4361,12},{2,197,60,7008,12}};
        check(expected==reference[(level-1)/2],label+" charged tier, contacts and scaled damage");
        m.load_netplay_state(snapshot);
        check(expected==run(),label+" tier, first contact, hit count, damage and hitstop replay");
    }
}

// Optional full-roster simulation. Compare the same observed ticks after
// rewinding during the leap. Contact distance varies with the defender.
void crossover(Menu& m,const std::string& name) {
    if(name!="umbrella")load_combat_data(m,"umbrella");
    m.fighters[0]={character("umbrella")};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    for(bool right:{true,false})for(int mode=0;mode<5;++mode) {
        const float sign=right?1.f:-1.f;
        const float distance=mode==1?440.f:mode==2?600.f:180.f;
        const float x=mode==3?(right?3350.f:400.f):(right?1500.25f:2249.75f);
        m.practice_starts={x,x+distance*sign};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& player=m.practice_players[0];auto& other=m.practice_players[1];
        player.umbrella->facing_right=right;
        if(auto* actor=other.scripted())actor->facing_right=!right;
        for(int t=0;t<6;++t)m.practice_tick();
        const auto advance=[&](int t) {
            m.practice_keys_held[0]=t==0?512u:0u;
            m.practice_keys_held[1]=mode==4 && t>=15 && t<28?8u:0u;
            m.practice_tick();
        };
        for(int t=0;t<20;++t)advance(t);
        const auto snapshot=m.capture_netplay_state();
        int crossed=-1,caught=-1,hit=-1;
        bool rose=false;
        const auto replay=[&] {
            using Tick=std::tuple<float,float,float,float,unsigned,unsigned,unsigned,unsigned,
                                  unsigned,unsigned,bool,int,int,float,std::size_t,std::uint64_t>;
            std::vector<Tick> trace;
            for(int t=20;t<165;++t) {
                advance(t);
                const auto& a=*player.umbrella;
                if(crossed<0 && sign*(player.practice_x-other.practice_x)>0)crossed=t;
                if(caught<0&&a.captured_target)caught=t;
                if(hit<0&&m.hud_stats[0].damage)hit=t;
                rose|=other.jump_height>0 && caught<0;
                trace.emplace_back(player.practice_x,player.jump_height,other.practice_x,other.jump_height,
                    a.move,a.record,player.sprite(),other.sprite(),m.hud_stats[0].damage,m.hud_stats[1].life,
                    a.captured_target,m.practice_camera_center,m.practice_boundary_center,m.practice_camera_zoom,
                    m.practice_effects.size(),m.next_effect_id);
            }
            return trace;
        };
        const auto first=replay();
        m.load_netplay_state(snapshot);
        const auto second=replay();
        const auto mismatch=std::mismatch(first.begin(),first.end(),second.begin());
        const std::string label=name+" facing="+std::to_string(right)+" mode="+std::to_string(mode);
        check(mismatch.first==first.end(),label+" rollback differs on tick "+std::to_string(20+(mismatch.first-first.begin())));
        const auto damage=m.hud_stats[0].damage;
        std::cout<<label<<" cross="<<crossed<<" catch="<<caught<<" impact="<<hit<<" damage="<<damage<<" airborne="<<rose<<'\n';
        check(!player.umbrella->captured_target,label+" did not release the victim");
        check(caught<0 ? hit<0 : crossed>=0 && crossed<=caught && hit>caught && damage==1200,
              label+" inconsistent crossing, grab or landing damage");
        if(mode==0)check(caught>=0,label+" missed close grounded catch");
        if(mode==2)check(caught<0 && damage==0,label+" grabbed from 600 units");
        if(mode==4)check(rose,label+" defender did not jump");
    }
}

// Construct directly in the allocation. Keeping multiple rollback copies
// on the default Windows stack leaves too little room for practice_tick.
std::unique_ptr<Menu::NetplayState> snapshot_on_heap(const Menu& m) {
    return std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(m.capture_netplay_state()));
}

void moving_kicks(Menu& m, const std::string& name) {
    if(m.umbrella_assets.animations.empty())load_combat_data(m,"umbrella");
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;
    m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    auto& hit=m.umbrella_assets.tick_overrides.at(143)->frame.variants.at(3).hit;
    check(bool(hit),"Missing s.HK capture");
    std::cout<<std::setprecision(9);
    for(int side:{0,1})for(bool right:{true,false})for(unsigned level:{1000u,900u,450u,90u})
    for(int motion=0;motion<5;++motion) {
        m.fighters[side]={character("umbrella")};m.fighters[1-side]={character(name)};
        const float distance=motion==0?400.f:motion==1?220.f:motion==2?160.f:motion==3?440.f:380.f;
        const float x=right?1500.25f:2249.75f;
        const float sign=right?1.f:-1.f;
        m.practice_starts[side]=x;m.practice_starts[1-side]=x+sign*distance;
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& f=m.practice_players[side];auto& target=m.practice_players[1-side];
        f.umbrella->facing_right=right;f.umbrella->state.variables[0x6a]=float(level);
        if(auto* actor=target.scripted())actor->facing_right=!right;
        for(int t=0;t<6;++t)m.practice_tick();
        const auto& a=*f.umbrella;
        const auto hunger=a.value(0x68);
        // Walk toward or away, jump, then test two late guard timings.
        const auto advance=[&](int t) {
            m.practice_keys_held[side]=t==0?512u:0u;
            const unsigned toward=right?1u:2u,away=right?2u:1u;
            m.practice_keys_held[1-side]=motion==0 && t>=10 && t<22?toward:
                motion==1 && t>=8 && t<24?away:motion==2 && t>=15 && t<28?8u:
                motion==3 && t>=30 && t<40?toward:motion==4&&t>=31&&t<36?toward:0u;
            m.practice_tick();
        };
        // Replay the same control stream without the catch to observe
        // the body positions and boxes before the capture replaces them.
        const auto snapshot=snapshot_on_heap(m);
        const auto saved=hit;
        hit.reset();
        int trigger=-1;
        std::ostringstream path,probe;
        probe<<std::setprecision(9);
        path<<std::setprecision(9);
        for(int t=0;t<=44;++t) {
            path<<' '<<f.practice_x<<' '<<target.practice_x;
            advance(t);
            if(a.move!=143 || a.value(0xaf)!=1 || trigger!=-1)continue;
            trigger=t;
            const auto boxes=[&](auto& body,int side,int group) {
                const auto [sx,sy]=Menu::fighter_scale(body);
                const auto& rects=m.practice_metadata(body).at(body.sprite()-1).box_groups[group];
                probe<<' '<<body.practice_x<<' '<<body.jump_height<<' '<<!body.mirror(m.practice_facing_right(side))
                     <<' '<<sx<<' '<<sy<<' '<<m.native_fighter_state(body).variables[0x3d].value_or(0.f)
                     <<' '<<rects.size();
                for(const auto& rect:rects)for(auto edge:rect)probe<<' '<<edge;
            };
            boxes(f,side,0);
            boxes(target,1-side,1);
        }
        hit=saved;
        m.load_netplay_state(*snapshot);
        int caught=-1,impact=-1,block=-1,stops=-1;float speed=0;
        for(int t=0;t<110;++t) {
            advance(t);
            if(block<0&&target.blockstun){block=t;stops=int(f.hit_stop);speed=f.umbrella->value(0x9e);}
            if(caught<0 && f.umbrella->captured_target)caught=t;
            if(impact<0 && m.hud_stats[side].damage)impact=t;
        }
        const auto damage=m.hud_stats[side].damage;
        const auto label=name+" moving s.HK, mode "+std::to_string(motion);
        check(hunger==(level==1000?1:level==900?2:level==450?3:4),label+" Hunger initialization");
        check(!f.umbrella->captured_target && trigger>=0,label+" no active probe or release");
        if(motion>=3)check(block==trigger && stops==8 && speed==9 && caught<0 && !damage,
                           label+" blocked kick keeps the wrong pause or speed");
        else if(caught>=0)check(caught==trigger && impact>caught && damage==1200,label+" capture damage");
        else check(motion==2 && block<0 && !damage,label+" missed target");
        std::cout<<"K "<<name<<' '<<side<<' '<<right<<' '<<level<<' '<<motion<<' '<<hunger<<' '<<trigger<<' '
                 <<caught<<' '<<impact<<' '<<damage<<' '<<block<<' '<<stops<<' '<<speed<<path.str()<<probe.str()<<'\n';
    }
}

// Verify inputs read by the victim even when the attack doesn't move
// either body directly. Use two gaps and source states in each facing.
void contact_reads(Menu& m,const std::string& name) {
    m.local_versus=true;m.reset_practice();m.practice_presentation={};
    auto& a=m.practice_players[0];auto& d=m.practice_players[1];
    const auto& table=m.practice_move_table(a);
    const auto reads_source=[](const skullgirls::FoitOperand& op) {
        return skullgirls::contact_operand(op) || op.flags==0x11 || op.flags==0x30 || op.flags==0x32 ||
            (op.flags==1 && (op.value==0x17 || op.value==0x18 || op.value==0x1b ||
                             op.value==0xa0 || op.value==0xa1));
    };
    for(unsigned move=0;move<table.animations.size();++move) {
        const auto& frames=table.animations[move];
        for(unsigned i=0;i<=frames.size();++i) {
            if(i==frames.size()&&!table.tick_overrides[move])continue;
            const auto& frame=i==frames.size()?table.tick_overrides[move]->frame:frames[i];
            for(unsigned v=0;v<=frame.variants.size();++v) {
                const auto& hit=v ? frame.variants[v-1].hit : frame.hit;
                if(!hit)continue;
                for(bool air:{false,true}) {
                    const auto& script=hit->scripts[air?0:1];
                    if(std::none_of(script.begin(),script.end(),[&](const auto& e){
                        return !e.comparison && (reads_source(e.left)||reads_source(e.right));
                    }))continue;
                    for(bool distant:{false,true})for(int dir:{1,-1}) {
                        auto& state=m.native_fighter_state(a);
                        for(unsigned j=0;j<table.initial_variables.size();++j)
                            state.variables[j]=table.initial_variables[j];
                        for(auto& bit:state.bits)bit=false;
                        state.bits[0]=distant;
                        a.practice_x=850.f;a.jump_height=50.f;a.hit_stop=hit->stop;
                        state.variables[0x14]=distant?75.f:10.f;
                        state.variables[0x38]=float(dir);
                        if(auto* actor=a.scripted())actor->facing_right=dir>0;
                        state.variables[0x9e]=distant?-6.25f:15.f;
                        state.variables[0x9f]=a.jump_velocity=distant?21.75f:-5.25f;
                        d.practice_x=a.practice_x+dir*(distant?480.f:145.f);
                        d.jump_height=air?175.f:0.f;
                        d.jump_velocity=air?3.f:0.f;d.hurt_facing_right=dir<0;
                        const auto edges=[&](const auto& body) {
                            const auto x=int(body.practice_x);
                            const auto box=m.practice_body_box(body,true).value_or(skullgirls::WorldBox{0,0,x,x});
                            return std::pair{box[2]-x,box[3]-x};
                        };
                        const auto source=edges(a),target=edges(d);
                        const auto r=m.point_hit_reaction(*hit,a,d);
                        std::cout<<"V "<<name<<' '<<move<<' '<<i<<' '<<v<<' '<<air<<' '<<distant<<' '<<dir<<' '
                                 <<source.first<<' '<<source.second<<' '<<target.first<<' '<<target.second<<' '
                                 <<r.horizontal<<' '<<r.upward<<' '<<r.stun<<' '<<r.stop<<' '<<r.script_code<<'\n';
                    }
                }
            }
        }
    }
}

void contact_motion(Menu& m,const std::string& name) {
    m.local_versus=true;m.reset_practice();m.practice_presentation={};
    std::cout<<std::setprecision(9);
    auto& a=m.practice_players[0];auto& d=m.practice_players[1];
    const auto& table=m.practice_move_table(a);
    for(unsigned move=0;move<table.animations.size();++move) {
        const auto& frames=table.animations[move];
        for(unsigned i=0;i<=frames.size();++i) {
            if(i==frames.size()&&!table.tick_overrides[move])continue;
            const auto& frame=i==frames.size()?table.tick_overrides[move]->frame:frames[i];
            for(unsigned v=0;v<=frame.variants.size();++v) {
                const auto& hit=v ? frame.variants[v-1].hit : frame.hit;
                if(!hit)continue;
                for(bool air:{false,true}) {
                    if(!Menu::changes_attacker_motion(hit->scripts[air?0:1]))continue;
                    for(bool blocked:{false,true})for(int dir:{1,-1}) {
                        const float vx=dir>0?15.f:-6.25f;
                        a.practice_x=850.f;a.jump_height=50.f;a.hit_stop=hit->stop;
                        auto& state=m.native_fighter_state(a);
                        state.variables[0x38]=float(dir);
                        state.variables[0x9e]=vx;state.variables[0x9f]=a.jump_velocity=-5.25f;
                        d.practice_x=850.f+dir*145.f;d.jump_height=air?175.f:0.f;
                        d.jump_velocity=air?3.f:0.f;
                        d.hurt_facing_right=dir<0;
                        m.point_hit_reaction(*hit,a,d,blocked);
                        check(std::isfinite(a.jump_velocity) && std::isfinite(state.variables[0x9e].value_or(0)),
                              name+" non-finite contact velocity");
                        std::cout<<"R "<<name<<' '<<move<<' '<<i<<' '<<v<<' '<<air<<' '<<blocked<<' '<<dir<<' '
                                 <<a.hit_stop<<' '<<state.variables[0x9e].value_or(0)<<' '<<a.jump_velocity<<'\n';
                    }
                }
            }
        }
    }
}

void pushblock(Menu& m,const std::string& name) {
    m.local_versus=true;
    m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    std::cout<<std::setprecision(9);
    for(unsigned side:{0u,1u})for(unsigned stance:{0u,1u,2u})for(unsigned freeze:{0u,6u}) {
        m.practice_starts={680,1020};
        m.practice_keys_previous={};m.practice_keys_held={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        for(int t=0;t<6;++t)m.practice_tick();
        const auto label=name+" pushblock "+std::to_string(side)+" "+std::to_string(stance)+" "+std::to_string(freeze);
        auto& src=m.practice_players[side];auto& v=m.practice_players[1-side];
        v.practice_left=side==1;v.practice_right=side==0;v.practice_down=stance==1;
        if(stance==2){v.jump_height=180;v.jump_velocity=-3;}
        const auto stun=freeze?33u:4u;
        check(m.practice_guard(side,{0,stun,freeze,3},side==1),label+" initial guard");
        m.show_defense_contact(v);
        const float x0=src.practice_x,x1=v.practice_x;
        std::unique_ptr<Menu::NetplayState> saved;
        for(unsigned tick=0;tick<freeze+25;++tick) {
            m.practice_keys_held[1-side]=tick==0?48u:0u;
            m.practice_tick();
            const auto& a=m.native_fighter_state(v).variables;
            const auto elapsed=tick<freeze?0u:tick-freeze+1;
            const float travel=(src.practice_x-x0)*(side?1.f:-1.f);
            // Original Cerebella push records offset the origin behind the pose.
            const float authored_shift=name=="cerebella" && stance==0 && elapsed>=4 && elapsed<25 ?
                (elapsed==4?76.f:128.f)*(side?-1.f:1.f):0.f;
            if(v.practice_x!=x1+authored_shift || v.jump_height!=(stance==2?180.f:0.f))
                std::cerr<<"PUSH_MOTION "<<label<<" tick="<<tick<<" x="<<x1<<"->"<<v.practice_x
                    <<" y="<<v.jump_height<<" phase="<<int(v.guard_phase)<<" move="<<(v.scripted()?int(v.scripted()->move):-1)<<'\n';
            check(v.practice_x==x1+authored_shift && v.jump_height==(stance==2?180.f:0.f),label+" defender motion");
            check(v.blockstun==(elapsed?25-elapsed:stun) && v.guard_tick==elapsed &&
                  (elapsed || !travel) && (elapsed!=1 || travel==34) && (elapsed!=25 || travel==430),
                  label+" tick "+std::to_string(tick)+" distance "+std::to_string(travel));
            const unsigned pose=elapsed?(v.scripted()?v.scripted()->pose:v.movement_sprite):0;
            std::cout<<name<<' '<<side<<' '<<stance<<' '<<freeze<<' '<<tick<<' '<<v.hit_stop<<' '
                     <<v.blockstun<<' '<<a[0x5f].value_or(0)<<' '<<src.practice_x-x0<<' '<<pose<<' '
                     <<(elapsed==25?a[0x8a].value_or(0):0)<<'\n';
            if(elapsed==8)saved=snapshot_on_heap(m);
        }
        using GuardPhase = Menu::PracticeFighter::GuardPhase;
        check(!v.guard_locked() && v.guard_phase == (v.scripted() ? GuardPhase::none : GuardPhase::stun),
              label+" recovery");
        const auto recovered=Menu::online_state_checksum(*snapshot_on_heap(m));
        if (!v.scripted()) {
            const unsigned first = stance == 2 ? 887 : stance == 1 ? 879 : 871;
            for (unsigned t = 0; t < (stance == 1 ? 6u : 4u); ++t) {
                m.practice_tick();
                check(v.sprite() == first + t / 2, label+" post-guard pose at "+std::to_string(t));
            }
            check(v.guard_phase == (stance == 2 ? GuardPhase::air_recovery : GuardPhase::none),
                  label+" post-guard recovery");
        }
        m.load_netplay_state(*saved);
        for(int t=8;t<25;++t)m.practice_tick();
        check(Menu::online_state_checksum(*snapshot_on_heap(m))==recovered,label+" replay");
        // A second block cancels the remaining shove, keeps the original
        // push duration and freezes the defender for the new hitstop.
        m.load_netplay_state(*saved);
        auto& life=m.hud_stats[1-side];
        const auto hp=life.exact_life(),recoverable=life.recoverable_life;
        src.set_meter(100);v.set_meter(100);
        const auto stopped=src.practice_x;
        skullgirls::FoitHit follow{};follow.height=3;follow.stop=3;follow.stun=19;
        follow.chip=80;follow.meter=4;follow.responses={1,2,1,2};
        m.bind_native_contact(m.native_fighter_state(v),m.effect_parent_state(src,true),
                              m.practice_move_table(src),m.point_entity_id(side));
        check(m.practice_guard(side,{0,19,3,3},side==1,&follow),label+" second guard");
        const unsigned remaining_push=v.scripted()?16u:17u;
        check(v.blockstun==remaining_push && v.hit_stop==3 && life.exact_life()==hp-80 &&
              life.recoverable_life==recoverable && src.exact_meter()==103 && v.exact_meter()==100.75f,
              label+" chip and meter on a blocked follow-up");
        for(unsigned t=1;t<=20;++t) {
            m.practice_tick();
            check(v.blockstun==std::min(remaining_push,t>=3?remaining_push-std::min(remaining_push,t-3):remaining_push) && src.practice_x==stopped,label+" follow-up clock");
        }
    }
    if(name=="squigly") {
        // Challenge 8 can interrupt Squigly's regular entry with a block
        // before Stand. The incoming animation must release the point.
        m.practice_keys_previous={};m.practice_keys_held={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        for(int t=0;t<6;++t)m.practice_tick();
        auto& v=m.practice_players[1];const auto& moves=m.practice_move_table(v);
        auto& entry=v.sequel_entry.emplace();
        m.setup_regular_playback(entry,moves,m.native_fighter_state(v),v.practice_x,0,false);
        entry.start(m.named_record(moves,"s.PreBlock"));
        v.regular_tag_entry=true;v.practice_right=true;
        check(m.practice_guard(0,{0,15,2,3},false),"Block before tag recovery");
        m.show_defense_contact(v);
        for(unsigned tick=0;tick<27;++tick) {
            m.practice_keys_held[1]=tick==0?48u:0u;
            m.practice_tick();
            check(!v.sequel_entry&&!v.regular_tag_entry,"Guard takes over the incoming tag");
            check(v.blockstun==(tick<2?15:26-tick),"Pushblock after a regular tag counts down once per unfrozen tick");
        }
        check(!v.guard_locked(),"Pushblock after a tag releases the defender");
    }
}

// A Ringlet can disappear before its guard freeze has elapsed. Verify
// that the reserved fighter remains the source even after the child dies.
void pushblock_owners(Menu& m) {
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.fighters[0]={character("peacock"),character("filia")};
    m.fighters[1]={character("peacock")};
    m.locked_colors[0]={0,0};m.locked_colors[1]={0};
    for(bool right:{true,false})for(bool stays:{true,false}) {
        m.practice_starts=right?std::array<float,2>{1400,1950}:std::array<float,2>{2350,1800};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& team=m.practice_teams[0];auto& target=m.practice_players[1];
        for(int t=-6;t<60;++t) {
            m.practice_keys_held[0]=t==0?272u:0u;m.practice_tick();
            if(team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting)break;
        }
        check(team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting,"Filia assist entry");
        auto& reserve=team.assist->fighter;
        const auto point_x=m.practice_players[0].practice_x,reserve_x=reserve.practice_x;
        target.practice_right=right;target.practice_left=!right;
        reserve.ringlet_spikes.push_back({target.practice_x,right,1,team.assist->actor.slot,
                                          skullgirls::ringlet_spike_arm_frame+1});
        m.resolve_filia_projectiles(0);
        check(target.blockstun && target.hit_stop && target.recoil_source_slot==1,"reserve Ringlet guard");
        const auto freeze=target.hit_stop;
        reserve.ringlet_spikes.clear();
        // Isolate the first push from the assist's own movement.
        reserve.hit_stop=freeze+2;
        if(!stays)team.assist.reset();
        for(unsigned t=0;t<=freeze;++t) {
            m.practice_keys_held[1]=t==0?48u:0u;
            m.practice_tick();
        }
        check(m.practice_players[0].practice_x==point_x && target.guard_tick==1 &&
              (!stays || (team.assist && team.assist->fighter.practice_x==reserve_x+(right?-34.f:34.f))),
              "Ringlet pushblock must follow the launching reserve");
    }
}

void corner_recoil(Menu& m,const std::string& name) {
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.fighters[0]={character("filia")};
    std::cout<<std::setprecision(9);
    // Put the rear of the defender's camera box on either side of
    // the two-unit threshold. Keep a fractional starting coordinate.
    constexpr int gaps[]{0,2,3,18,95};
    constexpr int jab[]{30,30,22,9,0},strong[]{63,63,51,51,6};
    for(unsigned move:{97u,100u})for(bool right:{true,false})for(bool guard:{true,false})
    for(unsigned i=0;i<std::size(gaps);++i) {
        const auto gap=gaps[i];
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        auto& src=m.practice_players[0];auto& v=m.practice_players[1];
        const auto& root=m.practice_move_table(v);
        const float wall=95-root.camera_bounds[2]+gap;
        const float x=(right?3750.f-wall:wall)+0.25f;
        const float sign=right?1.f:-1.f;
        m.practice_starts={x-sign*310,x};m.reset_practice();m.practice_presentation={};
        for(int t=0;t<6;++t)m.practice_tick();
        const float x0=src.practice_x;
        const skullgirls::FoitHit* hit=nullptr;
        for(const auto& f:m.filia_move_table.animations.at(move))if(f.hit){hit=&*f.hit;break;}
        check(hit!=nullptr,name+" missing strike descriptor");
        const skullgirls::NormalHit normal{0,hit->stun,hit->stop,hit->height&3u};
        auto point=m.effect_parent_state(src,true);point.variables[0x1b]=1.f;
        m.bind_native_contact(m.native_fighter_state(v),point,m.filia_move_table,m.point_entity_id(0));
        if(guard){
            v.practice_left=!right;v.practice_right=right;
            check(m.practice_guard(0,normal,!right,hit),name+" guard");
        } else {
            v.take_hit(normal,!right,-1,m.cerebella_hit_reaction(*hit,v,false));
            m.record_practice_damage(0,hit->damage,-1,0,hit);
        }
        m.show_defense_contact(v);
        const auto freeze=v.hit_stop;
        for(unsigned t=0;t<=freeze+8;++t) {
            if(t)m.practice_tick();
            auto& a=m.native_fighter_state(v).variables;
            const auto [l,r]=m.practice_horizontal_limits();
            std::cout<<name<<' '<<move<<' '<<right<<' '<<guard<<' '<<gap<<' '<<t<<' '<<v.hit_stop<<' '
                     <<(src.practice_x-x0)<<' '<<v.practice_x<<' '<<v.recoil_x<<' '<<a[0x5f].value_or(-1)<<' '<<a[0x60].value_or(-1)<<' '<<l<<' '<<r<<'\n';
        }
        const auto travel=move==97?jab[i]:strong[i];
        check((x0-src.practice_x)*sign==travel,name+" corner recoil at gap "+std::to_string(gap));
    }
}

void corner_inputs(Menu& m,const std::string& name) {
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.fighters[0]={character("filia")};m.training_options.clear();
    // Drive the attack and guard through the normal input path,
    // including separation and collision checks before and after contact.
    for(unsigned button:{16u,32u})for(bool right:{true,false})for(bool guard:{true,false}){
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        auto& src=m.practice_players[0];auto& v=m.practice_players[1];
        const auto& root=m.practice_move_table(v);
        const float wall=95-root.camera_bounds[2];
        const float x=(right?3750.f-wall:wall)+0.25f;
        const float sign=right?1.f:-1.f;
        m.practice_starts={x-sign*172,x};m.reset_practice();m.practice_presentation={};
        for(int t=0;t<6;++t)m.practice_tick();
        const auto label=name+" corner command "+std::to_string(button);
        int contact=-1;unsigned stop=0;
        float origin=0,speed=0,remaining=0;
        for(int t=0;t<40;++t){
            m.practice_keys_held[0]=t==0?button:0u;
            m.practice_keys_held[1]=guard?(right?2u:1u):0u;m.practice_tick();
            if(contact<0 && (v.hit_stop||v.blockstun||v.hurt_group>=0)){
                contact=t;stop=v.hit_stop;
                auto& a=m.native_fighter_state(v).variables;
                remaining=a[0x5f].value_or(-1);speed=a[0x60].value_or(-1);
                origin=src.practice_x;
            }
            if(contact>=0 && t==contact+int(stop)+int(remaining))break;
        }
        check(contact==(button==16?5:13) && stop==(button==16?7:9) && remaining==(button==16?5:7) &&
              speed==(button==16?8:12),label+" contact");
        check(m.hud_stats[0].hits==unsigned(!guard) && m.hud_stats[0].blocked_hits==unsigned(guard) &&
              (origin-src.practice_x)*sign==(button==16?30:63) && v.practice_x==x,label+" recoil");
    }
}
void normal_chains(Menu& m,const std::string& name) {
    m.fighters[0]={character(name)};m.fighters[1]={character("filia")};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;
    for(bool right:{true,false})for(int mode=0;mode<3;++mode) {
        m.practice_starts={1875.f,1875.f+(right?1.f:-1.f)*(mode==2?575.f:114.f)};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& p=m.practice_players[0];
        for(int t=0;t<5;++t)m.practice_tick();
        const auto step=[&](unsigned key) {
            m.practice_keys_held[0]=key;m.practice_keys_held[1]=mode==1?(right?2u:1u):0u;
            m.practice_tick();
        };
        const auto attacking=[&]{return p.scripted()?p.scripted_attacking():p.active_normal>=0;};
        const auto& table=m.practice_move_table(p);
        const auto move=[&]() -> int {
            if(p.scripted())return int(p.scripted()->move);
            return p.active_normal>=0 && p.active_normal<=skullgirls::rapid_crouch_lp ?
                skullgirls::filia_foit_normals[p.active_normal]:-1;
        };
        step(16);
        check(attacking(),name+" light punch startup");
        const auto instance=p.attack_instance;
        const int source=move();
        const auto initial=snapshot_on_heap(m);
        int contact=-1,stop=0,end=1;
        for(;end<90 && attacking();++end) {
            if(contact<0 && p.hit_stop){contact=end-1;stop=p.hit_stop;}
            step(0);
        }
        const std::array<unsigned,4> buttons{1,2,4,5};
        const auto command=[&](unsigned code){
            return (16u<<buttons[code/2]) | (code%2 ? 4u:0u);
        };
        const auto label=[&](unsigned code) {
            return std::string(code%2?"c.":"s.")+
                ((name=="filia" || name=="fukua")?std::array{"Strong","Fierce","Fwd","RH"}[code/2]:
                    std::array{"MP","HP","MK","HK"}[code/2]);
        };
        const auto match=[&](int actual,unsigned code) {
            const auto& variant=table.names.at(actual);
            const auto prefix=label(code);
            return variant==prefix || variant.find(prefix+"_")==0;
        };
        const auto order=[&](unsigned code) {
            const auto& links=table.transitions.at(source);
            const auto target=m.named_record(table,label(code));
            return int(std::find_if(links.begin(),links.end(),[&](const auto& l){return l.target==target;})-links.begin());
        };
        const auto& stats=m.hud_stats[0];
        check(!attacking() && stats.hits==unsigned(mode==0) && stats.blocked_hits==unsigned(mode==1) &&
              (contact>=0)==(mode!=2),name+" jab control trial");
        // Try a single follow-up on both sides of the five-frame buffer,
        // across the freeze and on the last frame before recovery.
        std::vector<int> offsets;
        for(int tick:{1,contact-5,contact-4,contact,contact+1,contact+stop-1,contact+stop+1,end-1})
            if(tick>0 && tick<end)offsets.push_back(tick);
        // Peacock's missed jab returns to Stand on tick 22. The original
        // accepts a fresh edge there, but never a tap from tick 21.
        const bool peacock_whiff=name=="peacock" && mode==2;
        if(peacock_whiff) {
            check(end==23,"Peacock whiff recovery tick");
            offsets.push_back(21);
        }
        std::sort(offsets.begin(),offsets.end());
        offsets.erase(std::unique(offsets.begin(),offsets.end()),offsets.end());
        for(unsigned code=0;code<8;++code) {
            std::string accepted;
            const auto target=m.named_record(table,label(code));
            check(target<table.animations.size(),name+" missing normal "+label(code));
            for(int tick:offsets) {
                m.load_netplay_state(*initial);
                for(int k=1;k<tick;++k)step(0);
                int actual=-1;
                for(int frame=0;frame<90 && attacking();++frame) {
                    const bool frozen=p.hit_stop!=0;
                    step(frame==0?command(code):0u);
                    if(p.attack_instance==instance)continue;
                    check(!frozen,name+" advanced during hitstop");
                    actual=move();
                    break;
                }
                const bool eligible=(contact>=0 && tick+4>=contact) || (peacock_whiff && tick==22);
                check((actual>=0)==eligible && (!eligible || match(actual,code)),
                      name+" unexpected "+label(code)+" at tick "+std::to_string(tick));
                accepted+=actual>=0?'1':'0';
            }
            std::cout<<"single "<<name<<' '<<right<<' '<<mode<<' '<<source<<' '<<contact<<' '
                     <<stop<<' '<<end<<' '<<code<<' '<<target<<' '<<accepted<<'\n';
        }
        if(contact<0)continue;
        // Tap two different commands at opposite ends of the freeze.
        // The earlier command in the table takes priority in both orders.
        m.load_netplay_state(*initial);
        for(int t=1;t<=contact;++t)step(0);
        const auto frozen=snapshot_on_heap(m);
        for(unsigned first=0;first<8;++first)for(unsigned second=0;second<8;++second){
            if(first==second)continue;
            m.load_netplay_state(*frozen);
            for(int t=1;t<=stop;++t){
                step(t==1?command(first):t==stop?command(second):0u);
                check(p.attack_instance==instance,name+" advanced during hitstop");
            }
            step(0);
            const int actual=move();
            const int choice=actual<0?-1:match(actual,first)?int(first):match(actual,second)?int(second):-1;
            const int expected=int(order(first)<order(second)?first:second);
            check(p.attack_instance!=instance && choice==expected,name+" wrong priority for "+
                  label(first)+" then "+label(second));
            std::cout<<"pair "<<name<<' '<<right<<' '<<mode<<' '<<source<<' '<<contact<<' '<<stop<<' '
                     <<first<<' '<<second<<' '<<choice<<'\n';
        }
    }
}

// Place the active spike directly on each defender. Contact replay
// starts after startup, so it also covers a delayed shot after recovery.
void ringlet_responses(Menu& m,const std::string& name) {
    using Spin=Menu::RingletSpike::Spin;
    m.fighters[0]={character("filia")};m.local_versus=true;
    m.practice_width=2200;m.practice_height=2000;m.practice_floor=64;
    for(bool right:{true,false}) {
        const auto setup=[&] {
            m.practice_starts=right?std::array<float,2>{800,1200}:std::array<float,2>{1200,800};
            m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
            m.reset_practice();m.practice_presentation={};
            for(int t=0;t<6;++t)m.practice_tick();
        };
        auto& point=m.practice_players[0];auto& target=m.practice_players[1];
        for(bool used:{false,true})for(int mode=0;mode<4;++mode)for(float scale:{1.f,.375f}) {
            setup();
            point.script_state.bits[65]=used;
            auto& state=m.native_fighter_state(target);
            state.variables[0x53]=scale;
            if(mode==1){target.practice_right=right;target.practice_left=!right;}
            if(mode==2){target.jump_height=35;target.jump_velocity=1;}
            if(mode==3){target.hurt_group=0;target.recoil_landed=true;}
            point.ringlet_spikes.push_back({target.practice_x,right,1,0,skullgirls::ringlet_spike_arm_frame+1});
            const auto label=name+" Ringlet "+std::to_string(mode)+" "+std::to_string(used)+" "+std::to_string(right);
            const auto saved=snapshot_on_heap(m);
            const auto run=[&] {
                m.resolve_filia_projectiles(0);
                const auto& spike=point.ringlet_spikes.front();
                const auto& current=m.native_fighter_state(target);
                const auto stop=used || mode==1?12u:mode==3?55u:28u;
                const auto spin=stop==12?Spin::none:stop==55?Spin::otg:Spin::standard;
                check(spike.hit && target.hit_stop==stop && spike.spin==spin,label+" spin or hitstop");
                check(current.variables[0x53]==std::min(.5f,scale) && current.variables[0x5d]==2.f &&
                      point.script_state.bits[65]==true,label+" scale, response or owner bit");
                check(mode==1?target.blockstun && !m.hud_stats[0].hits:
                      m.hud_stats[0].damage==unsigned(600*scale) && target.recoil_x==(right?9.f:-9.f) &&
                      target.jump_velocity==16.f,label+" guard, damage or velocity");
                return Menu::online_state_checksum(*snapshot_on_heap(m));
            };
            const auto hash=run();
            const auto& current=m.native_fighter_state(target);
            std::cout<<name<<' '<<right<<' '<<used<<' '<<mode<<' '<<scale<<' '<<target.hit_stop<<' '
                     <<int(point.ringlet_spikes.front().spin)<<' '<<*current.variables[0x53]<<' '
                     <<*current.variables[0x5d]<<' '<<point.script_state.bits[65].value_or(false)<<'\n';
            m.load_netplay_state(*saved);
            check(run()==hash,label+" contact failed to replay");
            if(!used && mode<2 && scale==1) {
                for(unsigned t=0;t<190 && point.script_state.bits[65].value_or(false);++t)m.practice_tick();
                check(!point.script_state.bits[65].value_or(false) && m.native_fighter_state(target).variables[0x53]==1,
                      label+" recovery did not restore the next Ringlet");
            }
        }
        if(name!="cerebella" && name!="filia")continue;
        for(unsigned kind=0;kind<3;++kind) {
            setup();
            if(name=="cerebella") {
                auto& bella=*target.cerebella;bella.facing_right=!right;
                bella.start(182);bella.animate(m.cerebella_assets);bella.state.variables[0xa8]=12;
                target.active_normal=182;
            }
            const auto fire=[&] {
                if(kind==0)point.ringlet_spikes.push_back({target.practice_x,right,1,0,skullgirls::ringlet_spike_arm_frame+1});
                else point.tricobezoar=Menu::Tricobezoar{target.practice_x,125,right,1,0,kind==1?2u:4u};
                m.resolve_filia_projectiles(0);
            };
            fire();
            if(name=="cerebella") {
                check(target.cerebella->move==183 && target.hurt_group<0 && !m.hud_stats[0].damage,
                      name+" deflects Filia child "+std::to_string(kind));
            } else {
                const auto damage=kind==0?600u:kind==1?4750u:3000u;
                check(m.hud_stats[0].damage==damage,"Filia child damage "+std::to_string(kind));
                target.hit_stop=0;
                fire();
                check(m.hud_stats[0].damage==damage+(kind?0:300) && target.hit_stop==(kind?0u:12u),
                      "Filia child repeat condition "+std::to_string(kind));
            }
        }
    }
}

// Check who connects on the first contact tick, then replay the same
// inputs through hitstop and recovery from just before the two attacks.
void super_trades(Menu& m,const std::string& name) {
    // Start Gregor with a real command. Time a normal to collide with
    // its first active hit. Reverse both slots and the physical facing.
    struct Trial {const char* fighter;unsigned keys;int press,contact;unsigned damage;float gap=850;};
    constexpr Trial trials[]={
        {"filia",64,109,121,1500},{"cerebella",128,113,122,600,750},
        {"peacock",32,105,119,788},{"parasoul",68,105,121,1425,840},
        {"msfortune",16,112,118,338},{"painwheel",16,113,121,300},
        {"robofortune",64,105,122,270},{"valentine",32,106,119,210},
        {"squigly",128,111,120,300},{"fukua",64,109,121,1275},
        {"double",32,105,117,825},{"bigband",32,106,117,1050},
        {"eliza",32,110,121,825},{"beowulf",128,106,118,488},
        {"annie",512,105,122,1425,900},{"umbrella",16,105,116,525},
        {"marie",16,116,123,375},{"blackdahlia",128,107,117,638}
    };
    const auto* trial=std::find_if(std::begin(trials),std::end(trials),[&](const auto& c){return c.fighter==name;});
    check(trial!=std::end(trials),name+" missing Gregor trade");
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    std::array<float,12> expected{};
    // At 800 units Cerebella's s.LK interrupts Gregor, whose box
    // ends 41 units short. Keep that spacing as a one-sided control
    // alongside the simultaneous contact observed at 750 units.
    for(unsigned pass=0;pass<(name=="cerebella"?2u:1u);++pass)
    for(unsigned side:{0u,1u})for(bool right:{true,false}) {
        const bool interrupted = pass==1;
        const float gap = interrupted ? 800.f : trial->gap;
        const unsigned back=right?1u:2u;
        const auto sign=right?1.f:-1.f;
        m.fighters[side]={character("filia")};m.fighters[1-side]={character(name)};
        m.practice_starts[side]=1875.f-sign*gap*0.5f;
        m.practice_starts[1-side]=3750.f-m.practice_starts[side];
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& f=m.practice_players[side];auto& g=m.practice_players[1-side];
        if(auto* actor=g.scripted())actor->facing_right=!right;
        for(int t=0;t<6;++t)m.practice_tick();
        const auto step=[&](int t) {
            m.practice_keys_held[side]=t==-2?4u:t==-1?4u|back:t==0?back|(24u<<4):0u;
            m.practice_keys_held[1-side]=t==trial->press?trial->keys:t>trial->press?trial->keys&4u:0u;
            m.practice_tick();
        };
        const auto& s=m.hud_stats[side];const auto& d=m.hud_stats[1-side];
        for(int t=-2;t<trial->contact;++t)step(t);
        check(f.blockbuster_playback && !s.hits && !d.hits,name+" premature super contact");
        check(f.blockbuster_playback->value(0x26)==0.f,name+" Gregor started at the undizzy limit");
        const auto saved=snapshot_on_heap(m);
        const auto finish=[&](bool emit) {
            step(trial->contact);
            if(interrupted) {
                check(!s.hits && d.hits==1 && d.last_hit==600 && s.life==14900 && d.life==15500 &&
                      f.hurt_group>=0 && g.hurt_group<0 && !f.blockbuster_playback &&
                      f.recoil_x==-11.f*sign && f.hurt_hold==20 && !g.hurt_hold,
                      name+" Gregor should fall short at 800 units");
                const auto impact=Menu::online_state_checksum(*snapshot_on_heap(m));
                for(int t=0;t<120;++t){m.practice_keys_held={};m.practice_tick();}
                check(!f.blockbuster_playback && f.hurt_group<0 && g.hurt_group<0 &&
                      s.life==14900 && d.life==15500,name+" interrupted Gregor caused late damage");
                return std::pair{impact,Menu::online_state_checksum(*snapshot_on_heap(m))};
            }
            check(s.hits==1 && d.hits==1 && f.hurt_group>=0 && g.hurt_group>=0 && !f.blockbuster_playback,
                  name+" lost simultaneous super contact");
            check(s.last_hit==450 && d.last_hit==trial->damage && s.life==15500-d.last_hit && d.life==15050,
                  name+" wrong counter damage on a super trade");
            check(f.scaling_hits==1 && g.scaling_hits==1 && f.hit_stop && f.hit_stop==g.hit_stop &&
                  g.recoil_x==24.f*sign && g.hurt_hold==30,name+" wrong recoil or hitstop on a super trade");
            const std::array<float,12> current{f.exact_meter(),g.exact_meter(),f.recoil_x*sign,g.recoil_x*sign,
                f.jump_velocity,g.jump_velocity,float(f.hit_stop),float(g.hit_stop),
                float(f.hurt_group),float(g.hurt_group),float(f.hurt_hold),float(g.hurt_hold)};
            if(!side && right)expected=current;
            check(current==expected,name+" player order or facing changed a super trade");
            if(emit) {
                const auto move=g.scripted()?int(g.scripted()->move):g.visual.source;
                const auto record=g.scripted()?g.scripted()->record:g.visual.next_record;
                std::cout<<"T "<<name<<' '<<side<<' '<<right<<' '<<move<<' '<<record
                         <<' '<<f.reaction_code<<' '<<g.reaction_code<<' '<<d.last_hit<<' '<<s.last_hit;
                for(float field:current)std::cout<<' '<<field;
                std::cout<<'\n';
            }
            const auto impact=Menu::online_state_checksum(*snapshot_on_heap(m));
            for(int t=0;t<120;++t){m.practice_keys_held={};m.practice_tick();}
            check(!f.blockbuster_playback && f.hurt_group<0 && g.hurt_group<0 &&
                  s.life==15500-trial->damage && d.life==15050,name+" interrupted super resumed on recovery");
            return std::pair{impact,Menu::online_state_checksum(*snapshot_on_heap(m))};
        };
        const auto result=finish(true);
        m.load_netplay_state(*saved);
        check(finish(false)==result,name+" super trade changed on replay");
    }
}

void standing_trades(Menu& m,const std::string& name) {
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    std::cout<<std::setprecision(9)<<std::noboolalpha;
    for(bool right:{true,false})for(unsigned key:{16u,32u,64u,128u,256u,512u})for(int offset:{0,-1,1}) {
        const float start=right?1800.f:1950.f;
        const auto label=name+" "+std::to_string(right)+" "+std::to_string(key)+" "+std::to_string(offset);
        m.practice_starts={start,3750.f-start};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& a=m.practice_players[0];auto& b=m.practice_players[1];
        if(auto* actor=a.scripted())actor->facing_right=right;
        if(auto* actor=b.scripted())actor->facing_right=!right;
        for(int i=0;i<6;++i)m.practice_tick();
        const auto saved=snapshot_on_heap(m);
        const auto run=[&] {
            int t=0;
            for(;t<40;++t) {
                m.practice_keys_held[0]=t==1?key:0;
                m.practice_keys_held[1]=t==1+offset?key:0;
                m.practice_tick();
                if(m.hud_stats[0].hits || m.hud_stats[1].hits)break;
            }
            const auto state=[&](unsigned i) {
                const auto& p=m.practice_players[i];const auto& h=m.hud_stats[i];
                return std::tuple{h.hits,h.last_hit,h.exact_life(),p.hurt_group,p.hit_stop,p.hurt_hold,
                                  p.exact_meter(),p.jump_velocity,p.scaling_hits};
            };
            const auto left=state(0),right_state=state(1);
            const bool first=m.hud_stats[0].hits!=0,second=m.hud_stats[1].hits!=0;
            // Both heavy kicks can stay active across the one-tick offset.
            const bool overlap=(name=="filia" || name=="fukua") && key==512;
            const bool reached=!(name=="double" && key==64) && !(name=="umbrella" && key==512);
            check(first==(reached && (offset>=0 || overlap)) && second==(reached && (offset<=0 || overlap)),
                  label+" standing attack order changed");
            if(!offset)check(left==right_state && a.recoil_x==-b.recoil_x,label+" unequal trade");
            for(unsigned i=0;i<2;++i)if(m.hud_stats[i].hits) {
                auto& victim=m.practice_players[1-i];auto& stats=m.hud_stats[i];
                check(victim.hurt_group>=0 && victim.scaling_hits==1 && victim.hit_stop &&
                      m.native_fighter_state(victim).variables[0x46].value_or(0)>0,
                      label+" lost counter state");
                check(stats.notice && std::wstring_view(stats.notice)==L"Counter Hit" &&
                      m.hud_stats[1-i].life==15500-stats.last_hit,label+" counter display or life");
                if(key==16 && name=="filia")check(stats.last_hit==450,label+" Filia counter jab");
                if(key==32 && name=="blackdahlia")
                    check(victim.reaction_code==5 && victim.hit_stop==3 && stats.last_hit==300,
                          label+" Dahlia MP reads the outgoing attack flag on both sides");
                if(key==16 && name=="msfortune")
                    check(m.hud_stats[1-i].exact_life()==15162.f,label+" Fortune's jab settles fractional life");
            }
            const auto contact=Menu::online_state_checksum(*snapshot_on_heap(m));
            for(int i=0;i<65;++i){m.practice_keys_held={};m.practice_tick();}
            if(!offset)check(state(0)==state(1),label+" unequal recovery");
            return std::tuple{t,left,right_state,contact,Menu::online_state_checksum(*snapshot_on_heap(m))};
        };
        const auto result=run();
        m.load_netplay_state(*saved);
        check(run()==result,label+" trade or recovery changed on replay");
        if(key==16) {
            // Test both players' MP at the same time. When one jab
            // connects first only that player can use the on-hit link.
            m.load_netplay_state(*saved);
            for(int i=0;i<=std::get<0>(result);++i) {
                m.practice_keys_held[0]=i==1?key:0;
                m.practice_keys_held[1]=i==1+offset?key:0;
                m.practice_tick();
            }
            const auto impact=snapshot_on_heap(m);
            const std::array<std::uint64_t,2> original{a.attack_instance,b.attack_instance};
            const std::array<unsigned,2> freeze{a.hit_stop,b.hit_stop};
            const std::array<bool,2> eligible{offset>0,offset<0};
            for(unsigned i=0;i<2;++i) {
                const auto& p=m.practice_players[i];
                const auto count=p.scripted()?p.scripted()->value(3):float(p.normal_contact);
                check(count==float(eligible[i]),label+" interrupted jab kept its cancel contacts");
            }
            for(unsigned delay:{1u,2u,5u,7u,8u,9u,12u}) {
                const auto repeat=[&] {
                    m.load_netplay_state(*impact);
                    std::array<unsigned,2> armed{},started{};
                    for(unsigned i=1;i<=13;++i) {
                        m.practice_keys_held[0]=m.practice_keys_held[1]=i==delay?32u:0u;
                        m.practice_tick();
                        for(unsigned side=0;side<2;++side) {
                            const auto& p=m.practice_players[side];
                            const auto* actor=p.scripted();
                            if(!armed[side] && (actor?actor->frozen_command.has_value():p.queued_followup>=0))
                                armed[side]=i;
                            if(!started[side] && p.attack_instance!=original[side])started[side]=i;
                        }
                    }
                    for(unsigned i=0;i<2;++i) {
                        const auto latch=eligible[i] && delay<=freeze[i]?delay:0u;
                        const auto next=eligible[i]?std::max(freeze[i]+1,delay):0u;
                        check(armed[i]==latch && started[i]==next,label+" MP after jab at +"+std::to_string(delay));
                    }
                    return Menu::online_state_checksum(*snapshot_on_heap(m));
                };
                const auto hash=repeat();
                check(repeat()==hash,label+" MP after trade failed to replay");
            }
        }
        std::cout<<label<<' '<<std::get<0>(result)<<' '<<std::get<1>(std::get<1>(result))<<' '
                 <<std::get<1>(std::get<2>(result))<<'\n';
    }
}

// Place an armed child directly over a real LP+MK assist. The point
// is either clear or overlapping. The third setup adds projectile
// protection on the reserve to distinguish a miss from a lost contact.
void filia_assists(Menu& m,const std::string& name) {
    m.local_versus=true;
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]={0};m.locked_colors[1]={0,0};
    m.fighters[0]={character("filia")};m.fighters[1]={character("filia"),character(name)};
    std::cout<<std::setprecision(9)<<std::noboolalpha;
    for(bool right:{true,false}) {
        m.practice_starts=right?std::array<float,2>{1200,1910}:std::array<float,2>{2550,1840};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        for(int t=-20;t<19;++t){m.practice_keys_held[1]=t==0?272u:0u;m.practice_tick();}
        auto& team=m.practice_teams[1];
        check(team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting,name+" reserve did not enter");
        const auto saved=snapshot_on_heap(m);
        for(unsigned kind:{0u,1u,2u,3u})for(unsigned mode:{0u,1u,2u}) {
            m.load_netplay_state(*saved);
            auto& owner=m.practice_players[0];auto& target=m.practice_players[1];auto& body=team.assist->fighter;
            const auto x=body.practice_x;
            target.practice_x=mode==1?x:x+(right?600.f:-600.f);
            if(mode==2) {
                if(!body.scripted())body.active_normal=0;
                m.native_fighter_state(body).variables[0x3d]=32.f;
            }
            const auto& reserve=team.health[1];
            const auto before=reserve.exact_life();
            const auto marker=m.native_fighter_state(body).variables[0x84].value_or(0);
            const auto mask=m.native_fighter_state(body).variables[0x3d].value_or(0.f);
            const bool exposed=mode!=2 && name!="msfortune" && name!="marie";
            const auto label=name+" "+std::to_string(right)+" "+std::to_string(kind)+" "+std::to_string(mode);
            check(marker==1.f && (mask==3 || mask==32)==!exposed,label+" reserve vulnerability");
            owner.script_state.bits[65]=kind==1;
            if(kind<2)owner.ringlet_spikes.push_back({x,right,1,0,skullgirls::ringlet_spike_arm_frame+1});
            else owner.tricobezoar=Menu::Tricobezoar{x,125,right,1,0,kind==2?2u:4u};
            const auto sprite=kind<2?owner.ringlet_spikes.front().sprite():owner.tricobezoar->sprite();
            check(m.practice_attack_overlap(sprite,x,kind<2?0.f:125.f,right,body,!body.mirror(!right)).has_value(),
                  label+" reserve setup did not overlap");
            const auto contact=snapshot_on_heap(m);
            const auto run=[&] {
                m.resolve_filia_projectiles(0);
                auto& assist=team.assist->fighter;
                const auto& state=m.native_fighter_state(assist);
                const unsigned base=kind<2?600:kind==2?4750:3000;
                const float loss=before-team.health[1].exact_life();
                check(loss==(exposed?std::ceil(base*1.35f*1.5f):0.f) && state.variables[0x46].value_or(0)==float(exposed),
                      label+" reserve damage or counter");
                check(m.hud_stats[0].damage==(mode==1?base:0u),label+" independent point contact");
                check(assist.hit_stop==(exposed?(kind==0?28:kind==1?12:14):0) &&
                      assist.hurt_hold==(exposed?(kind<2?12:15):0),label+" reserve hitstop or stun");
                const bool struck=exposed || mode==1;
                if(kind<2) {
                    const auto& spike=owner.ringlet_spikes.front();
                    check(spike.hit==struck && owner.script_state.bits[65]==(kind==1 || struck) &&
                          (spike.spin==Menu::RingletSpike::Spin::standard)==(struck && kind==0),
                          label+" spike spin or owner marker");
                    check(state.variables[0x53].value_or(1)==(exposed?.5f:1.f),label+" reserve scale");
                } else {
                    check(bool(owner.tricobezoar)!=exposed,label+" projectile lifetime");
                    check(bool(owner.tricobezoar && owner.tricobezoar->can_hit())!=struck,
                          label+" spent projectile descriptor");
                }
                const auto result=std::tuple{loss,m.hud_stats[0].damage,assist.hit_stop,assist.hurt_hold,
                                             Menu::online_state_checksum(*snapshot_on_heap(m))};
                m.resolve_filia_projectiles(0);
                check(Menu::online_state_checksum(*snapshot_on_heap(m))==std::get<4>(result),
                      label+" duplicate same-frame contact");
                return result;
            };
            const auto result=run();
            m.load_netplay_state(*contact);
            check(run()==result,label+" reserve contact changed on replay");
            std::cout<<label<<' '<<mask<<' '<<marker<<' '<<std::get<0>(result)<<' '<<std::get<1>(result)
                     <<' '<<std::get<2>(result)<<' '<<std::get<3>(result)<<'\n';
        }
    }
}

// Call each reserve using LP+MK. Launch Bang, light Napalm Shot or
// George's kart from four timings while the reserve performs its assist.
void assist_projectiles(Menu& m,const std::string& name) {
    if(name!="peacock")load_combat_data(m,"peacock");
    if(name!="parasoul")load_combat_data(m,"parasoul");
    m.local_versus=true;
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]={0};m.locked_colors[1]={0,0};
    m.fighters[1]={character("filia"),character(name)};
    unsigned contacts=0;
    for(unsigned move:{167u,210u,193u})for(bool right:{true,false})for(int delay:{0,8,16,24}) {
        m.fighters[0]={character(move==210?"parasoul":"peacock")};
        m.practice_starts=right?std::array<float,2>{1200,1910}:std::array<float,2>{2550,1840};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& point=m.practice_players[0];auto& target=m.practice_players[1];auto& team=m.practice_teams[1];
        for(int i=0;i<20;++i)m.practice_tick();
        const auto remaining=[&] {return team.health[1].exact_life();};
        const auto before=remaining();
        const auto tick=[&](int t) {
            m.practice_keys_held[1]=t==0?272u:0;
            if(t==delay){point.scripted()->facing_right=right;point.scripted()->start(move);++point.attack_instance;}
            m.practice_tick();
        };
        for(int t=0;t<18;++t)tick(t);
        const auto label=name+" "+std::to_string(move)+" "+std::to_string(right)+" "+std::to_string(delay);
        check(team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting,label+" reserve did not enter");
        const auto saved=snapshot_on_heap(m);
        const auto run=[&] {
            int hit=-1,other=-1,exit=-1;
            unsigned stop=0,stun=0;
            float meter=0,enemy=0,counter=0;
            for(int t=18;t<180;++t) {
                tick(t);
                if(target.hurt_group>=0 && other<0)other=t;
                if(!team.assist || team.assist->phase==Menu::PracticeAssist::Phase::leaving){exit=t;break;}
                auto& f=team.assist->fighter;
                if(hit<0 && remaining()!=before) {
                    hit=t;stop=f.hit_stop;stun=f.hurt_hold;
                    meter=target.exact_meter();enemy=point.exact_meter();
                    counter=m.native_fighter_state(f).variables[0x46].value_or(0);
                    check(f.hurt_group>=0 && f.scaling_hits==1,label+" missing assist reaction");
                }
            }
            return std::tuple{hit,other,exit,before-remaining(),stop,stun,meter,enemy,counter,
                              Menu::online_state_checksum(*snapshot_on_heap(m))};
        };
        const auto result=run();
        const auto [hit,other,exit,loss,stop,stun,meter,enemy,counter,hash]=result;
        std::cout<<label<<' '<<hit<<' '<<other<<' '<<exit<<' '<<loss<<' '<<stop<<' '<<stun<<' '<<meter<<' '<<enemy<<' '<<counter<<'\n';
        check(exit>=0,label+" reserve did not leave");
        if(hit>=0) {
            const float expected=(move==167?472.5f:move==210?506.25f:877.5f)*(counter>0?1.5f:1.f);
            ++contacts;
            const unsigned expected_stun=move==167?18u:move==210?24u:23u;
            const unsigned minimum_stop=move==167?11u:move==210?10u:9u;
            check(loss==std::ceil(expected) && stun==expected_stun && stop>=minimum_stop,
                  label+" reserve life, stun or hitstop disagrees with descriptor");
        }
        if(name=="filia" && move==167) {
            if(delay==0)check(hit==24 && other<0,label+" first contact stops Bang before the point");
            if(delay==16)check(hit<0 && other==42,label+" Bang misses the assist and reaches the point");
        }
        if(name=="parasoul" && move==167 && delay==0)
            check(hit==26 && other==26,label+" both overlapping fighters register on the same tick");
        m.load_netplay_state(*saved);
        check(run()==result,label+" reserve reaction did not replay");
    }
    check(contacts>0 && contacts<24,name+" assist fixtures must exercise both hits and misses");
}

using DescriptorKey=std::array<int,3>;
std::map<const skullgirls::FoitHit*,DescriptorKey> index_hits(const skullgirls::FoitMoveTable& table) {
    std::map<const skullgirls::FoitHit*,DescriptorKey> descriptors;
    for(int id=0;id<int(table.animations.size());++id) {
        const auto add=[&](const auto& frame,int index) {
            if(frame.hit)descriptors[&*frame.hit]={id,index,-1};
            for(int v=0;v<int(frame.variants.size());++v)
                if(frame.variants[v].hit)descriptors[&*frame.variants[v].hit]={id,index,v};
        };
        const auto& clip=table.animations[id];
        for(int index=0;index<int(clip.size());++index)add(clip[index],index);
        if(table.tick_overrides[id])add(table.tick_overrides[id]->frame,-1);
    }
    return descriptors;
}

// The call uses LP+MK. Select each scripted fighter's standing light
// punch from a real input, or Filia's default Updo. Advance only the
// reserve so the defending pose and protection mask stay fixed.
void assist_attacks(Menu& m,const std::string& name) {
    if(name!="cerebella")load_combat_data(m,"cerebella");
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    const auto hits=index_hits(m.practice_move_table(m.practice_players[0]));
    int jab=-1;
    if(name!="filia") {
        m.practice_starts={1200,1800};m.reset_practice();m.practice_presentation={};
        for(int t=0;t<6;++t)m.practice_tick();
        m.practice_keys_held[0]=16;m.practice_tick();
        jab=int(m.practice_players[0].scripted()->move);
    }
    m.locked_colors[0]={0,0};m.locked_colors[1]={0};
    m.fighters[0]={character("filia"),character(name)};m.fighters[1]={character("cerebella")};
    std::cout<<std::setprecision(9)<<std::noboolalpha;
    unsigned contacts=0;
    for(bool right:{true,false})for(unsigned distance:{180u,300u,550u}) {
        const float x=right?1400.f:2350.f;
        m.practice_starts={x,x+(right?float(distance):-float(distance))};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        for(int t=-20;t<15;++t){m.practice_keys_held[0]=t==0?272u:0u;m.practice_tick();}
        auto& team=m.practice_teams[0];auto& target=m.practice_players[1];
        check(bool(team.assist),name+" no assist");
        if(jab>=0)team.assist->command.move=jab;
        const auto saved=snapshot_on_heap(m);
        int first=-1;
        unsigned loss=0;
        for(int mode:{0,1,2,3}) {
            const auto label=name+" "+std::to_string(right)+" "+std::to_string(distance)+" "+std::to_string(mode);
            const auto run=[&] {
                m.load_netplay_state(*saved);
                target.practice_right=mode==1 && right;
                target.practice_left=mode==1 && !right;
                target.cerebella->state.variables[0x3d]=mode==2?3.f:mode==3?32.f:0.f;
                int when=-1;
                DescriptorKey record{-1,-1,-1};
                unsigned stop=0;
                float form=0;
                for(int t=15;t<130 && team.assist;++t) {
                    m.advance_practice_assists(0,m.practice_width);
                    if(!m.hud_stats[0].hits && !m.hud_stats[0].blocked_hits) {
                        if(!team.assist || team.assist->phase==Menu::PracticeAssist::Phase::leaving)break;
                        continue;
                    }
                    check(bool(team.assist),label+" dropped an attacking reserve");
                    auto& f=team.assist->fighter;
                    const auto* h=m.current_practice_hit(f);
                    check(h && hits.count(h),label+" missing incoming record");
                    when=t;record=hits.at(h);stop=f.hit_stop;
                    const auto& state=target.cerebella->state;
                    check(state.last_contact_id==Menu::assist_entity_id(0,1) && state.last_contact &&
                          m.native_fighter_state(f).last_contact_id==Menu::point_entity_id(1),
                          label+" wrong attacking or receiving body");
                    form=state.last_contact->variables[0x8b].value_or(0.f);
                    check(stop==h->stop,label+" attacker hitstop");
                    break;
                }
                const unsigned taken=15500-m.hud_stats[1].life;
                const auto blocked=m.hud_stats[0].blocked_hits;
                if(mode==0) {first=when;loss=taken;}
                check(when==(mode==2?-1:first),label+" contact changed with protection");
                if(when<0)check(!taken && !blocked && target.hurt_group<0,label+" damage without contact");
                else if(mode==1)check(blocked==1 && target.blockstun && !m.hud_stats[0].hits,label+" failed to block");
                else {
                    check(!blocked && taken==loss && taken>0 && target.hurt_group>=0,label+" strike or projectile gate");
                    if(name=="msfortune")check(taken==225,label+" Fortune form modifier");
                }
                return std::tuple{when,record,form,taken,stop,target.hit_stop,target.hurt_hold,target.blockstun,
                                  Menu::online_state_checksum(*snapshot_on_heap(m))};
            };
            const auto expected=run();
            check(run()==expected,label+" lost assist attack after restore");
            const auto& [when,record,form,taken,stop,freeze,stun,guard,checksum]=expected;
            std::cout<<label<<' '<<when<<' '<<record[0]<<' '<<record[1]<<' '<<record[2]<<' '<<form<<' '
                     <<taken<<' '<<stop<<' '<<freeze<<' '<<stun<<' '<<guard<<'\n';
        }
        if(first>=0)++contacts;
    }
    check(contacts>0,name+" attack fixture missed at every distance");
}

// Call Filia as the reserve, then press LP or MP with each attacker.
// Capture the exact descriptor selected for each reserve contact.
void assist_strikes(Menu& m,const std::string& name) {
    m.local_versus=true;
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]={0};m.locked_colors[1]={0,0};
    m.fighters[1]={character("filia"),character("filia")};
    using Key=DescriptorKey;
    const auto descriptors=index_hits(m.practice_move_table(m.practice_players[0]));
    std::cout<<std::setprecision(9)<<std::noboolalpha;
    unsigned contacts=0;
    for(bool right:{true,false})for(int distance:{225,300,450,650})
    for(int delay:{12,20})for(unsigned key:{16u,32u}) {
        const float x=right?1200.f:2550.f;
        m.practice_starts={x,x+(right?distance:-distance)};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& point=m.practice_players[0];auto& target=m.practice_players[1];auto& team=m.practice_teams[1];
        for(int i=0;i<20;++i)m.practice_tick();
        const auto remaining=[&] {return team.health[1].exact_life();};
        const auto label=name+" "+std::to_string(right)+" "+std::to_string(distance)+" "+
                         std::to_string(delay)+" "+std::to_string(key);
        const auto tick=[&](int t) {
            m.practice_keys_held[1]=t==0?272u:0;
            m.practice_keys_held[0]=t==delay?key:0;
            m.practice_tick();
        };
        for(int t=0;t<11;++t)tick(t);
        const auto saved=snapshot_on_heap(m);
        const auto run=[&] {
            int other=-1;
            std::vector<std::tuple<int,Key,float,float,float,unsigned,unsigned,float,float>> hits;
            for(int t=11;t<95;++t) {
                const float life=remaining();
                const float scale=team.assist?team.assist->fighter.script_state.variables[0x53].value_or(1.f):1.f;
                tick(t);
                if(target.hurt_group>=0&&other<0)other=t;
                if(remaining()==life)continue;
                check(team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting,label+" lost reserve on contact");
                const auto& reserve=*team.assist;
                const auto* hit=reserve.point_contact.descriptor;
                check(hit && descriptors.count(hit) && reserve.fighter.hurt_group>=0,label+" missing reserve hit record");
                hits.emplace_back(t,descriptors.at(hit),scale,life,remaining(),point.hit_stop,reserve.fighter.hurt_hold,
                                  reserve.fighter.script_state.variables[0x46].value_or(0.f),
                                  m.native_fighter_state(point).variables[0x8b].value_or(0.f));
            }
            return std::tuple{other,hits,Menu::online_state_checksum(*snapshot_on_heap(m))};
        };
        const auto result=run();
        const auto& [other,hits,checksum]=result;
        std::cout<<label<<' '<<other<<' '<<hits.size();
        for(const auto& [t,record,scale,life,after,stop,stun,counter,form]:hits)
            std::cout<<' '<<t<<' '<<record[0]<<' '<<record[1]<<' '<<record[2]<<' '<<scale
                     <<' '<<life<<' '<<after<<' '<<stop<<' '<<stun<<' '<<counter<<' '<<form;
        std::cout<<'\n';
        // Explicitly guard the independent target histories. A held
        // attack must not repeat, but a later record can hit both bodies.
        if(name=="filia" && distance==225 && delay==12 && key==16)
            check(other==17 && hits.size()==1 && std::get<0>(hits[0])==25 &&
                  std::get<4>(hits[0])==15500-std::ceil(405*(std::get<7>(hits[0])>0?1.5f:1.f)),label+" jab reaches the assist after point hitstop");
        if(name=="squigly" && distance==300 && delay==20 && key==32)
            check(other==44 && hits.size()==2 && std::get<0>(hits[0])==33 &&
                  std::get<0>(hits[1])==44,label+" second hit reaches both fighters");
        if(name=="msfortune" && distance==225 && delay==12 && key==32) {
            check(hits.size()==5,label+" expected four light hits and the finisher");
            for(int i=0;i<5;++i)check(std::get<0>(hits[i])==24+4*i,label+" multi-hit spacing");
        }
        if(!hits.empty())++contacts;
        m.load_netplay_state(*saved);
        check(run()==result,label+" assist contact, hitstop or meter changed after replay");
    }
    check(contacts>0 && contacts<32,name+" expected both reserve contacts and misses");
}

// Drive the normal through the real input, contact and hitstop paths. A
// midstage launch lands before the wall in this fixture. The corner case
// enters the defender's impact records and returns toward the attacker.
void wall_bounce(Menu& m,const std::string& name) {
    m.fighters[0]={character("filia")};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    for(bool right:{true,false})for(bool corner:{true,false}) {
        const float sign=right?1.f:-1.f;
        const float start=corner?3310.f:1400.f;
        const float x=right?start:m.practice_width-start;
        const auto label=name+(corner?" corner":" midstage")+(right?" right":" left");
        m.practice_starts={x,x+sign*180};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& v=m.practice_players[1];
        if(auto* actor=v.scripted())actor->facing_right=!right;
        const auto& table=m.practice_move_table(v);
        for(int t=0;t<6;++t)m.practice_tick();
        m.practice_keys_held[0]=512u;
        m.practice_tick();m.practice_keys_held[0]=0;
        for(int t=1;t<36 && !v.hit_stop;++t)m.practice_tick();
        check(v.heavy_reaction==skullgirls::HeavyReaction::wall_bounce && v.hit_stop==14 &&
              v.recoil_x==30*sign && v.jump_velocity==18 && m.hud_stats[0].damage==1000,
              label+" standing HK must launch with the original impulse");
        const auto origin=v.practice_x;
        // The wider impact pose can still separate the bodies during
        // hitstop. FUN_0049d2b0 splits the 21-unit overlap and truncates
        // both final world positions, giving +10 on the right and -11 on the left.
        const auto separation=name=="bigband"?(right?10.f:-11.f):0.f;
        for(unsigned n=0;n<14;++n) {
            m.practice_tick();
            check(v.practice_x==origin+separation && !v.jump_height && v.jump_velocity==18 &&
                  v.hit_stop==13-n,label+" unexpected displacement or launch during hitstop");
        }
        const auto playback=[&]() -> const skullgirls::FoitEffectPlayback* {
            if(v.reaction_playback)return &*v.reaction_playback;
            if(v.robofortune && v.robofortune->reaction)return &*v.robofortune->reaction;
            return nullptr;
        };
        m.practice_tick();
        check(playback() && playback()->table==&table && table.names[playback()->move]==(name=="double"?"Wallbounce_Fly":"Hit_Wallbounce") &&
              v.jump_height==(name=="double"?0.f:18.f) && std::abs(v.jump_velocity-(18-table.initial_variables[0x36]))<0.0001f,
              label+" launch must use the defender's gravity");
        const auto saved=snapshot_on_heap(m);
        if(v.reaction_playback) {
            const auto hash=Menu::online_state_checksum(*saved);
            ++v.reaction_playback->ticks;
            check(Menu::online_state_checksum(*snapshot_on_heap(m))!=hash,label+" reaction clock missing from checksum");
            v.take_hit({0,12,3,3},!right,-1);
            check(!v.reaction_playback,label+" new hit kept the old trajectory");
            m.load_netplay_state(*saved);
        }
        const auto run=[&] {
            int impact=-1,release=-1,landing=-1,recovery=-1;
            bool departed=false;
            float impact_x=0;
            for(int t=1;t<200;++t) {
                m.practice_tick();
                if(v.hurt_group<0){recovery=t;break;}
                const auto* r=playback();
                check(r && r->move<table.names.size(),label+" reaction lost its animation");
                const auto& move=table.names[r->move];
                if(move=="Wallbounce_ForReal" && impact<0) {
                    impact=t;impact_x=v.practice_x;
                    check(std::abs(r->value(0x9e)-24.f)<0.001f && v.jump_velocity>=8.f,
                          label+" immediate impact records must reverse recoil");
                }
                if(move=="Wallbounce_To_FrontFall") {
                    if(release<0)release=t;
                    const float travel=sign*(impact_x-v.practice_x);
                    if(name=="bigband" && t-release<=2) {
                        // His wide pose 707 meets the advancing s.HK. Native
                        // 0049d2b0 pushes him back into the wall for two
                        // updates. Pose 708 moves 40, less a 24/25 correction.
                        check(travel==(t-release==0?(right?1.f:0.f):t-release==1?0.f:right?16.f:15.f),
                              label+" wrong Big Band wall separation");
                    } else if(t==release)check(travel>0,label+" wall exit went in the wrong direction");
                    departed|=travel>0;
                }
                if(move.find("OnFloor_")==0 && landing<0)landing=t;
            }
            check(landing>0 && recovery>landing && !playback() && m.hud_stats[0].damage==1000,
                  label+" landing and wakeup must return control without another hit");
            if(corner) {
                const auto hold=Menu::named_record(table,"Wallbounce_ForReal");
                check(impact>0 && impact<release && departed && release<landing && hold<table.animations.size(),
                      label+" missing wall contact or exit");
                const auto& records=table.animations[hold];
                check(!records.empty() && release-impact==int(records.back().ticks),
                      label+" impact hold differs from the installed record");
            } else check(impact<0 && release<0,label+" rebounded before the wall");
            return std::tuple{impact,release,landing,recovery,Menu::online_state_checksum(*snapshot_on_heap(m))};
        };
        const auto first=run();
        m.load_netplay_state(*saved);
        check(first==run(),label+" replay changed the reaction or recovered state");
        const auto [impact,release,landing,recovery,hash]=first;
        std::cout<<label<<" impact="<<impact<<" release="<<release<<" landing="<<landing
                 <<" recovery="<<recovery<<'\n';
    }
}

// Replay from every possible MP press while standing LP is active. Input
// recognition and entering the next move are separate events in hitstop.
// During jab hitstop, offer MP and a quarter circle in both orders.
// Test both button press and release at the end of the motion. Record the
// selected link before any immediate branches change the visible action.
#include "return_commands.inc"

void special_priority(Menu& m,const std::string& name,bool jumping) {
    m.fighters[0]={character(name)};m.fighters[1]={character("filia")};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;
    const bool toward=jumping?
        name!="parasoul" && name!="bigband" && name!="double" && name!="filia" && name!="msfortune" && name!="eliza":
        name!="parasoul" && name!="bigband" && name!="umbrella";
    const unsigned button=jumping?
        (name=="eliza" || name=="blackdahlia" || name=="fukua" || name=="robofortune"?64u:512u):
        (name=="parasoul"?128u:!toward || name=="eliza"?512u:64u);
    for(bool right:{true,false})for(unsigned mode:{0u,1u}) {
        const auto label=name+(right?" right":" left")+(mode?" blocked":" hit");
        const float gap=jumping?88.f:114.f;
        m.practice_starts={1875.f,1875.f+(right?gap:-gap)};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& p=m.practice_players[0];
        if(auto* actor=p.scripted())actor->facing_right=right;
        for(int t=0;t<5;++t)m.practice_tick();
        bool guarding=false;
        const auto tick=[&](unsigned key) {
            m.practice_keys_held[0]=key;
            m.practice_keys_held[1]=guarding?(right?2u:1u):0;
            m.practice_tick();
        };
        if(jumping) {
            for(int t=0;t<15 && p.jump_height<=0;++t)tick(8);
            // Start the jab low enough to reach Filia as she walks back.
            const bool late=name=="blackdahlia" || (mode && (name=="cerebella" || name=="double" || name=="robofortune"));
            // Filia stays in WalkBack against an airborne attacker. Native
            // 0049e470 misses pose 73 for all three active ticks of Ms.
            // Fortune's high jab. Starting at 207 reaches it on tick six.
            const float height=mode && name=="msfortune" ? 207.f : late ? 265.f : 310.f;
            for(int t=0;t<110 && (p.jump_velocity>0 || p.jump_height>height);++t)tick(0);
        }
        guarding=mode!=0;
        tick(16);
        const auto start=p.attack_instance;
        int at=0;
        while(!p.hit_stop && at<30){tick(0);++at;}
        const unsigned hold=p.hit_stop;
        check((hold>4 || (jumping && name=="marie" && hold==3)) && jumping==(p.jump_height>0) &&
               m.hud_stats[0].hits==1-mode && m.hud_stats[0].blocked_hits==mode,
              label+" missing jab contact");
        if(jumping && mode && name=="msfortune")
            check(at==6 && hold==7 && p.jump_height==21.5f && m.practice_players[1].sprite()==889,
                  label+" airborne jab block differs from original timing or pose");
        check(p.scripted() || (p.active_normal>=0 && p.active_normal<=skullgirls::rapid_crouch_lp),label+" jab ended");
        const auto src=p.scripted()?p.scripted()->move:skullgirls::filia_foit_normals[p.active_normal];
        const auto saved=snapshot_on_heap(m);
        const unsigned dir=toward==right?2u:1u;
        for(bool release:{false,true})for(unsigned age:{4u,hold})for(bool reversed:{false,true}) {
            if(age>hold)continue;
            std::cout<<(release?"R ":"C ")<<name<<' '<<right<<' '<<mode<<' '<<at<<' '<<hold<<' '<<src<<' '
                <<dir<<' '<<button<<' '<<age<<' '<<reversed;
            int medium=-1,special=-1;
            for(int trial=0;trial<3;++trial) {
                m.load_netplay_state(*saved);
                const unsigned last=reversed?3:age;
                const unsigned mp=reversed?age:1u;
                for(unsigned i=1;i<=hold;++i) {
                    unsigned key=i==mp && trial!=1?32u:0u;
                    if(trial!=0 && i+2==last)key|=4u;
                    if(trial!=0 && i+1==last)key|=4u|dir;
                    if(trial!=0 && i==last)key|=dir;
                    if(trial!=0 && (release?(i>=last-2 && i<last):i==last))key|=button;
                    tick(key);
                    check(p.attack_instance==start && p.hit_stop==hold-i,label+" started during hitstop");
                }
                int queued=-1;
                if(const auto* actor=p.scripted())queued=int(actor->frozen_command.value_or(0));
                else if(p.queued_followup==skullgirls::air_hairball)queued=151+int(p.visual_strength);
                else if(p.queued_followup==skullgirls::ringlet_spike)queued=141+int(p.visual_strength)*2;
                else if(p.queued_followup>=0 && p.queued_followup<=skullgirls::rapid_crouch_lp)
                    queued=int(skullgirls::filia_foit_normals[p.queued_followup]);
                tick(0);
                int target=p.scripted()?int(p.scripted()->move):p.active_normal;
                if(!p.scripted() && target>=0 && target<=skullgirls::rapid_crouch_lp)
                    target=int(skullgirls::filia_foit_normals[target]);
                check(queued>0 && target>0 && p.attack_instance==start+1,label+" missing attack on release");
                if(trial==0)medium=target;
                else if(trial==1)special=target;
                else if(jumping && (name=="peacock" || name=="cerebella" || name=="umbrella"))
                    check(target==medium,label+" heavy kick displaced medium punch");
                else check(target!=medium && (reversed || target==special),label+" normal displaced the special");
                std::cout<<' '<<queued<<' '<<target<<' '<<(p.attack_instance-start);
            }
            std::cout<<'\n';
        }
    }
}

void cancel_windows(Menu& m,const std::string& name) {
    m.fighters[0]={character(name)};m.fighters[1]={character("filia")};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;
    for(bool right:{true,false})for(int mode=0;mode<3;++mode) {
        const auto label=name+(right?" right":" left")+(mode==0?" hit":mode==1?" block":" whiff");
        m.practice_starts={1875.f,1875.f+(right?1.f:-1.f)*(mode==2?575.f:114.f)};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& p=m.practice_players[0];
        if(auto* actor=p.scripted())actor->facing_right=right;
        for(int t=0;t<5;++t)m.practice_tick();
        const auto step=[&](unsigned key) {
            m.practice_keys_held[0]=key;
            m.practice_keys_held[1]=mode==1?(right?2u:1u):0u;
            m.practice_tick();
        };
        const auto attacking=[&]{return p.scripted()?p.scripted_attacking():p.active_normal>=0;};
        const auto& table=m.practice_move_table(p);
        step(16);
        check(attacking(),label+" light punch did not start");
        const auto instance=p.attack_instance;
        const unsigned source=p.scripted()?p.scripted()->move:skullgirls::filia_foit_normals[0];
        const auto& links=table.transitions.at(source);
        const auto target=std::find_if(links.begin(),links.end(),[&](const auto& link) {
            const auto& move=table.names.at(link.target);
            return move=="s.MP" || move=="s.Strong";
        });
        check(target!=links.end() && target->condition.buffer==5,label+" missing five-tick MP buffer");
        int contact=-1;
        std::string accepted;
        for(int t=1;attacking() && t<90;++t) {
            if(contact<0 && p.hit_stop)contact=t-1;
            const auto saved=snapshot_on_heap(m);
            bool chained=false;
            // A press made before contact must be followed through the
            // entire freeze, including the first tick back in motion.
            for(int frame=0;frame<90 && attacking();++frame) {
                const bool frozen=p.hit_stop!=0;
                step(frame==0?32:0);
                if(p.attack_instance==instance)continue;
                const bool medium=p.scripted()?p.scripted()->move==target->target ||
                    (name=="msfortune" && table.names.at(p.scripted()->move)=="s.MP_WithHead"):
                    p.active_normal==1;
                check(medium && !frozen,label+" wrong follow-up or advanced while frozen");
                chained=true;
                break;
            }
            accepted+=chained?'1':'0';
            m.load_netplay_state(*saved);
            step(0);
        }
        const auto& stats=m.hud_stats[0];
        check(!attacking() && !accepted.empty() && stats.hits==unsigned(mode==0) &&
              stats.blocked_hits==unsigned(mode==1) && (contact>=0)==(mode!=2),
              label+" control trial did not reach its expected outcome");
        for(std::size_t i=0;i<accepted.size();++i) {
            // The first check after contact sees an edge of age contact-i.
            // The last whiff edge is a new normal from Stand. Earlier
            // inputs must still fail without a hit or block to cancel.
            const bool expected=(contact>=0 && int(i)+target->condition.buffer>=contact) ||
                                (name=="peacock" && mode==2 && i+1==22);
            check((accepted[i]=='1')==expected,label+" unexpected cancel on tick "+std::to_string(i+1));
        }
        std::cout<<label<<" source="<<source<<" target="<<target->target<<" contact="<<contact
                 <<" accepted="<<accepted<<'\n';
    }
    m.local_versus=false;
}

// Diagnostic for positioning during the Gregor to Fenrir follow-up.
// Mirror about the center of the stage. Swapping the two X coordinates
// in an off-center fixture would change the distance to the wall.
void super_links(Menu& m,const std::string& name) {
    m.fighters[0]={character("filia")};
    m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;
    for(float start:{400.f,425.f,450.f})for(bool right:{true,false}) {
        const auto label=name+" start="+std::to_string(int(start))+(right?" right":" left");
        m.practice_starts={start,start+850};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        if(!right)for(auto& p:m.practice_players)p.practice_x=m.practice_width-p.practice_x;
        m.update_practice_camera(true);
        const auto step=[&](std::initializer_list<WPARAM> keys) {
            for(auto key:keys)m.practice_key(key,true);
            m.practice_tick();
            for(auto key:keys)m.practice_key(key,false);
        };
        const WPARAM back=right?VK_LEFT:VK_RIGHT;
        auto& attacker=m.practice_players[0];
        auto& defender=m.practice_players[1];
        const auto& stats=m.hud_stats[0];
        step({VK_DOWN});step({VK_DOWN,back});step({back,'Z','X'});
        check(attacker.active_normal==skullgirls::gregor_start,label+" Gregor failed to start");
        int fifth=-1,wall=-1,sixth=-1;
        bool second=false,captured=false;
        for(int t=0;t<525;++t) {
            if(!second && attacker.active_normal<0 && stats.hits) {
                const WPARAM forward=attacker.practice_x<defender.practice_x?VK_RIGHT:VK_LEFT;
                step({forward});step({VK_DOWN});step({VK_DOWN,forward,'A','S'});
                check(attacker.active_normal==skullgirls::fenrir_start,label+" Fenrir failed to start");
                second=true;
            }
            m.practice_tick();
            if(fifth<0 && stats.hits>=5)fifth=t;
            if(sixth<0 && stats.hits>=6)sixth=t;
            if(wall<0 && (defender.wall_bounce_tick ||
               (defender.robofortune && defender.robofortune->reaction &&
                m.practice_move_table(defender).names.at(defender.robofortune->reaction->move)=="Wallbounce_ForReal")))
                wall=t;
            captured|=defender.fenrir_captured;
        }
        check(fifth>=0 && second && !defender.fenrir_captured,label+" incomplete sequence");
        std::cout<<label<<" fifth="<<fifth<<" wall="<<wall<<" sixth="<<sixth<<" hits="<<stats.hits
                 <<" captured="<<captured<<" damage="<<stats.damage<<'\n';
    }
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
            // A host-only contact keeps the supplied code. An evaluated
            // hit script can replace it with zero, ending the prior effect.
            skullgirls::FoitHit replacement{};replacement.stun=40;
            const auto ordinary=m.cerebella_hit_reaction(replacement,special);
            special.take_hit({0,40,0,3},!facing,-1,ordinary);
            check(ordinary.script_code==0 && special.scripted()->value(0x5d)==0,
                  name+" a zero reaction must replace the previous code");
        }
        // Hit-script default-query opcode 8 must read the victim, including when
        // it differs from Cerebella's inherited fallback.
        skullgirls::FoitHit hit{};hit.stun=30;
        hit.scripts[0]={{8,false,{1,0x36},{0,0},{1,0x9f}}};
        check(m.cerebella_hit_reaction(hit,hurt).upward==original.initial_variables[0x36],name+" launch expression uses victim defaults");
    }
    std::cout<<name<<": walking, jump/hurt gravity, floor return, launch defaults and snapshot replay passed\n";
}

void verify_combat(Menu& m, const std::string& name) {
    m.fighters[0]={character("filia")};
    m.practice_width=3750; m.practice_height=2000; m.practice_floor=64;
    auto& f=m.practice_players[0];
    auto& target=m.practice_players[1];
    const auto& table=m.practice_move_table(target);
    const auto setup=[&](bool right, float separation=120) {
        m.practice_starts={1800,1800+(right?separation:-separation)};
        m.reset_practice(); m.practice_presentation={};
        m.practice_keys_held={}; m.practice_keys_previous={}; m.practice_attack_edges={};
        for(int n=0;n<4;++n)m.practice_tick();
    };
    const auto press=[&](WPARAM button) {
        m.practice_key(button,true); m.practice_tick(); m.practice_key(button,false);
    };
    const auto wait_contact=[&]{
        for(unsigned t=0;t<30&&!f.normal_contact;++t)m.practice_tick();
        check(f.normal_contact!=0,name+" launcher must reach the idle hurtbox");
    };
    for(bool right:{true,false}) {
        const int sign=right?1:-1;
        setup(right);
        press('D'); wait_contact();
        check(f.hit_stop==11 && target.hit_stop==11 && target.hurt_hold==31 &&
            target.jump_velocity==37 && target.recoil_x==sign*6,name+" standing launch contact");
        const auto impact=target.sprite();
        if (target.umbrella) {
            const auto& state=m.related_fighter_state(target);
            check(!state.variables[0x63].value_or(0) && !state.variables[0x8b].value_or(0),
                "Umbrella clears her idle prop on impact");
            check(std::none_of(m.practice_effects.begin(),m.practice_effects.end(),[&](const auto& effect){
                return effect.table==&m.umbrella_assets.children.at(1) && effect.alive &&
                    effect.pose>1 && effect.value(0xa6)>0;
            }),"Hungern cannot overlay a second umbrella on hit frames");
        }
        const auto entry=Menu::named_record(table,"j.Hit_HitstopFrame");
        check(entry<table.animations.size()&&std::any_of(table.animations[entry].begin(),table.animations[entry].end(),
            [&](const auto& frame){return impact>1&&frame.sprites[1]==impact;}),name+" victim's own impact pose");
        for(int t=0;t<11;++t) {
            m.practice_tick();
            // 00499a61 clears the last stop tick before 00498eff tests
            // whether to advance stun. Filia uses this clock on impact.
            const unsigned expected_stun = t == 10 ? 30u : 31u;
            check(!target.jump_height && target.hurt_hold==expected_stun && (t==10 || target.sprite()==impact),
                name+" hitstop holds pose and physics");
        }
        m.practice_tick();
        check(target.jump_height==37 && std::abs(target.jump_velocity-(37-table.initial_variables[0x36]))<0.001f,
            name+" first launch tick uses the victim's gravity");
        bool recovery=false, end=false, landed=false;
        int expected_bottom=0;
        for(int t=0;t<120;++t) {
            m.practice_tick();
            if(!target.jump_height){landed=true;break;}
            check(m.hud_stats[1].life==14500,name+" training health refilled in the air");
            // 0057f150 follows the high point at this spacing. Tall boxes
            // can reach the top edge before the standard 40% threshold.
            const int y=int(m.practice_floor+target.jump_height);
            const int delta=std::max({0,y-288,y-table.camera_bounds[0]-720})-expected_bottom;
            expected_bottom+=std::abs(delta)<=4?delta:int(delta/2.5f);
            check(m.practice_camera_zoom==0 && m.practice_camera_bottom==expected_bottom,
                  name+" vertical tracking during launcher");
            if(auto* a=target.scripted()) {
                recovery|=table.names.at(a->move)=="j.HitMid2";
                end|=table.names.at(a->move)=="j.HitMid3";
            } else {
                recovery|=target.hurt_phase==skullgirls::hurt_recovery;
                end|=target.hurt_phase==skullgirls::hurt_end;
            }
        }
        check(recovery&&end&&landed,name+" authored airborne recovery phases and landing");
        m.practice_tick();
        check(m.hud_stats[1].life==15500 && !m.hud_stats[0].combo,name+" recovery enables training refill");
        setup(right);
        press('D');wait_contact();
        m.practice_key(right?VK_RIGHT:VK_LEFT,true);
        press(VK_UP);
        m.practice_key(right?VK_RIGHT:VK_LEFT,false);
        for(int t=0;t<22 && f.jump_velocity==0;++t)m.practice_tick();
        check(f.super_jump && f.jump_height==39 && f.jump_velocity==37.5f && f.jump_horizontal==10*sign,
            name+" a one-frame directional launcher cancel survives hitstop");
        setup(right,540);
        press('D');
        for(int t=0;t<13;++t)m.practice_tick();
        press(VK_UP);
        check(!f.normal_contact && f.queued_jump<0 && f.active_normal==2,name+" whiff cannot jump cancel");
        setup(right);
        m.practice_key(right?'L':'J',true);
        press('D');wait_contact();
        check(target.blockstun==19 && target.recoil_x==sign*6 && !target.jump_velocity,
            name+" guard uses launcher block override and the BlockStunStart extension");
        press(VK_UP);
        check(target.blockstun && !f.normal_hit_landed && f.queued_jump<0,name+" block cannot launch or jump cancel");
        m.practice_key(right?'L':'J',false);
        setup(right,400);
        f.attack_instance=9;
        f.ringlet_spikes.push_back({target.practice_x,right,8,0,skullgirls::ringlet_spike_arm_frame});
        for (int i=0;i<10 && !m.hud_stats[0].hits;++i) m.practice_tick();
        check(m.hud_stats[0].hits==1 && m.hud_stats[0].damage==600 && target.hit_stop==28 &&
              target.recoil_x==sign*9 && target.jump_velocity==16 && !f.normal_contact,
              name+" delayed Ringlet contacts="+std::to_string(m.hud_stats[0].hits)+
              " damage="+std::to_string(m.hud_stats[0].damage)+" stop="+std::to_string(target.hit_stop)+
              " vx="+std::to_string(target.recoil_x)+" vy="+std::to_string(target.jump_velocity));
        for(int i=0;i<24;++i)m.practice_tick();
        check(m.hud_stats[0].hits==1,name+" a single Ringlet cannot repeat its contact");
        setup(right,400);
        m.practice_key(right?'L':'J',true);
        f.ringlet_spikes.push_back({target.practice_x,right,8,0,skullgirls::ringlet_spike_arm_frame});
        for(int i=0;i<10 && !target.blockstun;++i)m.practice_tick();
        check(target.blockstun && !m.hud_stats[0].hits && m.hud_stats[1].life==15400 &&
              m.hud_stats[1].recoverable_life==15400,name+" blocked Ringlet only applies its 100 chip damage");
        m.practice_key(right?'L':'J',false);
        if (name=="umbrella") {
            setup(right);
            f.practice_x=right?3520:230;
            target.practice_x=right?3655:95;
            m.update_practice_camera(true);
            press('S');wait_contact();
            check(target.recoil_x==sign*20,name+" standing medium punch recoil");
            press('D');
            for(int i=0;i<36 && m.hud_stats[0].hits<2;++i)m.practice_tick();
            check(m.hud_stats[0].hits==2 && m.hud_stats[0].damage==1550 && target.jump_velocity==37 && target.hurt_hold==31,
                name+" corner medium punch chains into launcher");
            setup(right);
            m.practice_key(VK_DOWN,true);
            press('S');wait_contact();
            m.practice_key(VK_DOWN,false);
            press(VK_UP);
            for(int t=0;t<20 && f.jump_velocity==0;++t)m.practice_tick();
            check(f.super_jump && f.jump_height==39 && f.jump_velocity==37.5f && !f.jump_horizontal,
                name+" crouching medium punch can cancel into a neutral super jump");
        }
    }
    if (target.scripted()) for (const bool right : {true,false}) {
        setup(right);
        auto* actor=target.scripted();
        // Feed the same one-frame command into the victim's own adapter.
        // Contact counters are set by the regular collision pass.
        m.local_versus=true;
        press('V');
        for(int i=0;i<30 && !target.hit_stop;++i)m.practice_tick();
        check(target.hit_stop>0 && actor->value(1)>0,name+" player two normal reached Filia");
        const auto old=actor->move;
        press('B');
        const auto next=actor->frozen_command;
        check(next.has_value() && *next!=old,name+" one-frame medium punch buffered in hitstop");
        const auto saved=std::make_unique<Menu::NetplayState>(m.capture_netplay_state());
        const auto hash=Menu::online_state_checksum(*saved);
        actor->frozen_command.reset();
        check(Menu::online_state_checksum(m.capture_netplay_state())!=hash,name+" rollback checksum includes the cancel");
        m.load_netplay_state(*saved);
        actor=target.scripted();
        check(actor->frozen_command==next,name+" restoring hitstop preserves its cancel");
        if (target.hit_stop>1) {
            press('N');
            check(actor->frozen_command==next,name+" a later input cannot replace the first valid cancel");
        }
        while(target.hit_stop)m.practice_tick();
        m.practice_tick();
        check(actor->move==*next || target.attack_instance>1,name+" buffered cancel starts on thaw");
        m.local_versus=false;
    }
    std::cout<<name<<" combat, mirrored launcher, recovery, camera, cancel, whiff and block passed\n";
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
    unsigned failures=0,selected=0;try{
        if(argc==3 && (std::string_view(argv[2])=="--bubble-return" || std::string_view(argv[2])=="--return-commands" ||
                       std::string_view(argv[2])=="--barrel")) {
            auto menu=std::make_unique<Menu>();menu->game_data=argv[1];
            std::cout<<std::nounitbuf;
            if(std::string_view(argv[2])=="--bubble-return")bubble_return(*menu);
            else if(std::string_view(argv[2])=="--barrel")barrel_launch(*menu);
            else command_returns(*menu);
            return 0;
        }
        struct Profile{const char* name;float forward,backward;};
        for(const auto p:{Profile{"filia",6,-4.5f},Profile{"cerebella",4,-3.5f},Profile{"peacock",5.5f,-4},
            Profile{"parasoul",0,0},Profile{"msfortune",6,-4.5f},Profile{"painwheel",5.5f,-4},
            Profile{"valentine",5.5f,-4.5f},Profile{"squigly",3,-3},Profile{"fukua",6,-4.5f},
            Profile{"double",4.125f,-4},Profile{"bigband",8.55f,-4.5f},Profile{"eliza",4.5f,-4},
            Profile{"beowulf",7.5f,-4.5f},Profile{"annie",5.5f,-4},Profile{"umbrella",3,-2.5f},
            Profile{"marie",4.5f,-4},Profile{"blackdahlia",3.75f,-4},Profile{"robofortune",7.5f,-6}}){
            const bool legion_tests=argc>2 && std::string_view(argv[2])=="--legion";
            const bool revivals=argc>2 && std::string_view(argv[2])=="--revivals";
            const bool throwing=argc>2 && std::string_view(argv[2])=="--fukua-throw";
            const bool rotations=argc>2 && std::string_view(argv[2])=="--rotations";
            if(rotations) {
                constexpr std::string_view users[]{"cerebella","beowulf","fukua","umbrella"};
                if(std::find(std::begin(users),std::end(users),p.name)==std::end(users))continue;
            }
            const bool followups=argc>2 && std::string_view(argv[2])=="--followups";
            if(followups) {
                constexpr std::string_view repeats[]{"peacock","parasoul","painwheel","valentine",
                                                    "eliza","annie","umbrella","marie"};
                if(std::find(std::begin(repeats),std::end(repeats),p.name)==std::end(repeats))continue;
            }
            const bool camera=argc>2 && std::string_view(argv[2])=="--camera";
            const bool flights=argc>2 && std::string_view(argv[2])=="--flights";
            const bool tossing=argc>2 && std::string_view(argv[2])=="--toss";
            if(tossing && std::string_view(p.name)!="peacock" && std::string_view(p.name)!="parasoul")continue;
            const bool attacker_motion=argc>2 && std::string_view(argv[2])=="--attacker-motion";
            const bool kick=argc>2 && std::string_view(argv[2])=="--kick-window";
            const bool floor=argc>2 && std::string_view(argv[2])=="--floor";
            const bool landings=argc>2 && std::string_view(argv[2])=="--landings";
            const bool sequels=argc>2 && std::string_view(argv[2])=="--sequels";
            const bool charging=argc>2 && std::string_view(argv[2])=="--charges";
            if(charging && std::string_view(p.name)!="cerebella" && std::string_view(p.name)!="parasoul" &&
               std::string_view(p.name)!="bigband" && std::string_view(p.name)!="umbrella")continue;
            const bool wish=argc>2 && std::string_view(argv[2])=="--wish";
            const bool crossing=argc>2 && std::string_view(argv[2])=="--crossover";
            const bool walls=argc>2 && std::string_view(argv[2])=="--walls";
            const bool cancels=argc>2 && std::string_view(argv[2])=="--cancels";
            const bool supers=argc>2 && std::string_view(argv[2])=="--super-links";
            const bool meter=argc>2 && std::string_view(argv[2])=="--contact-meter";
            const bool air=argc>2 && std::string_view(argv[2])=="--air-guard";
            const bool strings=argc>2 && std::string_view(argv[2])=="--guard-strings";
            const bool pushing=argc>2 && std::string_view(argv[2])=="--pushblock";
            const bool recoil=argc>2 && std::string_view(argv[2])=="--recoil";
            const bool chains=argc>2 && std::string_view(argv[2])=="--chains";
            const bool air_priority=argc>2 && std::string_view(argv[2])=="--air-priority";
            const bool priority=air_priority || (argc>2 && std::string_view(argv[2])=="--special-priority");
            const bool beams=argc>2 && std::string_view(argv[2])=="--beams";
            const bool assists=argc>2 && std::string_view(argv[2])=="--assist-projectiles";
            const bool strikes=argc>2 && std::string_view(argv[2])=="--assist-strikes";
            const bool ringlets=argc>2 && std::string_view(argv[2])=="--ringlets";
            const bool trades=argc>2 && std::string_view(argv[2])=="--trades";
            const bool children=argc>2 && std::string_view(argv[2])=="--filia-assists";
            const bool attacks=argc>2 && std::string_view(argv[2])=="--assist-attacks";
            const int filter=(attacker_motion || legion_tests || revivals || rotations || throwing || followups || camera || flights || tossing || kick || floor || landings || sequels || charging || wish || crossing || walls || cancels || supers || meter || beams || assists || strikes ||
                              ringlets || trades || children || attacks || air || strings || pushing || recoil || chains || priority)?3:2;
            if(argc>filter && std::string_view(argv[filter])!=p.name)continue;
            ++selected;
            try{auto menu=std::make_unique<Menu>();menu->game_data=argv[1];load(*menu,p.name,argc>2 && std::string_view(argv[2]).substr(0,2)=="--");
                if(rotations) {
                    std::cout<<std::nounitbuf;rotation_commands(*menu,p.name);
                }
                else if(legion_tests) {
                    std::cout<<std::nounitbuf<<std::setprecision(9);
                    positions(*menu,p.name);
                    legion(*menu,p.name);
                }
                else if(revivals) {
                    std::cout<<std::nounitbuf;revival_trials(*menu,p.name);
                }
                else if(throwing) {
                    std::cout<<std::nounitbuf;fukua_throw(*menu,p.name);
                }
                else if(followups) {
                    std::cout<<std::nounitbuf;
                    if(std::string_view(p.name)=="peacock")bang_controls(*menu);
                    else if(std::string_view(p.name)=="parasoul" || std::string_view(p.name)=="painwheel")
                        normal_repeats(*menu,p.name);
                    else repeat_buttons(*menu,p.name);
                }
                else if(camera)camera_trials(*menu,p.name);
                else if(flights) {
                    if(std::string_view(p.name)=="peacock" || std::string_view(p.name)=="parasoul")
                        projectile_flights(*menu,p.name);
                    george_reactions(*menu,p.name);
                }
                else if(tossing) {
                    spawn_offsets(*menu,p.name);
                    if(std::string_view(p.name)=="parasoul")tear_cases(*menu);
                }
                else if(attacker_motion){contact_motion(*menu,p.name);contact_reads(*menu,p.name);}
                else if(kick) {
                    kick_window(*menu,p.name);
                    moving_kicks(*menu,p.name);
                }
                else if(floor) {
                    air_inputs(*menu,p.name);
                    if(std::string_view(p.name)=="umbrella")umbrella_kick_landing(*menu);
                }
                else if(landings) {
                    landing_commands(*menu,p.name);
                    if(std::string_view(p.name)=="robofortune")robo_throw_inputs(*menu);
                }
                else if(sequels) {
                    sequel_commands(*menu,p.name);
                    sequel_replays(*menu,p.name);
                    if(std::string_view(p.name)=="parasoul")sequel_teams(*menu);
                }
                else if(charging)charge_commands(*menu,p.name);
                else if(wish)wish_maker(*menu,p.name);
                else if(crossing)crossover(*menu,p.name);
                else if(walls)wall_bounce(*menu,p.name);
                else if(cancels)cancel_windows(*menu,p.name);
                else if(supers)super_links(*menu,p.name);
                else if(air)air_guard(*menu,p.name);
                else if(strings)followup_guard(*menu,p.name);
                else if(pushing) {
                    pushblock(*menu,p.name);
                    if(std::string_view(p.name)=="peacock")pushblock_owners(*menu);
                }
                else if(recoil) {
                    corner_recoil(*menu,p.name);
                    corner_inputs(*menu,p.name);
                }
                else if(priority)special_priority(*menu,p.name,air_priority);
                else if(chains)normal_chains(*menu,p.name);
                else if(meter)contact_meter(*menu,p.name);
                else if(beams)beam_contacts(*menu,p.name);
                else if(assists)assist_projectiles(*menu,p.name);
                else if(strikes)assist_strikes(*menu,p.name);
                else if(ringlets)ringlet_responses(*menu,p.name);
                else if(trades){standing_trades(*menu,p.name);super_trades(*menu,p.name);}
                else if(children)filia_assists(*menu,p.name);
                else if(attacks)assist_attacks(*menu,p.name);
                else {verify(*menu,p.name,p.forward,p.backward);verify_air_exits(*menu,p.name);verify_combat(*menu,p.name);
                      wall_bounce(*menu,p.name);}}
            catch(const std::exception& error){++failures;std::cerr<<error.what()<<'\n';}
        }
    }catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 1;}
    if(!selected){std::cerr<<"No matching fighter\n";return 2;}
    return failures?1:0;
}
