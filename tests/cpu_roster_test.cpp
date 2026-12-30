// Original-script bots exercise the actual match host. This is a host soak,
// not a claim that every observed match equals a retail recording.
#define SKULLGIRLS_NO_MAIN
#include "../src/main_menu.cpp"
#include <iostream>
#include <iomanip>
#include <set>

namespace {
#include "combat_fixture.inc"
constexpr const char* names[]={"filia","cerebella","peacock","parasoul","msfortune","painwheel",
    "valentine","double","squigly","bigband","fukua","eliza","beowulf","robofortune","annie","umbrella","blackdahlia","marie"};
void require(bool condition,const std::string& message){if(!condition)throw std::runtime_error(message);}
void prepare(Menu& m,unsigned first,unsigned second,unsigned members,bool reverse,std::uint32_t seed) {
    m.local_versus=true;m.network_mode=false;m.training_options.clear();m.original_cpu.reset();
    m.versus_match={};
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.practice_starts=reverse?std::array<float,2>{2250,1500}:std::array<float,2>{1500,2250};
    for(unsigned side=0;side<2;++side) {
        m.fighters[side].clear();m.locked_colors[side].clear();
        for(unsigned slot=0;slot<members;++slot) {
            m.fighters[side].push_back(character(names[((side?second:first)+slot*5)%18]));
            m.locked_colors[side].push_back(0);
        }
    }
    // reset_practice() can restart a round on the same stage. Each bot
    // case starts a new match. The stage clock seeds spawned effects.
    m.practice_stage_tick=0;m.next_effect_id=1;
    m.training_rng_state=seed;m.training_random.seed(seed);
    m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};
    m.reset_practice();m.practice_presentation={};
}

void interface_checks(Menu& m) {
    m.practice_stage_tick=11762;m.next_effect_id=3133;
    prepare(m,1,0,3,false,1);
    require(m.practice_stage_tick==0 && m.next_effect_id==1,
            "A new bot match must start with a fresh stage clock and entity IDs");
    for(unsigned tick=0;tick<3;++tick)m.practice_tick();
    auto& team=m.practice_teams[0];team.regular_order={0,2,1};
    auto frame=m.original_ai_frame(3,0);
    require(frame.characters[3]->id==1 && frame.characters[4]->id==3 && frame.characters[5]->id==2,
            "AI reserve order must follow the native team order with stable handles");
    auto& owner=m.native_fighter_state(m.practice_players[0]);
    owner.variables[0x1c]=-1;owner.variables[0x22]=0;
    frame=m.original_ai_frame(3,0);
    require(frame.characters[3]->state.variables[0x1c]==-1.f && frame.characters[3]->state.variables[0x22]==0.f,
            "AssistOK and PointAssistLock must preserve distinct native publications");
    require(owner.category_move.has_value(),"Live actor must have entered an authored move before category controls");
    owner.added_categories[*owner.category_move].push_back(skullgirls::OriginalAi::hash("AI_dynamic_probe"));
    frame=m.original_ai_frame(3,0);
    require(std::find(frame.characters[3]->tags.begin(),frame.characters[3]->tags.end(),skullgirls::OriginalAi::hash("AI_dynamic_probe"))!=frame.characters[3]->tags.end(),
            "Native dynamic move categories must be visible to AI");
    auto& reserve=team.regular_departures[2]->playback;
    reserve.state.variables[0xa8]=73.f;reserve.state.bits[28]=true;
    frame=m.original_ai_frame(3,0);
    require(frame.characters[4]->state.variables[0xa8]==73.f && frame.characters[4]->state.bits[28]==true,
            "AI must see the full retained reserve state");
    m.apply_original_ai_writes({{3,0xa8,74.f,false}});
    require(reserve.state.variables[0xa8]==74.f,"Writes through a reserve handle must reach the retained actor");

    prepare(m,1,0,1,false,2);
    bool active_whiff=false,cleared=false;std::uint64_t descriptor=0;
    for(unsigned tick=0;tick<65;++tick) {
        m.practice_keys_held={tick==2?16u:0u,0};m.practice_tick();
        frame=m.original_ai_frame(3,0);const auto& point=*frame.characters[3];
        if(point.hit_id) {
            active_whiff=true;descriptor=point.hit_id;
            require(point.state.variables[3].value_or(0)==0,"Wide jab control must remain a whiff");
            require(std::find(point.tags.begin(),point.tags.end(),skullgirls::OriginalAi::hash("Idle"))==point.tags.end(),
                    "A scripted attack must not acquire a fabricated Idle category");
        } else if(descriptor)cleared=true;
    }
    require(active_whiff&&cleared,"getHitInfo must observe an active whiff and clear on recovery");

    // Live Filia Ringlet input; the child is visible before/after contact and
    // keeps its opaque reference while the independent animation advances.
    prepare(m,0,1,1,false,3);
    std::uint64_t child_id=0;unsigned child_ticks=0;
    for(unsigned tick=0;tick<100;++tick) {
        const unsigned input=tick==4?4u:tick==5?6u:tick==6?18u:0u;
        m.practice_keys_held={input,0};m.practice_tick();frame=m.original_ai_frame(3,0);
        for(const auto& child:frame.characters[3]->children)if(child.id>=0x1000000000000ull) {
            if(child_id)require(child_id==child.id,"Legacy projectile handle changed during its lifetime");
            child_id=child.id;++child_ticks;
        }
    }
    require(child_ticks>4,"Original AI must see Filia's separately timed Ringlet child");
    // A release must not pass through strike armor, even while an armored
    // point controller is suspended under Throw_Stun. Exercise both armor
    // implementations, both facings and the authored exit selectors.
    for(unsigned fighter:{5u,9u})for(bool facing:{false,true})for(int exit:{-1,0,1,3,4,5}) {
        prepare(m,fighter,12,1,!facing,3);
        auto& victim=m.practice_players[0];auto& actor=*victim.scripted();
        if(victim.bigband) {victim.bigband->start(203);victim.bigband->animate(m.bigband_assets);}
        else {
            victim.painwheel->start(117);victim.held_attack_buttons=4;
            for(unsigned n=0;n<20&&actor.value(0x7b)<=0;++n)m.tick_painwheel(victim,2250,0,3750,true);
        }
        require(actor.value(0x7b)>0,"Release regression requires an authored armor window");
        victim.throw_phase=Menu::PracticeFighter::ThrowPhase::grabbed;
        auto captured=m.capture_state_for(victim);
        captured.variables[0xb0]=float(exit);captured.variables[0x38]=facing?1.f:-1.f;
        captured.variables[0x35]=20.f;
        m.release_scripted_victim(victim,captured);
        require(victim.throw_phase==Menu::PracticeFighter::ThrowPhase::none && victim.armor_before_hit==0,
                "Original release unlinks an armored victim without consuming strike armor");
        require(victim.reaction_playback && victim.reaction_playback->value(0x0a)==0,
                "Release dispatcher must receive an unlinked victim");
    }
    // Reduced Filia 5/0 trade. The regular tag controller is still live
    // when Filia's j.HP and Black Dahlia's j.LP connect on the same tick.
    for(unsigned side:{0u,1u})for(bool reverse:{false,true}) {
        prepare(m,side?16:0,side?0:16,1,reverse,1044);
        const bool facing=side==unsigned(reverse);
        auto& filia=m.practice_players[side];
        auto& dahlia=m.practice_players[1-side];
        filia.practice_x=facing?1825.f:1925.f;
        dahlia.practice_x=3750.f-filia.practice_x;
        for(int t=0;t<5;++t)m.practice_tick();
        const auto step=[&](int t) {
            m.practice_keys_held[1-side]=t==-15?8u:t==3?16u:0u;
            m.practice_tick();
        };
        for(int t=-15;t<0;++t)step(t);
        auto& state=m.native_fighter_state(filia);
        auto& entry=filia.sequel_entry.emplace();
        filia.regular_tag_entry=true;
        state.variables[5]=0.f;state.variables[0x3b]=2.f;
        state.variables[0xa0]=filia.practice_x;
        state.variables[0xa1]=filia.jump_height=390.f;
        state.variables[0x9f]=filia.jump_velocity=-2.f;state.variables[0x9e]=0.f;
        m.setup_regular_playback(entry,m.filia_move_table,state,filia.practice_x,filia.jump_height,facing);
        entry.team_supported=false;
        entry.start(m.named_record(m.filia_move_table,"j.Fierce"));
        state=entry.state;
        for(int t=0;t<10;++t)step(t);
        const auto& f=m.hud_stats[side];const auto& d=m.hud_stats[1-side];
        require(!f.total_hits&&!d.total_hits,"No early tag trade");
        step(10);
        require(f.total_hits==1&&d.total_hits==1&&f.life==15175&&d.life==14150&&
                filia.hit_stop==11&&dahlia.hit_stop==11&&filia.reaction_playback&&dahlia.reaction_playback,
                "Tag-controlled strike and j.LP both resolve before either hurt record clears the outgoing hit");
    }
    // Reduced state from the bot's throw-tech -> SkullBall cancel. The same
    // authored clock continues after release; its deferred writes are events,
    // not a standing request to reapply a pause on every later frame.
    prepare(m,0,6,1,false,3);
    auto& released_owner=m.practice_players[0];auto& enemy=m.practice_players[1];
    released_owner.set_meter(500.f);released_owner.throw_tick=1;
    auto& released=released_owner.throw_playback.emplace();
    released.root=&m.filia_move_table;released.initialize(m.filia_move_table);
    released.state=m.effect_parent_state(released_owner);released.authored_timeline=true;
    released.floor_collision=true;released.x=released_owner.practice_x;released.facing_right=true;
    released.start(m.named_record(m.filia_move_table,"s.SkullBall"));
    unsigned paused=0;
    for(unsigned tick=0;tick<180;++tick) {
        m.practice_keys_held={4,0};m.practice_tick();paused+=enemy.hit_stop>0;
        require(!released_owner.throw_playback || (released_owner.throw_playback->state.opponent_writes.empty() &&
                released_owner.throw_playback->state.contact_writes.empty()),"Released controller must retire published writes");
    }
    require(paused>0 && paused<90 && enemy.hit_stop==0,"One-shot SkullBall pause must expire");
    // A released s.HK throw can continue into Bite Grab without passing
    // through Stand. Child 50 binds the target to the point on contact.
    for(unsigned side:{0u,1u}) {
        prepare(m,15,15,1,false,19);
        auto& owner=m.practice_players[side];
        auto& victim=m.practice_players[1-side];
        owner.practice_x=side?1800.f:1400.f;
        victim.practice_x=side?1400.f:1800.f;
        for(int n=0;n<4;++n)m.practice_tick();
        auto& p=owner.throw_playback.emplace();
        owner.throw_phase=Menu::PracticeFighter::ThrowPhase::capture;
        owner.throw_tick=1;
        m.setup_regular_playback(p,m.umbrella_assets,m.effect_parent_state(owner),owner.practice_x,0.f,!side);
        p.independent_capture_damage=p.initialize_before_links=true;
        p.start(m.named_record(m.umbrella_assets,"s.BiteGrab"));
        bool grabbed=false;
        for(unsigned tick=0;tick<280;++tick) {
            m.practice_tick();
            if(victim.throw_phase!=Menu::PracticeFighter::ThrowPhase::grabbed)continue;
            grabbed=true;
            require(m.captured_visual_state(1-side)!=nullptr,"Bite retains its victim after a released throw");
            require(!owner.throw_playback && owner.throw_phase!=Menu::PracticeFighter::ThrowPhase::capture,
                    "Bite takes over the released throw timeline");
        }
        require(grabbed && !owner.umbrella->captured_target && m.hud_stats[side].damage>0 &&
                victim.throw_phase!=Menu::PracticeFighter::ThrowPhase::grabbed,"Bite connects, deals damage and releases");
    }
    std::cout<<"CPU_INTERFACE passed\n";
}

struct Result {
    unsigned ticks=0,attacks[2]{},movement[2]{},damage[2]{},handoffs[2]{},rollback_ticks=0;
    std::string outcome="frame_limit";
};
// Optional observer output keeps forced button edges as well as held inputs:
// reconstructing these matches from held keys alone loses repeated bot presses.
std::filesystem::path telemetry_directory;
int selected_fighter=-1,selected_difficulty=-1,selected_reverse=-1;
void gameplay_row(std::ostream& out,const Menu& m,unsigned tick,unsigned side,const std::array<unsigned,4>& inputs) {
    const auto& p=m.practice_players[side];const auto& state=m.related_fighter_state(p);
    const auto& table=m.practice_move_table(p);const auto move=state.category_move;
    int record=-1,left=-1;
    const auto cursor=[&](const auto& clock){record=int(clock.record);left=int(clock.ticks);};
    if(p.reaction_playback)cursor(*p.reaction_playback);
    else if(p.throw_playback)cursor(*p.throw_playback);
    else if(p.blockbuster_playback)cursor(*p.blockbuster_playback);
    else if(p.scripted())cursor(*p.scripted());
    out<<tick<<','<<side<<','<<m.practice_teams[side].active_slot<<','<<inputs[side*2]<<','<<inputs[side*2+1]
       <<','<<(move?int(*move):-1)<<','<<(move&&*move<table.names.size()?table.names[*move]:"")
       <<','<<record<<','<<left<<','<<p.sprite()
       <<','<<p.practice_x<<','<<p.jump_height<<','<<p.jump_velocity<<','<<p.hit_stop<<','<<p.blockstun
       <<','<<bool(p.reaction_playback)<<','<<int(p.throw_phase)<<','<<p.fenrir_captured
       <<','<<m.hud_stats[side].exact_life()<<','<<m.hud_stats[side].recoverable_life<<','<<p.exact_meter()
       <<','<<m.hud_stats[side].total_hits<<','<<m.hud_stats[side].total_blocks;
    for(unsigned slot:{0x1bu,0x34u,0x35u,0x9eu,0x9fu,5u,0xa8u,0xa9u})out<<','<<state.variables[slot].value_or(0.f);
    out<<','<<bool(p.throw_playback)<<','<<m.practice_super_mask()
       <<','<<(p.throw_playback?p.throw_playback->state.opponent_writes.size():0)
       <<','<<(p.throw_playback?p.throw_playback->state.contact_writes.size():0);
    out<<'\n';
}
Result run_match(Menu& m,skullgirls::SpriteArchive& core,unsigned fighter,unsigned difficulty,bool reverse,bool full) {
    const unsigned opponent=full?(fighter+difficulty+1)%18:fighter;
    const unsigned members=full&&difficulty>=3?3:1;
    prepare(m,fighter,opponent,members,reverse,1009+fighter*31+difficulty*7+unsigned(reverse));
    std::array<std::unique_ptr<skullgirls::OriginalAi>,2> bots;
    for(auto& bot:bots)bot=std::make_unique<skullgirls::OriginalAi>([&](const std::string& path){return core.read(path);});
    Result result;std::array<unsigned,2> previous_slot{};unsigned observed_tick=0;
    std::ofstream telemetry;
    if(!telemetry_directory.empty()) {
        std::filesystem::create_directories(telemetry_directory);
        telemetry.open(telemetry_directory/(std::string(names[fighter])+"-"+std::to_string(difficulty)+"-"+std::to_string(unsigned(reverse))+".csv"));
        require(bool(telemetry),"Cannot create gameplay telemetry");
        telemetry<<"tick,side,slot,held,pressed,move,name,record,left,pose,x,y,vy,hitstop,blockstun,reaction,throwphase,captured,life,redlife,meter,hits,blocks,var1b,var34,var35,vx,scriptvy,ground,slot0,slot1,throwclock,supermask,queued_opponent_writes,queued_contact_writes\n";
    }
    const auto step=[&](bool count) {
        std::array<unsigned,4> inputs{};
        for(unsigned side=0;side<2;++side) {
            const auto input=bots[side]->tick(m.original_ai_frame(int(difficulty),side),m.training_rng_state);
            const auto context=" tick="+std::to_string(observed_tick)+" side="+std::to_string(side);
            require(bots[side]->error().empty(),"AI runtime"+context+": "+bots[side]->error());
            require(bots[side]->diagnostic().empty(),"AI routine"+context+": "+bots[side]->diagnostic());
            m.apply_original_ai_writes(bots[side]->writes());
            m.practice_keys_held[side]=input.held;m.practice_attack_edges[side]=input.pressed;
            inputs[side*2]=input.held;inputs[side*2+1]=input.pressed;
            if(count){result.attacks[side]+=bool(input.held&0x3f0);result.movement[side]+=bool(input.held&15);}
        }
        m.practice_tick();
        ++observed_tick;
        for(unsigned side=0;side<2;++side) {
            const auto& p=m.practice_players[side];
            require(std::isfinite(p.practice_x)&&std::isfinite(p.jump_height)&&std::isfinite(p.exact_meter())&&std::isfinite(m.hud_stats[side].exact_life()),"Non-finite gameplay state");
            require(p.throw_phase!=Menu::PracticeFighter::ThrowPhase::grabbed || m.captured_visual_state(side),
                    "Orphaned grabbed victim tick="+std::to_string(observed_tick)+" side="+std::to_string(side));
            if(count) {
                if(previous_slot[side]!=m.practice_teams[side].active_slot)++result.handoffs[side];
                previous_slot[side]=unsigned(m.practice_teams[side].active_slot);
                if(telemetry)gameplay_row(telemetry,m,result.ticks,side,inputs);
            }
        }
        return inputs;
    };
    // Original round clock: 99 * 125 ticks, plus superfreeze/recovery budget.
    const unsigned limit=full?24000:600;
    for(unsigned tick=0;tick<limit;++tick) {
        if(tick==240) {
            auto saved=std::make_unique<Menu::NetplayState>(m.capture_netplay_state());
            std::array<skullgirls::OriginalAi::Snapshot,2> ai_saved{bots[0]->save(),bots[1]->save()};
            struct Row {std::array<unsigned,4> inputs;std::uint32_t checksum;};
            std::vector<Row> expected;
            for(unsigned i=0;i<90;++i){auto inputs=step(false);expected.push_back({inputs,Menu::online_state_checksum(m.capture_netplay_state())});}
            m.load_netplay_state(*saved);for(unsigned side=0;side<2;++side)bots[side]->restore(ai_saved[side]);
            observed_tick=tick;
            for(const auto& row:expected) {
                require(step(false)==row.inputs,"Restored bot input mismatch");
                require(Menu::online_state_checksum(m.capture_netplay_state())==row.checksum,"Restored bot gameplay mismatch");
                ++result.rollback_ticks;
            }
            m.load_netplay_state(*saved);for(unsigned side=0;side<2;++side)bots[side]->restore(ai_saved[side]);
            observed_tick=tick;
        }
        step(true);result.ticks=tick+1;
        if(m.versus_match.timeout){result.outcome="timeout";break;}
        bool defeated=false;
        for(unsigned side=0;side<2;++side)if(m.hud_stats[side].life<=0) {
            bool reserve_alive=false;
            for(unsigned slot=0;slot<m.fighters[side].size();++slot)
                if(slot!=m.practice_teams[side].active_slot && m.practice_teams[side].health[slot].life>0)reserve_alive=true;
            defeated|=!reserve_alive;
        }
        if(defeated){result.outcome="knockout";break;}
    }
    for(unsigned side=0;side<2;++side) {
        result.damage[side]=m.hud_stats[side].hits;
        require(result.attacks[side]>0||difficulty==0,"Bot produced no attack inputs");
    }
    require(!full||result.outcome!="frame_limit","Match did not reach knockout or native timeout within its budget");
    return result;
}

int run(Menu& m,bool full,bool skip_interface,unsigned shard=0,unsigned shards=1) {
    for(const auto* name:names)load_combat_data(m,name);
    skullgirls::SpriteArchive core(m.game_data/"core.gfs");if(!skip_interface)interface_checks(m);
    unsigned cases=0,failed=0,ordinal=0;
    for(unsigned difficulty=full?0:2;difficulty<(full?6:3);++difficulty)
    for(unsigned fighter=0;fighter<18;++fighter)for(unsigned facing=0;facing<(full?2u:1u);++facing) {
        // Each case resets the match and has its own fixed seed. Partition
        // independent cases across processes; keep the default CTest intact.
        if(ordinal++%shards!=shard)continue;
        if(selected_fighter>=0&&(fighter!=unsigned(selected_fighter)||difficulty!=unsigned(selected_difficulty)||facing!=unsigned(selected_reverse)))continue;
        try {
            const auto r=run_match(m,core,fighter,difficulty,facing!=0,full);
            std::cout<<"CPU_CASE "<<names[fighter]<<' '<<difficulty<<' '<<facing<<" PASS "<<r.ticks<<' '<<r.outcome<<' '
                <<r.attacks[0]<<' '<<r.attacks[1]<<' '<<r.damage[0]<<' '<<r.damage[1]<<' '
                <<r.handoffs[0]<<' '<<r.handoffs[1]<<' '<<r.rollback_ticks<<'\n';
        } catch(const std::exception& error) {
            ++failed;std::string message=error.what();std::replace(message.begin(),message.end(),'\n',' ');
            std::cout<<"CPU_CASE "<<names[fighter]<<' '<<difficulty<<' '<<facing<<" FAIL "<<std::quoted(message)<<'\n';
        }
        ++cases;std::cout.flush();
    }
    std::cout<<"CPU_SUMMARY "<<cases<<' '<<failed<<'\n';return failed?1:0;
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2)return 2;try{
    const bool full=argc>2&&std::filesystem::path(argv[2])=="--full";
    unsigned shard=0,shards=1;
    for(int arg=3;arg<argc;++arg) {
        const auto option=std::filesystem::path(argv[arg]).string();
        if(option=="--shard"&&arg+2<argc&&full) {
            shard=unsigned(std::stoul(std::filesystem::path(argv[++arg]).string()));
            shards=unsigned(std::stoul(std::filesystem::path(argv[++arg]).string()));
            if(!shards||shards>216||shard>=shards)return 2;
        } else if(option=="--case"&&arg+3<argc&&full) {
            const auto name=std::filesystem::path(argv[++arg]).string();
            for(int i=0;i<18;++i)if(name==names[i])selected_fighter=i;
            selected_difficulty=std::stoi(std::filesystem::path(argv[++arg]).string());
            selected_reverse=std::stoi(std::filesystem::path(argv[++arg]).string());
            if(selected_fighter<0||selected_difficulty<0||selected_difficulty>5||selected_reverse<0||selected_reverse>1)return 2;
        } else if(option=="--telemetry"&&arg+1<argc)telemetry_directory=argv[++arg];
        else return 2;
    }
    auto m=std::make_unique<Menu>();m->game_data=argv[1];
    return run(*m,full,argc>2&&std::filesystem::path(argv[2])=="--matches",shard,shards);
}
catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 1;}}
