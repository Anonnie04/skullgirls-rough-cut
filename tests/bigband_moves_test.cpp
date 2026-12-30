#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
void check(bool ok,const std::string& m){if(!ok)throw std::runtime_error(m);}
int character(std::string_view n){return int(std::find(roster.begin(),roster.end(),n)-roster.begin());}
void setup(Menu& m){m.load_movement_frames();m.load_bigband();m.load_parasoul();
 m.fighters[0]={character("bigband")};m.fighters[1]={character("parasoul")};
 for(auto name:{"bigband","parasoul"})m.palettes[character(name)].push_back({0,skullgirls::CharacterAssets(m.game_data,name).read_default_palette()});
 m.locked_colors[0]=m.locked_colors[1]={0};m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={700,1000};
 m.prepare_practice_bitmaps();m.load_practice_effects();m.prepare_combat_art();m.reset_practice();}
void tick(Menu& m,Menu::PracticeFighter& f,bool facing,unsigned dir=8,unsigned buttons=0){
 constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
 f.practice_left=dir>=3&&dir<=5;f.practice_right=dir==0||dir==1||dir==7;f.practice_down=dir>=1&&dir<=3;f.practice_up=dir>=5&&dir<=7;
 auto edges=buttons&~f.held_attack_buttons;f.pressed_punches=edges&7;f.pressed_kicks=edges>>3;f.held_attack_buttons=buttons;
 m.tick_bigband(f,facing?1500:100,0,1700,facing);}
void takeoff_inputs(Menu& m){
 constexpr unsigned attacks[]{129,130,131,132,133,135};
 constexpr unsigned poses[]{256,256,256,276,283,299};
 constexpr unsigned ticks_left[]{1,2,3,1,3,2};
 for(bool facing:{true,false})for(unsigned button=0;button<6;++button){
  Menu::PracticeFighter f;f.practice_x=800;auto& a=f.bigband.emplace();a.facing_right=facing;
  for(unsigned frame=0;frame<8;++frame)tick(m,f,facing,frame>=4?6u:8u);
  auto restored=f;
  tick(m,f,facing,8,1u<<button);tick(m,restored,facing,8,1u<<button);
  check(a.move==attacks[button]&&int(a.record)-1==1&&a.ticks==ticks_left[button]&&a.pose==poses[button],
        "Big Band accepts the aerial normal on the original takeoff tick: button="+std::to_string(button));
  check(f.jump_height==35.f&&f.jump_velocity==35.f-skullgirls::BigBandPlayback::gravity,
        "Big Band integrates its original takeoff impulse once");
  for(unsigned frame=0;frame<32;++frame){
   const auto& b=*restored.bigband;
   check(b.move==a.move&&b.record==a.record&&b.ticks==a.ticks&&b.pose==a.pose&&
         restored.practice_x==f.practice_x&&restored.jump_height==f.jump_height&&
         restored.jump_velocity==f.jump_velocity&&restored.tension==f.tension,
         "Big Band restores takeoff input and subsequent aerial playback");
   tick(m,f,facing);tick(m,restored,facing);
  }
 }
 for(bool facing:{true,false}){
  Menu::PracticeFighter f;f.practice_x=800;auto& a=f.bigband.emplace();a.facing_right=facing;
  for(unsigned frame=0;frame<51;++frame)tick(m,f,facing,frame>=4?4u:8u);
  auto restored=f;
  for(float speed:{-2.5f,-1.f,0.f}){
   tick(m,f,facing,2);tick(m,restored,facing,2);
   check(a.move==23&&a.value(0x9e)==speed,
         "Big Band crouch entry retains walking velocity until original friction consumes it");
   const auto& b=*restored.bigband;
   check(b.move==a.move&&b.record==a.record&&b.ticks==a.ticks&&b.pose==a.pose&&
         b.value(0x9e)==a.value(0x9e)&&restored.practice_x==f.practice_x,
         "Big Band restores the walk-to-crouch friction boundary");
  }
 }
}
void parries(Menu& m){
 m.fighters[0]={character("parasoul")};m.fighters[1]={character("bigband")};
 for(bool facing:{true,false})for(unsigned mode:{0u,1u,2u,3u}){
  m.training_options.clear();m.training_options.push_back({L"Parry",{},mode,"OPT_STR_PARRYING"});
  m.practice_starts=facing?std::array<float,2>{700,800}:std::array<float,2>{1000,900};
  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
  auto& source=m.practice_players[0];auto& target=m.practice_players[1];
  source.parasoul->facing_right=facing;target.bigband->facing_right=!facing;
  source.parasoul->start(112);++source.attack_instance;
  bool parried=false;unsigned damage=0,source_stop=0;
  for(unsigned n=0;n<300;++n){m.practice_tick();parried|=target.bigband->move>=228&&target.bigband->move<=239;
   damage=std::max(damage,m.hud_stats[0].damage);source_stop=std::max(source_stop,source.hit_stop);}
  std::cout<<"PARRY facing="<<facing<<" mode="<<mode<<" caught="<<parried<<" damage="<<damage<<" stop="<<source_stop<<'\n';
  check(parried==(mode==2||mode==3),"Training parry modes use the original first-contact gate");
  check((damage==0)==parried,"A parried strike must not apply its normal damage");
  if(parried)check(source_stop>=15,"The authored parry writes hitstop through its source relation");
 }
 m.training_options.clear();m.fighters[0]={character("bigband")};m.fighters[1]={character("parasoul")};m.reset_practice();
}
void manual_parries(Menu& m){
 for(unsigned side:{0u,1u})for(bool right:{false,true})for(unsigned input:{0u,1u,2u,3u,4u,5u}) {
  m.fighters[side]={character("bigband")};m.fighters[1-side]={character("parasoul")};
  m.practice_starts[side]=right?700.f:800.f;m.practice_starts[1-side]=right?800.f:700.f;
  m.local_versus=true;m.reset_practice();m.practice_presentation={};
  m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
  auto& target=m.practice_players[side];auto& source=m.practice_players[1-side];
  source.parasoul->facing_right=!right;target.bigband->facing_right=right;
  for(int i=0;i<5;++i)m.practice_tick();
  const unsigned forward=right?2u:1u;
  m.practice_keys_held[side]=input==1||input==4?forward:input==2||input==5?4:input==3?forward|4:0;
  m.practice_tick();
  const auto high=target.bigband->state.bits[20].value_or(false);
  const auto low=target.bigband->state.bits[21].value_or(false);
  check(high==(input==1||input==4)&&low==(input==2||input==5),"Directional parry flags");
  if(input==4){
   for(int i=0;i<21;++i)m.practice_tick();
   check(!target.bigband->state.bits[20].value_or(false),"Holding forward cannot extend the parry window");
  }
  source.parasoul->start(input==5?127:112);++source.attack_instance;
  bool caught=false;unsigned damage=0;
  for(int i=0;i<70;++i){
   m.practice_tick();caught|=target.bigband->move>=228&&target.bigband->move<=239;
   damage=std::max(damage,m.hud_stats[1-side].damage);
  }
  check(caught==(input==1||input==5)&&caught==(damage==0),
      "Manual parry contact side="+std::to_string(side)+" input="+std::to_string(input));
 }
 m.local_versus=false;
 m.fighters[0]={character("bigband")};m.fighters[1]={character("parasoul")};m.reset_practice();
}
void contact_parries(Menu& m) {
    m.load_movement_frames();m.load_peacock();m.load_parasoul();m.load_bigband();
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]=m.locked_colors[1]={0};
    m.training_options.clear();m.training_options.push_back({L"Parry",{},2,"OPT_STR_PARRYING"});
    m.training_options.push_back({L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"});
    std::cout<<std::setprecision(9)<<std::noboolalpha;
    const auto snapshot=[&] {
        return std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(m.capture_netplay_state()));
    };
    struct Attack { unsigned move; int contact; };
    for(const auto [move,contact]:{Attack{112,7}, {117,10}, {122,19}, {127,8}, {167,20}, {189,20}, {193,52}, {197,59},
                                  {210,26}, {211,25}, {212,24}, {171,32}})
    for(bool right:{true,false})for(unsigned mode:{0u,1u,2u,3u,4u}) {
        const bool air=mode>=3;
        if(air && move!=167 && move!=171 && move!=210 && move!=212)continue;
        // The automatic dummy occupies player two. Repeat with human inputs
        // on either side of the screen and in either player slot.
        const unsigned side=mode==2 || mode==4 ? 1 : 0;
        m.local_versus=mode!=0;
        m.fighters[side]={character(move<167||move>=210?"parasoul":"peacock")};
        m.fighters[1-side]={character("bigband")};
        const float offset=(right?1.f:-1.f)*(move<167?100.f:260.f);
        m.practice_starts[side]=1875-offset;m.practice_starts[1-side]=1875+offset;
        m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        auto& source=m.practice_players[side];auto& victim=m.practice_players[1-side];
        auto& health=m.hud_stats[1-side];
        for(int t=0;t<6;++t)m.practice_tick();
        source.set_meter(130.5f);victim.set_meter(110.25f);
        source.scripted()->start(move);++source.attack_instance;
        const auto label=std::to_string(move)+" right="+std::to_string(right)+" mode="+std::to_string(mode);
        bool caught=false;
        for(int t=0;t<contact+12;++t) {
            // Enter the fall state before overlap. Air hurtboxes can
            // touch the projectile earlier than the standing hurtboxes.
            if(air && t==contact-5) {
                victim.jump_height=65;victim.jump_velocity=3;
                victim.bigband->start(98);victim.bigband->state.variables[0x9f]=3.f;
                victim.bigband->state.variables[0x3b]=2.f;
            }
            m.practice_keys_held[1-side]=mode&&t==contact-(air?5:2)?(move==127?4u:right?1u:2u):0;
            const float sm=source.exact_meter(),dm=victim.exact_meter(),life=health.exact_life(),red=health.recoverable_life;
            m.practice_tick();
            const auto& actor=*victim.bigband;
            if(actor.move!=229 && actor.move!=233 && actor.move!=237)continue;
            caught=true;
            const auto entry=actor.move-1;
            check(entry==(air?236u:move==127?232u:228u),label+" wrong parry stance");
            const auto relation=actor.state.last_contact_id;
            const auto projectile=move>=167;
            const auto pause=[&] {
                if(!projectile)return source.hit_stop;
                const auto it=std::find_if(m.practice_effects.begin(),m.practice_effects.end(),
                    [&](const auto& e){return e.entity_id==relation;});
                check(it!=m.practice_effects.end(),label+" missing projectile");
                check(it->value(0x34)==float(it->hit_stop),label+" stale projectile pause");
                return it->hit_stop;
            };
            const unsigned stop=pause();
            const float gain=actor.value(0x59),chip=actor.value(0x56),strength=actor.value(0x58);
            const float gap=actor.value(0x14),facing=actor.value(0x38);
            const float dx=victim.practice_x-(source.practice_x-gap*facing),speed=actor.value(0x9e);
            const auto hp=health.exact_life(),recover=health.recoverable_life;
            const auto attack_meter=source.exact_meter(),parry_meter=victim.exact_meter();
            const auto saved=snapshot();
            const auto recover_parry=[&] {
                unsigned delay=0;
                for(unsigned i=1;i<=16;++i) {
                    m.practice_tick();
                    if(i==5)delay=victim.hit_stop;
                    if(i<=stop)check(pause()==stop-i,label+" source pause "+std::to_string(i));
                    check(victim.hit_stop==((i>=5&&i<5+delay)?delay+5-i:0),label+" defender pause");
                    check(victim.bigband->value(0x34)==float(victim.hit_stop),label+" stale defender pause");
                    const auto phase=i<5?1u:i<=5+delay?2u:3u;
                    check(victim.bigband->move==entry+phase,label+" recovery "+std::to_string(i));
                    check(health.exact_life()==hp && health.recoverable_life==recover &&
                          victim.exact_meter()==parry_meter && !m.hud_stats[side].hits,label+" repeated cost or gain");
                }
                return std::make_pair(delay,Menu::online_state_checksum(*snapshot()));
            };
            const auto result=recover_parry();
            std::cout<<"parry "<<move<<' '<<right<<' '<<mode<<' '<<t<<' '<<entry<<' '<<chip<<' '<<strength<<' '
                     <<gain<<' '<<life<<' '<<red<<' '<<sm<<' '<<dm<<' '<<facing<<' '<<gap<<' '<<hp<<' '<<recover<<' '
                     <<attack_meter<<' '<<parry_meter<<' '<<stop<<' '<<result.first<<' '<<dx<<' '<<speed<<'\n';
            check(stop==(move==117?16u:move==122?17u:15u) && result.first==(projectile?8u:6u),label+" hitstop");
            check(hp==std::floor(life-chip*.75f) && red==recover && attack_meter==sm+gain &&
                  parry_meter==dm+std::max(1.f,.75f*gain),label+" chip or meter");
            m.load_netplay_state(*saved);
            check(result==recover_parry(),label+" changed on replay");
            break;
        }
        check(caught,label+" missed parry, damage="+std::to_string(m.hud_stats[side].damage));
    }

    // Argus can re-enter parry while Big Band is frozen. The main beam
    // retains the attacking entity and has six independent descriptors.
    m.local_versus=false;
    m.fighters[0]={character("peacock")};m.fighters[1]={character("bigband")};
    for(bool right:{true,false})for(unsigned mode:{0u,1u,2u}) {
        m.practice_starts=right?std::array<float,2>{1615,2135}:std::array<float,2>{2135,1615};
        m.training_options.back().choice=mode==2?2:1;
        m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        for(int t=0;t<6;++t)m.practice_tick();
        auto& source=m.practice_players[0];auto& victim=m.practice_players[1];auto& hp=m.hud_stats[1];
        source.set_meter(130.5f);victim.set_meter(mode==1?498.75f:110.25f);
        if(mode==1)hp.reset_life(100);
        source.peacock->start(201);++source.attack_instance;
        for(int t=0;t<88;++t)m.practice_tick();
        const auto saved=snapshot();
        const auto run=[&](bool trace) {
            for(unsigned n=0;n<6;++n) {
                const auto life=hp.exact_life(),red=hp.recoverable_life,sm=source.exact_meter(),dm=victim.exact_meter();
                m.practice_tick();
                const auto& actor=*victim.bigband;
                check(actor.move==229 && actor.record==2 && !victim.hit_stop && !m.hud_stats[0].hits,
                      "Argus did not restart parry at hit "+std::to_string(n+1));
                const auto it=std::find_if(m.practice_effects.begin(),m.practice_effects.end(),
                    [&](const auto& e){return e.entity_id==actor.state.last_contact_id;});
                check(it!=m.practice_effects.end() && it->table==&m.peacock_assets.children[49] &&
                      it->hit_stop==0 && it->hit_resolved,"Argus beam must stay active through parry");
                const float gap=actor.value(0x14),facing=actor.value(0x38);
                const float dx=victim.practice_x-(source.practice_x-gap*facing),speed=actor.value(0x9e);
                const auto chip=actor.value(0x56),strength=actor.value(0x58),gain=actor.value(0x59);
                const auto stop=it->hit_stop;
                for(unsigned i=1;i<=5;++i)m.practice_tick();
                check(victim.hit_stop==8 && victim.bigband->move==230 && hp.exact_life()==
                      (mode==2?life:std::max(1.f,life-75.f)) && hp.recoverable_life==red &&
                      source.exact_meter()==sm && victim.exact_meter()==std::min(500.f,dm+1.f),"Argus parry cost");
                if(trace)std::cout<<"parry 201 "<<right<<' '<<mode<<' '<<n<<" 228 "<<chip<<' '<<strength<<' '
                     <<gain<<' '<<life<<' '<<red<<' '<<sm<<' '<<dm<<' '<<facing<<' '<<gap<<' '<<hp.exact_life()<<' '
                     <<hp.recoverable_life<<' '<<source.exact_meter()<<' '<<victim.exact_meter()<<' '<<stop<<' '
                     <<victim.hit_stop<<' '<<dx<<' '<<speed<<'\n';
            }
            return Menu::online_state_checksum(*snapshot());
        };
        const auto result=run(true);
        m.load_netplay_state(*saved);
        check(run(false)==result,"Argus parries changed on replay");
    }

    m.training_options.back().choice=1;
    m.fighters[0]={character("filia")};
    for(bool right:{true,false})for(bool used:{false,true}) {
        m.practice_starts=right?std::array<float,2>{1615,2135}:std::array<float,2>{2135,1615};
        m.reset_practice();m.practice_presentation={};
        for(int t=0;t<6;++t)m.practice_tick();
        auto& source=m.practice_players[0];auto& victim=m.practice_players[1];
        source.script_state.bits[65]=used;
        source.ringlet_spikes.push_back({victim.practice_x,right,1,0,skullgirls::ringlet_spike_arm_frame+1});
        m.resolve_filia_projectiles(0);
        const auto& spike=source.ringlet_spikes.front();
        check(spike.hit && spike.clashes.stop==15 && victim.bigband->move==229 &&
              m.hud_stats[1].life==15425 && !m.hud_stats[0].hits,"Ringlet parry");
        const auto frame=spike.frame,tick=spike.tick;
        for(unsigned t=1;t<=15;++t) {
            m.practice_tick();
            check(!source.ringlet_spikes.empty() && source.ringlet_spikes.front().clashes.stop==15-t &&
                  source.ringlet_spikes.front().frame==frame && source.ringlet_spikes.front().tick==tick,
                  "Parried spike advanced during its pause");
        }
    }
}

void level_five(Menu& m) {
    m.load_movement_frames();m.load_bigband();
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]=m.locked_colors[1]={0};
    std::cout.precision(9);
    m.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    const auto snapshot=[&] {
        return std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(m.capture_netplay_state()));
    };
    for(unsigned side:{0u,1u})for(bool right:{true,false})for(int trial=0;trial<11;++trial) {
        // No follow-up, close, distant, insufficient meter, miss, one
        // button, cancel from a button, guard, final tick and two MP entries.
        const bool low=trial==3,miss=trial==4||trial==10,guard=trial==7,timeout=trial==0||trial==5;
        const unsigned forward=right?2u:1u;
        m.fighters[side]={character("bigband")};m.fighters[1-side]={character("filia")};
        const float start=right?1500.f:2250.f;
        m.practice_starts[side]=start;
        m.practice_starts[1-side]=start+(right?1.f:-1.f)*(miss?1650.f:trial==2?900.f:240.f);
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& f=m.practice_players[side];auto& q=m.practice_players[1-side];
        f.bigband->facing_right=right;
        f.set_meter(low?499.f:500.f);
        for(int t=0;t<8;++t)m.practice_tick();
        if(trial>=9) {
            // Reach the alternate entry through a held standing MP.
            for(unsigned t=0;t<100 && f.bigband->move!=115;++t) {
                m.practice_keys_held[side]=2u<<4;
                m.practice_tick();
            }
            check(f.bigband->move==115,"Standing MP did not enter its second stage");
        }
        const auto input=[&](int t) {
            // The long route attempts the follow-up with one unit left.
            const int first=trial==8?514:42;
            if(t==0||t==2)return 1u<<4;
            if(t==1)return 4u|(8u<<4);
            if(t==3)return 2u<<4;
            if(trial==5&&t==first)return 1u<<4;
            if(!low&&!timeout) {
                if(t==first)return 4u;
                if(t==first+1)return 4u|forward|(trial==6?1u<<4:0u);
                if(t==first+2)return forward|(3u<<4);
            }
            return 0u;
        };
        const auto step=[&](int t) {
            m.practice_keys_held[side]=input(t);
            m.practice_keys_held[1-side]=guard&&t>=92?forward:0u;
            m.practice_tick();
        };
        const auto label="Big Band five bars side="+std::to_string(side)+" facing="+
                         std::to_string(right)+" trial="+std::to_string(trial);
        std::cout<<"S "<<side<<' '<<right<<' '<<trial<<'\n';
        for(int t=0;t<3;++t)step(t);
        const auto& entry=*f.bigband;
        std::cout<<"P "<<entry.move<<' '<<f.exact_meter();
        for(unsigned slot:{0x86,0xa8,0xa9,0xaa,0xab,0xad,0x9e})std::cout<<' '<<entry.value(slot);
        std::cout<<'\n';
        const auto hp=m.hud_stats[1-side].life;
        bool finish=false,released=false,blocked=false,contact_on_release=false;
        int last=-1,freeze=0,active=0,release_stop=-1,enemy_step=0;
        std::unique_ptr<Menu::NetplayState> saved;
        for(int t=3;t<1000;++t) {
            if(t==38 && trial==1)saved=snapshot();
            const bool stop=f.hit_stop!=0,was_frozen=m.practice_super_frozen();
            const unsigned prior=unsigned(f.bigband->value(3));
            const auto before=q.practice_x;
            step(t);
            const auto& a=*f.bigband;
            if(low){check(!a.level_five(),label+" accepted 499");if(t==4)break;continue;}
            if(t==3)check(a.move==(trial>=9?221u:219u),label+" command rejected, got "+std::to_string(a.move));
            if(was_frozen && m.practice_super_frozen() && before!=q.practice_x)++enemy_step;
            if(was_frozen && !m.practice_super_frozen()) {
                released=true;
                release_stop=int(q.hit_stop);
                contact_on_release=a.move==226 && a.value(3)!=0;
            }
            if(m.practice_super_frozen())++freeze;
            blocked|=q.blockstun!=0;
            if(!stop && a.level_five()) {
                active+=a.move==226;
                finish|=a.move==227;
                std::cout<<"A "<<t<<' '<<input(t)<<' '<<prior<<' '<<a.move<<' '<<a.record<<' '<<a.ticks<<' '
                         <<a.pose<<' '<<f.exact_meter()<<' '<<a.visual.freeze<<' '<<a.value(0xa8)<<' '
                         <<a.value(0xa9)<<' '<<a.value(0xaa)<<' '<<a.value(0xab)<<' '<<(a.hit?a.hit->damage:0)<<' '<<a.value(0x9e)<<' '<<a.value(0x3d)<<'\n';
            }
            if(!a.level_five() && last<0)last=t;
            if(!a.attacking())break;
        }
        std::cout<<"Z "<<last<<' '<<release_stop<<' '<<freeze<<' '<<active<<' '<<m.hud_stats[side].hits<<' '
                 <<blocked<<' '<<enemy_step<<' '<<m.hud_stats[1-side].life<<' '<<f.exact_meter()<<' '<<contact_on_release<<'\n';
        if(low)continue;
        // A hit on the release tick also supplies the descriptor's two
        // ticks of hitstop. The distant MP entry isolates the zero delay.
        const int delay=timeout?6:trial>=9?0:7;
        check(enemy_step==0 && release_stop==std::max(delay,contact_on_release?2:0),label+" wrong opponent release");
        if(guard)check(blocked && m.hud_stats[side].hits==0,label+" failed guard");
        if(!guard&&!miss&&!timeout)
            check(m.hud_stats[side].hits==(trial==2?3:trial==9?22:21),label+" lost hits");
        check(last>0 && released && freeze>0 && !f.bigband->attacking(),label+" did not recover");
        check(!m.practice_super_frozen() && f.exact_meter()==0,label+" left a freeze or meter");
        check(finish!=timeout && active==(timeout?0:80),label+" invalid rush duration");
        if(timeout||miss)check(m.hud_stats[1-side].life==hp,label+" damaged opponent on miss");
        if(saved) {
            const auto final=Menu::online_state_checksum(*snapshot());
            m.load_netplay_state(*saved);
            for(int t=38;t<1000 && f.bigband->attacking();++t)step(t);
            check(Menu::online_state_checksum(*snapshot())==final,label+" replay diverged");
        }
    }
}

void recovery_command_locks(Menu& m){
 // Press a special on the last crouching hit record. Its legal normal
 // should still start immediately if only the special is unavailable.
 for(unsigned side:{0u,1u})for(bool right:{false,true})for(bool punch:{false,true})
 for(bool at_impact:{false,true})for(bool on_release:{false,true}) {
  m.fighters[side]={character("bigband")};m.fighters[1-side]={character("parasoul")};
  m.practice_starts[side]=right?700.f:1000.f;m.practice_starts[1-side]=right?1000.f:700.f;
  m.local_versus=true;m.reset_practice();m.practice_presentation={};
  m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
  auto& f=m.practice_players[side];auto& source=m.practice_players[1-side];
  source.parasoul->facing_right=!right;auto& a=*f.bigband;a.facing_right=right;
  const auto input=[&](unsigned mask,bool lock){
   a.state.locked.tags.clear();
   if(lock)a.state.locked.add("Special");
   m.practice_keys_held[side]=mask;m.practice_tick();
  };
  for(int n=0;n<12;++n)input(4,at_impact);
  f.take_hit({0,18,2,1},right,-1);
  m.enter_point_impact(f,source,1);
  for(int n=0;n<17;++n)input(4,n<10?at_impact:on_release);
  const unsigned forward=right?2u:1u,back=right?1u:2u;
  input(punch?forward:4u,on_release);
  input(punch?4u:back|4u,on_release);
  const auto& names=m.practice_move_table(f).names;
  check(f.reaction_playback&&names[f.reaction_playback->move]=="c.HitHigh3","Big Band recovery setup");
  input(punch?forward|4u|16u:back|128u,on_release);
  const auto expected=punch?(on_release?"c.WP":"s.Tambourine_L"):(on_release?"s.WK":"FootPedal_ForReal");
  check(!f.reaction_playback&&names[a.move]==expected&&a.state.locked.contains("Special")==on_release,
        "Big Band recovery must use current locks: expected="+std::string(expected)+" got="+names[a.move]);
 }
}
void commands(Menu& m,bool facing){
 struct Command{unsigned motion,buttons,first,last,cost;bool air=false;};
 for(const auto c:{Command{2,1,160,160,0},{2,2,161,161,0},{2,4,162,165,0},
  {3,8,166,171,0},{3,16,166,171,0},{3,32,166,171,0},
  {3,8,173,173,0,true},{3,16,174,174,0,true},{3,32,175,176,0,true},
  {4,1,177,181,0},{4,2,177,181,0},{4,4,177,181,0},
  {4,8,188,192,0},{4,16,188,192,0},{4,32,188,192,0},
  {0,3,203,204,1},{0,24,210,211,1,true},{3,3,218,218,3}}){
  for(bool enough:{true,false}){
   if(!c.cost&&!enough)continue;
   m.practice_starts=facing?std::array<float,2>{800,1400}:std::array<float,2>{800,200};
   m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};
   auto& f=m.practice_players[0];auto& a=*f.bigband;a.facing_right=facing;
   f.tension=enough?std::max(1u,c.cost):0;
   if(c.air){a.start(98);f.jump_height=800;a.state.variables[0x3b]=2.0f;}
   const auto input=[&](unsigned dir,unsigned buttons){constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
    unsigned mask=buttons<<4;if(dir>=3&&dir<=5)mask|=1;if(dir==0||dir==1||dir==7)mask|=2;
    if(dir>=1&&dir<=3)mask|=4;if(dir>=5&&dir<=7)mask|=8;m.practice_keys_held[0]=mask;m.practice_tick();};
   for(unsigned n=0;n<7;++n)input(8,0);
   if(c.motion==0){input(2,0);input(1,0);input(0,c.buttons);}
   if(c.motion==2){input(0,0);input(2,0);input(1,c.buttons);}
   if(c.motion==3){input(2,0);input(3,0);input(4,c.buttons);}
   if(c.motion==4){for(unsigned n=0;n<50;++n)input(4,0);input(0,c.buttons);}
   const bool entered=a.move>=c.first&&a.move<=c.last;
   check(entered==enough,"Original command/meter entry: expected="+std::to_string(c.first)+" got="+std::to_string(a.move));
   if(enough){bool freeze=false;for(unsigned n=0;n<1100&&a.attacking();++n){input(8,0);freeze|=m.practice_super_frozen();}
    check(!a.attacking(),"Command recovers: "+std::to_string(c.first)+" got="+std::to_string(a.move)+" x="+std::to_string(f.practice_x)+" target="+std::to_string(m.practice_players[1].practice_x)+" a8="+std::to_string(a.value(0xa8))+" a9="+std::to_string(a.value(0xa9))+" b0="+std::to_string(a.value(0xb0))+" hits="+std::to_string(a.value(3))+" desc="+std::to_string(a.hit?a.hit->damage:0));
    if(c.cost)check(freeze && f.tension==0,"Super freezes and spends its native meter once");
    check(f.practice_x>=0&&f.practice_x<=1700,"Move returns its owner to the playfield");}
  }
 }
 m.practice_keys_held={};m.practice_keys_previous={};
}
void combat(Menu& m,bool facing){
 for(unsigned move:{111u,113u,114u,117u,119u,120u,121u,123u,124u,126u,127u,128u,129u,130u,131u,132u,133u,135u,160u,161u,162u,166u,167u,168u,173u,174u,176u,177u,178u,179u,203u,210u,218u}){
  m.practice_starts=facing?std::array<float,2>{700,820}:std::array<float,2>{1000,880};
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.bigband;
  a.facing_right=facing;a.start(move);++f.attack_instance;
  bool air=(move>=129&&move<=138)||move==173||move==174||move==176||move==210;
  if(air){f.jump_height=300;a.state.variables[0x3b]=2.0f;m.practice_players[1].jump_height=300;}
  if(move==135){m.practice_players[1].jump_height=0;}
  unsigned hits=0;std::ostringstream trace;unsigned damage=0;bool freeze=false;std::set<unsigned> children;
  for(unsigned t=0;t<1100;++t){m.practice_tick();damage=std::max(damage,m.hud_stats[0].damage);hits=std::max(hits,m.hud_stats[0].hits);freeze|=m.practice_super_frozen();
   for(auto& e:m.practice_effects)if(e.root==&m.bigband_assets){
    if(move>=156&&move<=160&&e.table==&m.bigband_assets.children[51]&&t%10==0&&t<100)trace<<" tick="<<t<<" x="<<e.x<<" y="<<e.y<<" move="<<e.move<<" hit="<<(e.hit?e.hit->damage:0)<<" alive="<<e.alive;
    children.insert(unsigned(e.table-m.bigband_assets.children.data()));}
  }
  check(damage>0,"Combat damages Parasoul: "+std::to_string(move)+" facing="+std::to_string(facing)+trace.str());
  check(!a.attacking(),"Combat move recovers: "+std::to_string(move));
  check(m.practice_players[1].throw_phase!=Menu::PracticeFighter::ThrowPhase::grabbed,"Special releases opponent: "+std::to_string(move));
  if(move==203)check(hits>=2,"Horncrush executes multiple authored impacts");
  if(move==203||move==210||move==218)check(freeze && f.tension==(move==218?2u:4u),"Blockbuster has freeze and one meter debit");

 }
}
void grabs(Menu& m){
 // Isolate the final catch in Big Band trial 1. An air throw shares the
 // target height but has a different contact descriptor from A-Train.
 for(bool right:{true,false})for(unsigned move:{151u,194u}){
  m.practice_starts=right?std::array<float,2>{700,800}:std::array<float,2>{1000,900};
  m.reset_practice();m.practice_presentation={};
  auto& f=m.practice_players[0];auto& a=*f.bigband;auto& victim=m.practice_players[1];
  a.facing_right=right;a.start(move);++f.attack_instance;
  if(move==151){f.jump_height=240;a.state.variables[0x3b]=2.f;}
  else a.state.variables[0xa8]=2.f;
  victim.jump_height=240;victim.take_hit({0,30,0,3},!right,-1);
  bool caught=false;unsigned damage=0;
  for(unsigned n=0;n<300;++n){
   const bool stunned=victim.hurt_group>=0&&victim.jump_height>0;
   m.practice_tick();
   if(!caught&&a.captured_target){
    check(stunned&&a.move==197&&a.value(0xa8)==2,"Heavy A-Train enters its air success during hitstun");
    caught=true;
   }
   damage=std::max(damage,m.hud_stats[0].damage);
  }
  check(caught==(move==194)&&(damage>0)==caught,"Only A-Train catches the airborne hitstun victim");
  check(!a.captured_target&&!a.attacking()&&victim.throw_phase==Menu::PracticeFighter::ThrowPhase::none,
        "A-Train releases the juggle victim and recovers");
 }

 for(unsigned move:{143u,151u,194u,195u}){
  m.practice_starts={700,800};
  m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.bigband;
  a.start(move);++f.attack_instance;
  if(move==151){f.jump_height=300;a.state.variables[0x3b]=2.0f;}
  if(move==151||move==194)m.practice_players[1].jump_height=300;
  bool caught=false;unsigned damage=0;
  for(unsigned n=0;n<1000;++n){m.practice_tick();caught|=a.captured_target;damage=std::max(damage,m.hud_stats[0].damage);}
  std::cout<<"GRAB "<<move<<" caught "<<caught<<" damage "<<damage<<" end "<<a.move<<" captured "<<a.captured_target<<'\n';
  check(caught && damage>0 && !a.captured_target && !a.attacking(),"Throw captures, damages, releases and recovers: "+std::to_string(move));
 }
}
void snapshot(Menu& m){
 m.begin_netplay_match(1234);m.practice_presentation={};auto& a=*m.practice_players[0].bigband;a.start(203);
 for(unsigned t=0;t<55;++t)m.advance_netplay_frame({},false);
 const auto saved=m.capture_netplay_state();
 const auto observe=[&](){std::ostringstream o;auto s=m.capture_netplay_state();
  o<<s.next_entity<<','<<s.simulation.stage_tick<<','<<s.simulation.combat.tick<<','<<s.simulation.stats[0].damage<<','<<s.simulation.stats[1].life;
  auto& f=s.simulation.fighters[0];o<<','<<f.bigband->move<<','<<f.bigband->record<<','<<f.bigband->ticks;
  for(auto& e:s.simulation.effects)o<<','<<e.entity_id<<','<<e.move<<','<<e.record<<','<<e.ticks<<','<<e.x<<','<<e.y;
  return o.str();};
 for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},false);const auto expected=observe();
 m.load_netplay_state(saved);for(unsigned t=0;t<120;++t)m.advance_netplay_frame({},true);
 check(observe()==expected,"Big Band rollback restores independent super, effects, entity IDs and damage state");
 m.network_mode=false;
}
void teams(Menu& m){
 m.fighters[0]={character("filia"),character("bigband")};m.locked_colors[0]={0,0};m.reset_practice();m.practice_presentation={};
 m.begin_practice_tag(0,1,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==1 && !m.practice_teams[0].tag && m.practice_players[0].bigband,"Tag activates Big Band playback");
 for(unsigned n=0;n<650;++n)m.practice_tick();
 const auto& arrived=m.practice_players[0];
 check(arrived.bigband->move==21&&arrived.jump_height==0&&arrived.bigband->value(0xa4)==1&&arrived.bigband->value(0xa5)==1&&arrived.bigband->value(0xa6)>0,"Two-pass tag-in lands in visible playable idle: move="+std::to_string(arrived.bigband->move));
 m.begin_practice_tag(0,0,Menu::PracticeTag::Kind::regular);
 for(unsigned t=0;t<400 && m.practice_teams[0].tag;++t)m.practice_tick();
 check(m.practice_teams[0].active_slot==0 && !m.practice_teams[0].tag && !m.practice_players[0].scripted(),"Big Band tags back to Filia");
 m.reset_practice();m.practice_presentation={};m.practice_key('A',true);m.practice_key('X',true);m.practice_tick();m.practice_key('A',false);m.practice_key('X',false);
 auto& team=m.practice_teams[0];check(team.assist && team.assist->fighter.bigband,"Big Band assist uses own playback");bool acted=false;
 for(unsigned t=0;t<450 && team.assist;++t){m.practice_tick();acted|=team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting;}
 check(acted && !team.assist,"Big Band assist acts and exits");
 m.fighters[0]={character("bigband")};m.locked_colors[0]={0};m.reset_practice();
}
void chain(Menu& m,bool facing){
 m.practice_starts=facing?std::array<float,2>{700,800}:std::array<float,2>{1000,900};
 m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];auto& a=*f.bigband;
 a.facing_right=facing;
 unsigned stage=0,max_hits=0;float launch=0;bool air_attack=false;
 for(unsigned t=0;t<500;++t){unsigned mask=0;
  if(!stage){mask=16;stage=1;}
  else if(!f.hit_stop && a.value(1)>0){
   if(stage==1){mask=256;stage=3;}
   else if(stage==3){mask=8|(facing?2u:1u);}
   else if(stage==4){mask=32;stage=5;}
  }
  if(stage==3 && f.jump_height>60){mask=16;stage=4;}
  m.practice_keys_held[0]=mask;m.practice_tick();
  max_hits=std::max(max_hits,m.hud_stats[0].hits);launch=std::max(launch,m.practice_players[1].jump_height);
  air_attack|=a.move>=129&&a.move<=138;
 }
 std::cout<<"CHAIN "<<stage<<" hits "<<max_hits<<" launch "<<launch<<" air "<<air_attack<<'\n';
 check(max_hits>=3 && launch>100 && air_attack,"Ground chain launches and follows with air normals");
}
void charge_and_armor(Menu& m){
 for(bool facing:{true,false}){
  auto f=std::make_unique<Menu::PracticeFighter>();f->practice_x=800;
  f->bigband.emplace().facing_right=facing;
  for(unsigned n=0;n<7;++n)tick(m,*f,facing);
  for(unsigned n=0;n<5;++n)tick(m,*f,facing,4);
  tick(m,*f,facing,0,1);
  check(f->bigband->move<177||f->bigband->move>198,"Short back hold cannot trigger a charge special");
 }
 auto f=std::make_unique<Menu::PracticeFighter>();auto& a=f->bigband.emplace();
 a.start(203);a.animate(m.bigband_assets);
 check(a.value(0x7b)>0,"Super startup authors its armor budget");
 const auto move=a.move;const auto budget=a.value(0x7b);
 skullgirls::NormalHit strike{};strike.height_mask=1;strike.stop=4;
 f->take_hit(strike,false,-1);
 check(a.move==move&&f->hurt_group<0&&a.value(0x7b)==budget-1&&f->hit_stop==4,"Armored strike preserves the authored move and consumes one armor hit");
 a.report_contact(false);a.report_contact(true);
 check(a.value(1)==1&&a.value(2)==1&&a.value(3)==2,"Contact serial counts both hits and blocks");
}
void movement(Menu& m,bool facing){
 Menu::PracticeFighter f;f.practice_x=800;auto& a=f.bigband.emplace();a.facing_right=facing;
 for(unsigned n=0;n<10;++n)tick(m,f,facing,0);
 check(facing?f.practice_x>800:f.practice_x<800,"Walk respects facing");
 tick(m,f,facing,6);for(unsigned n=0;n<20;++n)tick(m,f,facing);
 check(f.jump_height>0,"Jump rises");const auto before=f.jump_height;
 tick(m,f,facing,6);for(unsigned n=0;n<8;++n)tick(m,f,facing);
 check(f.jump_height>before,"Big Band jump rises again");
 for(unsigned n=0;n<250;++n)tick(m,f,facing);
 check(f.jump_height==0 && a.move==21,"Jump/double jump lands and recovers to idle");
}
#ifdef _WIN32
void preview(Menu& m,const std::filesystem::path& output){
 skullgirls::SpriteArchive ui_win(m.game_data/"ui-win.gfs"),ui(m.game_data/"ui.gfs");
 m.combat_scene=skullgirls::read_combat_scene(ui_win.read("ui/Win/InGame.gbs"));
 for(unsigned i=0;i<2;++i)m.hud_atlas[i].load(ui_win.read("ui/Win/Textures/TA_1001_"+std::to_string(i+1)+".dds"));
 for(auto name:{"bigband","parasoul"}){auto portrait=std::make_unique<Texture>();portrait->load(ui.read("ui/true_color_hud/super_"+std::string(name)+"01.dds"));m.super_portraits[character(name)]=std::move(portrait);}
 m.prepare_hud_portraits();m.prepare_combat_art();
 m.practice_background=std::make_unique<Texture>();m.practice_background->load(skullgirls::read_sprite_asset(m.game_data/"stages-textures2d.gfs","stages/textures/2D/stage_class_notes-alt.dds"),Texture::Encoding::stage_rgb);
 std::filesystem::create_directories(output);CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
 for(auto move:{111u,127u,130u,177u,203u,210u,218u}){m.reset_practice();m.practice_presentation={};auto& f=m.practice_players[0];f.bigband->start(move);++f.attack_instance;
  if(move==130){f.jump_height=400;f.bigband->state.variables[0x3b]=2.0f;}
  for(unsigned t=0;t<(move==203?65u:move==210?75u:move==218?140u:12u);++t){m.practice_tick();
   if(move==203&&f.bigband->move==204&&f.practice_x>300&&f.practice_x<1300)break;}

  Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color(255,0,0,0));m.paint_practice(dc);}
  check(canvas.Save((output/(std::to_string(move)+".png")).c_str(),&png)==Gdiplus::Ok,"Render Big Band preview");
 }
}
#endif
void basic(Menu& m,bool facing){
 for(unsigned stance=0;stance<3;++stance)for(unsigned button:{1u,2u,4u,8u,16u,32u}){
 Menu::PracticeFighter f;f.practice_x=800;f.bigband.emplace().facing_right=facing;
 if(stance==2){f.bigband->start(98);f.bigband->state.variables[0x3b]=2.0f;f.jump_height=800;}
 tick(m,f,facing,stance==1?2:8,button);check(f.bigband->attacking(),"Big Band normal starts: "+std::to_string(button)+" got "+std::to_string(f.bigband->move));
 for(unsigned t=0;t<400&&f.bigband->attacking();++t)tick(m,f,facing);
 check(!f.bigband->attacking(),"Normal recovers");}
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2)return 2;Gdiplus::GdiplusStartupInput gi;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&gi,nullptr);int result=0;
try{auto m=std::make_unique<Menu>();m->game_data=argv[1];
 const bool contacts=argc>2 && std::filesystem::path(argv[2])=="--parry-contacts";
 const bool five=argc>2 && std::filesystem::path(argv[2])=="--level-five";
 const bool takeoff=argc>2 && std::filesystem::path(argv[2])=="--takeoff";
 if(!contacts && !five && !takeoff)setup(*m);
 if(takeoff){m->load_bigband();takeoff_inputs(*m);std::cout<<"Fourteen Big Band takeoff, crouch and restoration checks passed\n";}
 else if(five)level_five(*m);
 else if(contacts)contact_parries(*m);
 else if(argc>2){
#ifdef _WIN32
 if(std::filesystem::path(argv[2])==L"--parries"){parries(*m);manual_parries(*m);}else if(std::filesystem::path(argv[2])==L"--commands"){commands(*m,true);commands(*m,false);recovery_command_locks(*m);}else if(std::filesystem::path(argv[2])==L"--preview")preview(*m,"build/bigband-check/preview");else throw std::invalid_argument("Unknown preview option");
#endif
#ifndef _WIN32
 throw std::invalid_argument("Preview output requires Windows");
#endif
}else{parries(*m);manual_parries(*m);takeoff_inputs(*m);basic(*m,true);basic(*m,false);commands(*m,true);commands(*m,false);charge_and_armor(*m);movement(*m,true);movement(*m,false);combat(*m,true);combat(*m,false);grabs(*m);snapshot(*m);teams(*m);chain(*m,true);chain(*m,false);recovery_command_locks(*m);std::cout<<"Big Band movement, normals, specials, armor, super meter/presentation, combat, throws, rollback and combo tests passed\n";}}
catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}Gdiplus::GdiplusShutdown(token);return result;}
