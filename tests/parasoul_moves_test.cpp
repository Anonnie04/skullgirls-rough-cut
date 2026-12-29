#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>

namespace {
#include "combat_fixture.inc"
void check(bool ok, const std::string& message) { if (!ok) throw std::runtime_error(message); }

// Earn the guard through paired combat. The timings below are independently
// measured in parasoul_counter_deadline.py; no guard or reserve is seeded.
void counter_deadline(Menu& m) {
    load_combat_data(m, "filia");
    load_combat_data(m, "parasoul");
    m.practice_width = 3750;
    m.practice_height = 2000;
    m.practice_floor = 64;
    m.local_versus = true;
    m.training_options.clear();
    unsigned contexts = 0, controls = 0;
    for (const auto opponent : {"parasoul", "filia"})
        for (unsigned side : {0u, 1u}) for (bool right : {false, true})
            for (unsigned slot : {1u, 2u}) {
                const bool crouch = (side + unsigned(right) + slot + unsigned(opponent[0] == 'f')) % 2 != 0;
                ++contexts;
                const unsigned last_stop = opponent[0] == 'f' ? 16u : 18u;
                for (unsigned meter : {99u, 100u}) for (unsigned when : {last_stop, 34u, 35u}) {
                    const bool accepted = meter == 100 && when != 35;
                    const bool regular = when == 35;
                    const std::string label = std::string(opponent) + " p" + std::to_string(side + 1) +
                        (right ? " right" : " left") + (crouch ? " crouch" : " stand") +
                        " slot=" + std::to_string(slot) + " meter=" + std::to_string(meter) +
                        " t=" + std::to_string(when);
                    const auto run = [&](bool restore) {
                        const auto fighter = character("parasoul");
                        m.fighters[side] = {fighter, fighter, fighter};
                        m.fighters[1-side] = {character(opponent)};
                        m.locked_colors[side] = {0, 0, 0};
                        m.locked_colors[1-side] = {0};
                        m.practice_keys_held = m.practice_keys_previous = m.practice_attack_edges = {};
                        m.next_effect_id = 1;
                        m.practice_stage_tick = 0;
                        m.training_rng_state = 1; m.training_random.seed(1);
                        m.online_competitive = true;
                        m.online_rules.emplace().teams[side].assists = {0, 0, 1};
                        m.practice_starts[side] = right ? 1500.f : 2250.f;
                        m.practice_starts[1-side] = m.practice_starts[side] + (right ? 95.f : -95.f);
                        m.reset_practice();
                        m.practice_presentation = {};
                        auto& point = m.practice_players[side];
                        const auto& team = m.practice_teams[side];
                        point.set_meter(float(meter));
                        std::vector<std::uint64_t> checksums;
                        const unsigned count = accepted ? when + 45 : regular ? when + 4 : when + 1;
                        const unsigned back = right ? 1u : 2u, forward = right ? 2u : 1u;
                        const unsigned chord = slot == 1 ? 32u | 256u : 64u | 512u;
                        float paid = 0;
                        for (unsigned tick = 0; tick < count; ++tick) {
                            if (restore && (tick + 1 == when || tick == when + 7 || tick == when + 20 ||
                                            (!accepted && tick == when + 2))) {
                                const auto saved = m.capture_netplay_state();
                                const auto checksum = Menu::online_state_checksum(saved);
                                for (unsigned prediction = 0; prediction < 3; ++prediction) {
                                    m.practice_keys_held = {prediction ? 2u : 18u, prediction ? 5u : 129u};
                                    m.practice_tick();
                                }
                                m.load_netplay_state(saved);
                                check(Menu::online_state_checksum(m.capture_netplay_state()) == checksum,
                                      "Counter restore checkpoint " + label);
                            }
                            float before = 0;
                            if (tick == when) {
                                check(m.hud_stats[1-side].total_blocks == 1 && m.hud_stats[side].life == 15500,
                                      "Counter requires a real, undamaged block " + label);
                                check(point.blockstun && point.guard_stance == (crouch ?
                                      Menu::PracticeFighter::GuardStance::crouching :
                                      Menu::PracticeFighter::GuardStance::standing), "Counter guard stance " + label);
                                check(point.hit_stop == (when == last_stop ? 1u : 0u),
                                      "Counter hitstop boundary " + label);
                                before = point.exact_meter();
                                check(before > float(meter) && ((before >= 100.f) == (meter == 100)),
                                      "Blocked jab earned actual meter " + label);
                                check(!team.tag && !team.assist && team.active_slot == 0,
                                      "Counter starts from the original point " + label);
                            }
                            const float handoff_x = point.practice_x;
                            const float handoff_world_y = point.jump_height + m.practice_floor;
                            m.practice_keys_held[side] = tick < when ? back | (crouch ? 4u : 0u) :
                                tick == when ? forward | chord : 0u;
                            m.practice_keys_held[1-side] = tick == 4 ? 16u : 0u;
                            m.practice_tick();
                            check(!team.assist && (!team.tag || team.tag->kind == (regular ?
                                  Menu::PracticeTag::Kind::regular : Menu::PracticeTag::Kind::guard)),
                                  "Counter does not substitute another team action " + label);
                            if (tick == when) {
                                paid = before - (accepted ? 100.f : 0.f);
                                check(point.exact_meter() == paid, "Counter exact debit/rejection " + label);
                                check(regular ? (!team.tag && team.active_slot == slot) :
                                      (bool(team.tag) == accepted && (!team.tag || team.tag->incoming.slot == slot)),
                                      "Counter pending slot/rejection " + label);
                                if (regular) {
                                    // 005A6A90 exchanges existing actors in-stage. The
                                    // outgoing TagOut now lives in the retained bank.
                                    const auto& outgoing=team.regular_departures[0];
                                    check(!point.blockstun && point.guard_phase == Menu::PracticeFighter::GuardPhase::none &&
                                          outgoing && outgoing->playback.value(0x1b)==0.f &&
                                          outgoing->playback.value(0x93)==float(slot) && outgoing->playback.value(0x94)==1.f &&
                                          m.parasoul_assets.names[outgoing->playback.move].rfind("TagOut",0)==0,
                                          "Expired guard selects ordinary TagOut without counter debit " + label);
                                }
                            }
                            if (accepted && tick >= when && tick < when + 15) {
                                check(team.tag && team.tag->incoming.slot == slot && team.active_slot == 0,
                                      "Counter remains pending until handoff " + label);
                                check(point.exact_meter() == paid, "Counter does not charge twice " + label);
                            }
                            if (accepted && tick >= when + 15)
                                check(team.active_slot == slot, "Counter activates the requested reserve " + label);
                            if (accepted && tick == when + 15) {
                                check(point.sequel_entry && point.sequel_entry->x == float(int(handoff_x)) &&
                                      point.sequel_entry->value(0x1f) == float(int(handoff_x)) &&
                                      point.sequel_entry->value(0x20) == float(int(handoff_world_y)),
                                      "Counter inherits the original integer stage origin " + label);
                            }
                            if (!accepted && !regular)
                                check(!team.tag && team.active_slot == 0, "Expired guard cannot queue a counter " + label);
                            if (regular && tick >= when)
                                check(!team.tag && team.active_slot == slot && team.regular_departures[0] &&
                                      point.exact_meter() == paid,
                                      "Regular tag retains its outgoing actor and does not charge counter meter " + label);
                            auto snapshot=std::make_unique<Menu::NetplayState>(m.capture_netplay_state());
                            checksums.push_back(Menu::online_state_checksum(*snapshot));
                        }
                        if (accepted) {
                            check(!point.sequel_entry && point.parasoul && point.parasoul->move == 209 + slot,
                                  "Counter reaches the configured Napalm Shot " + label);
                            check(point.exact_meter() == paid + 2.5f,
                                  "Incoming Shot earns its original first-record meter " + label);
                        }
                        return checksums;
                    };
                    const auto uninterrupted = run(false);
                    check(run(true) == uninterrupted, "Counter restored replay differs " + label);
                    ++controls;
                }
            }
    std::cout << "Parasoul counter deadline: " << contexts << " contexts, " << controls
              << " paired controls and restored replays passed\n";
}

void commands(Menu& menu, bool facing) {
    constexpr unsigned normals[][6] = {{112,117,122,115,119,125}, {126,128,130,127,129,131}, {132,135,159,133,136,160}};
    for (unsigned stance=0; stance<3; ++stance) for (unsigned button=0; button<6; ++button) {
        Menu::PracticeFighter fighter;
        auto& actor=fighter.parasoul.emplace(); actor.facing_right=facing;
        fighter.practice_x=800;
        if (stance==2) { actor.start(97); actor.state.variables[0x3b]=2.0f; fighter.jump_height=450; }
        const auto tick=[&](unsigned buttons) {
            fighter.practice_down=stance==1;
            fighter.pressed_punches=buttons&7u; fighter.pressed_kicks=buttons>>3;
            fighter.held_attack_buttons=buttons;
            menu.tick_parasoul(fighter,facing?1500.0f:100.0f,0,1700,facing);
        };
        tick(1u<<button);
        check(actor.move==normals[stance][button], "Normal entry stance="+std::to_string(stance)+" button="+std::to_string(button)+" got="+std::to_string(actor.move));
        bool hit=actor.hit!=nullptr;
        for (unsigned i=0;i<240 && actor.attacking();++i) { tick(0); hit|=actor.hit!=nullptr; }
        check(!actor.attacking(), "Normal completes recovery");
        // Check body hit data for ground normals; spawned child combat is a later milestone.
        if (stance!=2 && !(stance==1 && button==1)) check(hit,"Normal exposes original hit descriptor stance="+std::to_string(stance)+" button="+std::to_string(button));
    }
}
void training(Menu& menu) {
    auto id=[](std::string_view name) { return int(std::find(roster.begin(),roster.end(),name)-roster.begin()); };
    menu.load_movement_frames(); menu.load_cerebella(); menu.load_peacock();
    menu.practice_width=1700; menu.practice_height=900; menu.practice_floor=145; menu.practice_starts={760,878};
    for (auto name:{"parasoul","filia","cerebella","peacock"}) { const int n=id(name); menu.palettes[n].push_back({0,skullgirls::CharacterAssets(menu.game_data,name).read_default_palette()}); }
    for (auto partner:{"parasoul","filia","cerebella","peacock"}) {
        menu.fighters[0]={id("parasoul")}; menu.fighters[1]={id(partner)};
        for(auto& colors:menu.locked_colors) colors={0};
        menu.prepare_practice_bitmaps(); menu.reset_practice();
        menu.start_practice_intro();
        check(menu.practice_presentation.phase == Menu::PracticePresentation::Phase::intro, "Parasoul starts intro");
        for (unsigned i=0; i<600 && menu.practice_presentation.phase != Menu::PracticePresentation::Phase::none; ++i) menu.practice_tick();
        check(menu.practice_presentation.phase == Menu::PracticePresentation::Phase::none && menu.practice_players[0].parasoul->move == 20, "Intro returns to idle");
        check(menu.practice_slot_playable(0,0),"Parasoul is playable");
        Gdiplus::Bitmap canvas(640,480,PixelFormat32bppARGB); Gdiplus::Graphics dc(&canvas);
        dc.Clear(Gdiplus::Color::Transparent);
        menu.draw_practice_frame(dc,0,2,320,410,false,false);
        bool painted=false;
        for(int y=20;y<440;y+=12) for(int x=120;x<520;x+=12) { Gdiplus::Color pixel; canvas.GetPixel(x,y,&pixel); painted|=pixel.GetAlpha()!=0; }
        check(painted,"Parasoul renders using her own palette and sprites");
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
        check(menu.hud_stats[0].blocked_hits && !menu.hud_stats[0].damage, "Parasoul jab can be guarded");
        menu.training_options.pop_back();
        menu.reset_practice(); menu.practice_key('A',true); menu.practice_tick(); menu.practice_key('A',false);
        const unsigned saved=menu.practice_players[0].parasoul->move;
        menu.save_or_restore_practice(false); menu.practice_tick(); menu.reset_practice(); menu.save_or_restore_practice(true);
        check(menu.practice_players[0].parasoul && menu.practice_players[0].parasoul->move==saved,"Practice state restores Parasoul playback");
    }
}
void movement_and_defense(Menu& menu) {
    for (const bool facing : {false, true}) {
        Menu::PracticeFighter fighter;
        fighter.practice_x = 800;
        auto& actor = fighter.parasoul.emplace(); actor.facing_right = facing;
        fighter.practice_right = facing; fighter.practice_left = !facing;
        for (unsigned i=0; i<20; ++i) menu.tick_parasoul(fighter, facing ? 1500 : 100, 0, 1700, facing);
        check(facing ? fighter.practice_x > 800 : fighter.practice_x < 800, "Walk moves in facing direction");
        fighter.practice_left = fighter.practice_right = false;
        fighter.practice_up = true;
        bool rose = false;
        for (unsigned i=0; i<120; ++i) {
            menu.tick_parasoul(fighter, facing ? 1500 : 100, 0, 1700, facing);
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
        check(fighter.parasoul->move==(stance==2?427u:stance==1?421u:412u), "Pushblock selects Parasoul stance");
        for (unsigned i=0;i<100;++i) menu.tick_parasoul(fighter,1500,0,1700,true);
        check(!fighter.blockstun && fighter.guard_phase==Menu::PracticeFighter::GuardPhase::none,"Pushblock recovers");
    }
    for (bool air : {false,true}) {
        menu.reset_practice(); auto& fighter=menu.practice_players[0];
        fighter.hurt_group=skullgirls::air_mid; fighter.burst_available=true;
        fighter.jump_height=air?450.0f:0.0f; fighter.pressed_punches=1;
        menu.advance_training_bursts();
        check(fighter.parasoul->move==439,"Burst uses Parasoul move");
        for(unsigned i=0;i<300;++i) menu.tick_parasoul(fighter,1500,0,1700,true);
        check(!fighter.burst_ticks && !fighter.burst_fall_tick && fighter.jump_height==0 && fighter.parasoul->move==20,"Burst lands and returns to idle air="+std::to_string(air)+" move="+std::to_string(fighter.parasoul->move)+" height="+std::to_string(fighter.jump_height)+" burst="+std::to_string(fighter.burst_ticks)+" fall="+std::to_string(fighter.burst_fall_tick));
    }
}
void specials(Menu& menu, bool facing) {
    const auto ready=[&](bool air=false) {
        Menu::PracticeFighter f; f.practice_x=800;f.parasoul.emplace().facing_right=facing;
        if(air){f.jump_height=450;f.parasoul->start(97);f.parasoul->state.variables[0x3b]=2.0f;}
        return f;
    };
    const auto tick=[&](Menu::PracticeFighter& f,unsigned dir,unsigned buttons=0) {
        constexpr unsigned mirror[]{4,3,2,1,0,7,6,5,8};if(!facing)dir=mirror[dir];
        f.practice_left=dir>=3 && dir<=5;f.practice_right=dir==0 || dir==1 || dir==7;
        f.practice_down=dir>=1 && dir<=3;f.practice_up=dir>=5 && dir<=7;
        f.pressed_punches=buttons&7;f.pressed_kicks=buttons>>3;f.held_attack_buttons=buttons;
        menu.tick_parasoul(f,facing?1500:100,0,1700,facing);
    };
    const auto finishes=[&](Menu::PracticeFighter& f,unsigned entry) {
        for(unsigned i=0;i<700 && f.parasoul->attacking();++i)tick(f,8);
        check(!f.parasoul->attacking(),"Recovery "+menu.parasoul_assets.names[entry]+" stuck="+std::to_string(f.parasoul->move));
    };
    struct Command { std::initializer_list<unsigned> motion;unsigned buttons,move,cost;bool air=false; };
    for(const auto& c : {Command{{2,3,4},8,189,0},{{2,3,4},16,189,0},{{2,3,4},32,189,0},
        {{2,3,4},8,201,0,true},{{2,3,4},16,201,0,true},{{2,3,4},32,201,0,true},
        {{2,1,0},3,220,1},{{2,1,0},24,224,1},{{2,3,4},3,221,3},
        {{2,1,0},18,229,1},{{2,1,0},36,229,1},{{8},9,165,0},{{8},9,174,0,true}}) {
        auto f=ready(c.air);
        for(auto i=c.motion.begin();i!=c.motion.end();++i)tick(f,*i,i+1==c.motion.end()?c.buttons:0);
        check(f.parasoul->move==c.move,"Command "+menu.parasoul_assets.names[c.move]+" got="+menu.parasoul_assets.names[f.parasoul->move]);
        if(c.cost)for(unsigned i=0;i<60&&f.tension==5;++i)tick(f,8);
        check(f.tension==5-c.cost,"Command meter cost");finishes(f,c.move);
        if(c.cost){auto empty=ready(c.air);empty.tension=c.cost-1;for(auto i=c.motion.begin();i!=c.motion.end();++i)tick(empty,*i,i+1==c.motion.end()?c.buttons:0);check(empty.parasoul->move!=c.move && empty.tension==c.cost-1,"Insufficient meter rejects command");}
    }
    for(unsigned charge : {10u,40u}) for(unsigned strength=0;strength<3;++strength) for(unsigned kind=0;kind<3;++kind) {
        auto f=ready();
        for(unsigned i=0;i<charge;++i)tick(f,kind==1?2:4);
        tick(f,kind==1?6:0,(kind?8u:1u)<<strength);
        const unsigned expected=kind==0?210+strength:kind==1?183+strength:215+strength;
        check((f.parasoul->move==expected || (!kind && expected==210 && f.parasoul->move==213))==(charge==40),
            "Charge command "+menu.parasoul_assets.names[expected]+" duration="+std::to_string(charge)+" got="+menu.parasoul_assets.names[f.parasoul->move]);
        finishes(f,expected);
    }
}
void teams(Menu& menu) {
    const auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    menu.fighters[0]={id("filia"),id("parasoul"),id("cerebella")};
    menu.fighters[1]={id("parasoul")};
    menu.locked_colors[0]={0,0,0}; menu.locked_colors[1]={0};
    menu.reset_practice();
    for(unsigned ref:{1012u,1013u,1014u,119u,134u,135u,150u,153u,176u,180u,113u}) {
        auto pose=menu.parasoul_team_pose(ref);
        check(pose>1 && menu.parasoul_frames.at(pose).width,"Parasoul team travel visible");
    }
    menu.begin_practice_tag(0,1,Menu::PracticeTag::Kind::regular);
    for(unsigned i=0;i<300 && menu.practice_teams[0].tag;++i) menu.practice_tick();
    check(menu.practice_teams[0].active_slot==1 && menu.practice_players[0].parasoul,"Tag activates Parasoul playback");
    menu.begin_practice_tag(0,2,Menu::PracticeTag::Kind::regular);
    for(unsigned i=0;i<300 && menu.practice_teams[0].tag;++i) menu.practice_tick();
    check(menu.practice_teams[0].active_slot==2 && menu.practice_players[0].cerebella,"Parasoul tags out into Cerebella");
    menu.reset_practice();
    menu.practice_key('A',true); menu.practice_key('X',true); menu.practice_tick();
    menu.practice_key('A',false); menu.practice_key('X',false);
    auto& team=menu.practice_teams[0];
    check(team.assist && team.assist->fighter.parasoul,"Parasoul assist has own playback");
    bool acted=false;
    for(unsigned i=0;i<400 && team.assist;++i) { menu.practice_tick(); acted |= team.assist && team.assist->phase==Menu::PracticeAssist::Phase::acting; }
    check(acted && !team.assist,"Parasoul assist acts and exits");
}
void combat(Menu& menu) {
    const auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    menu.fighters[0]={id("parasoul")};menu.fighters[1]={id("filia")};menu.locked_colors[0]=menu.locked_colors[1]={0};
    for(bool facing : {false,true})for(unsigned move : {112u,117u,128u,160u,184u,185u,210u,211u,212u,217u,220u,221u,224u,165u,174u}) {
        menu.practice_starts={facing?760.0f:940.0f,facing?878.0f:822.0f};
        menu.reset_practice();auto& f=menu.practice_players[0];auto& target=menu.practice_players[1];
        f.parasoul->facing_right=facing;f.parasoul->start(move);++f.attack_instance;
        const bool air=move==174 || move==160;
        if(air){f.jump_height=target.jump_height=450;f.parasoul->state.variables[0x3b]=2.0f;}
        unsigned damage=0;bool captured=false;
        for(unsigned i=0;i<800;++i){menu.practice_tick();damage=std::max(damage,menu.hud_stats[0].damage);captured|=target.throw_phase==Menu::PracticeFighter::ThrowPhase::grabbed;}
        check(damage>0,"Combat "+menu.parasoul_assets.names[move]+" facing="+std::to_string(facing)+" captured="+std::to_string(captured));
        if(move==165 || move==174 || move==217)check(captured && target.throw_phase!=Menu::PracticeFighter::ThrowPhase::grabbed,"Throw captures and releases");
        check(!f.parasoul->attacking(),"Combat recovery "+menu.parasoul_assets.names[move]);
    }
    for(bool facing : {false,true}) {
        menu.practice_starts={facing?600.0f:1100.0f,facing?1000.0f:700.0f};
        menu.reset_practice();auto& f=menu.practice_players[0];auto& target=menu.practice_players[1];
        f.parasoul->facing_right=facing;f.parasoul->start(210);++f.attack_instance;
        bool tear=false;float tear_x=0,tear_y=0;
        for(unsigned i=0;i<180 && !tear;++i) {
            menu.practice_tick();
            for(const auto&e:menu.practice_effects)if(e.table==&menu.parasoul_assets.children[34] && e.alive && (e.move==2 || e.move==9)) {tear=true;tear_x=e.x;tear_y=e.y;}
        }
        check(tear,"Shot leaves a set tear after contact");
        for(unsigned i=0;i<30;++i)menu.practice_tick();
        check(std::any_of(menu.practice_effects.begin(),menu.practice_effects.end(),[&](const auto&e){return e.table==&menu.parasoul_assets.children[34] && (e.move==2 || e.move==9);}),"Unignited tear persists independently");
        menu.save_or_restore_practice(false);const auto count=menu.practice_effects.size();
        menu.practice_effects.clear();menu.save_or_restore_practice(true);
        check(menu.practice_effects.size()==count,"Save restores set tears");
        target.practice_x=tear_x;target.jump_height=std::max(0.0f,tear_y-120);target.jump_velocity=0;
        target.hurt_group=-1;target.hurt_hold=target.hit_stop=0;
        f.parasoul->start(183);++f.attack_instance;
        menu.hud_stats[0].hits=menu.hud_stats[0].damage=0;bool ignited=false;
        for(unsigned i=0;i<120;++i){menu.practice_tick();for(const auto&e:menu.practice_effects)if(e.table==&menu.parasoul_assets.children[34] && e.hit)ignited=true;}
        check(ignited && menu.hud_stats[0].hits>0,"Napalm Quake ignites tear: ignited="+std::to_string(ignited)+" hits="+std::to_string(menu.hud_stats[0].hits));
    }
    menu.reset_practice();menu.practice_players[0].parasoul->start(186);
    bool tossed=false,set=false;
    for(unsigned i=0;i<200;++i){menu.practice_tick();for(const auto&e:menu.practice_effects){tossed|=e.table==&menu.parasoul_assets.children[33];set|=e.table==&menu.parasoul_assets.children[34];}}
    check(tossed && set,"Napalm Toss arcs into a persistent tear");
    menu.fighters[1]={id("parasoul")};menu.reset_practice();
    menu.practice_players[0].practice_x=600;menu.practice_players[1].practice_x=1100;
    menu.practice_players[0].parasoul->start(216);
    for(unsigned i=0;i<15;++i)menu.practice_tick();
    menu.practice_players[1].parasoul->facing_right=false;menu.practice_players[1].parasoul->start(210);
    bool intercepted=false;
    for(unsigned i=0;i<180;++i){menu.practice_tick();for(const auto&e:menu.practice_effects)if(e.table==&menu.parasoul_assets.children[44])intercepted|=e.value(6)!=0;}
    check(intercepted && !menu.hud_stats[1].damage,"Egret Dive intercepts an incoming Napalm Shot");
}
void throw_victim(Menu& menu) {
    auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    menu.fighters[0]={id("filia")}; menu.fighters[1]={id("parasoul")};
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
            check(defender.sprite() < menu.parasoul_frames.size(), "Throw victim uses Parasoul sprite references");
        }
        check(tech ? teched && !menu.hud_stats[0].damage : captured, "Parasoul throw victim/tech outcome tech="+std::to_string(tech)+" captured="+std::to_string(captured)+" teched="+std::to_string(teched)+" damage="+std::to_string(menu.hud_stats[0].damage));
        check(menu.practice_players[1].throw_phase==Menu::PracticeFighter::ThrowPhase::none, "Parasoul throw victim recovers");
        menu.training_options.pop_back();
    }
}
void egret_camera(Menu& menu) {
    const float width=menu.practice_width;
    menu.practice_width=4000;
    for (bool facing:{false,true}) {
        menu.reset_practice();
        auto& fighter=menu.practice_players[0];
        fighter.practice_x=facing?2200.0f:2300.0f;
        menu.practice_players[1].practice_x=facing?2320.0f:2180.0f;
        menu.update_practice_camera(true);
        fighter.parasoul->facing_right=facing;
        fighter.parasoul->start(215);++fighter.attack_instance;
        for(unsigned i=0;i<12;++i)menu.practice_tick();
        auto egret=std::find_if(menu.practice_effects.begin(),menu.practice_effects.end(),[&](const auto& e){
            return e.root==&menu.parasoul_assets && e.table==&menu.parasoul_assets.children[42];
        });
        check(egret!=menu.practice_effects.end(),"Egret Call spawns its soldier");
        auto view=menu.practice_viewport();
        check(egret->x>=view.left && egret->x<=view.right,"Egret enters the visible camera in both facings");
        check(egret->pose>1 && menu.parasoul_frames.at(egret->pose).width,"Egret has visible soldier artwork");
        menu.practice_camera_center-=300;
        menu.practice_camera_zoom=0.5f;
        view=menu.practice_viewport();
        menu.advance_practice_effects(false);
        check(std::abs(egret->value(0x0f)-view.left)<0.01f &&
              egret->value(0x10)==view.right,"Egret camera bounds refresh during pan and zoom");
    }
    menu.practice_width=width;menu.reset_practice();
}
void portrait_transparency(Menu& menu) {
    skullgirls::SpriteArchive ui(menu.game_data/"ui.gfs"), foits(menu.game_data/"characters-foits.gfs");
    const auto layer=[&](const char* suffix) {
        return skullgirls::read_hud_portrait_layer(ui.read(std::string("ui/palettized_hud_art/character_parasoul_")+suffix+".pcx"));
    };
    const auto colors=layer("colors"), shade=layer("shade"), lines=layer("lines");
    const auto map=skullgirls::read_hud_palette_map(foits.read("characters/parasoul.foit"));
    const auto palette=skullgirls::CharacterAssets(menu.game_data,"parasoul").read_default_palette();
    const auto pixels=skullgirls::colorize_hud_portrait(colors,shade,lines,palette,map);
    const auto hair=pixels.at(370*colors.width+150);
    check(map[4]==2 && (hair>>24)>=250 && ((hair>>16)&255)>(hair&255),
        "Parasoul red hair stays opaque instead of exposing the portrait background");
    check(pixels.front()==0,"Parasoul portrait background stays transparent");
}
void napalm_clashes(Menu& menu) {
    const auto id=int(std::find(roster.begin(),roster.end(),std::string_view("parasoul"))-roster.begin());
    menu.fighters[0]=menu.fighters[1]={id};
    menu.locked_colors[0]=menu.locked_colors[1]={0};
    menu.practice_width=3750;menu.practice_height=2000;menu.practice_floor=64;
    for(bool reversed:{false,true})for(bool delayEarlyShot:{false,true}) {
        menu.practice_starts=reversed?std::array<float,2>{2375,1375}:std::array<float,2>{1375,2375};
        menu.practice_keys_previous={};menu.practice_keys_held={};menu.practice_attack_edges={};
        menu.reset_practice();
        menu.practice_presentation={};
        std::array<bool,2> launched{},set{};
        for(int t=0;t<6;++t)menu.practice_tick();
        const unsigned delayedSide=reversed?0u:1u;
        for(unsigned side=0;side<2;++side) {
            auto& fighter=menu.practice_players[side];
            const bool right=(side==0)!=reversed;
            fighter.set_meter(0);
            fighter.parasoul->facing_right=right;
            if(!delayEarlyShot||side!=delayedSide){
                fighter.parasoul->start(210);
                ++fighter.attack_instance;
            }
        }
        std::array<int,2> contact{-1,-1};
        for(unsigned tick=0;tick<130;++tick) {
            if(delayEarlyShot&&tick==7){
                auto& fighter=menu.practice_players[delayedSide];
                fighter.parasoul->start(210);
                ++fighter.attack_instance;
            }
            menu.practice_tick();
            for(const auto& effect:menu.practice_effects)if(effect.alive) {
                if(effect.table==&menu.parasoul_assets.children[34] && (effect.move==2 || effect.move==9))
                    set[effect.side]=true;
                if(effect.table!=&menu.parasoul_assets.children[32])continue;
                launched[effect.side]=true;
                if(effect.value(6)!=0) {
                    check(contact[effect.side]<0 && effect.value(3)==1 && effect.value(1)==1 &&
                          effect.contacted_helper(effect.state.last_contact_id),"Both directed shot contacts occur once");
                    contact[effect.side]=int(tick);
                }
            }
        }
        check(launched[0]&&launched[1]&&set[0]&&set[1],"Clashing Napalm Shots both set tears");
        check(contact[0]==(delayEarlyShot?36:32) && contact[0]==contact[1],"Light shots collide on their first overlap");
        for(unsigned side=0;side<2;++side)
            check(!menu.hud_stats[side].damage && !menu.hud_stats[side].hits &&
                  menu.practice_players[side].exact_meter()==2.5f,"A shot clash never awards a fighter hit");
    }
}
void projectile_regressions(Menu& menu) {
    const auto id=[](std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());};
    menu.fighters[0]={id("parasoul")};menu.fighters[1]={id("filia")};menu.locked_colors[0]=menu.locked_colors[1]={0};
    const auto visible = [&](const skullgirls::FoitEffectPlayback& effect) {
        return effect.alive && effect.pose>1 && effect.pose<menu.parasoul_frames.size() &&
            menu.parasoul_frames[effect.pose].width && effect.value(0xa4)>0 && effect.value(0xa5)>0 && effect.value(0xa6)>0;
    };
    const auto rendered = [&](const skullgirls::FoitEffectPlayback& effect) {
        Gdiplus::Bitmap canvas(1024,1024,PixelFormat32bppARGB);Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color::Transparent);
        dc.TranslateTransform(512,512);dc.ScaleTransform(effect.value(0xa4),effect.value(0xa5));
        menu.draw_practice_frame(dc,0,effect.pose,0,0,!effect.facing_right,false,{},effect.value(0xa6));
        for(int y=0;y<1024;y+=8)for(int x=0;x<1024;x+=8){Gdiplus::Color pixel;canvas.GetPixel(x,y,&pixel);if(pixel.GetAlpha())return true;}
        return false;
    };
    for(bool facing:{false,true})for(const auto& spec : {std::pair{210u,32u},{211u,32u},{212u,32u},{186u,33u},{187u,33u},{188u,33u}}) {
        menu.reset_practice();auto& f=menu.practice_players[0];f.practice_x=facing?300.0f:1400.0f;
        menu.practice_players[1].practice_x=facing?1550.0f:150.0f;
        f.parasoul->facing_right=facing;f.parasoul->start(spec.first);++f.attack_instance;
        bool painted=false;unsigned first=0;
        for(unsigned t=0;t<200 && !painted;++t){menu.practice_tick();for(const auto& effect:menu.practice_effects)
            if(effect.root==&menu.parasoul_assets && effect.table==&menu.parasoul_assets.children[spec.second] && visible(effect)){
                painted=rendered(effect);first=t;break;
            }}
        check(painted,"Visible projectile artwork "+menu.parasoul_assets.names[spec.first]+" facing="+std::to_string(facing));
        check(first>0 && first<100,"Projectile respects the move's startup");
    }

    for(bool facing:{false,true}) {
        menu.practice_starts={facing?300.0f:1400.0f,facing?1600.0f:100.0f};
        menu.reset_practice();auto& f=menu.practice_players[0];f.parasoul->facing_right=facing;f.parasoul->start(210);++f.attack_instance;
        std::uint64_t shot=0;float start=0,height=0;unsigned launch=0;bool travelled=false,independent=false;
        for(unsigned t=0;t<60;++t){menu.practice_tick();for(const auto& e:menu.practice_effects)if(e.table==&menu.parasoul_assets.children[32] && e.move==5){
            if(!shot){shot=e.entity_id;start=e.x;height=e.y;launch=t;}
            if(e.entity_id==shot && t==launch+10){check(std::abs((e.x-start)*(facing?1:-1)-240)<0.1f && e.y==height,"Light Napalm Shot travels straight at 24 units/tick");travelled=true;}
            independent|=!f.parasoul->attacking();
        }}
        check(travelled && independent,"Napalm Shot stays active after owner recovery");
        menu.practice_starts={facing?300.0f:1400.0f,facing?1600.0f:100.0f};
        menu.reset_practice();f.parasoul->facing_right=facing;
        f.parasoul->start(211);++f.attack_instance;bool down=false,bounced=false;float previous=10000;
        for(unsigned t=0;t<80;++t){menu.practice_tick();for(const auto&e:menu.practice_effects)if(e.table==&menu.parasoul_assets.children[32] && e.move==6){
            down|=e.value(0x9f)<0 && e.y<previous;bounced|=down && e.value(0x9f)>0;previous=e.y;
        }}
        check(down && bounced,"Medium Napalm Shot uses its downward trajectory and floor bounce");
    }
    // An unheld medium toss sets in the air on its default countdown.
    menu.reset_practice();menu.practice_players[0].parasoul->start(187);bool set=false,expired=false;
    for(unsigned t=0;t<350;++t){menu.practice_tick();for(const auto&e:menu.practice_effects)if(e.table==&menu.parasoul_assets.children[34]){
        set|=e.move==2;expired|=set && e.move>=3;
    }}
    check(set && expired,"Set tears expire/ignite on their authored timer");

}

void ignition(Menu& m) {
    m.load_movement_frames();
    m.local_versus=true;m.practice_width=3750;m.practice_height=2000;
    m.locked_colors[0]=m.locked_colors[1]={0};
    const auto& bank=m.parasoul_assets.children;
    const auto fighter=[](std::string_view n){return int(std::find(roster.begin(),roster.end(),n)-roster.begin());};
    std::cout.precision(9);
    for(unsigned side:{0u,1u})for(bool right:{true,false})for(int setup=0;setup<3;++setup) {
        const float sign=right?1.f:-1.f;
        const unsigned back=right?1u:2u;
        m.fighters[side]={fighter("parasoul")};m.fighters[1-side]={fighter("filia")};
        m.practice_floor=side?145.f:64.f;
        m.practice_starts[side]=right?1400.f:2350.f;
        m.practice_starts[1-side]=m.practice_starts[side]+900*sign;
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& f=m.practice_players[side];auto& a=*f.parasoul;a.facing_right=right;
        for(int t=0;t<6;++t)m.practice_tick();
        // Tap LK to set a ground tear, release on 23 for an air tear,
        // or tap twice with a 50-tick gap to test a chain reaction.
        const auto toss=[&](int t) {
            return t==-2?4u:t==-1?back|4u:t==0?back|128u:setup==1 && t<23?128u:0u;
        };
        for(int t=-2;t<=(setup==2?96:47);++t) {
            m.practice_keys_held[side]=toss(t<48?t:t-50);
            m.practice_tick();
        }
        std::vector<std::uint64_t> tears;
        for(const auto& e:m.practice_effects)if(e.table==&bank[34]) {
            check(e.move==(setup==1?2u:9u),"Expected a live set tear");
            tears.push_back(e.entity_id);
        }
        check(tears.size()==(setup==2?2u:1u),"Wrong set tear count");
        const auto start=m.capture_practice_state();
        // Keys 1..3 select a charged shot, 4 selects light Quake.
        for(unsigned key:{16u,32u,64u,128u,256u,512u,20u,36u,68u,132u,260u,516u,1u,2u,3u,4u}) {
            if(setup==2 && key!=16 && key!=2 && key!=4)continue;
            const auto run=[&](bool emit) {
                m.load_practice_state(start);
                const auto find=[&](unsigned id)->const skullgirls::FoitEffectPlayback& {
                    const auto i=std::find_if(m.practice_effects.begin(),m.practice_effects.end(),
                        [&](const auto& e){return e.entity_id==tears[id];});
                    check(i!=m.practice_effects.end(),"Set tear disappeared before ignition");return *i;
                };
                std::array<int,4> result{-1,0,-1,0};
                if(emit)for(unsigned id=0;id<tears.size();++id) {
                    const auto& e=find(id);
                    std::cout<<"S "<<side<<' '<<right<<' '<<setup<<' '<<key<<' '<<id<<' '
                             <<e.move<<' '<<e.record<<' '<<e.ticks<<' '<<e.pose<<' '<<e.x<<' '<<e.y
                             <<' '<<e.value(0xae)<<' '<<e.value(0x80)<<' '<<e.value(0x86)<<' '<<e.value(0x7c)<<'\n';
                }
                for(int t=0;t<90;++t) {
                    if(key>4)m.practice_keys_held[side]=t==0?key:key&4u;
                    else if(key==4)m.practice_keys_held[side]=t<40?4u:t==40?8u|128u:0u;
                    else m.practice_keys_held[side]=t<40?back|4:t==40?(3-back)|(16u<<(key-1)):0u;
                    m.practice_tick();
                    for(unsigned id=0;id<tears.size();++id) {
                        if(result[id*2]>=0)continue;
                        const auto& e=find(id);
                        const auto& c=e.state.last_contact;
                        const float source=c?c->variables[0x2f].value_or(0):0;
                        unsigned hash;std::memcpy(&hash,&source,4);
                        if(e.hit){result[id*2]=t;result[id*2+1]=int(e.hit->damage);}
                        if(emit)std::cout<<"I "<<id<<' '<<t<<' '<<f.practice_x<<' '<<f.jump_height<<' '
                            <<a.state.bits[17].value_or(false)<<' '<<e.value(6)<<' '<<hash<<' '
                            <<(c && c->bits[10].value_or(false))<<' '<<e.move<<' '<<e.record<<' '<<e.ticks<<' '
                            <<e.pose<<' '<<e.value(0xae)<<' '<<e.value(0xa8)<<' '<<e.value(0xa4)<<' '
                            <<(e.hit?e.hit->damage:0)<<'\n';
                    }
                }
                if(emit)std::cout<<"Z "<<result[0]<<' '<<result[1]<<' '<<result[2]<<' '<<result[3]<<'\n';
                return result;
            };
            const auto outcome=run(true);
            check(run(false)==outcome,"Set tear ignition changed on replay");
            if(setup==2) {
                const auto expected=key==16?std::array<int,4>{73,400,84,600}:
                                    key==2?std::array<int,4>{69,400,71,400}:std::array<int,4>{52,600,52,600};
                check(outcome==expected,"Wrong expiry, chain, shot or Quake on a second tear");
            } else {
                int tick=-1,damage=0;
                switch(key) {
                case 32:tick=21;damage=600;break;
                case 64:tick=30;damage=600;break;
                case 36:tick=22;damage=600;break;
                case 68:tick=27;damage=600;break;
                case 1:if(setup==1){tick=67;damage=400;}break;
                case 2:if(setup==0){tick=71;damage=400;}break;
                case 3:if(setup==1){tick=69;damage=400;}break;
                case 4:tick=52;damage=600;break;
                }
                check(outcome[0]==tick && outcome[1]==damage,"Wrong single tear ignition or damage");
            }
        }
    }
}

void toss_and_charge(Menu& menu) {
    const auto id=[](std::string_view n){return int(std::find(roster.begin(),roster.end(),n)-roster.begin());};
    menu.fighters[0]={id("parasoul")};menu.fighters[1]={id("filia")};
    menu.locked_colors[0]=menu.locked_colors[1]={0};
    menu.practice_width=3750;menu.practice_height=2000;menu.practice_floor=64;
    const auto& children=menu.parasoul_assets.children;
    for (bool right:{true,false}) {
        const float sign=right?1.f:-1.f;
        const unsigned back=right?1:2;
        const auto reset=[&](float start) {
            menu.practice_starts={start,start+sign*400};
            menu.practice_keys_held={};menu.practice_attack_edges={};menu.practice_keys_previous={};
            menu.reset_practice();menu.practice_presentation={};
            menu.practice_players[0].parasoul->facing_right=right;
            for(int i=0;i<6;++i)menu.practice_tick();
        };
        const float center=right?1600.f:2150.f;
        for(bool air:{false,true})for(unsigned k=0;k<3;++k)for(int release:{0,23,80}) {
            reset(center);
            auto& point=menu.practice_players[0];auto& actor=*point.parasoul;
            if(air){point.jump_height=450;actor.start(97);actor.state.variables[0x3b]=2;}
            const unsigned kick=128u<<k;
            const float vx=(air?std::array{5,13,24}:std::array{9,13,30})[k];
            const float vy=(air?std::array{-17,-7,-3}:std::array{13,39,31})[k];
            bool launched=false,set=false;int start=0;float x=0,y=0;
            for(int t=-2;t<90;++t) {
                menu.practice_keys_held[0]=t==-2?4:t==-1?back|4:t==0?back|kick:t<release?kick:0;
                menu.practice_tick();
                if(t==0)check(actor.move==(air?201u:189u),"Quarter circle back and kick selects Tear Toss");
                if(!air && t==45)check((point.practice_x-center)*sign==52,"Recovery moves forward in either facing");
                for(const auto& e:menu.practice_effects) {
                    if(e.table==&children[33] && !launched) {
                        launched=true;start=t;x=e.x;y=e.y;
                        check(e.value(0x9e)==vx && e.value(0x9f)==vy,"Toss starts at its authored velocity");
                        check((x-center)*sign==(air?(k?239:156):91),"Toss starts at the facing-relative hand");
                    } else if(e.table==&children[33] && t==start+6) {
                        const float expected=y+6*vy-15*children[33].initial_variables[0x36];
                        check((e.x-x)*sign==6*vx && std::abs(e.y-expected)<0.01f,"Six ticks of parabolic flight");
                    } else if(e.table==&children[34] && !set) {
                        set=true;
                        check(launched && t>start+6,"A tap does not immediately set the tear");
                        if(release==23) {
                            check(t==24 && (e.x-x)*sign==(release-start)*vx && e.y>0,"Button release sets the tear during flight");
                        } else if(k==0 || (k==1 && (air || release==80))) {
                            check(e.y==0,"Land subtracts the 30-unit collision offset exactly once");
                        } else if(k==1) {
                            check(t==start+36 && (e.x-x)*sign==35*vx && e.y>0,"Medium tap uses the original 35-tick timer");
                        } else {
                            check((e.x-center)*sign>750 && (e.x-center)*sign<950,"Heavy tear sets near the gameplay edge");
                        }
                    }
                }
            }
            check(launched&&set,"All six kick variants create a persistent tear");
        }
        for(bool corner:{false,true}) {
            const float start=corner?(right?3100.f:650.f):center;
            reset(start);
            auto& point=menu.practice_players[0];
            point.parasoul->start(217);++point.attack_instance;
            bool grabbed=false,released=false;float zoom=0;
            for(unsigned t=0;t<155;++t) {
                const auto expected=menu.practice_horizontal_motion(menu.parasoul_assets,point.practice_x,0,right,1);
                menu.practice_tick();
                if(!released)check(point.practice_x==expected.x,"Only the wall can displace Parasoul before the slam");
                for(const auto& e:menu.practice_effects)if(e.table==&children[45]) {
                    grabbed|=e.captured_target;
                    if(!released && e.move==6) {
                        released=true;zoom=menu.practice_camera_zoom;
                        check(grabbed&&!e.captured_target,"Egret slams and releases its captive");
                        check(e.value(13)>1 || e.capture_state.variables[13].value_or(0)<0,"Authored exit link triggers Slam");
                        check(menu.hud_stats[0].damage==500,"Egret grab and slam each deal damage once");
                    }
                }
                if(!released)check(std::abs(point.practice_x-start)<=(corner?0.f:right?1.f:2.f),
                    "Egret Charge keeps Parasoul near the starting position during the carry");
            }
            check(grabbed && released && (corner || zoom>0.97f),"Egret Charge reaches the correct edge after camera expansion");
        }
    }
}

// Each line describes a new pair. Release is the first tick without
// the kick held. Move 224 uses a forward motion and two kicks.
void projectile_trace(Menu& m) {
    load_combat_data(m,"filia");
    load_combat_data(m,"parasoul");
    const auto& children=m.parasoul_assets.children;
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.locked_colors[0]=m.locked_colors[1]={0};
    m.local_versus=true;
    std::cout.precision(9);
    std::string id, foe;
    unsigned side, right, move;
    float x, gap, vx, vy;
    int release, count;
    while(std::cin>>id) {
        check(bool(std::cin>>foe>>side>>right>>x>>gap>>move>>vx>>vy>>release>>count) &&
              (foe=="filia" || foe=="parasoul") && side<2 && right<2 &&
              ((move>=186 && move<=188) || (move>=198 && move<=200) || move==224) &&
              count>0 && count<=500,"Invalid projectile trial "+id);
        m.fighters[side]={character("parasoul")};
        m.fighters[1-side]={character(foe)};
        m.practice_starts[side]=x;
        m.practice_starts[1-side]=x+(right?gap:-gap);
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.practice_stage_tick=0;m.next_effect_id=1;
        m.reset_practice();m.practice_presentation={};
        auto& p=m.practice_players[side];
        auto& a=*p.parasoul;
        const auto& victim=m.practice_players[1-side];
        const auto& stats=m.hud_stats[side];
        for(int t=0;t<6;++t)m.practice_tick();
        const bool brigade=move==224, air=!brigade && move>=198;
        const unsigned direction=brigade==bool(right)?2u:1u;
        const unsigned buttons=brigade?384u:128u<<(move-(air?198:186));
        for(int t=-2;t<count;++t) {
            if(!t) {
                // Seed a fixed airborne state immediately before the
                // button edge. Both directions still use the input buffer.
                if(air) {
                    a.start(97);a.state.variables[0x3b]=2;
                    p.jump_height=450.5f;
                }
                a.state.variables[0x9e]=vx;
                a.state.variables[0x9f]=p.jump_velocity=vy;
            }
            m.practice_keys_held[side]=t==-2?4u:t==-1?4u|direction:t==0?direction|buttons:t<release?buttons:0u;
            m.practice_tick();
            if(t<0)continue;
            const auto view=m.practice_viewport(false);
            const auto& rx=victim.reaction_playback;
            std::cout<<"P "<<id<<' '<<t<<' '<<a.move<<' '<<a.record<<' '<<a.pose<<' '
                     <<p.practice_x<<' '<<p.jump_height<<' '<<a.value(0x9e)<<' '<<a.value(0x9f)<<' '
                     <<victim.practice_x<<' '<<victim.jump_height<<' '<<!victim.mirror(m.practice_facing_right(1-side))
                     <<' '<<m.practice_camera_center<<' '<<m.practice_boundary_center<<' '<<m.practice_camera_zoom
                     <<' '<<m.practice_camera_bottom<<' '<<view.left<<' '<<view.right
                     <<' '<<stats.total_hits<<' '<<stats.total_blocks<<' '<<victim.hit_stop
                     <<' '<<(rx?int(rx->move):-1)<<' '<<(rx?rx->value(0x9e):victim.recoil_x)
                     <<' '<<victim.jump_velocity<<' '<<p.exact_meter()<<'\n';
            for(const auto& e:m.practice_effects) {
                if(e.side!=side || e.root!=&m.parasoul_assets)continue;
                const int child=e.table==&children[33]?33:e.table==&children[34]?34:e.table==&children[60]?60:0;
                if(!child)continue;
                std::cout<<"E "<<id<<' '<<t<<' '<<child<<' '<<e.move<<' '<<e.record<<' '
                         <<e.x<<' '<<e.y<<' '<<e.value(0x9e)<<' '<<e.value(0x9f)<<' '<<e.value(0x8e)
                         <<' '<<e.value(0x36)<<' '<<e.value(0xaf)<<' '<<e.value(0x0d)
                         <<' '<<e.entity_id<<' '<<(e.hit?e.hit->damage:0)<<' '<<e.hit_resolved<<'\n';
            }
        }
    }
}
}
#ifdef _WIN32
int wmain(int argc, wchar_t** argv)
#else
int main(int argc, char** argv)
#endif
{
    const bool trace=argc==3 && std::filesystem::path(argv[2])=="--projectiles";
    const bool deadline=argc==3 && std::filesystem::path(argv[2])=="--counter-deadline";
    if(!trace && !deadline && argc!=2 && (argc!=3 || std::filesystem::path(argv[2])!="--ignition"))return 2;
    Gdiplus::GdiplusStartupInput input; ULONG_PTR graphics=0;
    if(Gdiplus::GdiplusStartup(&graphics,&input,nullptr)!=Gdiplus::Ok) return 2;
    int result=0;
    try { auto menu_storage = std::make_unique<Menu>(); auto& menu = *menu_storage; menu.game_data=argv[1];
        menu.controls_profile.migrate_preview_layout(); // This fixture presses the preview P2 keyboard bindings.
        if(deadline)counter_deadline(menu);
        else if(trace)projectile_trace(menu);
        else {
        menu.load_parasoul();
        check(menu.parasoul_assets.animations.size()==568 && menu.parasoul_frames[2].width,"Parasoul assets load");
        if(argc==3)ignition(menu);
        else {
            commands(menu,true); commands(menu,false); specials(menu,true);specials(menu,false); training(menu); movement_and_defense(menu); teams(menu); throw_victim(menu);combat(menu);projectile_regressions(menu);napalm_clashes(menu);egret_camera(menu);portrait_transparency(menu);
            toss_and_charge(menu);
            std::cout<<"Parasoul moves, projectiles, throws, and Training integration passed\n";
        }
        }
    } catch(const std::exception& e) { std::cerr<<e.what()<<'\n'; result=1; }
    Gdiplus::GdiplusShutdown(graphics); return result;
}
