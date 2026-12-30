#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iomanip>
#include <iostream>
#include <set>

namespace {
void check(bool ok, const std::string& message) { if (!ok) throw std::runtime_error(message); }
#include "combat_fixture.inc"

void projectile_contact_flags(const std::filesystem::path& data) {
    skullgirls::FoitEffectPlayback shot;
    shot.report_contact(true);
    check(!shot.state.bits[1].value_or(false) && shot.value(2)==1 && shot.value(3)==1,
          "A block cannot latch a hit");
    shot.hit_resolved=false;
    shot.report_contact(false);
    check(!shot.state.bits[1].value_or(false) && shot.value(1)==1 && shot.value(3)==2 && shot.hit_resolved,
          "A raw projectile hit increments counters without setting local flag 1");
    auto scene = std::make_unique<Menu>();
    scene->game_data = data;
    load_combat_data(*scene, "peacock");
    scene->fighters[0] = scene->fighters[1] = {character("peacock")};
    scene->locked_colors[0] = scene->locked_colors[1] = {0};
    scene->practice_width = 3750;
    scene->practice_height = 2000;
    scene->practice_floor = 64;
    scene->reset_practice();
    const auto& loop = scene->peacock_assets.children.at(17).tick_overrides.at(1);
    check(loop && loop->frame.hit && loop->frame.hit->damage == 250, "Peacock j.HK Loop descriptor");
    std::array<bool,3> flags{};
    shot.initialize(scene->peacock_assets.children.at(17));
    const auto source = shot.state;
    scene->cerebella_hit_reaction(*loop->frame.hit, scene->practice_players[1], false,
                                  &source, &flags, nullptr, nullptr, &shot);
    check(flags[1] && shot.state.bits[1].value_or(false),
          "Peacock j.HK sets flag 1 through the unblocked incoming script");
    for(bool right:{false,true}) {
        Menu::PracticeFighter target;
        target.hurt_group=skullgirls::stand_high;
        target.hurt_facing_right=right;
        target.normal_facing_right=!right;
        for(unsigned pose=694;pose<=701;++pose) {
            target.movement_sprite=pose;
            check(target.mirror(!right)==!right,"Filia item reaction facing");
        }
    }
}

void projectile_trace(Menu& m) {
    load_combat_data(m,"filia");
    load_combat_data(m,"peacock");
    const auto& children=m.peacock_assets.children;
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]=m.locked_colors[1]={0};
    m.local_versus=true;
    std::cout.precision(9);
    std::string id,foe;
    unsigned side,right,count,seed;
    float x,gap;
    while(std::cin>>id) {
        check(bool(std::cin>>foe>>side>>right>>x>>gap>>count>>seed) &&
              (foe=="filia" || foe=="peacock") && side<2 && right<2 && count>0 && count<=1200,
              "Invalid projectile trial "+id);
        std::vector<std::array<unsigned,2>> keys(count);
        for(auto& pair:keys)check(bool(std::cin>>pair[0]>>pair[1]),"Missing input "+id);
        m.fighters[side]={character("peacock")};
        m.fighters[1-side]={character(foe)};
        m.practice_starts[side]=x;
        m.practice_starts[1-side]=x+(right?gap:-gap);
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.practice_stage_tick=0;m.next_effect_id=1;
        m.reset_practice();m.practice_presentation={};
        m.training_rng_state=seed;
        // Give Goodfellas its three bars without capping the meter
        // earned by ordinary projectile hits.
        for(auto& point:m.practice_players)point.set_meter(300);
        const auto snapshot=[&] {return std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(m.capture_netplay_state()));};
        std::unique_ptr<Menu::NetplayState> saved;
        std::vector<std::uint32_t> hashes;
        unsigned restart=0;
        for(unsigned t=0;t<count;++t) {
            m.practice_keys_held=keys[t];
            m.practice_tick();
            const auto& p=m.practice_players[side];
            const auto& a=*p.peacock;
            const auto& victim=m.practice_players[1-side];
            const auto& stats=m.hud_stats[side];
            const auto view=m.practice_viewport(false);
            const auto& rx=victim.reaction_playback;
            // Lenny's self-hit enters its reaction before the ordinary
            // actor resumes. Sample that live record throughout hitstop.
            const auto& hit=p.reaction_playback;
            std::cout<<"P "<<id<<' '<<t<<' '<<(hit?hit->move:a.move)<<' '<<(hit?hit->record:a.record)
                     <<' '<<a.pose<<' '<<p.practice_x<<' '<<p.jump_height<<' '
                     <<(hit?hit->value(0x9e):a.value(0x9e))<<' '<<(hit?hit->value(0x9f):a.value(0x9f))<<' '
                     <<victim.practice_x<<' '<<victim.jump_height<<' '<<!victim.mirror(m.practice_facing_right(1-side))
                     <<' '<<m.practice_camera_center<<' '<<m.practice_boundary_center<<' '<<m.practice_camera_zoom
                     <<' '<<m.practice_camera_bottom<<' '<<view.left<<' '<<view.right
                     <<' '<<stats.total_hits<<' '<<stats.total_blocks<<' '<<victim.hit_stop
                     <<' '<<(rx?int(rx->move):-1)<<' '<<(rx?rx->value(0x9e):victim.recoil_x)
                     <<' '<<victim.jump_velocity<<' '<<p.exact_meter();
            for(unsigned bit:{20u,23u,25u,26u,27u})std::cout<<' '<<a.state.bits[bit].value_or(false);
            std::cout<<' '<<a.value(0x63)<<'\n';
            bool live=false;
            for(const auto& e:m.practice_effects) {
                if(e.side!=side || e.root!=&m.peacock_assets || !e.combat_entity)continue;
                const auto child=std::find_if(children.begin(),children.end(),[&](const auto& table){return &table==e.table;});
                if(child==children.end())continue;
                live=true;
                std::cout<<"E "<<id<<' '<<t<<' '<<(child-children.begin())<<' '<<e.move<<' '<<e.record<<' '
                         <<e.x<<' '<<e.y<<' '<<e.value(0x9e)<<' '<<e.value(0x9f)<<' '<<e.value(0x8e)
                         <<' '<<e.value(0x36)<<' '<<e.value(0xaf)<<' '<<e.value(0x0d)
                         <<' '<<e.entity_id<<' '<<(e.hit?e.hit->damage:0)<<' '<<e.hit_resolved
                         <<' '<<e.pose<<' '<<e.facing_right<<' '<<e.spawner_id<<' '<<e.hit_stop<<'\n';
            }
            if(saved)hashes.push_back(Menu::online_state_checksum(*snapshot()));
            else if(live){saved=snapshot();restart=t+1;}
        }
        if(saved) {
            m.load_netplay_state(*saved);
            for(unsigned t=restart;t<count;++t) {
                m.practice_keys_held=keys[t];
                m.practice_tick();
                check(Menu::online_state_checksum(*snapshot())==hashes[t-restart],
                      "Peacock rollback diverged in "+id+" at tick "+std::to_string(t));
            }
            std::cout<<"R "<<id<<' '<<restart<<' '<<hashes.size()<<'\n';
        }
    }
}

// Exercise actual commands, team handoffs, child timelines and rollback.
// 0 = tag, 1 = assist, 2 = tag to Filia, 3 = tag back, 4 = unrelated Quake flag.
void projectile_owners(Menu& m) {
    m.load_parasoul();
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    const auto character=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    const auto snapshot=[&] {return std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(m.capture_netplay_state()));};
    for(unsigned side:{0u,1u})for(bool right:{false,true})for(unsigned kind=0;kind<9;++kind) {
        const bool george=kind<3,tear=kind>=6,item=!george && !tear;
        const unsigned strength=kind%3,flag=george?25+strength:item?23:17;
        const auto source=character(tear?"parasoul":"peacock");
        const auto& root=tear?m.parasoul_assets:m.peacock_assets;
        const auto* child=&root.children[george?28+strength:item?32:34];
        for(unsigned mode=0;mode<5;++mode) {
            const bool assist=mode==1,filia=mode==2,returning=mode==3;
            if((assist && tear) || (filia && !item) || (returning && kind!=0) || (mode==4 && !tear))continue;
            const auto other=character(filia?"filia":tear?"peacock":"parasoul");
            const unsigned slot=assist?1:0;
            m.local_versus=!assist;
            m.training_options={{L"Assist",{},kind+3,Menu::practice_assist_options[side*3+1]}};
            m.fighters[side]={source,other};
            if(assist)std::swap(m.fighters[side][0],m.fighters[side][1]);
            m.fighters[1-side]={character("filia")};
            m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};
            for(int when:{42,95,175}) {
                if((!item || assist) && when!=42)continue;
                const int tag=item?when:50;
                const auto label="Projectile "+std::to_string(kind)+"/"+std::to_string(mode)+
                    "/"+std::to_string(side)+"/"+std::to_string(right)+"/"+std::to_string(tag);
                m.practice_starts[side]=right?(item && !assist?1450.f:1350.f):(item && !assist?2300.f:2400.f);
                m.practice_starts[1-side]=3750.f-m.practice_starts[side];
                m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
                m.reset_practice();m.practice_presentation={};
                auto& point=m.practice_players[side];auto& team=m.practice_teams[side];
                point.scripted()->facing_right=right;
                for(int t=0;t<20;++t)m.practice_tick();
                if(assist)point.set_meter(152.75f);
                const unsigned forward=right?2u:1u,dir=george?forward:3-forward;
                const unsigned button=item?16u<<strength:tear?(kind==8?256u:128u):128u<<strength;
                const auto tick=[&](int t) {
                    unsigned keys=assist?(t==0?16u|256u:0u):t==-2?4u:t==-1?4u|dir:t==0?dir|button:
                        ((item && t<185) || (kind==7 && t<23))?button:0u;
                    if(!assist && (t==tag || (returning && t==200))) {
                        // MP is still held for the middle item. Trigger the
                        // regular team transition directly for that variant.
                        if(item && strength==1)m.begin_practice_tag(side,1,Menu::PracticeTag::Kind::regular);
                        else keys|=32u|256u;
                    }
                    m.practice_keys_held[side]=keys;m.practice_tick();
                };
                const auto find=[&]()->const skullgirls::FoitEffectPlayback* {
                    for(const auto& e:m.practice_effects)if(e.side==side && e.palette_slot==slot &&
                        e.root==&root && e.table==child)return &e;
                    // The shadow can retire before the dropped item's
                    // landing pose releases the owner's bit23 (child33).
                    if(item)for(const auto& e:m.practice_effects)if(e.side==side && e.palette_slot==slot &&
                        e.root==&root && e.table==&root.children[33])return &e;
                    return nullptr;
                };
                int handoff=-1;bool entered=false;
                std::unique_ptr<Menu::NetplayState> before_handoff;
                for(int t=-2;t<=tag+45;++t) {
                    if(t==(assist?0:tag))before_handoff=snapshot();
                    tick(t);
                    entered=entered || (team.assist && team.assist->actor.slot==slot);
                    // Saved reserve state exists before entry. Observe the real
                    // role change; 005A6A90 performs regular handoff in-stage.
                    if(assist ? team.effect_owners[slot] && entered&&!team.assist : team.active_slot!=slot) {
                        handoff=t;break;
                    }
                }
                check(handoff>=0 && (assist || handoff==tag),label+" failed handoff");
                if(item && !find()) {
                    // Child32 compares its owner's live role (1B) with the
                    // role saved at birth. Original 004985C0 selects
                    // EndState_NoDrop on a tag. An assist's item may instead
                    // finish normally before its owner leaves the screen.
                    const auto& retained=team.regular_departures[slot];
                    const bool held=team.effect_owners[slot]?team.effect_owners[slot]->bits[flag].value_or(false):
                        retained?retained->playback.state.bits[flag].value_or(false):
                        (team.reserve_commands[slot]&(std::uint64_t(1)<<flag))!=0;
                    check(!held,label+" completed shadow flag");
                    const auto hash=Menu::online_state_checksum(*snapshot());
                    m.load_netplay_state(*before_handoff);
                    for(int t=assist?0:tag;t<=handoff;++t)tick(t);
                    check(Menu::online_state_checksum(*snapshot())==hash,label+" held shadow cancellation replay");
                    std::cout<<"OWNER_CANCEL "<<side<<' '<<right<<' '<<kind<<' '<<mode<<' '<<tag<<'\n';
                    continue;
                }
                check(find()!=nullptr,label+" missing live child after handoff");
                const auto& owner=*team.effect_owners[slot];
                const int original=owner.bits[flag].value_or(false);
                check(original==int(!tear),label+" lost original flag");
                // Deliberately exercise the same slot on the other fighter.
                // Filia's unbound bit reproduces the stuck shadow.
                const int unrelated=filia?-1:int(!item && (!tear || mode==4));
                if(!filia)point.scripted()->state.bits[flag]=bool(unrelated);
                const int child_bit=find()->state.bits[flag].value_or(false);
                const unsigned move=find()->move;
                const auto saved=snapshot();
                const auto follow=[&](bool emit) {
                    int released=-1,finished=-1,exploded=-1,back=-1;
                    for(int t=handoff+1;t<=700;++t) {
                        tick(t);
                        if(returning && team.active_slot==slot && back<0) {
                            back=t;
                            check(!team.effect_owners[slot] && point.peacock->state.bits[flag].value_or(false),
                                  label+" returning fighter lost a live George");
                        }
                        if(!filia && back<0)check(point.scripted()->state.bits[flag]==bool(unrelated),
                                                    label+" wrote to another fighter");
                        const auto* e=find();
                        const auto* state=back>=0?&point.scripted()->state:
                            team.effect_owners[slot]?&*team.effect_owners[slot]:
                            team.regular_departures[slot]?&team.regular_departures[slot]->playback.state:nullptr;
                        if(!tear && state && !state->bits[flag].value_or(false) && released<0)released=t;
                        if(!e) {
                            finished=t;
                            if(george && state && state->bits[flag]==false)released=t;
                            break;
                        }
                        check(state!=nullptr,label+" missing owner");
                        if(!tear && !state->bits[flag].value_or(false) && released<0)released=t;
                        if(tear && (e->move==8 || e->move==13) && exploded<0)exploded=t;
                    }
                    if(finished<=handoff+1) {
                        std::cerr<<"OWNER_END "<<label<<" handoff="<<handoff<<" finished="<<finished;
                        if(const auto* e=find())std::cerr<<" move="<<e->move<<" x="<<e->x<<" y="<<e->y<<" age="<<e->record<<" ticks="<<e->ticks<<" stop="<<e->hit_stop<<" slot34="<<e->value(0x34)<<" alive="<<e->alive;
                        std::cerr<<'\n';
                    }
                    check(finished>handoff+1,label+" child expired on tag or stayed forever");
                    if(returning)check(back==200,label+" missing return");
                    // The incoming TagIn can start a later combo before
                    // George's puff expires. Ownership follows his destroy
                    // record; projectile-counters checks the contact damage.
                    if(george)check(released==finished,label+" George release");
                    if(assist && george)check(point.exact_meter()==159.75f,label+" shared team meter");
                    if(tear)check(exploded==(kind==6?170:kind==7?156:180),label+" wrong tear detonation");
                    // Child33 releases bit23 before its final cosmetic pose
                    // finishes (Boot_Land alone has 25 ticks after release).
                    if(item)check(released>=0 && finished>=released,
                                  label+" dropped item cleanup");
                    // Item landing poses and George's last puff can outlive the projectile.
                    for(int t=finished+1;t<finished+160 && team.effect_owners[slot];++t)tick(t);
                    check(!team.effect_owners[slot],label+" stranded owner");
                    if(emit)std::cout<<"OWNER "<<side<<' '<<right<<' '<<kind<<' '<<mode<<' '<<tag<<' '
                        <<handoff<<' '<<move<<' '<<child_bit<<' '<<original<<' '<<unrelated<<' '
                        <<released<<' '<<finished<<' '<<exploded<<' '<<back<<'\n';
                    return Menu::online_state_checksum(*snapshot());
                };
                const auto hash=follow(true);m.load_netplay_state(*saved);
                check(follow(false)==hash,label+" replay");
            }
        }
    }
}

// Compare the failed two-bar counter with an ordinary contact that
// starts two bars lower. Use the unopposed hit tick to time the input.
void team_counters(Menu& m) {
    const auto character=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    std::cout<<std::setprecision(9);
    m.load_cerebella();m.load_valentine();m.load_parasoul();
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    for(unsigned side:{0u,1u})for(bool right:{true,false})for(unsigned kind:{0u,1u,2u,5u})
    for(bool assist:{false,true})for(bool valentine:{false,true}) {
        // QCF kick selects one of the three Georges. QCB HP holds the item.
        const bool item=kind==5;
        const auto& root=m.peacock_assets;
        const auto* child=&root.children[item?33:28+kind];
        const unsigned slot=assist?1:0;
        m.local_versus=!assist;
        m.training_options={{L"Assist",{},kind+3,Menu::practice_assist_options[side*3+1]}};
        m.fighters[side]={character("peacock"),character("parasoul")};
        if(assist)std::swap(m.fighters[side][0],m.fighters[side][1]);
        m.fighters[1-side]={character(valentine?"valentine":"cerebella")};
        m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};
        int base=-1;
        float base_source=0,base_target=0;
        const unsigned damage=item?(assist?850:1200):kind==1?650:550;
        for(int lag:{-1,3,9,25}) {
            if(item && lag==9)continue;
            const auto label=std::to_string(side)+"/"+std::to_string(right)+"/"+std::to_string(kind)+"/"+
                std::to_string(assist)+"/"+std::to_string(valentine)+"/"+std::to_string(lag);
            m.practice_starts[side]=right?1350.f:2400.f;
            m.practice_starts[1-side]=3750.f-m.practice_starts[side];
            m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
            m.reset_practice();m.practice_presentation={};
            auto& point=m.practice_players[side];auto& team=m.practice_teams[side];
            auto& defender=m.practice_players[1-side];
            auto& actor=*defender.scripted();
            point.scripted()->facing_right=right;actor.facing_right=!right;
            for(int t=0;t<20;++t)m.practice_tick();
            defender.set_meter(valentine?(lag<0?300.f:500.f):0.f);point.set_meter(0);
            const unsigned forward=right?2u:1u,dir=item?3-forward:forward;
            const unsigned button=item?64u:128u<<kind;
            // Wait for the held item to be emitted. Its waiting shadow
            // cancels on an owner-role change in the original records.
            const int tag=item?190:50;
            int handoff=-1,hit=-1,entered=-1,caught=-1,dummy=-1,diamond=-1,returned=-1;
            int returned_to=-1;
            bool returned_counter=false;
            const auto partner_life=assist?team.health[1].life:m.hud_stats[side].life;
            const int when=lag<0?999:base-lag;
            const unsigned motion=valentine?forward:3-forward;
            std::uint64_t id=0;
            unsigned incoming=0;
            float target_before_hit=defender.exact_meter();
            float target_multiplier=1.f;
            for(int t=-2;t<700;++t) {
                unsigned keys=assist?(t==0?16u|256u:0u):t==-2?4u:t==-1?4u|dir:t==0?dir|button:item&&t<185?button:0u;
                if(!assist && t==tag)keys|=32u|256u;
                m.practice_keys_held[side]=keys;
                m.practice_keys_held[1-side]=t==when-2?motion:t==when-1?4u:t==when?4u|motion|(valentine?384u:16u):0u;
                const float life_before=m.hud_stats[1-side].exact_life();
                const bool waiting_for_hit=hit<0;
                if(lag<0?waiting_for_hit:t==when)target_before_hit=defender.exact_meter();
                m.practice_tick();
                if((assist?team.effect_owners[slot]&&!team.assist&&t>0:team.active_slot!=slot) && handoff<0)handoff=t;
                if(actor.move==(valentine?227:182)&&entered<0)entered=t;
                if(actor.move==(valentine?231:183)&&caught<0)caught=t;
                for(const auto& e:m.practice_effects){
                    if(e.side==side && e.palette_slot==slot && e.root==&root && e.table==child){
                        if(hit<0 && e.value(1)) {
                            hit=t;
                            // The original incoming Hit record multiplies
                            // damage by 1.5 for its counter-hit flag (46).
                            target_multiplier=m.native_fighter_state(defender).variables[0x46].value_or(0)>0?1.5f:1.f;
                        }
                    }
                    if(e.side==1-side&&e.root==&m.cerebella_assets&&e.table==&m.cerebella_assets.children[2]){
                        if(diamond<0) {diamond=t;id=e.entity_id;}
                        check(e.entity_id==id && e.facing_right!=right && e.palette_slot==0,label+" diamond identity");
                    }
                    if(e.side==1-side&&e.root==&m.valentine_assets&&e.table==&m.valentine_assets.children[43]&&dummy<0)dummy=t;
                }
                if(waiting_for_hit && hit>=0)incoming=unsigned(std::max(0.f,life_before-m.hud_stats[1-side].exact_life()));
                if(m.hud_stats[1-side].hits && returned<0){returned=t;returned_to=int(team.active_slot);
                    returned_counter=m.native_fighter_state(point).variables[0x46].value_or(0)>0;}
                if(hit>=0 && t>=hit+90 && handoff>=0)break;
            }
            const auto outgoing=m.hud_stats[1-side].damage;
            std::cout<<"D "<<side<<' '<<right<<' '<<kind<<' '<<assist<<' '<<valentine<<' '<<lag<<' '
                <<handoff<<' '<<entered<<' '<<hit<<' '<<caught<<' '<<diamond<<' '<<returned<<' '<<returned_to<<' '
                <<incoming<<' '<<outgoing<<' '<<defender.exact_meter()<<' '<<point.exact_meter()<<'\n';
            check(hit>=0 && handoff>=0 && dummy<0,label+" contact, handoff or counter dummy");
            check(lag<0 || entered>=0,label+" defense input");
            if(lag<0) {
                check(incoming==damage && !outgoing,label+" baseline");
                base=hit;base_source=point.exact_meter();base_target=defender.exact_meter()-target_before_hit;
            } else if(valentine) {
                check(caught<0 && incoming==unsigned(damage*target_multiplier) && !outgoing,label+" Countervenom projectile");
                // A full-meter defender discards the earlier TagIn award
                // before paying for Countervenom. Compare the projectile's
                // earned meter from its own contact boundary.
                check(defender.exact_meter()-target_before_hit+200.f==base_target && point.exact_meter()==base_source,label+" duplicate awards");
            } else if(caught>=0) {
                check(!incoming && outgoing==(returned_counter?450u:300u) && hit==caught && diamond==caught+1 && returned>diamond,
                      label+" reflected damage or timing");
                check(returned_to==(assist?0:1) && team.health[assist?1:0].life==partner_life,
                      label+" wrong target after handoff");
            } else {
                check(diamond<0 && !outgoing && incoming>0,label+" deflector miss");
            }
        }
    }
}

void commands(Menu& menu, bool facing) {
    constexpr unsigned normals[][6] = {{120,123,125,122,124,126}, {127,130,132,129,131,133}, {134,136,141,135,140,142}};
    for (unsigned stance=0; stance<3; ++stance) for (unsigned button=0; button<6; ++button) {
        Menu::PracticeFighter fighter;
        auto& actor=fighter.peacock.emplace(); actor.facing_right=facing;
        fighter.practice_x=800;
        if (stance==2) { actor.start(98); actor.state.variables[0x3b]=2.0f; fighter.jump_height=450; }
        const auto tick=[&](unsigned buttons) {
            fighter.practice_down=stance==1;
            fighter.pressed_punches=buttons&7u; fighter.pressed_kicks=buttons>>3;
            fighter.held_attack_buttons=buttons;
            menu.tick_peacock(fighter,facing?1500.0f:100.0f,0,1700,facing);
        };
        tick(1u<<button);
        check(actor.move==normals[stance][button], "Normal entry stance="+std::to_string(stance)+" button="+std::to_string(button)+" got="+std::to_string(actor.move));
        bool hit=actor.hit!=nullptr;
        for (unsigned i=0;i<240 && actor.attacking();++i) { tick(0); hit|=actor.hit!=nullptr; }
        check(!actor.attacking(), "Normal completes recovery");
        // Check body hit data for ground normals; spawned child combat is a later milestone.
        if (stance!=2 && button!=2) check(hit,"Normal exposes original hit descriptor stance="+std::to_string(stance)+" button="+std::to_string(button));
    }
}
void training(Menu& menu) {
    auto id=[](std::string_view name) { return int(std::find(roster.begin(),roster.end(),name)-roster.begin()); };
    menu.load_movement_frames(); menu.load_cerebella();
    menu.practice_width=1700; menu.practice_height=900; menu.practice_floor=145; menu.practice_starts={760,878};
    for (auto name:{"peacock","filia","cerebella"}) { const int n=id(name); menu.palettes[n].push_back({0,skullgirls::CharacterAssets(menu.game_data,name).read_default_palette()}); }
    for (auto partner:{"peacock","filia","cerebella"}) {
        menu.fighters[0]={id("peacock")}; menu.fighters[1]={id(partner)};
        for(auto& colors:menu.locked_colors) colors={0};
        menu.prepare_practice_bitmaps(); menu.reset_practice();
        menu.start_practice_intro();
        check(menu.practice_presentation.phase == Menu::PracticePresentation::Phase::intro, "Peacock starts intro");
        for (unsigned i=0; i<600 && menu.practice_presentation.phase != Menu::PracticePresentation::Phase::none; ++i) menu.practice_tick();
        check(menu.practice_presentation.phase == Menu::PracticePresentation::Phase::none && menu.practice_players[0].peacock->move == 20, "Intro returns to idle");
        check(menu.practice_slot_playable(0,0),"Peacock is playable");
        Gdiplus::Bitmap canvas(640,480,PixelFormat32bppARGB); Gdiplus::Graphics dc(&canvas);
        dc.Clear(Gdiplus::Color::Transparent);
        menu.draw_practice_frame(dc,0,2,320,410,false,false);
        bool painted=false;
        for(int y=20;y<440;y+=12) for(int x=120;x<520;x+=12) { Gdiplus::Color pixel; canvas.GetPixel(x,y,&pixel); painted|=pixel.GetAlpha()!=0; }
        check(painted,"Peacock renders using her own palette and sprites");
        for(unsigned side:{0u,1u}) {
            menu.reset_practice(); const WPARAM jab=side?'V':'A';
            menu.practice_key(jab,true); menu.practice_tick(); menu.practice_key(jab,false);
            for(unsigned i=0;i<50 && !menu.hud_stats[side].damage;++i) menu.practice_tick();
            check(menu.hud_stats[side].damage>0,"Jab hits mixed-character hurtboxes side="+std::to_string(side)+" partner="+partner);
        }
        menu.reset_practice();
        menu.training_options.push_back({L"Block", {}, 2, "OPT_STR_BLOCKING"});
        menu.practice_key('A',true); menu.practice_tick(); menu.practice_key('A',false);
        for (unsigned i=0;i<50 && !menu.hud_stats[0].blocked_hits;++i) menu.practice_tick();
        check(menu.hud_stats[0].blocked_hits && !menu.hud_stats[0].damage, "Peacock jab can be guarded");
        menu.training_options.pop_back();
        menu.reset_practice(); menu.practice_key('A',true); menu.practice_tick(); menu.practice_key('A',false);
        const unsigned saved=menu.practice_players[0].peacock->move;
        menu.save_or_restore_practice(false); menu.practice_tick(); menu.reset_practice(); menu.save_or_restore_practice(true);
        check(menu.practice_players[0].peacock && menu.practice_players[0].peacock->move==saved,"Practice state restores Peacock playback");
    }
}
void specials(Menu& menu, bool facing) {
    const auto tick = [&](Menu::PracticeFighter& f, unsigned dir, unsigned buttons=0) {
        constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};
        if (!facing) dir=mirror[dir];
        f.practice_left=dir>=3 && dir<=5; f.practice_right=dir==0 || dir==1 || dir==7;
        f.practice_down=dir>=1 && dir<=3; f.practice_up=dir>=5 && dir<=7;
        f.pressed_punches=buttons&7; f.pressed_kicks=buttons>>3; f.held_attack_buttons=buttons;
        // This standalone actor has no stage relationship publication.
        // Teleport_ForReal reads opponent A0 through original 0048BEC0.
        skullgirls::FoitScriptState opponent;
        opponent.variables[0xa0]=facing?1500.f:100.f;
        f.peacock->state.bind_opponent(opponent);
        menu.tick_peacock(f,facing?1500:100,0,1700,facing);
    };
    struct Command { std::initializer_list<unsigned> motion; unsigned buttons, move, cost; };
    for (const auto& c : {
        Command{{2,1,0},1,165,0}, {{2,1,0},2,166,0}, {{2,1,0},4,167,0},
        {{2,3,4},1,170,0}, {{2,3,4},2,171,0}, {{2,3,4},4,172,0},
        {{2,3,4},8,182,0}, {{2,3,4},16,184,0}, {{2,3,4},32,185,0},
        {{2,1,0},8,189,0}, {{2,1,0},16,193,0}, {{2,1,0},32,197,0},
        {{2,1,0},3,201,1}, {{2,1,0},24,207,1},
        {{2,1,0},18,219,1}, {{2,1,0},36,219,1}, {{8},9,147,0}}) {
        Menu::PracticeFighter f; f.practice_x=800; f.peacock.emplace().facing_right=facing;
        for(auto i=c.motion.begin();i!=c.motion.end();++i) tick(f,*i,i+1==c.motion.end()?c.buttons:0);
        check(f.peacock->move==c.move || (c.move==170 && f.peacock->move==178) ||
            (c.move==171 && f.peacock->move==178) || (c.move==172 && f.peacock->move==178) ||
            (c.move>=182 && c.move<=185 && f.peacock->move==186) ||
            (c.move==189 && f.peacock->move==190) || (c.move==193 && f.peacock->move==194) ||
            (c.move==197 && f.peacock->move==198),
            "Special command "+menu.peacock_assets.names[c.move]+" got="+menu.peacock_assets.names[f.peacock->move]);
        if(c.cost)for(unsigned i=0;i<60&&f.tension==5;++i)tick(f,8);
        check(f.tension==5-c.cost,"Command meter cost");
        for(unsigned i=0;i<1000 && f.peacock->attacking();++i) tick(f,8);
        check(!f.peacock->attacking(),"Special recovers "+menu.peacock_assets.names[c.move]+" stuck="+std::to_string(f.peacock->move));
        if(c.cost) {
            Menu::PracticeFighter empty; empty.practice_x=800; empty.tension=0; empty.peacock.emplace().facing_right=facing;
            for(auto i=c.motion.begin();i!=c.motion.end();++i) tick(empty,*i,i+1==c.motion.end()?c.buttons:0);
            check(empty.tension==0 && empty.peacock->move!=c.move,"Super/Snapback requires meter");
        }
    }
    for (unsigned meter : {2u,3u,5u}) {
        Menu::PracticeFighter f; f.practice_x=800; f.tension=meter;
        auto& actor=f.peacock.emplace(); actor.facing_right=facing;
        constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};
        actor.sample(facing?2:mirror[2],0,0,true,meter);
        actor.sample(facing?3:mirror[3],0,0,true,meter);
        actor.sample(facing?4:mirror[4],3,3,true,meter);
        actor.start(149);
        tick(f,8);
        check((actor.move==208)==(meter>=3),"Goodfellas throw cancel requires three bars");
        if(meter>=3)for(unsigned i=0;i<60&&f.tension==meter;++i)tick(f,8);
        check(f.tension==(meter>=3?meter-3:meter),"Goodfellas spends meter once");
        for(unsigned i=0;i<1000 && actor.attacking();++i)tick(f,8);
        check(!actor.attacking(),"Goodfellas/throw recovery completes");
    }
    for (unsigned move : {182u,184u,185u}) {
        Menu::PracticeFighter f; f.practice_x=800; auto& actor=f.peacock.emplace(); actor.facing_right=facing;
        actor.start(move);
        for(unsigned i=0;i<150;++i)tick(f,8);
        const float delta=(f.practice_x-800)*(facing?1:-1);
        check(move==182 ? delta < -300 : delta > 300,"Teleport uses strength-specific travel "+std::to_string(move)+" delta="+std::to_string(delta));
    }
}
void crouch_drag(Menu& menu) {
    for (bool facing : {false, true}) {
        Menu::PracticeFighter fighter;
        fighter.practice_x=1500;
        fighter.peacock.emplace().facing_right=facing;
        const float enemy=facing?2800.f:200.f;
        for(unsigned tick=0;tick<51;++tick) {
            fighter.practice_left=tick>=4&&facing;
            fighter.practice_right=tick>=4&&!facing;
            menu.tick_peacock(fighter,enemy,0,3750,facing);
        }
        auto restored=fighter;
        const auto crouch=[&](auto& point) {
            point.practice_left=point.practice_right=false;
            point.practice_down=true;
            menu.tick_peacock(point,enemy,0,3750,facing);
        };
        crouch(fighter);crouch(restored);
        // Native slot 9E is local to facing: it is -1 in both directions
        // on tick 51. The comparison trace projects it to world +/-1.
        const auto local_vx=fighter.peacock->value(0x9e);
        check(fighter.peacock->move==22 && fighter.peacock->facing_right==facing &&
              local_vx==-1.f && restored.peacock->value(0x9e)==-1.f,
              "Peacock crouch entry retains the original remaining walking velocity: facing="+
              std::to_string(facing)+" move="+std::to_string(fighter.peacock->move)+
              " local_vx="+std::to_string(local_vx)+
              " world_vx="+std::to_string(local_vx*(fighter.peacock->facing_right?1.f:-1.f)));
        crouch(fighter);crouch(restored);
        check(fighter.peacock->value(0x9e)==0&&restored.peacock->value(0x9e)==0&&
              fighter.practice_x==restored.practice_x&&fighter.peacock->pose==restored.peacock->pose,
              "Peacock crouch drag stops on the original next tick after restoration");
    }
}

void movement_and_defense(Menu& menu) {
    crouch_drag(menu);
    for (const bool facing : {false, true}) {
        Menu::PracticeFighter fighter;
        fighter.practice_x = 800;
        auto& actor = fighter.peacock.emplace(); actor.facing_right = facing;
        fighter.practice_right = facing; fighter.practice_left = !facing;
        for (unsigned i=0; i<20; ++i) menu.tick_peacock(fighter, facing ? 1500 : 100, 0, 1700, facing);
        check(facing ? fighter.practice_x > 800 : fighter.practice_x < 800, "Walk moves in facing direction");
        fighter.practice_left = fighter.practice_right = false;
        fighter.practice_up = true;
        bool rose = false;
        for (unsigned i=0; i<120; ++i) {
            menu.tick_peacock(fighter, facing ? 1500 : 100, 0, 1700, facing);
            if (i>8) fighter.practice_up = false;
            rose |= fighter.jump_height > 100;
        }
        check(rose && fighter.jump_height == 0, "Jump rises and lands in both facings");
    }
    for (unsigned stance=0; stance<3; ++stance) {
        menu.reset_practice();
        auto& fighter=menu.practice_players[0];
        fighter.blockstun=30; fighter.crouching=stance==1; fighter.jump_height=stance==2?450.0f:0.0f;
        fighter.pressed_punches=fighter.held_attack_buttons=3;
        menu.advance_training_pushblock(0,1700);
        check(fighter.peacock->move==(stance==2?417u:stance==1?411u:402u), "Pushblock selects Peacock stance");
        for (unsigned i=0;i<100;++i) menu.tick_peacock(fighter,1500,0,1700,true);
        check(!fighter.blockstun && fighter.guard_phase==Menu::PracticeFighter::GuardPhase::none,"Pushblock recovers");
    }
    for (bool air : {false,true}) {
        menu.reset_practice(); auto& fighter=menu.practice_players[0];
        fighter.hurt_group=skullgirls::air_mid; fighter.burst_available=true;
        fighter.jump_height=air?450.0f:0.0f; fighter.pressed_punches=1;
        menu.advance_training_bursts();
        check(fighter.peacock->move==429,"Burst uses Peacock move");
        for(unsigned i=0;i<300;++i) menu.tick_peacock(fighter,1500,0,1700,true);
        check(!fighter.burst_ticks && !fighter.burst_fall_tick && fighter.jump_height==0 && fighter.peacock->move==20,"Burst lands and returns to idle air="+std::to_string(air)+" move="+std::to_string(fighter.peacock->move)+" height="+std::to_string(fighter.jump_height)+" burst="+std::to_string(fighter.burst_ticks)+" fall="+std::to_string(fighter.burst_fall_tick));
    }
}
void combat(Menu& menu) {
    const auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    menu.fighters[0]={id("peacock")}; menu.fighters[1]={id("filia")};
    menu.locked_colors[0]=menu.locked_colors[1]={0};
    for(bool facing : {false,true}) for(unsigned move : {125u,165u,166u,167u,170u,171u,172u,189u,193u,197u,201u,207u,147u,157u}) {
        menu.reset_practice();
        auto& f=menu.practice_players[0]; auto& target=menu.practice_players[1];
        f.practice_x=facing?760.0f:940.0f; target.practice_x=facing?878.0f:822.0f;
        f.peacock->facing_right=facing;
        f.peacock->start(move); ++f.attack_instance;
        const bool throwing=move==147 || move==157;
        if (move==170) target.practice_x=f.practice_x+(facing?290:-290);
        // Heavy Shadow tracks beyond its authored minimum distance of 775.
        if (move==172) { f.practice_x=facing?400.0f:1300.0f;target.practice_x=facing?1300.0f:400.0f; }
        // George's plane enters relative to the camera. Recenter after
        // teleporting the two points into the mirrored test formation.
        menu.update_practice_camera(true);
        if (move==157) { f.jump_height=target.jump_height=450; f.peacock->state.variables[0x3b]=2.0f; }
        bool captured=false;
        unsigned maximum=0;
        for(unsigned i=0;i<1000;++i) {
            menu.practice_tick();
            maximum=std::max(maximum,menu.hud_stats[0].damage);
            captured|=target.throw_phase==Menu::PracticeFighter::ThrowPhase::grabbed;
        }
        check(maximum>0,"Combat damage "+menu.peacock_assets.names[move]+" captured="+std::to_string(captured));
        if(throwing)check(captured && target.throw_phase!=Menu::PracticeFighter::ThrowPhase::grabbed,"Throw releases victim");
        check(!f.peacock->attacking(),"Combat move recovers "+menu.peacock_assets.names[move]);
    }
    for (unsigned hold : {0u,100u,260u}) {
        menu.reset_practice();
        auto& f=menu.practice_players[0];
        menu.practice_players[1].practice_x=f.practice_x+290;
        f.peacock->start(170); ++f.attack_instance;
        if(hold)menu.practice_key('A',true);
        unsigned damage=0;
        for(unsigned i=0;i<700;++i) {
            if(i==hold)menu.practice_key('A',false);
            menu.practice_tick(); damage=std::max(damage,menu.hud_stats[0].damage);
        }
        check(damage>= (hold>=260?1500u:hold>=100?1000u:850u),"Item charge increases damage hold="+std::to_string(hold)+" damage="+std::to_string(damage));
    }
    menu.reset_practice();
    auto& f=menu.practice_players[0]; f.peacock->start(193); ++f.attack_instance;
    for(unsigned i=0;i<25;++i)menu.practice_tick();
    check(!menu.practice_effects.empty(),"Projectile is independently active");
    menu.save_or_restore_practice(false);
    const auto effects=menu.practice_effects;
    menu.practice_effects.clear();menu.save_or_restore_practice(true);
    check(menu.practice_effects.size()==effects.size() && menu.practice_effects.front().x==effects.front().x &&
        menu.practice_effects.front().hit==effects.front().hit,"Save restores projectile position and combat descriptor");
    for(auto& e:menu.practice_effects) {
        if(e.root!=&menu.peacock_assets || !e.hit)continue;
        const auto x=e.x; const auto record=e.record; const auto ticks=e.ticks;
        e.advance(menu.effect_parent_state(f),true,true);
        check(e.x==x && e.record==record && e.ticks==ticks,"Super freeze pauses combat children");
    }
    menu.reset_practice();
    menu.training_options.push_back({L"Block",{},2,"OPT_STR_BLOCKING"});
    menu.practice_players[0].peacock->start(193);
    for(unsigned i=0;i<250;++i)menu.practice_tick();
    check(menu.hud_stats[0].blocked_hits && !menu.hud_stats[0].damage,"Combat projectile can be guarded");
    menu.training_options.pop_back();
    for(bool air : {false,true}) {
        menu.reset_practice();
        menu.training_options.push_back({L"Throw tech",{},1,"OPT_STR_THROWTECH"});
        auto& f=menu.practice_players[0]; f.peacock->start(air?157:147);
        if(air) {f.jump_height=menu.practice_players[1].jump_height=450;f.peacock->state.variables[0x3b]=2.0f;}
        bool teched=false;
        for(unsigned i=0;i<300;++i) {menu.practice_tick();teched|=f.throw_phase==Menu::PracticeFighter::ThrowPhase::tech;}
        check(teched && !menu.hud_stats[0].damage,"Offensive throw can be teched");
        menu.training_options.pop_back();
    }
}
void teams(Menu& menu) {
    const auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    menu.fighters[0]={id("filia"),id("peacock"),id("cerebella")};
    menu.fighters[1]={id("peacock")};
    menu.locked_colors[0]={0,0,0}; menu.locked_colors[1]={0};
    menu.reset_practice();
    for(unsigned ref:{1012u,1013u,1014u,119u,134u,135u,150u,153u,176u,180u,113u}) {
        auto pose=menu.peacock_team_pose(ref);
        check(pose>1 && menu.peacock_frames.at(pose).width,"Peacock team travel visible");
    }
    menu.begin_practice_tag(0,1,Menu::PracticeTag::Kind::regular);
    for(unsigned i=0;i<300 && menu.practice_teams[0].tag;++i) menu.practice_tick();
    check(menu.practice_teams[0].active_slot==1 && menu.practice_players[0].peacock,"Tag activates Peacock playback");
    menu.begin_practice_tag(0,2,Menu::PracticeTag::Kind::regular);
    for(unsigned i=0;i<300 && menu.practice_teams[0].tag;++i) menu.practice_tick();
    check(menu.practice_teams[0].active_slot==2 && menu.practice_players[0].cerebella,"Peacock tags out into Cerebella");
    menu.reset_practice();
    menu.practice_key('A',true); menu.practice_key('X',true); menu.practice_tick();
    menu.practice_key('A',false); menu.practice_key('X',false);
    auto& team=menu.practice_teams[0];
    check(team.assist && team.assist->fighter.peacock,"Peacock assist has own playback");
    bool acted=false;
    for(unsigned i=0;i<400 && team.assist;++i) { menu.practice_tick(); acted |= team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting; }
    check(acted && !team.assist,"Peacock assist acts and exits");
}
void throw_victim(Menu& menu) {
    auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    menu.fighters[0]={id("filia")}; menu.fighters[1]={id("peacock")};
    menu.locked_colors[0]=menu.locked_colors[1]={0};
    for (bool tech : {false,true}) {
        menu.reset_practice();
        menu.training_options.push_back({L"Throw tech", {}, tech?1u:0u, "OPT_STR_THROWTECH"});
        menu.practice_key('A',true); menu.practice_key('Z',true); menu.practice_tick();
        menu.practice_key('A',false); menu.practice_key('Z',false);
        bool captured=false, teched=false;
        for(unsigned i=0;i<300;++i) {
            menu.practice_tick();
            const auto& defender=menu.practice_players[1];
            captured |= defender.throw_phase==Menu::PracticeFighter::ThrowPhase::grabbed;
            teched |= defender.throw_phase==Menu::PracticeFighter::ThrowPhase::tech;
            check(defender.sprite() < menu.peacock_frames.size(), "Throw victim uses Peacock sprite references");
        }
        check(tech ? teched && !menu.hud_stats[0].damage : captured, "Peacock throw victim/tech outcome tech="+std::to_string(tech)+" captured="+std::to_string(captured)+" teched="+std::to_string(teched)+" damage="+std::to_string(menu.hud_stats[0].damage));
        check(menu.practice_players[1].throw_phase==Menu::PracticeFighter::ThrowPhase::none, "Peacock throw victim recovers");
        menu.training_options.pop_back();
    }
}
void projectile_timelines(Menu& menu) {
    const auto& children=menu.peacock_assets.children;
    menu.practice_width=3750;menu.practice_floor=64;menu.practice_height=2000;
    for(bool right:{false,true}) {
        const float sign=right?1.f:-1.f;
        const float x=1875-sign*255;
        menu.practice_starts={x,x+sign*510};
        const auto begin=[&](unsigned move) {
            menu.practice_keys_held={};menu.practice_keys_previous={};menu.practice_attack_edges={};
            menu.reset_practice();menu.practice_presentation={};
            auto& owner=menu.practice_players[0];
            owner.peacock->facing_right=right;
            // The previous movement category used to cancel the beam if
            // Peacock had been idle before the super.
            for(int t=0;t<4;++t)menu.practice_tick();
            owner.peacock->start(move);++owner.attack_instance;
        };
        const auto prior_random=menu.training_rng_state;
        begin(201);
        menu.training_rng_state=0;
        constexpr std::array<float,4> first_x{-24,8,-62,51};
        constexpr std::array<float,4> first_y{173,252,234,256};
        unsigned emitters=0;
        std::set<std::uint64_t> shots;
        bool beam=false;
        int beam_birth=-1;
        std::vector<unsigned> primary_damage;
        for(int t=0;t<400;++t) {
            menu.practice_tick();
            unsigned segments=0;
            for(const auto& e:menu.practice_effects) {
                if(e.table==&children[48] && !beam) {
                    // 0049a60d leaves all seven children on the spawn
                    // origin until their first marker runs on the next tick.
                    const bool birth=beam_birth<0;
                    check(e.record==(birth?0u:1u) && e.value(0xb0)==segments+1 &&
                          (e.x-x)*sign==173+(birth?0:315*segments),
                          "Argus segment marker, index or owner offset");
                    ++segments;
                }
                if(e.table==&children[50] && e.record==2) {
                    if(emitters<first_x.size())
                        check(e.value(0x9e)==first_x[emitters] && e.value(0x9f)==first_y[emitters],
                              "Argus emitters share the scene random sequence");
                    ++emitters;
                }
                if(e.table==&children[51])shots.insert(e.entity_id);
            }
            if(segments || (beam_birth>=0 && !beam)) {
                check(segments==7,"All seven beam segments spawn together");
                if(beam_birth<0)beam_birth=t;
                else {
                    check(t==beam_birth+1,"Argus segments separate on their first update");
                    beam=true;
                }
            }
            const auto& stats=menu.hud_stats[0];
            if(shots.empty() && stats.hits>primary_damage.size())primary_damage.push_back(stats.last_hit);
        }
        // The five 300 descriptors and 750 finisher count separately.
        // Original damage and combo routines give 1,893 at this range.
        check(beam && primary_damage==std::vector<unsigned>{300,300,300,262,229,502},
              "Argus beam applies the original scale to each hit before the barrage");
        check(emitters==30 && shots.size()==30,"The ninety-tick barrage produces one laser every three ticks");
        menu.training_rng_state=prior_random;
        check(std::none_of(menu.practice_effects.begin(),menu.practice_effects.end(),[&](const auto& e){
            return e.table==&children[48]||e.table==&children[49]||e.table==&children[51];
        }),"Argus beam and barrage expire after recovery");

        // Manual guard against the first beam hit. Release back for the
        // remaining five contacts while the defender is in blockstun.
        const bool versus=menu.local_versus;
        menu.local_versus=true;
        begin(201);
        for(unsigned t=0;t<132 && menu.hud_stats[0].blocked_hits<6;++t) {
            menu.practice_keys_held[1]=menu.hud_stats[0].blocked_hits?0u:right?2u:1u;
            menu.practice_tick();
        }
        check(menu.hud_stats[0].blocked_hits==6 && !menu.hud_stats[0].hits,
              "Releasing back during Argus blockstun must guard the rest of the main beam");
        menu.local_versus=versus;

        begin(171);
        bool dropped=false;
        unsigned wait_ticks=0;
        for(int t=0;t<90 && !dropped;++t) {
            menu.practice_tick();
            for(const auto& e:menu.practice_effects)
                if(e.table==&children[32] && e.move==1)++wait_ticks;
            for(const auto& e:menu.practice_effects)if(e.table==&children[33]) {
                const auto view=menu.practice_viewport();
                check(e.x==menu.practice_players[1].practice_x,"Medium shadow tracks the opponent");
                check(e.y==view.bottom+view.height-menu.practice_floor+50,"Item falls from just above the visible camera");
                dropped=true;
            }
        }
        check(dropped,"The shadow creates a falling item");
        check(wait_ticks>=10,"Tapping item drop still allows the shadow to finish its growth");

        // Restore the falling item before its first active frame and
        // check its trajectory and any secondary entities on replay.
        const auto saved=menu.capture_netplay_state();
        const auto replay=[&] {
            std::vector<std::tuple<std::uint64_t,unsigned,unsigned,float,float,unsigned>> result;
            for(int t=0;t<155;++t) {
                menu.practice_tick();
                for(const auto& e:menu.practice_effects)if(e.root==&menu.peacock_assets)
                    result.emplace_back(e.entity_id,e.move,e.record,e.x,e.y,e.random_state);
            }
            check(menu.hud_stats[0].damage>=850,"The medium item reaches the opponent");
            return result;
        };
        const auto first=replay();
        menu.load_netplay_state(saved);
        check(!first.empty() && replay()==first,"Item trajectory and child state survive rollback");
        begin(167);
        std::set<std::uint64_t> bullets;
        for(unsigned t=0;t<185;++t) {
            menu.practice_keys_held[0]=t%6==0&&t<58?64u:0u;
            menu.practice_tick();
            for(const auto& e:menu.practice_effects)if(e.table==&children[22]&&e.move==0) {
                if(bullets.insert(e.entity_id).second)
                    check(e.facing_right==right && e.value(0x9e)==44,"Bang fires in the facing direction");
            }
        }
        check(bullets.size()==3 && menu.hud_stats[0].damage==1050,"Bang and both follow-up shots hit once each");

        begin(140);
        auto& point=menu.practice_players[0];
        point.jump_height=300;point.peacock->state.variables[0x3b]=2;
        bool grounded=false,armed=false;
        for(unsigned t=0;t<75;++t) {
            menu.practice_tick();
            for(const auto& e:menu.practice_effects)if(e.table==&children[8]) {
                grounded|=e.y==0 && e.pose>1;
                armed|=grounded && e.hit && e.hit->damage==500;
            }
        }
        check(grounded&&armed,"Jumping medium kick places its delayed hit on the floor");

        begin(147);
        menu.practice_players[1].practice_x=x+sign*118;
        menu.update_practice_camera(true);
        bool captured=false,lit=false,exploded=false;
        bool super_loop=false,stepped=false,returned=false,landed=false;
        std::optional<unsigned> slide;
        std::optional<float> held_x;
        bool frozen_prop=false,cleared_flash=false;
        std::optional<unsigned> helper_birth;
        std::array<std::uint64_t,2> helper_ids{};
        std::array<unsigned,2> helper_samples{};
        std::optional<std::pair<unsigned,unsigned>> prop_clock;
        for(unsigned t=0;t<600;++t) {
            const auto& actor=*menu.practice_players[0].peacock;
            const unsigned back=right?1:2;
            const auto age=actor.age%5;
            menu.practice_keys_held[0]=actor.move!=148?0u:age==0?4u:age==1?(4u|back):age==2?(back|48u):0u;
            menu.practice_tick();
            captured|=actor.captured_target;
            const auto& held=menu.practice_players[1];
            if(actor.move==210 && actor.record==5)held_x=held.practice_x;
            if(actor.move==210 && actor.record==7 && held_x) {
                if(!stepped) {
                    check(held.practice_x==*held_x-75 && held.practice_x==menu.practice_players[0].practice_x,
                          "Beatdown carries its victim on the immediate offset");
                    stepped=true;
                } else {
                    check(held.practice_x==*held_x,"Beatdown restores the anchor on the next tick");
                    returned=true;
                }
            }
            if(held.reaction_playback && held.reaction_playback->move==295 && held.hit_stop==10)slide=t;
            if(slide && t==*slide+14) {
                check(held.jump_height==0,"The explosion's fourth active slide tick reaches the floor");
                landed=true;
            }
            for(const auto& e:menu.practice_effects) {
                if(e.table==&children[19] && e.move!=0 && !super_loop) {
                    check(e.move==2,"The first active prop loop reads the caster's super mode");
                    super_loop=true;
                }
                if(actor.visual.freeze && e.table==&children[19]) {
                    const auto clock=std::make_pair(unsigned(e.record),unsigned(e.ticks));
                    if(prop_clock) {
                        check(*prop_clock==clock,"Goodfellas keeps the preexisting prop frozen");
                        frozen_prop=true;
                    } else prop_clock=clock;
                }
                if(e.table!=&children[54] && e.table!=&children[55])continue;
                // 0049A60D skips the birth marker for slot 3A == 0.
                // Both helpers enter FlyIn on the next masked update.
                const unsigned index=e.table==&children[54]?0u:1u;
                if(!helper_birth)helper_birth=t;
                const auto helper_age=t-*helper_birth;
                if(helper_age<=2) {
                    check(actor.visual.freeze && e.spawned_during_caster_flash && helper_samples[index]==helper_age,
                          "Goodfellas updates both helpers together during the flash");
                    ++helper_samples[index];
                    if(!helper_age)helper_ids[index]=e.entity_id;
                    const float y=index?800.f:300.f;
                    const float vy=index?-40.f:-15.f;
                    check(e.entity_id==helper_ids[index] && e.move==0 && e.value(0x9f)==vy && e.y==y+vy*helper_age,
                          "Goodfellas helpers retain their spawn heights until the following tick");
                    if(!helper_age)check(e.record==0 && e.ticks==0 && e.value(0x3a)==0,
                                         "Goodfellas defers both FlyIn clocks at birth");
                    else check(e.record==1 && e.ticks==300-helper_age && e.pose==(index?1727u:1717u),
                               "Goodfellas advances both first records during the flash");
                } else if(!actor.visual.freeze) {
                    check(!e.spawned_during_caster_flash,"Flash inheritance expires after release");
                    cleared_flash=true;
                }
            }
            for(const auto& e:menu.practice_effects)if(e.table==&children[57]) {
                lit|=e.move==2 && actor.state.bits[20].value_or(false);
                exploded|=e.move==3;
            }
        }
        check(frozen_prop && helper_samples[0]==3 && helper_samples[1]==3 && helper_ids[0]!=helper_ids[1] &&
              cleared_flash,"Goodfellas child clocks straddle the flash");
        check(super_loop && stepped && returned && landed,"Goodfellas reaches its prop, stagger and slide checks");
        check(captured && lit && exploded,"Goodfellas signals the delayed bomb from the throw follow-up");
        check(std::none_of(menu.practice_effects.begin(),menu.practice_effects.end(),[&](const auto& e){
            return e.table==&children[57];
        }),"Goodfellas bomb does not linger after the throw");
        for(unsigned move:{193u,197u}) {
            begin(move);
            bool entered=false;
            for(int t=0;t<80&&!entered;++t) {
                const auto view=menu.practice_viewport();
                menu.practice_tick();
                for(const auto& e:menu.practice_effects)if(e.table==&children[move==193?29:30] && e.move==1) {
                    const float edge=right?view.left:view.left+view.width;
                    check(std::abs((e.x-edge)*sign+50-e.value(0x9e))<0.01f,"George enters from 50 units outside the current view");
                    entered=true;
                }
            }
            check(entered,"George begins driving or flying");
        }
    }
}
void conditional_projectiles(Menu& menu) {
    const auto& children=menu.peacock_assets.children;
    for(bool right:{false,true}) {
        const float sign=right?1.f:-1.f,x=1875-sign*245;
        menu.practice_starts={x,x+sign*490};
        const auto begin=[&](unsigned move) {
            menu.practice_keys_held={};menu.practice_keys_previous={};menu.practice_attack_edges={};
            menu.reset_practice();menu.practice_presentation={};
            auto& owner=menu.practice_players[0];owner.peacock->facing_right=right;
            for(unsigned t=0;t<6;++t)menu.practice_tick();
            owner.peacock->start(move);++owner.attack_instance;
        };
        begin(214);
        for(int t=0;t<120;++t)menu.practice_tick();
        auto& point=menu.practice_players[0];
        check(point.peacock->value(0x63)==1,"Taunt primes the special large item");
        const auto prior_random=menu.training_rng_state;
        menu.training_rng_state=0;
        point.peacock->start(171);++point.attack_instance;
        constexpr std::array<float,8> offsets{187,-97,192,-47,151,-144,173,-114};
        std::optional<float> weight_x;
        bool weight=false;
        std::optional<int> emitted;
        std::optional<bool> weight_facing;
        std::set<std::uint64_t> spikes;
        for(int t=0;t<600;++t) {
            menu.practice_keys_held[0]=t<239?32u:0u;
            menu.practice_tick();
            for(const auto& e:menu.practice_effects) {
                if(e.table==&children[33] && e.move==54) {
                    weight=true;
                    weight_x=e.x;
                }
                if(e.table==&children[33] && e.move==55 && !emitted)weight_facing=e.facing_right;
                if(e.table!=&children[39])continue;
                if(!emitted)emitted=t;
                if(e.move!=1 || !spikes.insert(e.entity_id).second)continue;
                const auto index=spikes.size()-1;
                // The zero-delay ball enters Fall immediately. The other
                // seven consume their first delay tick during that update.
                check(t-*emitted==(index?int(index)*7-1:0),"The weight preserves each ball's spawn delay");
                check(e.hit && e.hit->damage==200,"Each falling ball carries its own hit");
                check(weight_facing && *weight_facing!=right && e.facing_right==*weight_facing,
                      "Each ball inherits the weight's live facing after it turns");
                check(weight_x && index<offsets.size() && (e.x-*weight_x)*(e.facing_right?1.f:-1.f)==offsets[index],
                      "The weight uses consecutive native offsets");
            }
        }
        check(weight && spikes.size()==8 && point.peacock->value(0x63)==0,
              "A charged drop consumes the taunt and releases eight staggered balls");
        menu.training_rng_state=prior_random;
        for(bool punch:{false,true}) {
            begin(185);bool bomb=false;
            for(int t=0;t<150;++t) {
                menu.practice_keys_held[0]=punch && t<10?16u:0u;
                menu.practice_tick();
                for(const auto& e:menu.practice_effects)bomb|=e.table==&children[26];
            }
            check(bomb==punch && menu.hud_stats[0].damage==(punch?550u:0u),
                  "Only the punch variant of heavy teleport leaves a damaging explosion");
        }
        begin(171);menu.practice_keys_held[0]=32;
        for(int t=0;t<35;++t)menu.practice_tick();
        check(std::any_of(menu.practice_effects.begin(),menu.practice_effects.end(),[&](const auto& e){
            return e.table==&children[32]&&e.move==1;
        }),"The held item is waiting when its owner is grabbed");
        point.throw_phase=Menu::PracticeFighter::ThrowPhase::grabbed;
        for(int t=0;t<20;++t)menu.advance_practice_effects(false);
        check(std::none_of(menu.practice_effects.begin(),menu.practice_effects.end(),[&](const auto& e){
            return e.table==&children[32]||e.table==&children[33];
        }) && !point.peacock->state.bits[23].value_or(true),"Capture cancels the drop and clears the shadow");
    }
}

void close_argus_landing(Menu& m) {
    m.local_versus=true;
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]=m.locked_colors[1]={0};
    m.fighters[0]={character("peacock")};m.fighters[1]={character("filia")};
    m.practice_starts={1725,2025};
    m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};
    m.practice_stage_tick=0;m.next_effect_id=1;
    m.reset_practice();m.practice_presentation={};m.training_rng_state=0;
    for(auto& fighter:m.practice_players)fighter.set_meter(300);
    const auto& victim=m.practice_players[1];
    for(unsigned tick=0;tick<=294;++tick) {
        m.practice_keys_held[0]=tick==6?4u:tick==7?6u:tick==8?50u:0u;
        m.practice_tick();
        if(tick==170 || tick==171)
            check(m.hud_stats[0].total_hits==(tick==170?7u:8u) && victim.hit_stop==2,
                  "Close Argus resolves the overlapping small lasers on consecutive ticks");
        if(tick==277)
            check(m.hud_stats[0].total_hits==36 && victim.reaction_playback && victim.reaction_playback->move==232 &&
                  victim.practice_x==3029 && victim.jump_height==11.5f && victim.jump_velocity==-19.5f,
                  "Close Argus reaches Filia's airborne hit loop at the viewport edge");
        // The original clips the 14-unit recoil to 2 at the wall, then
        // travels 11.5/19.5 of that step to the floor. Preserve its remainder.
        if(tick==278)
            check(victim.practice_x==3030.179443359375f && victim.jump_height==0,
                  "The wall limits horizontal recoil before the diagonal floor intersection");
        if(tick==294)
            check(victim.practice_x==3041.179443359375f && !victim.reaction_playback,
                  "Filia retains the fractional landing position through Argus recovery");
    }
}

void lenny_clocks(Menu& m) {
    m.local_versus=true;
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]=m.locked_colors[1]={0};
    for(unsigned side:{0u,1u})for(bool right:{false,true}) {
        m.fighters[side]={character("peacock")};
        m.fighters[1-side]={character("filia")};
        m.practice_starts[side]=right?1685.f:2065.f;
        m.practice_starts[1-side]=3750-m.practice_starts[side];
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& owner=m.practice_players[side];
        for(auto& fighter:m.practice_players)fighter.set_meter(300);
        const auto helper=[&] {
            return std::any_of(m.practice_effects.begin(),m.practice_effects.end(),[&](const auto& e){
                return e.side==side && e.table==&m.peacock_assets.children[53];
            });
        };
        const auto forward=right?2u:1u;
        const auto& target=m.practice_players[1-side];
        for(unsigned t=0;t<=678;++t) {
            m.practice_keys_held[side]=t==6?4u:t==7?(4u|forward):t==8?(forward|384u):0u;
            m.practice_tick();
            if(t>=84 && t<=94)check(target.hit_stop==std::min(3u,94u-t),"Lenny's point-only freeze extension");
            if(t==497) {
                check(owner.hit_stop==16 && owner.reaction_playback && owner.reaction_playback->move==252 &&
                      owner.reaction_playback->record==2 && owner.peacock->pose==789 &&
                      owner.exact_meter()==201.5f,"Boom starts Peacock's airborne hit record on contact");
                check(helper(),"Lenny's meter helper is present on contact");
            }
            if(t==498)check(!helper() && owner.hit_stop==15 && owner.exact_meter()==200,
                            "The meter helper exits during the owner's hitstop");
            if(t==514)check(owner.peacock->move==299 && owner.jump_height==60 && owner.exact_meter()==200,
                            "Lenny's meter cap survives the resumed reaction");
            if(t==677 || t==678)check(target.practice_x==(right?2533.f:1216.f),
                                     "Wakeup keeps Filia inside the original camera boundary");
        }
    }
}

// Send each eligible pair, including misses, to the original rectangle
// contact procedure. Keep the data independent of the host overlap test.
void write_projectile(const Menu& menu,const skullgirls::FoitEffectPlayback& shot) {
    const auto& boxes=menu.capture_effect_metadata(shot.root).at(shot.pose-1).box_groups[0];
    const auto& hit=*shot.hit;
    std::cout<<' '<<int(shot.x)<<' '<<int(shot.y)<<' '<<shot.facing_right
        <<' '<<shot.value(0xa4)<<' '<<shot.value(0xa5)<<' '<<shot.value(0x8f)
        <<' '<<shot.value(0x90)<<' '<<shot.value(0x3d)<<' '<<hit.stun<<' '<<hit.damage
        <<' '<<hit.chip<<' '<<hit.stop<<' '<<int(hit.reaction)<<' '<<int(hit.height)
        <<' '<<int(hit.strength)<<' '<<int(hit.flags)<<' '<<int(hit.extra_flags)<<' '<<hit.meter;
    for(auto r:hit.responses)std::cout<<' '<<int(r);
    std::cout<<' '<<boxes.size();
    for(const auto& box:boxes)for(auto edge:box)std::cout<<' '<<edge;
}

void interceptions(Menu& m, bool first_pass = false) {
    using Shot=skullgirls::FoitEffectPlayback;
    const auto character=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    m.load_parasoul();m.load_umbrella();
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]=m.locked_colors[1]={0};
    std::cout<<std::setprecision(9)<<std::noboolalpha;
    unsigned count=0;
    // These are also the original executable comparison inputs. Include
    // misses so the comparison can detect contacts lost by the host.
    const auto sample=[&](unsigned trial,unsigned kind,int tick,const Shot& shot,const Shot& guard,
                          bool stopped,bool covers) {
        const auto& boxes=m.capture_effect_metadata(guard.root).at(guard.pose-1).box_groups[1];
        const auto impact=m.projectile_overlap(shot,boxes,guard.x,guard.y,guard.facing_right,guard.value(0xa4),guard.value(0xa5));
        std::cout<<trial<<' '<<kind<<' '<<tick<<' '<<stopped<<' '<<covers<<' '<<int(m.practice_players[1].practice_x)
                 <<' '<<int(guard.x)<<' '<<int(guard.y)<<' '<<guard.facing_right<<' '<<guard.value(0xa4)<<' '<<guard.value(0xa5)
                 <<' '<<guard.value(0x8f)<<' '<<guard.value(0x90)<<' '<<guard.value(0x3d)<<' '<<guard.value(0x45)
                 <<' '<<guard.value(0x53)<<' '<<(stopped?guard.value(0x54):0)<<' '<<(stopped?guard.value(0x34):0)
                 <<' '<<(stopped?guard.value(0x35):0)<<' '<<(stopped&&impact?int(impact->X):0)
                 <<' '<<(stopped&&impact?int(impact->Y):0)<<' '<<boxes.size();
        for(const auto& box:boxes)for(auto edge:box)std::cout<<' '<<edge;
        write_projectile(m,shot);
        std::cout<<'\n';++count;
    };
    unsigned trial=0;
    const auto begin=[&](std::string_view source,std::string_view target,bool right){
        m.fighters[0]={character(source)};m.fighters[1]={character(target)};
        m.practice_starts=right?std::array<float,2>{1625,2125}:std::array<float,2>{2125,1625};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.next_effect_id=1;m.reset_practice();m.practice_presentation={};
        for(int t=0;t<6;++t)m.practice_tick();
    };
    for(bool right:{true,false})for(unsigned move:{210u,167u,189u,193u,197u}) {
        // Retain the original trial IDs for the mirror and Filia probes.
        // The full --interceptions mode still runs every opponent pair.
        if (first_pass && move != 210) { ++trial; continue; }
        begin(move==210?"parasoul":"peacock","parasoul",right);
        auto& source=m.practice_players[0];auto& victim=m.practice_players[1];
        const auto child=move==210?32u:move==167?22u:move==189?28u:move==193?29u:30u;
        const auto* table=move==210?&m.parasoul_assets.children[child]:&m.peacock_assets.children[child];
        source.set_meter(150);victim.set_meter(100);
        victim.parasoul->start(216);++victim.attack_instance;
        int intercepted=-1;
        for(int t=0;t<120;++t) {
            if(t==15){source.scripted()->start(move);++source.attack_instance;}
            m.practice_tick();
            const auto it=std::find_if(m.practice_effects.begin(),m.practice_effects.end(),[&](const auto& e){
                return e.table==&m.parasoul_assets.children[44];
            });
            if(it==m.practice_effects.end())continue;
            if(intercepted>=0) {
                const auto age=t-intercepted;
                check(!it->value(6) && it->hit_stop==(age<4?4-age:0) && victim.exact_meter()==109.5f,
                      "Repeated Egret response "+std::to_string(move)+" tick "+std::to_string(t));
                continue;
            }
            for(const auto& shot:m.practice_effects) {
                if(shot.table!=table || !shot.alive || !shot.hit || shot.pose<=1)continue;
                const bool accepted=shot.contacted_helper(it->entity_id);
                sample(trial,move,t,shot,*it,accepted,accepted);
                if(accepted) {
                    check(it->value(6) && shot.value(1)==1 && shot.value(2)==0,"Egret source must record one hit");
                    intercepted=t;break;
                }
            }
        }
        check((intercepted>=0)==(move!=197) && (m.hud_stats[0].damage==0)==(move!=197),
              "Egret flight coverage "+std::to_string(move)+" "+std::to_string(right));
        ++trial;
    }
    // Hold the selected helper pose while varying the shot's origin. A
    // second test with the same source must not charge the helper again.
    struct Guard { unsigned child,move,pose,mask; };
    for(const auto test:{Guard{44,1,1445,0}, {44,2,1447,0}, {44,3,1450,23},
                         {34,0,1786,0}, {57,2,2048,0}, {57,1,2045,23}})
    for(bool right:{true,false}) {
        begin("filia",test.child==44?"parasoul":"umbrella",right);
        m.practice_effects.clear();
        auto& guard=m.practice_effects.emplace_back();
        guard.root=test.child==44?static_cast<const skullgirls::FoitMoveTable*>(&m.parasoul_assets):&m.umbrella_assets;
        guard.initialize(guard.root->children.at(test.child));
        guard.combat_entity=true;guard.entity_id=m.next_effect_id++;guard.side=1;
        guard.start(test.move);guard.pose=test.pose;guard.facing_right=!right;
        guard.x=1875;guard.y=0;guard.state.variables[0x3d]=float(test.mask);
        const auto initial=guard;
        for(unsigned kind:{0u,1u,2u}) {
            int tick=0;
            for(int y:{0,150})for(float offset:{-420.f,-120.f,-40.f,0.f,.75f,40.f,120.f,420.f}) {
                guard=initial;
                const auto* hit=m.filia_projectile_descriptor(!kind,kind==1,false);
                check(hit!=nullptr,"Missing Filia projectile descriptor");
                const auto x=guard.x+offset*(right?1.f:-1.f);
                auto shot=m.filia_shot(0,0,kind?3:0,kind,kind?kind==1?1192:1193:
                     skullgirls::ringlet_spike_frames[skullgirls::ringlet_spike_arm_frame+1].sprite,x,float(y),right,hit);
                const auto result=m.intercept_with_helpers(shot);
                const bool accepted=shot.contacted_helper(guard.entity_id);
                sample(trial,kind,tick++,shot,guard,accepted,result.point);
                check(accepted==bool(guard.value(6)) && (!accepted || !test.mask),"Shield protection");
                if(accepted) {
                    check(result.point==(right?int(x)<=int(guard.x):int(x)>=int(guard.x)),"Shield direction");
                    m.intercept_with_helpers(shot);
                    check(shot.value(1)==1 && shot.value(3)==1,"Repeated shield contact");
                }
            }
            ++trial;
        }
    }

    if (first_pass)
        check(count == 584 && trial == 46, "Incomplete mirror and Filia helper samples");
    else
        check(count==750 && trial==46,"Missing projectile and helper samples");

    // Filia's two shots have independent clocks. Exercise the actual
    // point resolver with the shot overlapping both Parasoul and the soldier.
    const auto snapshot=[&] {return std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(m.capture_netplay_state()));};
    for(bool right:{false,true})for(unsigned kind:{0u,1u,2u})for(int offset:{-40,0,40}) {
        begin("filia","parasoul",right);
        auto& source=m.practice_players[0];auto& target=m.practice_players[1];
        target.parasoul->start(216);++target.attack_instance;
        for(int t=0;t<20;++t)m.practice_tick();
        const auto soldier=[&]() -> const Shot& {
            const auto it=std::find_if(m.practice_effects.begin(),m.practice_effects.end(),[&](const auto& e){
                return e.table==&m.parasoul_assets.children[44];
            });
            check(it!=m.practice_effects.end(),"Missing Egret Dive soldier");
            return *it;
        };
        const auto label="Filia vs Egret "+std::to_string(kind)+" "+std::to_string(right)+" "+std::to_string(offset);
        const float sign=right?1.f:-1.f;
        const float x=soldier().x+offset*sign;
        target.practice_x=soldier().x+50*sign;
        if(!kind)source.ringlet_spikes.push_back({x,right,1,0,skullgirls::ringlet_spike_arm_frame+1});
        else source.tricobezoar=Menu::Tricobezoar{x,125.f,right,1,0,
            kind==1?skullgirls::tricobezoar_charge_ticks:skullgirls::tricobezoar_start_ticks};
        m.resolve_filia_projectiles(0);
        check(soldier().value(6)!=0 && !source.tricobezoar && (kind || source.ringlet_spikes.front().hit),
              label+" helper overlap");
        check(bool(m.hud_stats[0].damage)==(offset>0),label+" wrong side of the soldier");
        const auto before=target.exact_meter();
        const auto saved=snapshot();
        const auto run=[&] {
            for(int t=0;t<6;++t)m.practice_tick();
            check(!soldier().value(6) && target.exact_meter()==before+7,label+" repeated meter");
            return Menu::online_state_checksum(*snapshot());
        };
        const auto hash=run();m.load_netplay_state(*saved);
        check(run()==hash,label+" pending contact did not replay");
    }
}

// Use a live shot from each side. The Filia child starts at midstage
// on six different ticks, before, during and after the other shot.
void paired_filia(Menu& m,bool emit) {
    const auto character=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    m.load_parasoul();m.training_options.clear();
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]=m.locked_colors[1]={0};
    unsigned trial=0,spike_clashes=0,ball_clashes=0;
    std::cout<<std::setprecision(9)<<std::noboolalpha;
    for(unsigned move:{167u,189u,193u,197u,210u,211u,212u})for(bool right:{true,false})
    for(unsigned kind:{0u,1u})for(int start:{16,24,32,40,48,56}) {
        const auto& enemy=move<210?m.peacock_assets:m.parasoul_assets;
        const auto child=move==167?22:move==189?28:move==193?29:move==197?30:32;
        m.fighters[0]={character("filia")};m.fighters[1]={character(move<210?"peacock":"parasoul")};
        m.practice_starts=right?std::array<float,2>{1375,2375}:std::array<float,2>{2375,1375};
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.next_effect_id=1;m.practice_stage_tick=0;
        m.reset_practice();m.practice_presentation={};
        auto& owner=m.practice_players[0];auto& other=m.practice_players[1];
        for(int t=-6;t<start;++t) {
            if(t==0){other.scripted()->facing_right=!right;other.scripted()->start(move);++other.attack_instance;}
            m.practice_tick();
        }
        if(!kind)owner.ringlet_spikes.push_back({1875.f,right,1,0,skullgirls::ringlet_spike_arm_frame+1});
        else owner.tricobezoar=Menu::Tricobezoar{1875.f,125.f,right,1,0,2};
        const auto label=std::to_string(move)+" vs Filia child "+std::to_string(kind)+" at "+std::to_string(start);
        const auto snapshot=[&] {return std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(m.capture_netplay_state()));};
        const auto saved=snapshot();
        const auto run=[&](bool dump) {
            int clash=-1;
            std::uint32_t contact=0;
            for(int t=start;t<120;++t) {
                m.practice_tick();
                const auto* spike=owner.ringlet_spikes.empty()?nullptr:&owner.ringlet_spikes.front();
                const auto* tri=owner.tricobezoar?&*owner.tricobezoar:nullptr;
                if((spike && !spike->can_hit()) || (!spike && !tri) || clash>=0)continue;
                const auto& history=spike?spike->clashes:tri->clashes;
                for(const auto& shot:m.practice_effects) {
                    if(shot.side!=1 || !shot.alive || !shot.hit || shot.table!=&enemy.children[child] || shot.pose<=1)continue;
                    const bool hit=shot.contacted_helper(history.id);
                    const bool reverse=std::find(history.targets.begin(),history.targets.end(),shot.entity_id)!=history.targets.end();
                    check(hit==reverse,label+" one-sided clash");
                    Gdiplus::PointF spark{};
                    if(hit) {
                        clash=t;
                        const auto& sparks=m.hud_stats[1].sparks.empty()?m.hud_stats[0].sparks:m.hud_stats[1].sparks;
                        check(!sparks.empty() && !owner.script_state.bits[65].value_or(false),label+" unexpected fighter reaction");
                        spark=sparks.back().position;
                        contact=Menu::online_state_checksum(*snapshot());
                    }
                    if(dump) {
                        const bool startup=tri && tri->age<skullgirls::tricobezoar_start_ticks;
                        const auto* descriptor=m.filia_projectile_descriptor(!kind,startup);
                        const auto source=m.filia_shot(0,0,kind?3:0,kind?(startup?1:2):0,
                            spike?spike->sprite():tri->sprite(),spike?spike->x:tri->x,tri?tri->y:0.f,right,descriptor);
                        std::cout<<trial<<' '<<t<<' '<<hit<<' '<<spark.X<<' '<<spark.Y<<' '<<(kind?(startup?1:2):0);
                        write_projectile(m,source);write_projectile(m,shot);std::cout<<'\n';
                    }
                }
            }
            if(clash>=0)check(!m.hud_stats[1].damage,label+" clashed shot reached Filia");
            return std::tuple{clash,contact,Menu::online_state_checksum(*snapshot())};
        };
        const auto result=run(emit);
        const auto clash=std::get<0>(result);
        if(clash>=0)++(kind?ball_clashes:spike_clashes);
        if(move==167 && start==16)check(clash==(kind?19:22),label+" Bang timing");
        if(move==212 && kind==1 && start==32)
            check(clash==32 && m.hud_stats[0].damage==4500,label+" traveling shot survives the clash");
        m.load_netplay_state(*saved);
        check(run(false)==result,label+" clash or recovery changed after restore");
        ++trial;
    }
    check(trial==168 && spike_clashes==30 && ball_clashes==40,"Filia projectile pair coverage");
}

void projectile_clashes(Menu& menu,bool emit=false) {
    struct Pair { unsigned first,second,delay; int clash; unsigned a=0,b=0; };
    constexpr Pair pairs[]{
        {210,210,0,32},{210,210,7,36},{210,212,0,29},{210,211,7,36},
        {167,167,0,23},{167,210,0,27},{210,167,7,31},{167,210,7,29},
        {189,193,0,52},{193,189,7,53},{193,193,0,48},{197,197,7,47},
        {211,197,7,40},{211,197,0,-1,0,550},
        {210,193,0,-1,375,650},{193,210,7,-1,650,375},
        {210,197,7,-1,375,550},{197,210,0,-1,550,375}
    };
    const auto slot=[](unsigned move) {
        const auto name=std::string_view(move<210?"peacock":"parasoul");
        return int(std::find(roster.begin(),roster.end(),name)-roster.begin());
    };
    const auto child=[](unsigned move) {
        return move==167?22u:move==189?28u:move==193?29u:move==197?30u:32u;
    };
    menu.load_parasoul();menu.training_options.clear();menu.local_versus=false;
    menu.practice_width=3750;menu.practice_height=2000;menu.practice_floor=64;
    menu.locked_colors[0]=menu.locked_colors[1]={0};
    unsigned trial=0;
    for(auto spec:pairs)for(bool right:{true,false}) {
        const std::array moves{spec.first,spec.second};
        const auto label=std::to_string(spec.first)+" vs "+std::to_string(spec.second)+" delay="+
            std::to_string(spec.delay)+" right="+std::to_string(right);
        for(unsigned s=0;s<2;++s) {
            menu.fighters[s]={slot(moves[s])};
            menu.practice_starts[s]=(s==0)==right?1375.f:2375.f;
        }
        menu.practice_keys_previous={};menu.practice_keys_held={};menu.practice_attack_edges={};
        menu.reset_practice();menu.practice_presentation={};
        for(int i=0;i<6;++i)menu.practice_tick();
        for(auto& point:menu.practice_players)point.set_meter(0);
        for(unsigned t=0;t<18;++t) {
            for(unsigned s=0;s<2;++s)if(t==(s?spec.delay:0u)) {
                auto& point=menu.practice_players[s];
                point.scripted()->facing_right=(s==0)==right;
                point.scripted()->start(moves[s]);++point.attack_instance;
            }
            menu.practice_tick();
        }
        const auto saved=std::unique_ptr<Menu::NetplayState>(new Menu::NetplayState(menu.capture_netplay_state()));
        const auto replay=[&](bool dump) {
            int clash=-1;
            using Shot=skullgirls::FoitEffectPlayback;
            using Tick=std::tuple<unsigned,unsigned,float,float,unsigned,unsigned,float,float>;
            std::vector<Tick> timeline;
            for(int t=18;t<118;++t) {
                menu.practice_tick();
                std::array<const Shot*,2> shot{};
                for(const auto& e:menu.practice_effects) {
                    const auto index=child(moves[e.side]);
                    const auto& children=moves[e.side]<210?menu.peacock_assets.children:menu.parasoul_assets.children;
                    if(e.alive && e.table==&children[index] && e.hit && !e.hit_resolved &&
                       e.pose>1 && e.value(0x90)>0)shot[e.side]=&e;
                }
                if(shot[0] && shot[1] && clash<0) {
                    const bool first=shot[0]->contacted_helper(shot[1]->entity_id);
                    const bool second=shot[1]->contacted_helper(shot[0]->entity_id);
                    check(first==second,label+" one-sided projectile clash");
                    Gdiplus::PointF spark{};
                    if(first) {
                        clash=t;
                        for(const auto* e:shot)check(e->value(6)==1 && e->value(1)==1 && e->value(3)==1 &&
                            e->state.last_contact_id==shot[1-e->side]->entity_id,label+" projectile flags");
                        const auto& sparks=menu.hud_stats[0].sparks.empty()?menu.hud_stats[1].sparks:menu.hud_stats[0].sparks;
                        check(!sparks.empty(),label+" missing spark");
                        spark=sparks.back().position;
                    }
                    if(dump) {
                        std::cout<<std::setprecision(9)<<trial<<' '<<t<<' '<<first<<' '<<spark.X<<' '<<spark.Y;
                        for(const auto* e:shot)write_projectile(menu,*e);
                        std::cout<<'\n';
                    }
                }
                const auto& p=menu.practice_players;
                timeline.emplace_back(menu.hud_stats[0].life,menu.hud_stats[1].life,p[0].exact_meter(),
                    p[1].exact_meter(),p[0].hit_stop,p[1].hit_stop,p[0].recoil_x,p[1].recoil_x);
            }
            check(clash==spec.clash,label+" clash tick "+std::to_string(clash));
            check(menu.hud_stats[0].damage==spec.a && menu.hud_stats[1].damage==spec.b,
                  label+" damage "+std::to_string(menu.hud_stats[0].damage)+","+std::to_string(menu.hud_stats[1].damage));
            if(clash>=0)for(auto& point:menu.practice_players)
                check(point.exact_meter()==2.5f,label+" fighter received meter from a clash");
            return timeline;
        };
        const auto expected=replay(emit);
        menu.load_netplay_state(*saved);
        check(replay(false)==expected,label+" contact timeline after rewind");
        ++trial;
    }
}

void projectile_protection(Menu& menu) {
    struct Case {unsigned move;int start,protected_overlap,hit;};
    constexpr Case cases[]{
        {165,27,-1,32}, // Flag protects against grabs and permits ordinary strikes.
        {166,10,29,34},{166,16,26,40},{166,20,26,-1},{166,29,31,-1},
        {185,10,-1,32},{185,16,33,37},{185,20,35,-1},{185,29,29,-1}
    };
    const auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    menu.load_parasoul();menu.training_options.clear();menu.local_versus=false;
    menu.practice_width=3750;menu.practice_height=2000;menu.practice_floor=64;
    menu.locked_colors[0]=menu.locked_colors[1]={0};
    for(const auto spec:cases)for(bool right:{true,false}) {
        const std::string label="Protection "+std::to_string(spec.move)+" start "+std::to_string(spec.start);
        menu.fighters[0]={id("parasoul")};
        menu.fighters[1]={id(spec.move==185?"parasoul":"peacock")};
        menu.practice_starts={right?1615.f:2135.f,right?2135.f:1615.f};
        menu.practice_keys_previous={};menu.practice_keys_held={};menu.practice_attack_edges={};
        menu.reset_practice();menu.practice_presentation={};
        auto& a=menu.practice_players[0];auto& b=menu.practice_players[1];
        a.scripted()->facing_right=right;b.scripted()->facing_right=!right;
        for(int t=0;t<6;++t)menu.practice_tick();
        a.set_meter(0);b.set_meter(0);a.parasoul->start(210);++a.attack_instance;
        int overlap=-1,hit=-1;
        float loss=0,counter=0;
        for(int t=0;t<90;++t) {
            if(t==spec.start){b.scripted()->start(spec.move);++b.attack_instance;}
            menu.practice_tick();
            if(menu.hud_stats[0].hits && hit<0) {
                hit=t;
                loss=15500.f-menu.hud_stats[1].exact_life();
                counter=b.scripted()->value(0x46);
            }
            if(hit>=0 || overlap>=0)continue;
            for(const auto& shot:menu.practice_effects) {
                if(shot.side!=0 || shot.table!=&menu.parasoul_assets.children[32] || !shot.hit ||
                   !menu.projectile_overlap(shot,b,!right))continue;
                check(!shot.hit_resolved && !shot.value(3) && b.scripted()->value(0x3d)==(spec.move==185?23:3),
                      label+" protected overlap cannot count as a hit or block");
                overlap=t;
            }
        }
        check(overlap==spec.protected_overlap && hit==spec.hit,label+" overlap="+std::to_string(overlap)+
              " hit="+std::to_string(hit));
        // All exposed contacts occur while the defender's attack
        // still has slot 84 set. The reaction multiplies 375 by 1.5.
        check(menu.hud_stats[0].damage==(hit<0?0u:563u) && !menu.hud_stats[0].blocked_hits &&
              loss==(hit<0?0.f:563.f) && counter==(hit<0?0.f:1.f),label+" projectile contact damage");
    }
}

struct ProjectileCase {
    unsigned move,child,hold,damage,chip,stop,guard_stop,stun,guard_stun;
    float recoil;
};
// Incoming hit scripts plus the victim's BlockStunStart records.
constexpr ProjectileCase projectile_cases[]{
    {167,22,0,350,133,11,8,18,15,16},
    {189,28,0,550,200,9,7,27,13,14},
    {193,29,0,650,250,9,9,23,17,13},
    {197,30,0,550,250,9,9,23,17,15},
    {171,33,0,850,200,9,9,26,21,16},
    {171,33,120,1200,300,11,11,34,21,18},
    {171,33,239,2100,500,14,14,38,24,4},
    {210,32,0,375,100,10,8,24,17,13},
    {211,32,0,375,100,10,8,24,17,15},
    {212,32,0,400,100,10,8,26,17,17}
};

void guarded_projectiles(Menu& menu,bool emit=false) {
    const auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    menu.load_parasoul();
    menu.practice_width=3750;menu.practice_height=2000;menu.practice_floor=64;
    menu.locked_colors[0]=menu.locked_colors[1]={0};
    for(const auto& shot:projectile_cases)for(unsigned guard=0;guard<(shot.move==171 && !shot.hold?4u:2u);++guard) {
        const bool peacock=shot.move<210;
        const bool drop=shot.child==33;
        const bool blocked=guard==1 || guard==2;
        const auto& children=peacock?menu.peacock_assets.children:menu.parasoul_assets.children;
        menu.fighters[0]={id(peacock?"peacock":"parasoul")};
        menu.fighters[1]={id(peacock?"parasoul":"peacock")};
        std::array<float,2> meters{};
        for(bool right:{true,false}) {
            const float sign=right?1.f:-1.f,x=1875-sign*260;
            menu.training_options.clear();
            if(guard==1)menu.training_options.push_back({L"Block",{},2,"OPT_STR_BLOCKING"});
            menu.local_versus=guard>=2;
            menu.practice_starts={x,x+sign*520};
            menu.practice_keys_previous={};menu.practice_keys_held={};menu.practice_attack_edges={};
            menu.reset_practice();menu.practice_presentation={};
            auto& point=menu.practice_players[0];auto& victim=menu.practice_players[1];
            point.scripted()->facing_right=right;victim.scripted()->facing_right=!right;
            for(int i=0;i<6;++i)menu.practice_tick();
            point.set_meter(0);victim.set_meter(0);
            point.scripted()->start(shot.move);++point.attack_instance;
            const auto life=menu.hud_stats[1].life;
            const auto& stats=menu.hud_stats[0];
            const auto label=std::to_string(shot.move)+" hold="+std::to_string(shot.hold)+
                " guard="+std::to_string(guard)+" facing="+std::to_string(right);
            std::array<float,2> before{};
            for(unsigned t=0;t<350 && !stats.hits && !stats.blocked_hits;++t) {
                before={point.exact_meter(),victim.exact_meter()};
                menu.practice_keys_held[0]=t<shot.hold?32u:0u;
                // Manual back and forward just before the item lands.
                if(t>=33 && guard>=2)menu.practice_keys_held[1]=right==(guard==2)?2u:1u;
                menu.practice_tick();
            }
            check(stats.hits==unsigned(!blocked) && stats.blocked_hits==unsigned(blocked),label+" contact type");
            check(life-menu.hud_stats[1].life==(blocked?shot.chip:shot.damage),label+" damage or chip");
            check(victim.hit_stop==(blocked?shot.guard_stop:shot.stop) &&
                  (blocked?victim.blockstun:victim.hurt_hold)==(blocked?shot.guard_stun:shot.stun),
                  label+" hitstop or stun");
            if(right)meters={point.exact_meter(),victim.exact_meter()};
            else check(meters==std::array{point.exact_meter(),victim.exact_meter()},label+" mirrored meter");
            const auto projectile=std::find_if(menu.practice_effects.begin(),menu.practice_effects.end(),
                [&](const auto& e){return e.table==&children[shot.child] && e.hit && e.hit_resolved;});
            check(projectile!=menu.practice_effects.end(),label+" lost incoming entity");
            // Direct team gain precedes the ordinary Hit or BlockStunStart
            // award. The item script also caps scaling before the hit award.
            const float base=projectile->hit->meter;
            const float direct=shot.child==22?1.2f:peacock?(blocked?2.f:3.f):0.f;
            const float scale=drop?.6f:1.f;
            check(std::abs(victim.exact_meter()-(before[1]+direct+base*(blocked?.1875f:
                  (1.f-scale)*1.25f+.25f)))<.00001f,label+" defender meter");
            check(std::abs(point.exact_meter()-(before[0]+base*(blocked?.75f:scale)))<.00001f,
                  label+" attacker meter");
            // YukkuriFortune sets its own facing to +1. The defender
            // turns relative to that value on hit, while the saved owner
            // direction still controls the sign of the world impulse.
            if(drop)check(projectile->value(0xaf)==sign,label+" missing owner direction");
            check(victim.hurt_facing_right==(blocked?!right:!projectile->facing_right) &&
                  victim.recoil_x==sign*(drop && blocked?-shot.recoil:shot.recoil),label+" facing or recoil");
            if(emit)std::cout<<shot.move<<' '<<shot.child<<' '<<shot.hold<<' '<<right<<' '<<guard<<' '
                <<projectile->value(0x38)<<' '<<projectile->value(0xaf)<<' '<<victim.hurt_facing_right<<' '
                <<victim.recoil_x<<' '<<victim.hit_stop<<' '<<(victim.hurt_hold+victim.blockstun)<<' '
                <<(life-menu.hud_stats[1].life)<<' '<<std::setprecision(9)
                <<before[0]<<' '<<before[1]<<' '<<point.exact_meter()<<' '<<victim.exact_meter()<<'\n';
        }
    }
    menu.training_options.clear();menu.local_versus=false;
}

void air_projectiles(Menu& menu) {
    menu.load_parasoul();
    const auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    menu.practice_width=3750;menu.practice_height=2000;menu.practice_floor=64;
    menu.locked_colors[0]=menu.locked_colors[1]={0};
    std::cout<<std::setprecision(9)<<std::noboolalpha;
    for(const auto& shot:projectile_cases)for(bool right:{true,false}) {
        const bool peacock=shot.move<210;
        const auto& children=peacock?menu.peacock_assets.children:menu.parasoul_assets.children;
        menu.fighters[0]={id(peacock?"peacock":"parasoul")};
        menu.fighters[1]={id(peacock?"parasoul":"peacock")};
        const float sign=right?1.f:-1.f,x=1875-sign*260;
        menu.practice_starts={x,x+sign*520};
        const auto reset=[&](unsigned guard){
            menu.training_options.clear();
            if(guard==1)menu.training_options.push_back({L"Block",{},2,"OPT_STR_BLOCKING"});
            menu.local_versus=guard>=2;
            menu.practice_keys_previous={};menu.practice_keys_held={};menu.practice_attack_edges={};
            menu.reset_practice();menu.practice_presentation={};
            for(int i=0;i<6;++i)menu.practice_tick();
        };
        // Let the installed move choose its descriptor and facing, including
        // the item variant. Replay that live shot at an airborne overlap.
        reset(0);
        auto& source=menu.practice_players[0];auto& victim=menu.practice_players[1];
        source.scripted()->start(shot.move);++source.attack_instance;
        for(unsigned t=0;t<350 && !menu.hud_stats[0].hits;++t) {
            menu.practice_keys_held[0]=t<shot.hold?32u:0u;
            menu.practice_tick();
        }
        const auto projectile=std::find_if(menu.practice_effects.begin(),menu.practice_effects.end(),
            [&](const auto& e){return e.table==&children[shot.child] && e.hit && e.hit_resolved;});
        check(projectile!=menu.practice_effects.end(),"Lost incoming entity");
        auto saved=std::make_unique<skullgirls::FoitEffectPlayback>(*projectile);
        saved->hit_resolved=false;saved->hit_stop=0;
        saved->state.variables[1]=saved->state.variables[2]=saved->state.variables[3]=0.f;
        for(float velocity:{-7.f,7.f})for(unsigned guard=0;guard<4;++guard) {
            reset(guard);
            const auto& table=menu.practice_move_table(victim);
            auto& actor=*victim.scripted();
            actor.start(menu.named_record(table,"JumpFall"));
            actor.state.variables[0x3b]=2.f;actor.state.variables[0x9f]=velocity;
            victim.jump_height=300;victim.jump_velocity=velocity;
            menu.practice_tick();
            victim.jump_velocity=velocity;
            actor.state.variables[0x9f]=velocity;
            victim.practice_left=guard>=2 && right!=(guard==2);
            victim.practice_right=guard>=2 && right==(guard==2);
            source.set_meter(100.25f);victim.set_meter(99.5f);
            menu.practice_effects.clear();
            auto& e=menu.practice_effects.emplace_back(*saved);
            const auto& hits=menu.capture_effect_metadata(e.root).at(e.pose-1).box_groups[0];
            const auto& hurts=menu.practice_metadata(victim).at(victim.sprite()-1).box_groups[1];
            check(!hits.empty() && !hurts.empty(),"Missing air contact boxes");
            // Align the two leading boxes to isolate reaction from flight time.
            const auto a=Menu::scaled_box(hits.front(),0,0,e.facing_right,e.value(0xa4),e.value(0xa5));
            const auto [sx,sy]=Menu::fighter_scale(victim);
            const auto b=Menu::scaled_box(hurts.front(),victim.practice_x,victim.jump_height,!right,sx,sy);
            check(a&&b,"Invalid air contact boxes");
            e.x=float(((*b)[2]+(*b)[3]-(*a)[2]-(*a)[3])/2);
            e.y=float(((*b)[0]+(*b)[1]-(*a)[0]-(*a)[1])/2);
            e.state.variables[0xa0]=e.x;e.state.variables[0xa1]=e.y;
            const auto life=menu.hud_stats[1].life;
            const auto& stats=menu.hud_stats[0];
            menu.resolve_scripted_projectiles();
            const bool blocked=guard==1 || guard==2;
            check(stats.hits==unsigned(!blocked) && stats.blocked_hits==unsigned(blocked) &&
                  life-menu.hud_stats[1].life==(blocked?shot.chip:shot.damage),"Wrong airborne hit or block");
            check(victim.hit_stop==(blocked?shot.guard_stop:shot.stop) &&
                  (blocked?victim.blockstun:victim.hurt_hold)==(blocked?shot.guard_stun:shot.stun),
                  "Airborne projectile stop or stun");
            if(blocked)check(victim.guard_stance==Menu::PracticeFighter::GuardStance::airborne &&
                             std::abs(victim.recoil_x)==7 && victim.jump_velocity<=0,"Air guard impulse");
            std::cout<<shot.move<<' '<<shot.child<<' '<<shot.hold<<' '<<right<<' '<<guard<<' '
                <<saved->value(0x38)<<' '<<saved->value(0xaf)<<' '<<velocity<<' '<<stats.hits<<' '<<stats.blocked_hits<<' '
                <<victim.hurt_facing_right<<' '<<victim.recoil_x<<' '<<victim.jump_velocity<<' '
                <<victim.hit_stop<<' '<<victim.hurt_hold+victim.blockstun<<' '<<life-menu.hud_stats[1].life<<' '
                <<source.exact_meter()<<' '<<victim.exact_meter()<<'\n';
        }
    }
}

// Save an actual Boom and replay it near Peacock in both directions.
// The bomb may already have contacted the other point in the same tick.
void lenny_self(Menu& menu) {
    const auto id=int(std::find(roster.begin(),roster.end(),std::string_view("peacock"))-roster.begin());
    check(id<int(roster.size()),"Missing Peacock roster entry");
    menu.fighters[0]=menu.fighters[1]={id};menu.locked_colors[0]=menu.locked_colors[1]={0};
    menu.local_versus=true;menu.practice_width=3750;menu.practice_height=2000;menu.practice_floor=64;
    menu.training_options={{L"Life",{},1,"OPT_STR_LIFEBAR_SETTING"}};
    const auto reset=[&](unsigned side,bool right){
        menu.practice_starts[side]=1875;menu.practice_starts[1-side]=1875+(right?520.f:-520.f);
        menu.practice_keys_previous={};menu.practice_keys_held={};menu.practice_attack_edges={};
        menu.reset_practice();menu.practice_presentation={};
        for(int t=0;t<6;++t)menu.practice_tick();
    };
    reset(0,true);
    auto& caster=menu.practice_players[0];caster.peacock->start(207);++caster.attack_instance;
    std::unique_ptr<skullgirls::FoitEffectPlayback> saved;
    for(int t=0;t<630 && !saved;++t) {
        menu.practice_tick();
        for(const auto& e:menu.practice_effects)
            if(e.table==&menu.peacock_assets.children[52] && e.move==5 && e.hit) {
                saved=std::make_unique<skullgirls::FoitEffectPlayback>(e);
                break;
            }
    }
    check(bool(saved),"Missing Lenny explosion");
    std::cout<<std::setprecision(9);
    for(unsigned side:{0u,1u})for(bool right:{false,true})for(bool facing:{false,true})
    for(bool from_right:{false,true})for(bool air:{false,true})for(unsigned control:{0u,1u,2u})
    for(unsigned protect:{0u,3u,32u}) {
        reset(side,right);
        auto& owner=menu.practice_players[side];auto& opponent=menu.practice_players[1-side];
        auto& life=menu.hud_stats[side];life.reset_life(10000);
        owner.set_meter(80);opponent.set_meter(10);
        // Right is the opposing point's direction. Back is the opposite input.
        const bool guard=control==1;
        owner.practice_left=control!=0 && (guard==right);
        owner.practice_right=control!=0 && (guard!=right);
        owner.jump_height=air?180.f:0.f;
        owner.peacock->state.variables[0x3d]=float(protect);
        menu.practice_effects.clear();
        auto& bomb=menu.practice_effects.emplace_back(*saved);
        bomb.side=side;bomb.facing_right=facing;bomb.hit_owner=false;bomb.hit_stop=0;
        bomb.state.variables[0x19]=float(side+1);bomb.state.variables[0x38]=facing?1.f:-1.f;
        bomb.state.variables[0xa0]=bomb.x=owner.practice_x+(from_right?80.f:-80.f);
        bomb.state.variables[0xa1]=bomb.y=owner.jump_height;
        menu.resolve_lenny_contacts();
        const bool contacted=bomb.hit_owner;
        const bool blocked=owner.blockstun!=0;
        const auto label=std::string("Lenny self-contact on side ")+std::to_string(side);
        check(contacted==(protect!=3) && blocked==(contacted && guard),label+" protection or guard");
        check(!menu.hud_stats[1-side].damage && opponent.exact_meter()==10,label+" opponent credit");
        if(contacted) {
            const auto speed=blocked && air ? 7.f:20.f;
            check(owner.hurt_facing_right==(blocked?right:!facing) &&
                  owner.recoil_x==(facing?speed:-speed) && owner.jump_velocity==(blocked?0:60) &&
                  owner.hit_stop==16 && owner.reaction_stun()==(blocked?27u:24u),label+" launch");
            check(life.exact_life()==(blocked?9400:7250) && life.recoverable_life==(blocked?9400:8166) &&
                  owner.exact_meter()==(blocked?81.125f:81.5f),label+" life or meter");
        } else check(life.exact_life()==10000 && life.recoverable_life==10000 &&
                     !owner.hit_stop && owner.exact_meter()==80,label+" protected point took damage");
        std::cout<<side<<' '<<right<<' '<<facing<<' '<<from_right<<' '<<air<<' '<<control<<' '<<protect<<' '
                 <<contacted<<' '<<blocked<<' '<<(contacted&&owner.hurt_facing_right)<<' '<<owner.recoil_x<<' '
                 <<owner.jump_velocity<<' '<<owner.hit_stop<<' '<<owner.reaction_stun()<<' '<<life.exact_life()<<' '
                 <<life.recoverable_life<<' '<<opponent.exact_meter()<<' '<<owner.exact_meter();
        const auto x=owner.practice_x,other=opponent.practice_x;
        if(blocked) {
            menu.practice_effects.clear();
            const auto stop=owner.hit_stop;
            for(unsigned t=0;t<=stop;++t) {
                menu.practice_keys_held[side]=t==0?48u:0u;
                menu.practice_tick();
            }
        }
        check(owner.practice_x-x==(blocked?(right?34.f:-34.f):0.f) &&
              opponent.practice_x==other,label+" wrong pushblock source");
        std::cout<<' '<<owner.practice_x-x<<' '<<opponent.practice_x-other<<'\n';
    }
}

void lenny_contacts(Menu& menu) {
    const auto id=[](std::string_view n){return int(std::find(roster.begin(),roster.end(),n)-roster.begin());};
    menu.load_parasoul();
    menu.fighters[0]={id("peacock")};menu.fighters[1]={id("parasoul")};
    menu.locked_colors[0]=menu.locked_colors[1]={0};
    menu.practice_width=3750;menu.practice_height=2000;menu.practice_floor=64;
    enum class Action {idle,heavy_punch,bang,napalm,retreat};
    for(bool right:{false,true}) {
        int idle_explosion=-1;
        for(const auto action:{Action::idle,Action::heavy_punch,Action::bang,Action::napalm,Action::retreat}) {
            const float sign=right?1.f:-1.f,x=1875-sign*260;
            menu.practice_starts={x,x+sign*520};
            menu.practice_keys_previous={};menu.practice_keys_held={};menu.practice_attack_edges={};
            menu.reset_practice();menu.practice_presentation={};
            auto& point=menu.practice_players[0];auto& other=menu.practice_players[1];
            auto& peacock=*point.peacock;peacock.facing_right=right;other.parasoul->facing_right=!right;
            for(int i=0;i<6;++i)menu.practice_tick();
            peacock.start(207);++point.attack_instance;
            const auto life=menu.hud_stats[0].life;
            bool struck=false,detonated=false;
            for(int t=0;t<630;++t) {
                if(t==150) {
                    if(action==Action::heavy_punch || action==Action::bang) {
                        peacock.start(action==Action::bang?167:125);++point.attack_instance;
                    } else if(action==Action::napalm) {
                        other.parasoul->start(210);++other.attack_instance;
                    } else if(action==Action::retreat)point.practice_x-=sign*270;
                }
                menu.practice_tick();
                for(const auto& e:menu.practice_effects)if(e.table==&menu.peacock_assets.children[52]) {
                    if((e.move==2 || e.move==3) && !struck) {
                        struck=true;
                        check(action==Action::napalm?e.value(0x9e)<0:e.value(0x9e)>0,
                              "Lenny reacts to the attacker's direction");
                    }
                    if(e.hit && e.move==5 && !detonated) {
                        detonated=true;
                        if(action==Action::idle)idle_explosion=t;
                        else if(action!=Action::retreat)check(t<idle_explosion,"Hitting Lenny shortens the fuse");
                        if(action==Action::idle || action==Action::retreat) {
                            const bool nearby=action==Action::idle;
                            check(e.hit_resolved && e.hit_owner==nearby,"Explosion checks each point separately");
                            check(menu.hud_stats[0].life==life-(nearby?2750u:0u),"Only nearby Peacock takes self damage");
                            check(menu.hud_stats[1].damage==0,"Self damage never creates an opponent combo");
                        }
                    }
                }
            }
            check(detonated && struck==(action!=Action::idle && action!=Action::retreat),
                  "Lenny reacts to strikes and projectiles and detonates in either direction");
            check(std::none_of(menu.practice_effects.begin(),menu.practice_effects.end(),[&](const auto& e){
                return e.table==&menu.peacock_assets.children[52];
            }),"Lenny cleans up after the explosion");
        }
    }
}
void argus_distance_render(Menu& menu) {
    menu.load_peacock();menu.load_movement_frames();
    menu.practice_width=3750;menu.practice_height=2000;menu.practice_floor=64;
    menu.local_versus=true;
    const auto output=std::filesystem::absolute("argus-distance-preview");
    std::filesystem::create_directories(output);
    for(unsigned side:{0u,1u})for(bool right:{false,true})for(unsigned gap:{300u,510u,1000u,1600u,2400u}) {
        menu.fighters[side]={character("peacock")};menu.fighters[1-side]={character("filia")};
        menu.locked_colors[0]=menu.locked_colors[1]={0};
        menu.prepare_practice_bitmaps();
        const float sign=right?1.f:-1.f;
        menu.practice_starts[side]=1875-sign*gap/2;
        menu.practice_starts[1-side]=1875+sign*gap/2;
        menu.practice_keys_held=menu.practice_keys_previous=menu.practice_attack_edges={};
        menu.reset_practice();menu.practice_presentation={};
        menu.training_rng_state=0;menu.practice_stage_tick=0;menu.next_effect_id=1;
        for(auto& p:menu.practice_players)p.set_meter(300);
        const auto label="p"+std::to_string(side+1)+(right?"-r-":"-l-")+std::to_string(gap);
        bool captured=false;unsigned born=0;
        for(unsigned tick=0;tick<200 && !captured;++tick) {
            const unsigned forward=right?2u:1u;
            menu.practice_keys_held[side]=tick==6?4u:tick==7?4u|forward:tick==8?forward|48u:0u;
            menu.practice_tick();
            const auto order=menu.practice_effect_draw_order();
            Menu::EffectList beam;
            for(const auto& list:{order.behind,order.front})for(const auto* e:list)
                if(e->table==&menu.peacock_assets.children[48])beam.push_back(e);
            if(beam.empty())continue;
            if(!born)born=tick;
            if(tick<born+4)continue;
            const auto view=menu.practice_viewport();
            Gdiplus::Bitmap isolated(1280,720,PixelFormat32bppARGB);
            {
                Gdiplus::Graphics dc(&isolated);dc.Clear(Gdiplus::Color::Transparent);
                dc.ScaleTransform(1280.f/view.width,720.f/view.height);
                menu.paint_practice_effects(dc,view.left,view.height-menu.practice_floor+view.bottom,beam);
            }
            unsigned pixels=0;
            for(int y=0;y<720;y+=4)for(int x=0;x<1280;x+=4) {
                Gdiplus::Color pixel;isolated.GetPixel(x,y,&pixel);pixels+=pixel.GetAlpha()!=0;
            }
            check(pixels>100,"Argus main beam has visible screen pixels at "+label);
#ifdef _WIN32
            const CLSID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
            Gdiplus::Bitmap image(1280,720,PixelFormat32bppARGB);
            {Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color(255,35,38,45));menu.paint_practice(dc,false);}
            check(image.Save((output/(label+".png")).c_str(),&png,nullptr)==Gdiplus::Ok,"Save Argus distance view");
            check(isolated.Save((output/(label+"-beam.png")).c_str(),&png,nullptr)==Gdiplus::Ok,"Save isolated main beam");
#endif
            std::cout<<label<<" tick="<<tick<<" beam-samples="<<pixels<<" actual-gap="
                     <<std::abs(menu.practice_players[0].practice_x-menu.practice_players[1].practice_x)<<'\n';
            captured=true;
        }
        check(captured,"Argus beam appears after an actual motion command at "+label);
    }
}

void projectile_regressions(Menu& menu) {
    const auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    menu.fighters[0]={id("peacock")};menu.fighters[1]={id("filia")};menu.locked_colors[0]=menu.locked_colors[1]={0};
    const auto visible = [&](const skullgirls::FoitEffectPlayback& effect) {
        return effect.alive && effect.pose>1 && effect.pose<menu.peacock_frames.size() &&
            menu.peacock_frames[effect.pose].width && effect.value(0xa4)>0 && effect.value(0xa5)>0 && effect.value(0xa6)>0;
    };
    const auto rendered = [&](const skullgirls::FoitEffectPlayback& effect) {
        Gdiplus::Bitmap canvas(1024,1024,PixelFormat32bppARGB);Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color::Transparent);
        dc.TranslateTransform(512,512);dc.ScaleTransform(effect.value(0xa4),effect.value(0xa5));
        menu.draw_practice_frame(dc,0,effect.pose,0,0,!effect.facing_right,false,{},effect.value(0xa6));
        for(int y=0;y<1024;y+=8)for(int x=0;x<1024;x+=8){Gdiplus::Color pixel;canvas.GetPixel(x,y,&pixel);if(pixel.GetAlpha())return true;}
        return false;
    };
    for(bool facing:{false,true})for(const auto& spec : {std::pair{167u,22u},{189u,28u},{193u,29u},{197u,30u},{170u,33u},{171u,33u},{172u,33u},{201u,48u},{207u,52u}}) {
        menu.reset_practice();auto& f=menu.practice_players[0];f.practice_x=facing?300.0f:1400.0f;
        menu.practice_players[1].practice_x=facing?1550.0f:150.0f;
        f.peacock->facing_right=facing;f.peacock->start(spec.first);++f.attack_instance;
        bool painted=false;unsigned first=0;
        for(unsigned t=0;t<200 && !painted;++t){menu.practice_tick();for(const auto& effect:menu.practice_effects)
            if(effect.root==&menu.peacock_assets && effect.table==&menu.peacock_assets.children[spec.second] && visible(effect)){
                painted=rendered(effect);first=t;break;
            }}
        check(painted,"Visible projectile artwork "+menu.peacock_assets.names[spec.first]+" facing="+std::to_string(facing));
        check(first>0 && first<100,"Projectile respects the move's startup");
    }

    for(bool facing:{false,true}) {
        menu.reset_practice();auto& f=menu.practice_players[0];f.practice_x=facing?300.0f:1400.0f;
        menu.practice_players[1].practice_x=facing?1600.0f:100.0f;f.peacock->facing_right=facing;f.peacock->start(193);++f.attack_instance;
        std::uint64_t kart=0;float start=0;unsigned spawn=0;bool travelled=false;
        for(unsigned t=0;t<180 && !travelled;++t){menu.practice_tick();for(const auto& e:menu.practice_effects)if(e.table==&menu.peacock_assets.children[29] && e.move==1){
            if(!kart){kart=e.entity_id;start=e.x;spawn=t;}
            if(e.entity_id==kart && t==spawn+10){check(std::abs((e.x-start)*(facing?1:-1)-190)<0.1f,"George's kart travels at its original 19 units/tick");
                // Drive is the third physics update. Floor contact clips
                // displacement while gravity keeps changing slot 9f.
                check(e.y==0 && e.value(5)==1 && e.value(0x9f)==-22.75f,
                      "George's kart keeps its ground contact and scripted velocity");
                travelled=true;
            }
        }}
        check(travelled,"George kart reaches sustained flight");
        for(unsigned t=0;t<400;++t)menu.practice_tick();
        check(std::none_of(menu.practice_effects.begin(),menu.practice_effects.end(),[&](const auto&e){return e.entity_id==kart;}),"George despawns after contact or leaving the stage");
        check(f.peacock->state.bits[26].has_value() && !*f.peacock->state.bits[26],"George releases its owner presence flag");
    }

}

}
#ifdef _WIN32
int wmain(int argc, wchar_t** argv)
#else
int main(int argc, char** argv)
#endif
{
    const bool takeoff=argc==3 && std::filesystem::path(argv[2])=="--takeoff";
    const bool trace=argc==3 && std::filesystem::path(argv[2])=="--projectiles";
    const bool shots=argc==3 && std::filesystem::path(argv[2])=="--guarded-projectiles";
    const bool clashes=argc==3 && std::filesystem::path(argv[2])=="--projectile-clashes";
    const bool filia=argc==3 && std::filesystem::path(argv[2])=="--filia-clashes";
    const bool roster_shields=argc==3 && std::filesystem::path(argv[2])=="--roster-interceptions";
    const bool shields=roster_shields || (argc==3 && std::filesystem::path(argv[2])=="--interceptions");
    const bool air=argc==3 && std::filesystem::path(argv[2])=="--air-shots";
    const bool counters=argc==3 && std::filesystem::path(argv[2])=="--team-counters";
    const bool owners=argc==3 && std::filesystem::path(argv[2])=="--owners";
    const bool lenny=argc==3 && std::filesystem::path(argv[2])=="--lenny";
    const bool flags=argc==3 && std::filesystem::path(argv[2])=="--contact-flags";
    const bool distance=argc==3 && std::filesystem::path(argv[2])=="--argus-distance";
    if(argc!=2 && !takeoff && !trace && !shots && !clashes && !filia && !shields && !air && !lenny && !owners && !counters && !flags && !distance) return 2;
    Gdiplus::GdiplusStartupInput input; ULONG_PTR graphics=0;
    if(Gdiplus::GdiplusStartup(&graphics,&input,nullptr)!=Gdiplus::Ok) return 2;
    int result=0;
    try { auto menu_storage = std::make_unique<Menu>(); auto& menu = *menu_storage; menu.game_data=argv[1];
        menu.controls_profile.migrate_preview_layout(); // This fixture presses the preview P2 keyboard bindings.
        if(distance) {
            const auto prefs=std::filesystem::absolute("argus-distance-preview")/"preferences.ini";
            menu.load(argv[1],prefs);argus_distance_render(menu);
        }
        else if(flags)projectile_contact_flags(menu.game_data);
        else if(trace)projectile_trace(menu);
        else if(takeoff) {
            menu.load_peacock();crouch_drag(menu);
            std::cout<<"Two Peacock crouch drag and restoration checks passed\n";
        }
        else {
        menu.load_peacock();
        check(menu.peacock_assets.animations.size()==548 && menu.peacock_frames[2].width,"Peacock assets load");
        if(shots || clashes || filia || shields || air || lenny || owners || counters)menu.load_movement_frames();
        else {
            commands(menu,true); commands(menu,false); specials(menu,true); specials(menu,false); training(menu); movement_and_defense(menu); teams(menu); throw_victim(menu); combat(menu); projectile_regressions(menu);
            projectile_contact_flags(menu.game_data);
            projectile_timelines(menu);
            conditional_projectiles(menu);
            lenny_contacts(menu);
        }
        if(counters)team_counters(menu);
        else if(owners)projectile_owners(menu);
        else if(lenny)lenny_self(menu);
        else if(air)air_projectiles(menu);
        else if(shields)interceptions(menu, roster_shields);
        else if(filia)paired_filia(menu,true);
        else {
            if(!clashes)guarded_projectiles(menu,shots);
            if(!shots)projectile_clashes(menu,clashes);
            if(!shots && !clashes) {
                projectile_protection(menu);
                paired_filia(menu,false);
                lenny_clocks(menu);
                close_argus_landing(menu);
                std::cout<<"Peacock moves, projectiles, throws, and Training integration passed\n";
            }
        }
        }
    } catch(const std::exception& e) { std::cerr<<e.what()<<'\n'; result=1; }
    Gdiplus::GdiplusShutdown(graphics); return result;
}
