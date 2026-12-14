#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include "../src/foit_push.hpp"
#include <iostream>

namespace {
void check(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
int character(std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());}
std::uint32_t hash(const char* name){std::uint32_t h=0x1505;while(*name){unsigned ch=*name++;if(ch>='a'&&ch<='z')ch-=32;h=h*33u^ch;}return h;}
void setup(Menu& m,bool versus){
    m.local_versus=versus;m.fighters[0]={character("filia")};m.fighters[1]={character("parasoul")};
    m.locked_colors[0]=m.locked_colors[1]={0};m.practice_width=1700;m.practice_height=900;
    m.practice_floor=64;m.practice_starts={400,1200};m.reset_practice();m.practice_presentation={};
    m.hud_stats[1].reset_life(5000);m.practice_players[1].parasoul->bind_defaults(m.parasoul_assets);
}
void combat_foundations(Menu& m){
    setup(m,true);
    using skullgirls::foit_contact_protected;
    check(foit_contact_protected(3,3) && !foit_contact_protected(3,4) &&
          foit_contact_protected(4,4) && !foit_contact_protected(4,3),"Strike and throw immunity use different bits");
    check(foit_contact_protected(32,3,1) && foit_contact_protected(32,3,-1) &&
          !foit_contact_protected(32,3,0),"Projectile immunity checks nonzero source slot 90");
    const auto center=Menu::practice_box_contact({{-10,0,0,20},{-3,0,10,11}},100,0,true,
                                                 {{-10,0,0,20}},130,0,false);
    check(center && center->X==112 && center->Y==3,"Contact position averages all original integer centers");
    for(bool right:{false,true}){
        const float sign=right?1.f:-1.f;
        const std::vector<skullgirls::FoitBox> hit{{-10,0,10,20}},hurt{{-2,0,-1,1}};
        const auto reaches=[&](float scale){
            return Menu::practice_box_contact(hit,100,50,right,hurt,100+sign*41,70,true,scale,scale).has_value();
        };
        check(!reaches(1)&&reaches(2),"Scaled projectile edges meet in both facings");
        const std::vector<skullgirls::FoitBox> edge{{-6,0,-5,0}};
        check(Menu::practice_box_contact(hit,100,50,right,edge,100+sign*30,70,right,1,2,2,1).has_value() &&
              !Menu::practice_box_contact(hit,100,50,right,edge,100+sign*31,70,right,1,2,2,1),
              "Scaling the victim around its own mirrored origin preserves inclusive edges");
        Menu::Tricobezoar shot{400,200,right,1,0};
        for(unsigned i=0;i<skullgirls::tricobezoar_charge_ticks;++i)shot.advance();
        check(shot.x==400+sign*188 && shot.y==287.5f && shot.sprite()==1192,"Tricobezoar startup offset");
        shot.advance();
        check(shot.x==400+sign*188 && shot.y==287.5f,"Startup holds its position");
        shot.advance();
        check(std::abs(shot.x-(400+sign*(188+100.0f/3)))<0.001f && shot.y==312.5f &&
              shot.sprite()==1193,"Loop uses the projectile script independently of victim knockback");
        auto& fighter=m.practice_players[0];
        fighter.practice_x=500;
        fighter.record_contact(true);
        fighter.record_contact(false);
        fighter.record_contact(true);
        check(fighter.script_state.variables[1]==1 && fighter.script_state.variables[2]==2 &&
              fighter.script_state.variables[3]==3,"Cancel conditions see mixed hit and block counts");
        fighter.queued_followup=4;
        fighter.script_state.variables[0x37]=1.5f;
        fighter.take_hit({0,10,0,3},!right,-1,{skullgirls::HeavyReaction::none,6,0});
        check(!fighter.normal_contact&&!fighter.normal_hit_landed&&fighter.queued_followup<0 &&
              fighter.script_state.variables[3]==0,
              "An interrupted attack cannot retain its cancel or contact");
        fighter.tick_hurt(0,1000,false,900);
        check(fighter.practice_x==500+sign*6&&fighter.recoil_x==sign*4.5f,
              "Ordinary hit preserves horizontal recoil and applies grounded drag");
        fighter.begin_guard_stun(true,false,3,right);
        check(fighter.recoil_x==0,"Air guard does not inherit previous launch momentum");
        fighter.jump_height=5;fighter.jump_velocity=-2;
        fighter.advance_air_guard(1);
        check(fighter.jump_height==3&&fighter.jump_velocity==-3,"Air guard continues gravity");
        fighter.advance_air_guard(1);
        check(!fighter.jump_height&&!fighter.jump_velocity &&
              fighter.guard_stance==Menu::PracticeFighter::GuardStance::standing,
              "Guard lands on the first floor contact");
        fighter.practice_x=right?999:1;
        fighter.jump_height=100;
        fighter.take_hit({0,30,0,3},!right,-1,{skullgirls::HeavyReaction::wall_bounce,30,12});
        for(int tick=0;tick<3;++tick)fighter.tick_hurt(0,1000,false,900);
        check(fighter.jump_height==112 && fighter.recoil_x==sign*30,"First two impact records hold");
        fighter.tick_hurt(0,1000,false,900);
        check(fighter.jump_height==82 && fighter.recoil_x==-sign*24 && fighter.jump_velocity==12,
              "Third wall impact record reverses local recoil and preserves fast upward motion");
        for(int tick=0;tick<7;++tick)fighter.tick_hurt(0,1000,false,900);
        fighter.tick_hurt(0,1000,false,900);
        check(fighter.practice_x==(right?976:24) && fighter.jump_height==94,
              "Wall exit consumes the prepared velocity once");
        setup(m,true);
    }
    skullgirls::FoitEffectPlayback effect;
    effect.root=&m.parasoul_assets;
    effect.pose=0;
    check(!m.projectile_overlap(effect,m.practice_players[1],false),"Missing projectile pose has no collision");
}
void damage(Menu& m,bool versus){
    struct Case{unsigned raw,expected;float scaling,minimum,undizzy,timer=0,stage=0;};
    for(const auto c:{Case{999,199,0,0,0},Case{1000,275,0,0,0},Case{1000,700,0,0.7f,0},
        Case{1000,1000,1,0,0},Case{1000,550,1,0,240},Case{1000,450,1,0,240,1},
        Case{1000,225,1,0,240,1,2}}){
        setup(m,versus);auto& state=m.practice_players[1].parasoul->state;
        state.variables[0x53]=c.scaling;state.variables[0x26]=c.undizzy;
        state.variables[0x83]=c.timer;state.variables[0x16]=c.stage;
        skullgirls::FoitHit hit{};hit.minimum_scaling=c.minimum;
        m.record_practice_damage(0,c.raw,-1,0,&hit);
        check(m.hud_stats[0].last_hit==c.expected && m.hud_stats[1].life==5000-c.expected,
            "Native scaled damage must reach combo stats and life in Training/Versus");
    }
    // Read the body's live move category rather than its last idle category.
    setup(m,versus);m.practice_players[1].parasoul->state.variables[0x53]=0.0f;
    auto& table=m.filia_move_table;
    const auto lv3=std::find_if(table.categories.begin(),table.categories.end(),[](const auto& tags){return std::find(tags.begin(),tags.end(),hash("Lv3"))!=tags.end();});
    check(lv3!=table.categories.end(),"Original Filia has a Lv3 move");
    m.practice_players[0].visual.source=int(lv3-table.categories.begin());
    skullgirls::FoitHit hit{};m.record_practice_damage(0,1000,-1,0,&hit);
    check(m.hud_stats[0].last_hit==450,"Body super uses original Lv3 minimum");
    // A helper's source context overrides its owner's current super category.
    for(bool flagged:{false,true}){
        setup(m,versus);m.practice_players[0].visual.source=int(lv3-table.categories.begin());
        m.practice_players[1].parasoul->state.variables[0x53]=0.0f;
        skullgirls::FoitScriptState helper;helper.move_categories=std::vector<std::uint32_t>{hash("Lv3IfFlag25")};helper.bits[25]=flagged;
        m.record_practice_damage(0,1000,-1,0,&hit,&helper);
        check(m.hud_stats[0].last_hit==(flagged?375:275),"Helper minimum uses its own category and flag 25");
    }
    setup(m,versus);auto captured=m.effect_parent_state(m.practice_players[1]);
    captured.variables[0x53]=0.1f;captured.variables[0x0a]=1.0f;
    skullgirls::FoitScriptState controller;controller.move_categories=std::vector<std::uint32_t>{hash("RespectMinScalingAtMaxUndizzy")};
    controller.variables[0x78]=-0.8f;
    m.record_practice_damage(0,1000,-1,0,&hit,&controller,&captured);
    check(m.hud_stats[0].last_hit==800,"Captured damage uses live victim scaling and negative controller minimum");
    setup(m,versus);skullgirls::CerebellaPlayback request;request.captured_target=true;request.throw_damage_slot=0x73;
    request.target_state=m.effect_parent_state(m.practice_players[1]);request.target_state.variables[0x0a]=1.0f;
    const auto literal=[](float f){std::uint32_t bits;std::memcpy(&bits,&f,4);return bits;};
    request.apply({{1,false,{0,literal(1)},{0,0},{1,0x73}}, {1,false,{0,literal(2000)},{0,0},{1,0x74}}});
    request.apply({{1,false,{0,literal(0.55f)},{0,0},{0x41,0x53}}});
    request.captured_target=false;
    m.record_capture_damage(0,request.throw_damage,request.throw_damage_requests,m.filia_move_table,
        request.state,request.target_state,nullptr);
    check(m.hud_stats[0].last_hit==2000 && m.hud_stats[1].life==3000 &&
        request.throw_damage==0 && request.throw_damage_requests.empty(),
        "Produced damage settles with its original inputs even after a later proration write or release");
    setup(m,versus);m.practice_players[1].parasoul->state.variables[0x53]=0.4f;
    const auto saved=m.capture_practice_state();m.record_practice_damage(0,1000,-1,0,&hit);
    const auto expected=m.hud_stats[1].life;m.load_practice_state(saved);m.record_practice_damage(0,1000,-1,0,&hit);
    check(m.hud_stats[1].life==expected&&m.hud_stats[0].damage==400,"Damage inputs and life replay identically after a snapshot");
}
void armor_contacts(Menu& m) {
    m.load_movement_frames();m.load_painwheel();m.load_bigband();
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]=m.locked_colors[1]={0};
    m.practice_starts={1750,1905};
    std::cout.precision(9);
    // Exercise each root move with its own armor override. The schedules
    // below separately test how the playable moves reach those records.
    unsigned moves=0;
    for(auto name:{"painwheel","bigband"}) {
        m.fighters[0]={character("filia")};m.fighters[1]={character(name)};
        m.reset_practice();m.practice_presentation={};
        const auto& table=m.practice_move_table(m.practice_players[1]);
        for(unsigned index=0;index<table.tick_overrides.size();++index) {
            const auto& tick=table.tick_overrides[index];
            if(!tick || std::none_of(tick->frame.variants.begin(),tick->frame.variants.end(),[](const auto& part){
                bool life=false,budget=false;
                for(const auto& e:part.script)if(e.destination.flags==1) {
                    life|=e.destination.value==0x40;budget|=e.destination.value==0x7b;
                }
                return life && budget;
            }))continue;
            ++moves;
            for(unsigned trial=0;trial<8;++trial) {
                m.reset_practice();m.practice_presentation={};
                auto& v=m.practice_players[1];auto& p=m.practice_players[0];
                auto& a=*v.scripted();a.start(index);a.bind_defaults(table);
                auto& life=m.hud_stats[1];
                life.reset_life(trial==3 || trial==4?110:13333);
                const bool install=trial==1 || trial==4;
                const bool shot=trial==7;
                a.state.bits[25]=install;
                a.state.variables[0x43]=trial==1?4700.f:0.f;
                a.state.variables[0x7b]=trial==2?1.f:3.f;
                a.state.variables[0x53]=trial==2?0.5f:1.f;
                a.state.variables[0x84]=0;
                v.set_meter(40);p.set_meter(trial%2?140:15);
                const auto& filia=m.filia_move_table;
                const auto& root=shot?filia.children[0]:filia;
                const auto& hit=shot?root.animations[0][6].hit.value():
                    trial==2?root.animations[100][9].hit.value():
                    trial==5?root.animations[110][8].hit.value():
                    trial==6?root.animations[170][9].hit.value():root.animations[97][7].hit.value();
                auto from=m.effect_parent_state(p,true);
                if(shot)from.variables[0x90]=1.f;
                m.bind_native_contact(a.state,from,root,shot?42:m.point_entity_id(0));
                const auto reaction=m.cerebella_hit_reaction(hit,v,false,&from);
                v.take_hit({0,hit.stun,hit.stop,hit.height&3u},false,-1,reaction);
                m.record_practice_damage(0,hit.damage,-1,0,&hit,&from);
                const bool broken=v.hurt_group>=0;
                check(!v.armor_before_hit && a.move==index,"Unsettled armor contact");
                check(!broken || trial==5,"Unexpected armor break");
                std::cout<<"A "<<name<<' '<<index<<' '<<trial<<' '<<broken<<' '<<a.value(0x7b)
                         <<' '<<life.life<<' '<<life.recoverable_life<<' '<<a.value(0x43)
                         <<' '<<v.exact_meter()<<' '<<p.exact_meter()<<' '<<v.hit_stop
                         <<' '<<a.value(0x4a)<<' '<<a.value(0x2a)<<'\n';
            }
        }
    }
    check(moves==36,"Incomplete armor override coverage");
    // Actual collisions with Filia, including guard, interruption and
    // replay after the charge has already absorbed a jab.
    for(unsigned side:{0u,1u})for(bool right:{true,false})for(unsigned kind=0;kind<6;++kind) {
        const bool pw=kind<4;
        m.fighters[side]={character(pw?"painwheel":"bigband")};m.fighters[1-side]={character("filia")};
        m.practice_starts[side]=1750.f;
        m.practice_starts[1-side]=1750.f+(right?155.f:-155.f);
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& v=m.practice_players[side];auto& p=m.practice_players[1-side];
        v.scripted()->facing_right=right;
        for(int t=0;t<6;++t)m.practice_tick();
        if(kind==3)v.painwheel->state.bits[25]=true;
        if(!pw){v.bigband->start(180);v.bigband->state.variables[0xb0]=2;++v.attack_instance;}
        const auto advance=[&](int t) {
            m.practice_keys_held[side]=pw && t<(kind==2?52:26)?4u<<4:0u;
            m.practice_keys_held[1-side]=t==(pw?10:0)?
                (kind==1 || kind==5?4u|(32u<<4):16u):kind==2 && t>=29?(right?2:1):0;
            m.practice_tick();
        };
        const int start=pw?(kind==1?22:15):(kind==4?5:12);
        for(int t=0;t<=start;++t)advance(t);
        constexpr unsigned remaining[]={15200,13850,15200,15275,15350,14950};
        const auto& life=m.hud_stats[side];
        check(life.life==remaining[kind] && (v.hurt_group>=0)==(kind==1),"Armor absorbed the wrong strike");
        const float bank=v.scripted()->value(0x43);
        check(bank==(pw && kind!=1?300.f:0.f),"Wrong damage bank after initial contact");
        const auto saved=m.capture_practice_state();
        const auto finish=[&]{
            int tick=start;
            while(tick<110 && !m.hud_stats[side].hits && !p.blockstun)advance(++tick);
            auto& a=*v.scripted();
            return std::array<int,5>{tick,int(m.hud_stats[1-side].life),int(a.value(0x43)),int(p.blockstun),
                                      a.hit?int(a.hit->damage):0};
        };
        const auto result=finish();
        m.load_practice_state(saved);
        check(finish()==result,"Armor and stored damage changed on replay");
        constexpr unsigned target[]={13853,15500,15500,13812,13750,12875};
        check(result[1]==int(target[kind]) && result[2]==(kind==2?300:0) &&
              (result[3]>0)==(kind==2),"Incorrect armor retaliation or guard");
        std::cout<<"D "<<side<<' '<<right<<' '<<kind<<' '<<bank;
        for(int field:result)std::cout<<' '<<field;
        std::cout<<'\n';
    }
}

void counter_damage(Menu& m) {
    const auto& jab=m.filia_move_table.animations.at(97).at(7).hit.value();
    for(bool versus:{false,true})for(unsigned mode:{0u,1u,2u,3u})
    for(bool recent:{false,true})for(float active:{-1.f,0.f,1.f}) {
        m.training_options={{L"Counter",{},mode,"OPT_STR_FORCECOUNTERHIT"}};
        setup(m,versus);
        auto& victim=m.practice_players[1];auto& state=victim.parasoul->state;
        state.variables[0x84]=active;
        m.recent_dummy_contact=recent?10:0;
        victim.take_hit({0,jab.stun,jab.stop,jab.height&3u},false,-1);
        m.record_practice_damage(0,jab.damage,-1,0,&jab);
        const bool forced=!versus && active==0 && (mode==2 || mode==(recent?3:1));
        const unsigned amount=active>0 || forced?450:300;
        check(m.hud_stats[0].last_hit==amount && m.hud_stats[1].life==5000-amount &&
              state.variables[0x84]==0.f && state.variables[0x46]==(forced?1.f:active),
              "Counter uses live vulnerability and Training leaves negative markers intact");
        victim.take_hit({0,jab.stun,jab.stop,jab.height&3u},false,-1);
        m.record_practice_damage(0,jab.damage,-1,0,&jab);
        check(m.hud_stats[0].last_hit==300 && state.variables[0x46]==0.f,
              "A follow-up during hitstun cannot reuse or force a counter");
    }
    for(unsigned allow:{0u,1u}) {
        m.training_options={{L"Allow KO",{},allow,"OPT_STR_DEATHALLOWED"}};
        setup(m,false);
        auto& target=m.practice_players[1];
        target.parasoul->state.variables[0x84]=1.f;
        m.hud_stats[1].reset_life(200);
        target.take_hit({0,jab.stun,jab.stop,jab.height&3u},false,-1);
        m.record_practice_damage(0,jab.damage,-1,0,&jab);
        check(m.hud_stats[1].exact_life()==(allow?0.f:1.f) && m.hud_stats[0].last_hit==450,
              "Training applies the one-life floor only when death is disabled");
    }
    m.training_options.clear();
    setup(m,true);
    auto& victim=m.practice_players[1];auto& state=victim.parasoul->state;
    const std::uint32_t marker=0xbf36596b;float value;
    std::memcpy(&value,&marker,sizeof(value));
    state.variables[0x84]=1.f;state.variables[0x5b]=value;
    victim.take_hit({0,jab.stun,jab.stop,jab.height&3u},false,-1);
    m.record_practice_damage(0,jab.damage,-1,0,&jab);
    check(m.hud_stats[0].last_hit==300,"The reaction exclusion marker suppresses the counter multiplier");
}
// Exercise the original descriptor's nonlethal bit independently of
// the Training floor. These are direct contacts at full damage scale.
void life_records(Menu& m,bool emit) {
    struct Case{unsigned move,frame;};
    for(const auto attack:{Case{97,7},Case{170,9},Case{182,25},Case{183,2},Case{183,4},Case{184,2}})
    for(unsigned life:{1u,3u,200u,301u,5000u})for(float counter:{-1.f,0.f,1.f}) {
        setup(m,true);
        auto& victim=m.practice_players[1];auto& stats=m.hud_stats[1];
        stats.reset_life(life);
        const auto& h=m.filia_move_table.animations[attack.move][attack.frame].hit.value();
        victim.parasoul->state.variables[0x84]=counter;
        victim.take_hit({0,h.stun,h.stop,h.height&3u},false,-1);
        m.record_practice_damage(0,h.damage,-1,0,&h);
        const auto loss=h.damage*(counter>0.f?1.5f:1.f);
        const auto expected=std::max(attack.move==97?0.f:1.f,std::floor(float(life)-loss));
        check(stats.exact_life()==expected,"Descriptor life floor on Filia jab, taunt or Fenrir");
        if(emit)std::cout<<attack.move<<' '<<attack.frame<<' '<<life<<' '<<counter<<' '
                         <<stats.life<<' '<<stats.recoverable_life<<'\n';
    }
}
void combo_damage(Menu& m,bool versus) {
    setup(m,versus);
    auto& victim=m.practice_players[1];
    auto& point=m.practice_players[0];
    point.set_meter(0);victim.set_meter(0);
    skullgirls::FoitHit hit{};
    hit.meter=2;
    const auto strike=[&] {
        victim.take_hit({0,20,0,3},false,-1);
        m.record_practice_damage(0,1000,-1,0,&hit);
    };
    strike();strike();strike();
    check(victim.scaling_hits==3 && victim.parasoul->value(0x53)==.875f &&
          m.hud_stats[0].damage==3000 && point.exact_meter()==5.75f,
          "Hit three uses the incoming scale for damage and the new scale for meter");
    const auto save=std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(m.capture_netplay_state()));
    const auto hash_before=Menu::online_state_checksum(*save);
    --victim.scaling_hits;
    check(hash_before!=Menu::online_state_checksum(m.capture_netplay_state()),
          "A changed reaction count must affect rollback checksums");
    m.load_netplay_state(*save);
    strike();
    check(victim.scaling_hits==4 && m.hud_stats[0].last_hit==875 && m.hud_stats[1].life==1125,
          "Hit four follows the restored scale and count");
    for(unsigned t=0;t<160 && m.hud_stats[0].combo;++t)m.practice_tick();
    check(!m.hud_stats[0].combo && !victim.scaling_hits && victim.parasoul->value(0x53)==1,
          "Recovery clears both scale and count");
    strike();
    check(m.hud_stats[0].last_hit==1000 && victim.scaling_hits==1,"Fresh combo starts at full damage");
}
void projectile_bounds(Menu& m,const char* name,const skullgirls::FoitMoveTable& root) {
    // Freeze each child at an exact position and sample the game's own
    // per-tick boundary publication with no motion or animation activity.
    m.practice_width=m.practice_height=8192;m.practice_floor=64;
    m.practice_boundary_center=m.practice_camera_center=4096;
    m.practice_camera_bottom=2400;
    constexpr int left=4096-800+95,right=4096+800-95,bottom=2400,top=3300;
    // Test the root character's motion separately from the child edge flags.
    for(bool facing:{false,true})for(int mode:{-1,0,1,2}) {
        const auto& box=root.camera_bounds;
        const auto lo=facing?box[2]:-box[3],hi=facing?box[3]:-box[2];
        for(int limit:{(mode<0?0:left)-lo,(mode<0?8192:right)-hi})
        for(float offset:{-60.5f,-1.f,0.f,0.25f,1.f,60.75f})
        for(float dx:{-90.25f,-1.f,0.f,1.f,90.25f}) {
            const auto x=float(limit)+offset;
            const auto motion=m.practice_horizontal_motion(root,x,dx,facing,mode);
            std::cout<<"motion "<<name<<' '<<facing<<' '<<mode<<' '<<int(x*4)<<' '<<int(dx*4);
            for(int edge:box)std::cout<<' '<<edge;
            std::cout<<' '<<left<<' '<<right<<" 8192 "<<int(motion.x*4)<<' '<<int(motion.local_correction*4)<<'\n';
        }
    }
    for(unsigned index=0;index<root.children.size();++index) {
        const auto& child=root.children[index];
        const auto& box=child.camera_bounds;
        m.practice_effects.clear();
        auto& e=m.practice_effects.emplace_back();
        e.root=&root;e.initialize(child);e.combat_entity=true;
        for(bool facing:{false,true}) {
            e.facing_right=facing;
            const int lo=facing?box[2]:-box[3],hi=facing?box[3]:-box[2];
            const auto sample=[&](int x,int y) {
                e.x=float(x);e.y=float(y)-m.practice_floor;e.hit_stop=1;
                m.advance_practice_effects(true);
                check(m.practice_effects.size()==1,"Frozen boundary probe must remain alive");
                std::cout<<name<<' '<<index<<' '<<facing<<' '<<x<<' '<<y;
                for(int edge:box)std::cout<<' '<<edge;
                std::cout<<' '<<top<<' '<<bottom<<' '<<left<<' '<<right<<' '<<e.value(13)<<' '<<e.value(14)<<'\n';
            };
            for(int delta:{-1,0,1}) {
                for(int x:{left+2-lo,left+2-hi,right-2-lo,right-2-hi})sample(x+delta,2800);
                for(int y:{top+box[0],top+box[1],bottom+box[0],bottom+box[1]})sample(4096,y+delta);
            }
        }
        m.practice_effects.clear();
    }
}

void super_edges(Menu& m,bool emit) {
    // Recorded before the collision pass in the off-center Gregor and
    // Fenrir trials. A successful hit replaces the victim's pose.
    const auto filia=skullgirls::CharacterAssets(m.game_data,"filia").read_animations_for_preview(false);
    const auto test=[&](const auto& victim,unsigned attacker_pose,unsigned defender_pose,
                        float x,float y,bool facing,float tx,float ty,bool other_facing,bool connects) {
        const auto& attacks=filia.sprites.at(attacker_pose-1).box_groups[0];
        const auto& hurts=victim.sprites.at(defender_pose-1).box_groups[1];
        check(Menu::practice_box_contact(attacks,x,y,facing,hurts,tx,ty,other_facing).has_value()==connects,
              "Fractional origin changed a super contact");
        if(!emit)return;
        for(const auto& hit:attacks)for(const auto& hurt:hurts) {
            std::cout<<attacker_pose<<' '<<defender_pose<<' '<<int(x)<<' '<<int(y)<<' '<<facing
                     <<' '<<int(tx)<<' '<<int(ty)<<' '<<other_facing;
            for(auto n:hit)std::cout<<' '<<n;
            for(auto n:hurt)std::cout<<' '<<n;
            std::cout<<' '<<Menu::practice_box_contact({hit},x,y,facing,{hurt},tx,ty,other_facing).has_value()<<'\n';
        }
    };
    const auto fortune=skullgirls::CharacterAssets(m.game_data,"msfortune").read_animations_for_preview(false);
    test(fortune,581,4,1004.5f,0,true,1250,0,false,false);
    test(fortune,581,4,695.5f,0,false,450,0,true,true);
    const auto marie=skullgirls::CharacterAssets(m.game_data,"marie").read_animations_for_preview(false);
    test(marie,619,661,1495.75f,210,false,1152,378,false,true);
    test(marie,619,661,204.246f,210,true,548,378,true,false);
    test(marie,619,661,204.246f,252,true,556,346,true,false);
    test(marie,619,661,204.246f,563,true,620,36,true,false);
}

void push_samples(const char* name,const skullgirls::FoitAnimationAsset& table) {
    using Pair=std::array<skullgirls::FoitPushBox,2>;
    std::vector<skullgirls::FoitBox> boxes;
    for(const auto& sprite:table.sprites)if(!sprite.box_groups[2].empty())
        boxes.push_back(sprite.box_groups[2].front());
    check(!boxes.empty(),"Missing character body boxes");
    const auto pose=[&](std::size_t index,int x,int y,bool facing) {
        return skullgirls::FoitPushBox{x,y,skullgirls::foit_world_box(boxes[index%boxes.size()],x,y,facing)};
    };
    for(int scenario=0;scenario<36;++scenario)for(bool right:{true,false}) {
        const int sign=right?1:-1;
        const int center=1500+scenario*23;
        const int gap=75+(scenario*37)%240;
        const int travel=std::array{0,1,13,80,160,370}[scenario%6];
        const int height=scenario%3==0?0:scenario%3==1?180:450;
        const Pair before{pose(scenario*13,center-sign*gap,height,right),pose(0,center,0,!right)};
        const Pair after{pose(scenario*23,center+sign*(travel-gap),height/2,right),
                         pose(scenario*43,center-sign*(scenario%5),scenario%4*40,!right)};
        for(unsigned frozen=0;frozen<4;++frozen) {
            const auto delta=skullgirls::foit_point_push(before,after,frozen==3);
            std::cout<<name<<' '<<(frozen&1)<<' '<<(frozen>>1);
            for(unsigned side=0;side<2;++side)for(const auto& box:{before[side],after[side]}) {
                std::cout<<' '<<box.x<<' '<<box.y;
                for(auto edge:box.edges)std::cout<<' '<<edge;
            }
            std::cout<<' '<<delta[0]<<' '<<delta[1]<<'\n';
        }
    }
}

void definitions(Menu& m,bool boxes=false,bool exits=false,bool pushes=false){
    unsigned descriptors=0;
    for(const char* name:{"filia","cerebella","peacock","parasoul","msfortune","painwheel","valentine","squigly","fukua","double","bigband","eliza","beowulf","annie","umbrella","marie","blackdahlia","robofortune"}){
        const auto table=skullgirls::CharacterAssets(m.game_data,name).read_animations_for_preview(false);
        if(pushes){push_samples(name,table);continue;}
        if(exits){projectile_bounds(m,name,table);continue;}
        if(boxes) {
            // Supply real attack, hurt and push rectangles to the external x86 comparison.
            for (unsigned group=0;group<3;++group) {
                unsigned index=0;
                for (const auto& sprite:table.sprites) for (const auto& box:sprite.box_groups[group]) {
                    if (index++%29) continue;
                    const int x=int(index*67%4360)-360, y=int(index*31%1700)-120;
                    for (bool facing:{false,true}) for (auto scale:{std::pair{1.0f,1.0f},
                            std::pair{0.75f,1.5f},std::pair{1.25f,0.625f}}) {
                        const auto [sx,sy]=scale;
                        const auto world=Menu::scaled_box(box,float(x),float(y),facing,sx,sy);
                        check(world.has_value(),"Original collision edges transform to finite coordinates");
                        std::cout<<name<<' '<<group<<' '<<x<<' '<<y<<' '<<facing<<' '<<sx<<' '<<sy;
                        for(auto n:box)std::cout<<' '<<n;
                        for(auto n:*world)std::cout<<' '<<n;
                        // Place the lower left of an 8x8 target just outside each edge.
                        const auto [top,bottom,left,right]=*world;
                        const std::vector<skullgirls::FoitBox> probe{{-8,0,0,8}};
                        const auto test_edge=[&](std::int64_t tx,std::int64_t ty) {
                            std::cout<<' '<<int(Menu::practice_box_contact({box},float(x),float(y),facing,
                                probe,float(tx),float(ty),true,sx,sy).has_value());
                        };
                        for (int gap:{0,1}) {
                            test_edge(right+gap,bottom);
                            test_edge(left-8-gap,bottom);
                            test_edge(left,top+gap);
                            test_edge(left,bottom-8-gap);
                        }
                        std::cout<<'\n';
                    }
                }
            }
            continue;
        }
        for(const auto& clip:table.animations)for(const auto& frame:clip){
            if(frame.hit){check(std::isfinite(frame.hit->minimum_scaling),"Original descriptor minimum is finite");++descriptors;}
            for(const auto& variant:frame.variants)if(variant.hit){check(std::isfinite(variant.hit->minimum_scaling),"Original variant minimum is finite");++descriptors;}
        }
        if(std::string_view(name)=="eliza"){
            skullgirls::ElizaPlayback fresh;fresh.bind_defaults(table);
            check(fresh.value(0x26)==0 && fresh.script_defaults().variables[0x26]==240,
                "Native spawn clears live undizzy while retaining the original definition limit");
            fresh.state.variables[0x26]=127;fresh.bind_defaults(table);
            check(fresh.value(0x26)==127,"Rebinding must preserve live undizzy");
        }
    }
    if(boxes||exits||pushes)return;
    check(descriptors>1000,"All eighteen original root hit tables were decoded");
    std::cout<<descriptors<<" original root descriptors decoded with minimum scaling\n";
}
}
int main(int argc,char** argv){if(argc!=2&&argc!=3)return 2;
    try{auto storage=std::make_unique<Menu>();auto& m=*storage;m.game_data=argv[1];
        if(argc==3) {
            if(std::string_view(argv[2])=="--armor")armor_contacts(m);
            else if(std::string_view(argv[2])=="--life-records") {
                m.load_movement_frames();m.load_parasoul();life_records(m,true);
            } else if(std::string_view(argv[2])=="--combat-boxes")definitions(m,true);
            else if(std::string_view(argv[2])=="--super-edges")super_edges(m,true);
            else if(std::string_view(argv[2])=="--push-boxes")definitions(m,false,false,true);
            else if(std::string_view(argv[2])=="--projectile-bounds") {
                definitions(m,false,true);
                for(bool same:{false,true})for(unsigned source=0;source<16;++source)for(unsigned target=0;target<16;++target)
                    std::cout<<"contact "<<same<<' '<<source<<' '<<target<<' '
                             <<skullgirls::foit_contact_allowed(same,source,target)<<'\n';
                for(int shot:{-1,0,1})for(unsigned mask=0;mask<256;++mask)for(unsigned attack=0;attack<256;++attack)
                    std::cout<<"protection "<<shot<<' '<<mask<<' '<<attack<<' '
                             <<skullgirls::foit_contact_protected(float(mask),attack,float(shot))<<'\n';
            }
            else return 2;
            return 0;
        }
        m.load_movement_frames();m.load_parasoul();definitions(m);combat_foundations(m);damage(m,false);damage(m,true);
        counter_damage(m);life_records(m,false);combo_damage(m,false);combo_damage(m,true);super_edges(m,false);
        std::cout<<"Native damage scaling, owner/helper/capture contexts, Training/Versus and snapshot replay passed\n";
    }catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 1;}
}
