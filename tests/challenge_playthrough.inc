// Full keyboard route tests. Each process has a disposable profile supplied
// by scripts/play-challenges.py. The game itself decides every hit and result.
namespace challenge_run {
namespace fs=std::filesystem;
using Phase=Menu::PracticePresentation::Phase;
using Masks=std::vector<unsigned>;

struct Attempt {
    unsigned id;
    std::string team;
    Masks intro, loop;
};

Masks parse(const std::string& encoded) {
    Masks out;
    if(encoded=="-")return out;
    std::istringstream in(encoded);
    std::string token;
    while(std::getline(in,token,',')) {
        const auto at=token.find(':');
        const auto value=std::stoul(token.substr(0,at));
        const auto count=at==std::string::npos?1:std::stoul(token.substr(at+1));
        require(value<1024&&count>0&&count<=60000&&out.size()+count<=60000,"Bad challenge command");
        out.insert(out.end(),count,unsigned(value));
    }
    return out;
}

void ready(Menu& m) {
    for(int n=0;n<100&&m.challenge_panel->phase!=Menu::ChallengePhase::idle;++n)m.challenge_tick();
    require(m.training==Menu::TrainingView::challenges&&m.challenge_panel->phase==Menu::ChallengePhase::idle,
            "Challenge list did not settle");
}

void select(Menu& m,unsigned id) {
    for(unsigned i=0;i<m.challenge_list.size()&&m.challenge_cursor+1!=id;++i) {
        m.training_input(VK_RIGHT,false,false);
        ready(m);
    }
    require(m.challenge_cursor+1==id,"Challenge not found");
}

void start(Menu& m,const Attempt& test) {
    select(m,test.id);
    m.training_input('A',true,false);
    for(int i=0;i<100&&m.training==Menu::TrainingView::challenges;++i)m.challenge_tick();
    if(m.challenge_list.at(test.id-1).sides[0].team.empty()) {
        const auto party=parse(test.team);
        require(m.training==Menu::TrainingView::team_size&&!party.empty()&&party.size()<=3,"Expected free team selection");
        for(int i=0;i<2&&m.team_size[0]!=party.size();++i)
            m.training_input(m.team_size[0]<party.size()?VK_RIGHT:VK_LEFT,false,false);
        m.training_input('A',true,false);
        for(auto target:party) {
            require(m.training==Menu::TrainingView::fighters,"Expected fighter select");
            for(int i=0;i<8&&m.fighter_cursor/3!=target/3;++i)
                m.training_input(target==1&&m.fighter_cursor%3!=1?VK_RIGHT:VK_DOWN,false,false);
            for(int i=0;i<3&&m.fighter_cursor!=target;++i)m.training_input(VK_RIGHT,false,false);
            require(m.fighter_cursor==target,"Fighter selection failed");
            m.training_input('A',true,false);
        }
    } else require(test.team=="-","Unexpected team selection");
    require(m.practice_load.valid(),"Challenge did not load");
    m.finish_practice(nullptr);
}

unsigned life(const Menu& m,unsigned side) {
    const auto& team=m.practice_teams[side];
    unsigned total=m.hud_stats[side].life;
    for(unsigned i=0;i<m.fighters[side].size();++i)
        if(i!=team.active_slot)total+=team.health[i].life;
    return total;
}

void play(Menu& m,LoadingAudioProbe& audio,const Attempt& test,bool retry,bool again,std::ofstream& trace) {
    const auto label="Challenge"+std::to_string(test.id);
    auto expected=m.cleared_challenges;
    const auto tracks=audio.tracks.size(),calls=audio.announcements.size();
    const auto tap=[&](WPARAM key) {
        m.controls_key_event(key,true);
        require(m.practice_input(key,false),label+" results control");
        m.practice_key(key,false);
    };
    if(retry)tap(VK_RETURN);
    else start(m,test);
    const auto& rule=m.challenge_list.at(test.id-1);
    auto& v=m.versus_match;
    auto& s=m.practice_presentation;
    const unsigned initial=v.remaining_ticks;
    require(m.catalog_challenge()&&m.arcade->current().challenge==label&&m.current_stage().id==rule.world,
            label+" opponent or stage");
    require(s.phase==Phase::intro&&initial==rule.seconds*Menu::VersusMatch::ticks_per_unit-1&&
            m.rounds_to_win()==1&&life(m,0)&&life(m,1),label+" starting conditions");
    unsigned held=0,action=0,updates=0;
    for(;updates<initial*4+3000&&!(s.phase==Phase::results&&s.tick>=45);++updates) {
        unsigned key=0;
        if(s.phase==Phase::none) {
            const auto i=action++;
            key=i<test.intro.size()?test.intro[i]:test.loop[(i-test.intro.size())%test.loop.size()];
            if(m.practice_players[0].practice_x>m.practice_players[1].practice_x)
                key=(key&~3u)|((key&1u)<<1)|((key&2u)>>1);
        }
        constexpr WPARAM buttons[]{VK_LEFT,VK_RIGHT,VK_DOWN,VK_UP,'A','S','D','Z','X','C'};
        for(unsigned i=0;i<std::size(buttons);++i)if((held^key)&(1u<<i)) {
            if(key&(1u<<i)) {
                m.controls_key_event(buttons[i],true);
                m.practice_input(buttons[i],false);
            } else m.practice_key(buttons[i],false);
        }
        held=key;
        const auto before=v.remaining_ticks;
        m.practice_tick();
        require(m.catalog_challenge()&&!m.practice_paused&&before>=v.remaining_ticks&&before-v.remaining_ticks<=1,
                label+" timer discontinuity");
        if(m.original_cpu)require(m.original_cpu->error().empty()&&m.original_cpu->diagnostic().empty(),label+" AI");
        trace<<test.id<<','<<updates<<','<<action<<','<<key<<','<<v.remaining_ticks<<','<<int(s.phase);
        for(unsigned side:{0u,1u}) {
            const auto& f=m.practice_players[side];
            require(std::isfinite(f.practice_x)&&std::isfinite(f.jump_height),label+" position");
            trace<<','<<m.practice_teams[side].active_slot<<','<<f.sprite()<<','<<f.practice_x<<','<<f.jump_height
                 <<','<<life(m,side)<<','<<m.hud_stats[side].hits;
        }
        trace<<'\n';
    }
    require(action&&s.phase==Phase::results&&s.tick>=45&&v.match_over&&v.round_awarded&&
            s.defeated[0]!=s.defeated[1]&&v.wins[s.defeated[0]?1:0]==1,label+" missing result");
    const bool won=s.defeated[1],timeout=v.timeout;
    require(timeout?v.remaining_ticks==0&&won==(rule.goal==skullgirls::ArcadeEncounter::Goal::survive)
                   :!life(m,won?1:0),label+" finish condition");
    if(won)expected.insert(label);
    require(!m.challenge_save_failed&&m.cleared_challenges==expected&&skullgirls::read_progress(m.challenge_file())==expected,
            label+" progress after result");
    const std::vector<std::string> cues{"MatchIntro","MatchStart",timeout?"CutTimeOut":"CutNormal",
                                        won?"VictoryP1Generic":"VictoryP2Generic"};
    require(audio.announcements.size()==calls+cues.size()&&
            std::equal(cues.begin(),cues.end(),audio.announcements.begin()+calls),label+" announcer order and count");
    const auto expected_tracks=retry?0u:test.team=="-"?1u:2u;
    require(audio.tracks.size()==tracks+expected_tracks,label+" unexpected music restart");
    if(!retry&&test.team!="-")require(audio.tracks[tracks]=="select_intro",label+" selection cue");
    std::cout<<"RESULT "<<test.id<<' '<<(won?1:2)<<' '<<(timeout?"timeout":"KO")<<' '<<updates
             <<' '<<action<<' '<<life(m,0)<<' '<<life(m,1)<<std::endl;
    if(!again) {
        tap('S');
        ready(m);
        require(!m.arcade&&m.challenge_cursor+1==test.id&&m.cleared_challenges==expected,label+" selector return");
        require(m.challenge_panel->pose==(expected.count(label)?"Andy_Status_Thumbsup_SET":"Andy_Status_Thumbsdown_SET"),
                label+" completion badge");
        require(audio.tracks.size()==tracks+expected_tracks+1&&audio.tracks.back()=="menu_intro",label+" return cue");
    }
}

void run(const fs::path& data,bool reload) {
    const fs::path dir="challenge-profile";
    if(!reload)require(fs::create_directory(dir),"Use a new Challenge test directory");
    else require(fs::is_directory(dir),"Missing Challenge profile");
    auto menu=std::make_unique<Menu>();
    auto& m=*menu;
    m.load(fs::absolute(data),fs::absolute(dir/"preferences.ini"));
    m.title_visible=m.entering_menu=false;
    auto audio=std::make_shared<LoadingAudioProbe>();m.audio=audio;
    m.open_challenges();
    require(m.challenge_panel&&m.challenge_list.size()==26,"Challenge selector");
    ready(m);
    if(reload) {
        std::set<std::string> expected;
        unsigned id;
        while(std::cin>>id) {
            select(m,id);
            expected.insert("Challenge"+std::to_string(id));
            require(m.challenge_panel->pose=="Andy_Status_Thumbsup_SET","Challenge badge after restart");
        }
        require(std::cin.eof()&&!expected.empty()&&m.cleared_challenges==expected,"Reloaded progress");
        std::cout<<"RELOAD "<<expected.size()<<std::endl;
        return;
    }
    require(m.cleared_challenges.empty(),"Expected fresh Challenge profile");
    std::vector<Attempt> series;
    std::string row;
    while(std::getline(std::cin,row)) {
        std::istringstream input(row);
        Attempt a;
        std::string intro,loop,extra;
        require((input>>a.id>>a.team>>loop>>intro)&&!(input>>extra)&&a.id>0&&a.id<=26,"Bad Challenge input");
        a.intro=parse(intro);a.loop=parse(loop);
        require(!a.loop.empty(),"Missing Challenge loop");
        series.push_back(a);
    }
    require(!series.empty(),"No Challenge inputs");
    std::ofstream trace("trace.csv");
    trace<<"challenge,tick,action,keys,timer,phase,slot1,pose1,x1,y1,hp1,hits1,slot2,pose2,x2,y2,hp2,hits2\n";
    bool retry=false;
    for(std::size_t i=0;i<series.size();++i) {
        const bool again=i+1<series.size()&&series[i].id==series[i+1].id&&series[i].team==series[i+1].team;
        play(m,*audio,series[i],retry,again,trace);
        retry=again;
    }
    trace.close();
    require(bool(trace),"Challenge trace write failed");
}
}
