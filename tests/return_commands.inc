// Included in movement_moves_test.cpp with the simulation loader and snapshot helper.
void bubble_return(Menu& m) {
    for(const char* n:{"filia","parasoul","umbrella","cerebella"})load_combat_data(m,n);
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;m.training_options.clear();
    const auto* bubble=&m.umbrella_assets.children.at(66);
    for(unsigned side:{0u,1u})for(bool right:{true,false})for(int gap:{520,940})for(bool change:{false,true}) {
        m.fighters[side]={character("umbrella"),character("parasoul")};
        m.fighters[1-side]={character("cerebella")};
        m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};
        m.practice_starts[side]=1875.f-(right?1.f:-1.f)*gap/2;
        m.practice_starts[1-side]=3750.f-m.practice_starts[side];
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& p=m.practice_players[side];auto& team=m.practice_teams[side];
        p.scripted()->facing_right=right;m.practice_players[1-side].scripted()->facing_right=!right;
        const unsigned back=right?1u:2u;
        const auto tick=[&](unsigned key){m.practice_keys_held[side]=key;m.practice_tick();};
        const auto cast=[&](int t,unsigned key){return t==-2?4u:t==-1?4u|back:t==0?key|back:0u;};
        const auto flag=[&](){return p.umbrella->state.bits[16].value_or(false);};
        std::uint64_t id=0;
        for(int t=-8;t<100;++t) {
            tick(change && t==50?32u|256u:cast(t,256));
            if(t==47)check(flag(),"Bubble failed to arm");
            for(const auto& e:m.practice_effects)if(e.table==bubble && e.move==3)id=e.entity_id;
        }
        bool holding=false;
        for(const auto& e:m.practice_effects)if(e.entity_id==id)holding=e.move>=3 && e.move<=5;
        check(id && (change?(team.active_slot==1 && team.effect_owners[0] &&
              team.effect_owners[0]->bits[16].value_or(false)==holding):flag()),"Missing bubble owner");
        const auto save=[&]{return snapshot_on_heap(m);};
        const auto off=save();
        int ready_tick=244;
        const auto resume=[&](){
            // Parasoul's authored entry ends at 153. Submit the return
            // after that handback and wait for Umbrella's actual entry.
            for(int t=100;t<244;++t)tick(change && t==154?32u|256u:0u);
            ready_tick=244;
            while(p.sequel_entry && ready_tick<500){tick(0);++ready_tick;}
            check(team.active_slot==0 && p.umbrella && !team.effect_owners[0],"Umbrella return");
            return Menu::online_state_checksum(*save());
        };
        const auto returned=resume();
        m.load_netplay_state(*off);
        check(resume()==returned,"Bubble tag rollback");
        const auto ready=save();
        for(int offset:{2,16,34,76,77,78,85})for(unsigned key:{128u,256u,512u}){
            if(key!=256 && offset!=2 && offset!=76)continue;
            const int when=ready_tick+offset;
            m.load_netplay_state(*ready);
            int before=-1,move=-1,src=-1,selected=-1,armed=-1,count=0;
            for(int t=ready_tick;t<=when+25;++t) {
                if(t==when){
                    before=flag();src=p.umbrella->move;
                    for(const auto& e:m.practice_effects)if(e.entity_id==id)move=e.move;
                }
                tick(cast(t-when,key));
                if(t==when){selected=p.umbrella->move;armed=flag();}
                int live=0;
                for(const auto& e:m.practice_effects)if(e.table==bubble && e.move>=2 && e.move<=5)++live;
                count=std::max(live,count);
            }
            const int requested=key==128?205:key==256?206:208;
            if(!change)check(before==(when<=321) && armed==(when<321) && count==1,"Bubble lifetime on return");
            else check(before==int(move>=3 && move<=5) && count==int(before || key==256),"Bubble lifetime after authored tag contact");
            check((selected==requested)==(key!=256 || !before),"Unexpected bubble command on return");
            std::cout<<"U "<<side<<' '<<right<<' '<<gap<<' '<<change<<' '<<when<<' '<<key<<' '<<move<<' '
                     <<before<<' '<<src<<' '<<selected<<' '<<armed<<' '<<count<<'\n';
        }
    }
}

void barrel_launch(Menu& m) {
    for(const char* n:{"filia","blackdahlia"})load_combat_data(m,n);
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;m.training_options.clear();
    // Original child 30, from emission through tick 155. The kick and
    // the first movement share a tick. The two slower rolls lose 0.4
    // before that first displacement, then hold through tick 60.
    struct Roll { unsigned keys; float initial, launch, end_right, end_left; int last; };
    constexpr Roll rolls[]{
        {384,11.f,10.6f,1695.79993f,2054.19995f,11},
        {640,22.f,21.6f,2144.f,1605.99963f,5},
        {768,29.f,29.f,2760.79980f,989.198975f,5},
        {896,29.f,29.f,2760.79980f,989.198975f,5}
    };
    for(unsigned side:{0u,1u})for(bool right:{true,false})for(const auto& roll:rolls) {
        const auto keys=roll.keys;
        m.fighters[side]={character("blackdahlia")};m.fighters[1-side]={character("filia")};
        m.locked_colors[side]=m.locked_colors[1-side]={0};
        m.practice_starts[side]=right?1400.f:2350.f;
        m.practice_starts[1-side]=3750.f-m.practice_starts[side];
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.practice_stage_tick=0;m.next_effect_id=1;
        m.reset_practice();m.practice_presentation={};
        auto& p=m.practice_players[side];p.scripted()->facing_right=right;
        for(int t=0;t<6;++t)m.practice_tick();
        p.set_meter(500.f);
        const unsigned dir=right?2u:1u;
        int emitted=-1,signaled=-1,rolling=-1,entry=-1,last=-1;
        float x=0,xf=0,speed=0,first=0;
        std::uint32_t signal=0;
        for(int t=-2;t<156;++t) {
            m.practice_keys_held[side]=t==-2?4:t==-1?4|dir:t==0?dir|keys:0;
            m.practice_tick();
            if(!t)entry=p.scripted()->move;
            const auto& slot=p.scripted()->state.variables[0xad];
            std::uint32_t hash=0;
            if(slot)std::memcpy(&hash,&*slot,4);
            if(hash && signaled<0) {signaled=t;signal=hash;}
            unsigned live=0;
            for(const auto& e:m.practice_effects) {
                if(e.side!=side || e.table!=&m.blackdahlia_assets.children.at(30) || e.spawner_id)continue;
                ++live;
                if(emitted<0){emitted=t;x=e.x;speed=e.value(0x9e);}
                if(e.x!=x && rolling<0) {rolling=t;first=e.x;}
                if(t<52)check(e.move==1 && e.x==x && e.value(0x9e)==roll.initial,"Barrel moved before the kick");
                if(t>=52 && t<=60)check(e.move==8 && e.x==first && e.value(0x9e)==roll.launch,
                    "Barrel kick or pause differs from the original");
                if(t==61)check(right?e.x>first:e.x<first,"Barrel failed to resume after the pause");
                if(t==155)check(e.value(0x9e)==0,"Barrel failed to come to rest");
                xf=e.x;last=e.move;
            }
            check(live==(t>=11?1u:0u),"Missing or duplicate primary barrel");
        }
        check(entry==228 && emitted==11 && signaled==52 && signal==0x7fdbbbfau && rolling==signaled,
              "Barrel kick timing or signal");
        check(x==(right?1550.f:2200.f) && speed==roll.initial && first==x+(right?roll.launch:-roll.launch),
              "Barrel launch position or speed");
        check(last==roll.last && xf==(right?roll.end_right:roll.end_left) && (right?xf>first:xf<first),
              "Barrel final move or distance");
        std::cout<<std::setprecision(9)<<"B "<<side<<' '<<right<<' '<<keys<<' '<<entry<<' '<<emitted<<' '<<signaled<<' '<<rolling<<' '<<last<<' '
                 <<signal<<' '<<x<<' '<<speed<<' '<<first<<' '<<xf<<'\n';
    }
}

void command_returns(Menu& m) {
    // Fire a move, switch out, then bring the same fighter back at the
    // first sampled tag window. Each flag comes from the move's input
    // condition and is released by the indicated child.
    struct Trial {const char* name;unsigned direction,button,bit,child;};
    constexpr Trial trials[]={
        {"blackdahlia",2,48,24,31},{"blackdahlia",2,384,25,30},{"blackdahlia",1,48,28,34},
        {"double",2,384,14,80},{"fukua",2,16,29,2},{"fukua",2,32,29,2},{"fukua",2,64,29,2},
        {"marie",1,128,14,35},{"marie",2,512,14,35},{"marie",2,16,15,33},{"marie",2,64,15,33},
        {"parasoul",0,256,24,44},{"parasoul",0,512,24,45},{"peacock",2,384,22,52},
        {"robofortune",1,48,29,57},{"squigly",1,384,20,66},
        {"umbrella",1,128,14,65},{"umbrella",1,256,16,66},{"umbrella",1,512,23,68},{"umbrella",2,384,28,57}
    };
    load_combat_data(m,"filia");
    load_combat_data(m,"cerebella");
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;m.training_options.clear();
    unsigned held=0,expired=0;
    for(const auto& z:trials) {
        load_combat_data(m,z.name);
        const auto& root=m.ai_character_table(z.name);
        for(unsigned side:{0u,1u})for(bool right:{true,false})for(int gap:{1060,1460}) {
            m.fighters[side]={character(z.name),character("cerebella")};m.fighters[1-side]={character("filia")};
            m.locked_colors[side]={0,0};m.locked_colors[1-side]={0};
            m.practice_starts[side]=1875.f-(right?1.f:-1.f)*gap/2;
            m.practice_starts[1-side]=3750.f-m.practice_starts[side];
            m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
            m.practice_stage_tick=0;m.next_effect_id=1;
            m.reset_practice();m.practice_presentation={};
            auto& p=m.practice_players[side];auto& team=m.practice_teams[side];
            p.scripted()->facing_right=right;
            for(int t=0;t<6;++t)m.practice_tick();
            p.set_meter(500.f);
            int armed=-1,tag=-1,back=-1,saved=-1,after=-1,alive=-1,cleared=-1,gone=-1;
            const unsigned dir=right?z.direction:3-z.direction;
            for(int t=z.direction?-2:-50;t<=900;++t) {
                unsigned key=z.direction?(t==-2?4:t==-1?4|dir:t==0?dir|z.button:0):
                    (t<0?(right?1u:2u):t==0?(right?2u:1u)|z.button:0u);
                if(t>23 && t%8==2 && !team.tag && !team.departing && back<0 && (tag<0 || t>tag+8))key=32u|256u;
                m.practice_keys_held[side]=key;
                const auto old=team.active_slot;
                const bool prior=team.effect_owners[0] && team.effect_owners[0]->bits[z.bit].value_or(false);
                m.practice_tick();
                if(team.active_slot) {
                    if(!old)tag=t;
                    continue;
                }
                const bool flag=p.scripted()->state.bits[z.bit].value_or(false);
                if(flag && armed<0)armed=t;
                if(tag<0)continue;
                const bool live=std::any_of(m.practice_effects.begin(),m.practice_effects.end(),[&](const auto& e) {
                    return e.side==side && e.palette_slot==0 && e.combat_entity && e.root==&root &&
                        e.table==&root.children.at(z.child);
                });
                if(old){back=t;saved=prior;after=flag;alive=live;}
                if(!flag && cleared<0)cleared=t;
                if(!live){gone=t;break;}
            }
            const auto label=std::string(z.name)+" child "+std::to_string(z.child);
            check(armed>=0 && tag>armed && back>tag,label+" missing tag or return");
            if(after!=saved || (after && !alive))
                std::cerr<<label<<" side="<<side<<" right="<<right<<" gap="<<gap
                    <<" tag="<<tag<<" back="<<back<<" saved="<<saved<<" after="<<after<<" alive="<<alive<<'\n';
            check(after==saved && (!after || alive),label+" lost or inherited another command flag");
            check(gone<0 || (cleared>=back && cleared<=gone),label+" flag persisted after removal");
            if(saved)++held;else ++expired;
            std::cout<<"T "<<z.name<<' '<<z.direction<<' '<<z.button<<' '<<z.bit<<' '<<z.child<<' '
                     <<side<<' '<<right<<' '<<gap<<' '<<armed<<' '<<tag<<' '<<back<<' '<<saved<<' '
                     <<after<<' '<<alive<<' '<<cleared<<' '<<gone<<'\n';
        }
    }
    check(held && expired && held+expired==160,"Missing return scenarios");
}
