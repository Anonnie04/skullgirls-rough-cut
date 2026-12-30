// Optional long route test for story_roster-moves-test. The player chooses
// ordinary keys from the current distance, facing, meter and attempt count.
// Skip dialogue with Start, play all fights and let the credits scroll.
namespace story_run {
// Bits match the host keyboard table, L R D U LP MP HP LK MK HK.
// No game object is visible to the player policy.
unsigned story_buttons(std::string_view id, int node, int attempt, int tick,
                       float distance, bool facingRight, float meter) {
    constexpr unsigned down=4, up=8, lp=16, mp=32, hp=64, mk=256, hk=512;
    const unsigned forward=facingRight?2u:1u, back=3u-forward;
    const auto tap=[&](unsigned key,int period){return tick%period==0 ? key : 0u;};
    const auto sequence=[&](std::array<unsigned,7> steps){return steps[tick%7];};

    if(id=="filia" && attempt==1)return forward|tap(hk,7);
    if(id=="bigband" && node==3) {
        const int period=5+attempt%3;
        switch((attempt-1)%6) {
        case 0:return forward|up|tap(hk,period);
        case 1:return forward|tap(hp,period);
        case 2:return forward|tap(mk,period);
        case 3:return sequence({down,down|forward,forward|hp,forward,forward,0,forward});
        case 4:return forward|down|tap(hk,period);
        default:return forward|tap(mp,period);
        }
    }
    if(id=="bigband" && node==14) {
        if(meter>=100)return sequence({down,down|forward,forward|lp|mp,forward,forward,0,forward});
        switch(attempt%4) {
        case 1:return sequence({forward,down,down|forward|hp,forward,forward,0,forward});
        case 2:return forward|tap(hp,7);
        case 3:return sequence({down,down|back,back|hk,forward,forward,0,forward});
        default:return forward|up|tap(hk,7);
        }
    }
    if(id=="blackdahlia" && node==2) {
        constexpr unsigned keys[]={hp,mk,hk,hp,mp,mk};
        const int slot=(attempt-1)%6;
        return forward|(slot>=3?up:0)|tap(keys[slot],5+attempt%3);
    }
    if(id=="blackdahlia" && node==15)
        return forward|(attempt%2==0?up:0)|tap(hp,5+attempt%4);
    if(id=="fukua" && node==14) {
        if(attempt%3==0)return sequence({down,down|forward,forward|hk,0,forward,forward,forward});
        return forward|(attempt%3==2 && distance<200?down:0)|tap(hk,5+attempt%3);
    }
    if(id=="peacock" && node==7 && attempt>1) {
        if(attempt%3==1)return sequence({down,down|forward,forward|hp,0,forward,forward,forward});
        if(attempt%3==2)return forward|tap(hp,7);
        return forward|up|tap(hk,7);
    }
    if(id=="valentine" && node==1) {
        switch(attempt%4) {
        case 1:return forward|up|tap(hp,4+attempt/4);
        case 2:return sequence({down,down|forward,forward|hk,forward,0,forward,forward});
        case 3:return sequence({down,down|forward,forward|hp,forward,0,forward,forward});
        default:return forward|up|tap(hk,5+attempt/4);
        }
    }
    if(attempt>=5) {
        constexpr unsigned keys[]={hp,hk,mk,hp,hk,mp};
        const int slot=(attempt-5)%6;
        return forward|(slot==3||slot==4?up:0)|tap(keys[slot],4+attempt%5);
    }
    const int opening =
        id=="painwheel" || id=="bigband" ? 1 :
        id=="eliza" || id=="umbrella" ? 2 :
        id=="cerebella" || id=="valentine" || id=="fukua" || id=="robofortune" || id=="blackdahlia" ? 3 :
        id=="parasoul" || id=="double" || id=="squigly" || id=="annie" ? 5 : 0;
    switch((opening+attempt-1+tick/2000)%6) {
    case 0:return forward|tap(hk,7);
    case 1:return forward|tap(hp,7);
    case 2:return forward|(distance<200?down:0)|tap(hk,6);
    case 3:return forward|up|tap(hp,6);
    case 4:return forward|tap(mk,5);
    default:return forward|up|tap(hk,7);
    }
}

void play(Menu& m,const std::string& id,const std::filesystem::path& trace,bool retry) {
    using namespace std;
    using P=Menu::PracticePresentation::Phase;
    using S=skullgirls::StoryPlayback::Phase;
    check(!filesystem::exists(trace),"Use a new directory for the Story input trace");
    string key="Story"+string(skullgirls::story_character(id).route);
    auto saved=[&]{return skullgirls::original_record_complete(skullgirls::read_progress_records(m.progression_file()),key);};
    check(!saved(),"starting profile not empty");
    ofstream out(trace);
    check(bool(out),"Cannot write the input trace");
    out<<"frame,node,attempt,tick,mask,pX,qX,pY,qY,pHP,qHP,meter,held,hurtGroup,qslot\n";
    cout<<unitbuf;
    const int map[]={2,3,1,0,8,9,10,11,12,13};
    WPARAM vk[10]={};
    cout<<"keys";
    for(unsigned i=0;i<10;i++) {
        vk[i]=m.controls_profile.tables.keyboard[m.controls_profile.keyboard_slots[0]][map[i]].code;
        cout<<" "<<vk[i];
    }
    cout<<"\n";
    unsigned held=0;
    auto press=[&](unsigned mask){
        for(int i=0;i<10;i++) if((held & ~mask)&(1u<<i))m.practice_key(vk[i],false);
        for(int i=0;i<10;i++) if((mask & ~held)&(1u<<i))m.practice_input(vk[i],false);
        held=mask;
    };
    m.begin_story_select();
    const auto chosen=int(find(roster.begin(),roster.end(),id)-roster.begin());
    check(chosen<int(roster.size()),"unknown selection");
    for(int i=0;i<3&&m.fighter_cursor%3!=chosen%3;++i)m.story_input(VK_RIGHT,false);
    for(int i=0;i<7&&m.fighter_cursor!=chosen;++i)m.story_input(VK_DOWN,false);
    check(m.fighter_cursor==chosen,"navigation failed");
    m.story_input('Z',false);
    check(m.story&&m.story->character_id==id,"selection failed "+m.story_error);
    int count=0,creditCount=0,unlock=-1;
    for(unsigned i=0;i<m.story->route.size();++i) {
        const auto& item=m.story->route[i];
        count+=item.type=="Fight";creditCount+=item.type=="Credits";
        if(!item.progression_unlock.empty()) {
            cout<<"AWARD "<<i<<" "<<item.progression_unlock<<"\n";
            unlock=i;key=item.progression_unlock;
        }
    }
    cout<<"ROUTE "<<id<<" fights "<<count<<" credits "<<creditCount<<" key "<<key<<" unlock "<<unlock<<"\n";
    check(count>0 && unlock>=0 && creditCount==1,"Unexpected Story route");
    int firstFight=-1;
    bool epilogue=false;
    set<int> victories;
    set<size_t> pages;
    size_t pageCount=0;
    bool awardExpected=false;
    cout<<"Normal difficulty setting index "<<m.story_cpu_difficulty()<<"\n";
    int frame=0,node=-1,attempt=0,t=0,wins=0,losses=0,credits=0;
    bool results=false;
    const array<skullgirls::ControllerSample,2> pads{};
    while(m.story&&frame++<600000) {
        const int idx=int(m.story->route_index);
        if(idx!=node){
            if(credits&&m.story->phase==S::scene)epilogue=true;
            check(!held,"input still held at scene change");
            check(saved()==awardExpected,"wrong progress at node "+to_string(idx));
            if(firstFight<0&&m.story->phase==S::fight)firstFight=idx;
            node=idx;attempt=1;t=0;results=false;
            cout<<"NODE "<<node<<" frame "<<frame<<" phase "<<int(m.story->phase)<<" saved "<<saved()<<"\n";
        }
        if(m.story->phase==S::scene)m.story_input(VK_RETURN,false);
        if(m.credits_open()){
            ++credits;
            if(m.credits_playback) {
                pageCount=m.credits_playback->pages.size();
                if(m.credits_playback->current<pageCount)pages.insert(m.credits_playback->current);
            }
        }
        m.controller_frame(pads,true,[](auto...){});
        m.tick_frontend();
        if(m.practice_load.valid())m.finish_practice(nullptr);
        check(m.story_error.empty(),"Story failed "+m.story_error);
        check(m.credits_error.empty(),"Credits failed "+m.credits_error);
        check(!m.progression_save_failed,"Progress save failed");
        if(!m.story||m.training!=Menu::TrainingView::practice)continue;
        check(!m.practice_paused,"Unrequested pause");
        if(m.original_cpu) check(m.original_cpu->error().empty(),"AI error "+m.original_cpu->error());
        const auto phase=m.practice_presentation.phase;
        const auto &p=m.practice_players[0],&q=m.practice_players[1];
        auto h=m.hud_stats[0].life,k=m.hud_stats[1].life;
        auto slot=m.practice_teams[1].active_slot;
        if(phase==P::results){
            press(0);
            if(!results) {
                results=true;
                bool won=m.story_won();
                if(won) {
                    check(victories.insert(idx).second,"Repeated fight victory");
                    ++wins;
                    if(idx==unlock)awardExpected=true;
                } else if(m.versus_match.match_over)++losses;
                cout<<(won?"WIN ":(m.versus_match.match_over?"LOSS ":"ROUND "))<<idx<<" attempt "<<attempt<<" t "<<t<<" hp "<<h<<" / "<<k<<" match_over "<<m.versus_match.match_over<<" timeout "<<m.versus_match.timeout<<"\n";
                out.flush();
                if(!won)check(saved()==awardExpected,"Loss awarded progress");
            }
            if(!m.story_won()&&m.practice_presentation.tick>=30){
                check(attempt<12,"Excess retries");
                m.practice_input('Z',false);m.practice_key('Z',false);
                if(m.versus_match.wins[0]==0&&m.versus_match.wins[1]==0)++attempt;
                t=0;results=false;
                cout<<"RETRY "<<idx<<" attempt "<<attempt<<"\n";
            }
        }else if(phase==P::none){
            const auto gap=abs(p.practice_x-q.practice_x);
            unsigned mask=story_buttons(id,idx,attempt,t,gap,m.practice_facing_right(0),p.exact_meter());
            if(retry&&idx==firstFight&&attempt==1)mask=0;
            check(mask<1024,"invalid mask");
            press(mask);
            check(mask==m.practice_keys_held[0],"button mask mismatch");
            out<<frame<<","<<idx<<","<<attempt<<","<<t<<","<<mask<<","<<p.practice_x<<","<<q.practice_x<<","<<p.jump_height<<","<<q.jump_height<<","<<h<<","<<k<<","<<p.exact_meter()<<","<<m.practice_keys_held[0]<<","<<p.hurt_group<<","<<int(slot)<<"\n";
            if(t==0)cout<<"PAIR "<<idx<<" "<<roster.at(m.fighters[0].at(0))<<" vs "<<roster.at(m.fighters[1].at(0))<<" difficulty "<<m.story_cpu_difficulty()<<"\n";
            if(t%600==0)cout<<"  "<<idx<<"/"<<attempt<<" "<<roster.at(m.fighters[1].at(slot))<<" t "<<t<<" gap "<<gap<<" hp "<<h<<"/"<<k<<" meter "<<p.exact_meter()<<"\n";
            ++t;
        }else press(0);
        m.practice_tick();
    }
    out.close();
    check(bool(out),"Input trace write failed");
    cout<<"END frame "<<frame<<" wins "<<wins<<" losses "<<losses<<" credits "<<credits<<" saved "<<saved()<<" story "<<bool(m.story)<<" pages "<<pages.size()<<"/"<<pageCount<<" epilogue "<<epilogue<<"\n";
    check(!m.story && !m.credits_open() && m.story_art.empty(),"Story did not return to the menu");
    check(wins==count && saved() && awardExpected,"Missing fight or completion record");
    check(credits && pageCount && pages.size()==pageCount,"Missing credits pages");
    check(!retry||losses,"Neutral opener did not exercise Retry");
}
} // namespace story_run
