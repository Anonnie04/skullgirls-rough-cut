void check_lesson_transitions(Menu& m) {
    const auto audio=std::make_shared<LoadingAudioProbe>();
    const auto previous=std::exchange(m.audio,audio);
    m.open_lessons(false);
    m.lesson_cursor=4;
    m.begin_lesson();m.finish_practice(nullptr);
    check(audio->tracks.size()==1&&audio->tracks.front()!="menu_intro","Lesson starts its own stage music");
    const auto stage=audio->tracks.front();
    m.practice_tick();
    for(int i=0;i<8;++i)m.practice_tick();
    check(m.tutor->lesson().explaining&&!m.combat_presentation.match_start.visible()&&audio->announcements.empty(),
          "A tutorial dialog must not freeze an opening flash or play skipped round cues");
    m.practice_input(m.lesson_retry_key(),false);
    check(m.practice_load.valid()&&audio->tracks.size()==1,"A retry never starts menu music");
    m.finish_practice(nullptr);
    check(audio->tracks==std::vector<std::string>{stage,stage}&&audio->announcements.empty(),
          "The existing music key survives the same-stage retry");
    // Advance the supplied Advanced Attacks script to a reload with an explanation.
    auto& ui=m.tutor->lesson();
    const auto tick=[&](unsigned frames) {
        for(unsigned i=0;i<frames;++i) {
            if(ui.explaining){m.practice_input(VK_RETURN,false);m.practice_key(VK_RETURN,false);}
            m.practice_tick();
        }
    };
    tick(10);
    m.practice_input(VK_DOWN,false);tick(1);
    m.practice_input(VK_LEFT,false);tick(1);
    m.practice_key(VK_DOWN,false);m.practice_input('C',false);tick(1);
    m.practice_key(VK_LEFT,false);m.practice_key('C',false);
    bool blank_outro=false;
    for(unsigned i=0;i<300&&!(ui.explaining&&ui.fade.progress>0);++i) {
        tick(1);
        if(ui.fade.reverse&&ui.fade.progress>0&&!ui.rows.empty()&&ui.rows.front().text.empty()) {
            check(m.lesson_row_label(ui.rows.front()).empty(),"Empty outro objective must stay blank during a wipe");
            blank_outro=true;
        }
    }
    check(blank_outro,"Advanced Attacks passed through its text-only outro");
    check(ui.explaining&&ui.fade.progress==1&&!ui.fade.reverse&&ui.fade.alpha==178,
          "Special Move Strength starts with a full reverse transition");
    m.practice_tick();
    const auto paused=m.practice_stage_tick;
    for(unsigned i=0;i<24;++i)m.practice_tick();
    check(ui.explaining&&ui.fade.progress==0&&m.practice_stage_tick==paused&&ui.input_display==0,
          "Fade-in completes while the tutorial remains paused and controls stay hidden");
    tick(8);
    check(!ui.explaining&&ui.input_display==1&&ui.rows.size()==3,"Next section displays only P1 history");
    m.practice_input(VK_ESCAPE,false);
    check(audio->tracks.size()==3&&audio->tracks.back()=="menu_intro","Leaving restores menu music once");
    m.training_input(VK_ESCAPE,false,true);
    m.audio=previous;
}

struct StuntDoubleCheck {
    bool opening=false,tracking=false,eligible=false,burst=false,guard=false,switched=false,reset=false;

    void observe(Menu& m) {
        const auto& stats=m.hud_stats[1];
        const auto& p=m.practice_players[0];
        const auto& tag=m.practice_teams[0].tag;
        const auto& chain=stats.lesson_chain;
        if(stats.combo&&!burst) {
            opening|=stats.hits==1&&chain.stage==2;
            tracking|=stats.hits==5&&chain.stage==3;
        }
        if(p.burst_available) {
            check(stats.hits==9&&chain.stage==5,"Only the repeated opener should enable Burst");
            eligible=true;
        }
        if(p.burst_ticks||(tag&&tag->from_burst)) {
            const auto view=m.original_ai_frame(3);
            const auto& tags=view.characters[0]->tags;
            check(std::find(tags.begin(),tags.end(),skullgirls::OriginalAi::hash("Idle"))==tags.end(),
                  "Burst and the outgoing switch must not also report Idle");
        }
        burst|=p.burst_ticks!=0;
        reset|=burst&&!stats.combo&&chain.stage==0&&chain.groups.empty();
        if(tag&&tag->kind==Menu::PracticeTag::Kind::guard) {
            if(tag->from_burst) {
                check(p.exact_meter()==400,"The Burst counter must cost one bar");
                switched=true;
            } else guard=true;
        }
    }

    void finish() const {
        check(opening&&tracking&&eligible&&burst&&guard&&switched&&reset,
              "Stunt Doubles requires both counters, a live Burst and a clean reset");
    }
};

// Completion of either script is possible even if the opponent never
// escapes. Check the actual Burst, the counter-hit route and gauge recovery.
struct LessonBurstCheck {
    bool drama;
    unsigned starts=0,sparks=0;
    bool running=false;

    void observe(Menu& m,unsigned frame) {
        auto& p=m.practice_players[1];
        const bool active=p.burst_ticks!=0;
        if(active&&!running) {
            const unsigned expected=drama ? 2110u : starts ? 1156u : 259u;
            check(frame==expected,"The lesson Burst must start on the first unfrozen tick");
            ++starts;
        }
        running=active;
        for(const auto& effect:m.practice_effects) {
            if(effect.root!=&m.shared_effects || effect.table!=effect.root || effect.move!=5 ||
               effect.value(0x51)!=1 || effect.ticks!=1)continue;
            ++sparks;
            check(effect.side==0 && effect.texture()==(drama?0xb1a122a3u:0xb1a122a1u),
                  "The first impact frame should show the authored green Drama or pink IPS spark");
            for(const auto& ordinary:m.hud_stats[0].sparks)
                check(ordinary.age!=0,"A Burst impact cannot also add an ordinary spark");
        }
        if(!drama) {
            if(frame==269)check(m.practice_players[0].hurt_group>=0,"Close IPS Burst should hit");
            if(frame>=1156 && frame<1218)
                check(m.practice_players[0].hurt_group<0,"Jumping away should evade the second Burst");
            return;
        }
        const float total=m.native_fighter_state(p).variables[0x26].value_or(0.f);
        switch(frame) {
        case 1859:
            check(m.hud_stats[0].lesson_chain.stage==3 && total==80 && !p.burst_available,
                  "Later hits of the jumping kick cannot start a new chain at the floor");
            break;
        case 2077:check(total==275&&!p.burst_available,"Full Drama waits for the next qualifying chain");break;
        case 2101:check(total==290&&p.burst_available,"Drama Burst becomes available on the last jumping kick");break;
        case 2104:case 2107:
            check(!active&&p.hit_stop>0&&p.reaction_playback&&p.reaction_playback->pending_burst,
                  "Keep a matched Burst pending without advancing the reaction in hitstop");
            break;
        case 2120:check(m.practice_players[0].hurt_group>=0,"The Drama Burst should hit the attacker");break;
        case 2416:check(total==-100,"The heavy counter-hit should subtract 100 Drama");break;
        case 2768:case 2777:
            check(total==190&&!active&&!p.burst_available,"The counter-hit route stays below the limit");
            break;
        case 3405:check(total==140.625f,"Drama begins to recover after hitstun");break;
        case 3432:check(total==0,"Drama must settle at zero");break;
        }
    }
    void finish() const {
        check(starts==(drama?1u:2u)&&sparks==starts,
              "The lesson must resolve every intended Burst with one matching spark");
    }
};

// Keyboard runs in a fresh profile. Never reposition an actor, edit a
// coroutine or grant a row. Frame counts include hitstop and recovery.
void check_lesson_objectives(Menu& session) {
    constexpr WPARAM keys[]{VK_LEFT,VK_RIGHT,VK_DOWN,VK_UP,'A','S','D','Z','X','C'};
    enum : unsigned {neutral=0,back=1,forward=2,down=4,up=8,lp=16,mp=32,hp=64,lk=128,mk=256,hk=512};
    struct Step {unsigned held,frames=1;};
    std::set<std::string> finished;
    const auto run=[&](Menu& m,const std::string& name,const std::vector<Step>& steps,unsigned expected_rows=0) {
        const auto id="core/training/"+name+".lua";
        m.open_lessons(name.find("trials/")==0);
        const auto it=std::find_if(m.lessons.begin(),m.lessons.end(),[&](const auto& lesson){return lesson.script==id;});
        check(it!=m.lessons.end()&&!m.completed_lessons.count(id),"Expected a fresh lesson "+id);
        check(m.completed_lessons==finished,"Reopening the catalog reloads only earlier completions");
        m.lesson_cursor=it-m.lessons.begin();
        m.training_input(VK_RETURN,true,false);
        m.finish_practice(nullptr);
        check(m.lesson_hud!=nullptr&&m.lesson_hud->state.intro==0,id+" objective assets and intro reset");
        const auto& ui=m.tutor->lesson();
        unsigned held=0,frame=0;
        const auto change=[&](unsigned next) {
            for(unsigned i=0;i<std::size(keys);++i)if(((held^next)>>i)&1u) {
                if(next&(1u<<i))m.practice_input(keys[i],false);
                else m.practice_key(keys[i],false);
            }
            held=next;
        };
        std::optional<StuntDoubleCheck> stunt;
        if(name=="combosystem/alphacounters")stunt.emplace();
        std::optional<LessonBurstCheck> bursts;
        if(name=="combosystem/undizzy"||name=="combosystem/ips")
            bursts=LessonBurstCheck{name=="combosystem/undizzy"};
        unsigned throw_age=0;
        unsigned guard_ticks=0,knockdown_ticks=0,pushes=0,forward_rolls=0,back_rolls=0;
        bool pushing=false,rolling=false;
        bool saw_counter=false;
        // Sections replace the objective list. Team Dynamics ends on a
        // text-only page with an empty label and no checkmark.
        // Consecutive sections can repeat the same move at the same index.
        using Row=std::tuple<unsigned,std::size_t,std::string>;
        std::set<Row> seen,credited;
        for(const auto& step:steps)for(unsigned i=0;i<step.frames&&!ui.finished;++i) {
            if(ui.explaining) {
                check(!m.training_value("OPT_STR_INPUT_DISPLAY",1),id+" hidden inputs during explanation");
                m.practice_input(VK_RETURN,false);
                m.practice_key(VK_RETURN,false);
            }
            unsigned next=step.held;
            // The random mixups use both jump-ins and lows. React to
            // the visible opponent instead of pre-timing the guard windows.
            if((name=="intermediate/mixupdefense"||name=="intermediate/punishing")&&frame>=8) {
                const auto view=m.original_ai_frame(3);
                const auto& enemy=*view.characters[3];
                const auto& self=*view.characters[0];
                next=enemy.x<self.x?forward:back;
                if(enemy.y<=view.floor)next|=down;
                if(name=="intermediate/punishing") {
                    const auto has=[](const auto& actor,const char* tag) {
                        return std::find(actor.tags.begin(),actor.tags.end(),skullgirls::OriginalAi::hash(tag))!=actor.tags.end();
                    };
                    // Crouching heavy punch punishes a blocked slide.
                    if(has(enemy,"c.HK")&&!has(self,"Blockstun")&&!has(self,"Attack")&&!(held&hp))
                        next|=hp;
                }
            }
            // The last Throwing section chooses high/low strings at random.
            // Defend the visible attack, then release to allow both sides to idle.
            if(name=="intermediate/throwing"&&ui.rows.size()==5&&ui.rows[2].done) {
                const auto view=m.original_ai_frame(3);
                const auto& enemy=*view.characters[3];
                const auto has=[&](const char* tag) {
                    return std::find(enemy.tags.begin(),enemy.tags.end(),skullgirls::OriginalAi::hash(tag))!=enemy.tags.end();
                };
                throw_age=has("Throw")?throw_age+1:0;
                next=neutral;
                if(has("Dash")||has("Normal")||has("Jumping")) {
                    next=enemy.x<view.characters[0]->x?forward:back;
                    if(has("Crouching")||has("Dash"))next|=down;
                }
                // Tap across the observed throw startup, independent of the global tick.
                if(throw_age==5||throw_age==7||throw_age==9)next=lp|lk;
            }
            if(name=="combosystem/defensivetechniques"&&frame>=12) {
                const auto view=m.original_ai_frame(3);
                const auto& self=*view.characters[0];
                const auto& enemy=*view.characters[3];
                const auto has=[](const auto& actor,const char* tag) {
                    return std::find(actor.tags.begin(),actor.tags.end(),skullgirls::OriginalAi::hash(tag))!=actor.tags.end();
                };
                const auto away=enemy.x>self.x?back:forward;
                if(ui.rows.size()==1) {
                    // A sustained push must not appear as fresh blockstun.
                    const bool live=has(self,"Pushblock");
                    if(live&&!pushing)++pushes;
                    pushing=live;
                    check(!pushing||(!has(self,"Blockstun")&&!has(self,"Idle")),id+" overlapping pushblock states");
                    check(ui.rows[0].count<=pushes,id+" repeated credit for the same pushblock");
                    next=away;
                    if(has(enemy,"Crouching")||has(enemy,"Dash"))next|=down;
                    guard_ticks=has(self,"Blockstun")?guard_ticks+1:0;
                    if(guard_ticks%4==1)next|=lp|mp;
                } else if(ui.rows.size()==2) {
                    const bool live=has(self,"GroundTech");
                    if(live&&!rolling) {
                        if(has(self,"Forward"))++forward_rolls;
                        if(has(self,"Backward"))++back_rolls;
                    }
                    rolling=live;
                    knockdown_ticks=has(self,"Knockdown")&&!rolling?knockdown_ticks+1:0;
                    if(knockdown_ticks) {
                        next=ui.rows[0].done?away:(away==back?forward:back);
                        if(knockdown_ticks%4==1)next|=lp;
                    }
                }
            }
            change(next);
            m.practice_tick();
            ++frame;
            if(name=="combosystem/infinitybreakers" && next==lp) {
                const auto& defender=m.practice_players[0];
                check(ui.locks(1).contains("Attack") && defender.burst_available && defender.hit_stop &&
                      defender.reaction_playback && defender.reaction_playback->pending_burst,
                      "The defensive tap queues a Burst during hitstop while attacks stay locked");
            }
            if(name=="combosystem/pbgc" && frame>=763 && frame<=779) {
                const auto& actor=*m.practice_players[0].valentine;
                const auto remaining=frame==763?6:std::min(0,int(frame)-768);
                check(actor.value(0x8a)==remaining,"The move consumes a positive guard-cancel window exactly once");
                if(frame>=764) {
                    check(actor.value(0x4e)==779-frame,"Guard cancel starts one 15-tick palette flash");
                    if(frame==779)check(actor.value(0x4d)==0,"Clear the palette when its timer expires");
                }
                const skullgirls::FoitEffectPlayback *front=nullptr,*back_layer=nullptr;
                for(const auto& effect:m.practice_effects) {
                    if(effect.root!=&m.shared_effects || effect.table!=effect.root)continue;
                    if(effect.move==48) {
                        check(!front && effect.side==0,"A guard cancel cannot duplicate the front layer");
                        front=&effect;
                    }
                    if(effect.move==49) {
                        check(!back_layer && effect.side==0,"A guard cancel cannot duplicate the rear layer");
                        back_layer=&effect;
                    }
                }
                check(bool(front)==(frame>=764) && bool(back_layer)==(frame>=768),
                      "The first layer emits the second four ticks later");
                if(front && back_layer)
                    check(back_layer->spawner_id==front->entity_id && back_layer->x==front->x &&
                          back_layer->y==front->y && front->y>0,"Guard cancel layers must share a center above the floor");
            }
            if(stunt)stunt->observe(m);
            if(bursts)bursts->observe(m,frame);
            check(m.tutor->error().empty()&&m.tutor->diagnostic().empty(),id+" tutor error at "+std::to_string(frame));
            if(frame==1)check(!m.practice_hud_state().first,id+" training stats must stay out of the objective list");
            // A retry keeps the same list. Distinct lists can repeat
            // every label, as in the two long Drama Gauge sequences.
            const auto section=ui.list_generation;
            for(std::size_t j=0;j<ui.rows.size();++j) {
                const auto& row=ui.rows[j];
                if(row.text.empty())continue;
                seen.emplace(section,j,row.text);
                if(row.done)credited.emplace(section,j,row.text);
            }
            if(!saw_counter&&!ui.rows.empty()&&ui.rows[0].count==2&&ui.rows[0].goal==3) {
                const auto label=m.lesson_row_label(ui.rows[0]);
                check(label.find("2/3")!=std::string::npos&&label.find("{1}")==std::string::npos,id+" localized live counter");
                saw_counter=true;
            }
        }
        change(0);
        if(stunt)stunt->finish();
        if(bursts)bursts->finish();
        if(name=="combosystem/defensivetechniques")
            check(pushes==3&&forward_rolls==3&&back_rolls==3&&saw_counter,
                  id+" required three distinct pushblocks and three recoveries in each direction");
        if(name=="beginner/basicmovement")check(saw_counter,"Movement counter did not advance");
        check(ui.finished&&!seen.empty()&&credited==seen,id+" credited "+std::to_string(credited.size())+
              " of "+std::to_string(seen.size())+" named steps after "+std::to_string(frame)+" frames");
        if(expected_rows)check(seen.size()==expected_rows,id+" expected "+std::to_string(expected_rows)+
            " section objectives, saw "+std::to_string(seen.size()));
        check(!ui.input_display&&!m.lesson_save_failed&&m.completed_lessons.count(id),id+" completion and persistence");
        finished.insert(id);
        std::cout<<"FINISH "<<id<<" frames="<<frame<<" rows="<<credited.size()<<std::endl;
        m.practice_input(VK_ESCAPE,false);
        check(!m.lesson_active&&m.training==Menu::TrainingView::lessons,id+" completion exits to list");
        m.training_input(VK_ESCAPE,false,true);
    };
    // Start with the randomized mixups, while this profile still has its initial RNG stream.
    run(session,"intermediate/mixupdefense",{{neutral,3800}},3);
    run(session,"beginner/basicmovement",{
        {neutral,20},{back,325},{forward,228},{back,300},{neutral,92},{forward,205},{back,234},{up,6},
        {neutral,174},{up,6},{neutral,174},{up,6},{neutral,300}});
    run(session,"beginner/blocking",{
        {neutral,5},{back,150},{neutral,23},{down|back,83},{neutral,52},{back,150},{neutral,56},
        {down|back,150},{neutral,35},{back,300}});
    run(session,"beginner/basicattacks",{
        {neutral,20},{forward,60},{lp},{neutral,85},{forward,35},{up,30},{lp},{neutral,130},{forward,42},
        {down|lp},{neutral,200}});
    run(session,"beginner/advancedmovement",{
        {neutral,30},{forward},{neutral},{forward,35},{neutral,130},{up,12},{forward},{neutral},{forward,60},
        {neutral,145},{up,12},{neutral,3},{up},{neutral,140},{down,4},{up,2},{neutral,240}});
    run(session,"beginner/advancedattacks",{
        {neutral,10},{down},{down|back},{back|hk},{neutral,260},{down},{down|forward},{forward|lp},
        {neutral,120},{down},{down|forward},{forward|mp},{neutral,120},{down},{down|forward},{forward|hp},
        {neutral,350},{down},{down|back},{back|lk|mk},{neutral,500}});
    run(session,"trials/filia/filia_01",{
        {neutral,5},{forward,65},{lp},{neutral,9},{lk},{neutral,15},{mp},{neutral,22},{down|mk},{down,19},
        {down|hp},{neutral,23},{down,2},{down|back,2},{back|hk},{neutral,26},{forward},{down},
        {down|forward|lp|mp},{neutral,580}});
    run(session,"trials/pea/pea_01",{
        {neutral,6},{forward,99},{lp},{neutral,12},{lp},{neutral,17},{mp},{neutral,21},{down|hp},{down,24},
        {down|forward},{forward|mp},{neutral,31},{down},{down|forward},{forward|lp|mp},{neutral,600}});
    run(session,"beginner/teamdynamics",{
        {neutral,55},{mp|mk},{neutral,300},{hp|hk},{neutral,300},{lp|mk},{neutral,360},{lp|hk},{neutral,380},
        {forward,170},{down},{down|forward},{forward|mp|mk},{neutral,220},{forward,245},{down},{down|forward},
        {forward|hp|hk},{neutral,460}});
    run(session,"trials/cere/cere_01",{
        {neutral,6},{forward,99},{up,27},{mp},{neutral,30},{lp},{neutral,10},{mp},{neutral,26},{hk},
        {neutral,23},{forward},{down},{down|forward|hp},{neutral,36},{down},{down|forward},{forward|lp|mp},
        {neutral,580}});
    run(session,"trials/squig/squig_01",{
        {neutral,6},{forward,99},{lp},{neutral,12},{lp},{neutral,17},{mp},{neutral,21},{hp},{neutral,22},{hp},
        {neutral,19},{down},{down|forward},{forward|lk},{neutral,39},{down},{down|back},{back|lk|mk},
        {neutral,580}});
    // Punishing also randomizes the dummy attacks. Start a fresh session
    // on the same profile so these fixed guard timings do not depend on
    // how many random choices the preceding fights consumed.
    auto reopened=std::make_unique<Menu>();
    reopened->load(session.game_data,session.audio_preferences_file);
    reopened->selected=6;
    run(*reopened,"intermediate/punishing",{{neutral,10000}},2);
    run(session,"intermediate/throwing",{
        {neutral,20},{forward,80},{lp|lk},{neutral,108},{forward,150},{lp|lk},{neutral,108},
        {forward,150},{lp|lk},{neutral,145},{forward,108},{back|lp|lk},{neutral,130},
        {back,175},{forward|lp|lk},{neutral,120},{forward,175},{back|lp|lk},{neutral,215},
        {back,172},{lp},{neutral,33},{lp|lk},{neutral,142},{back,172},{lp},{neutral,33},
        {lp|lk},{neutral,142},{back,172},{lp},{neutral,33},{lp|lk},{neutral,7500}});
    // Hit Confirmation and Mixup Offense choose random guards. Replay
    // their input pair in order on another fresh game clock.
    reopened.reset();
    reopened=std::make_unique<Menu>();
    reopened->load(session.game_data,session.audio_preferences_file);
    reopened->selected=6;
    std::vector<Step> confirm{
        {neutral,10},{forward,30},{lp},{neutral,45},{forward,11},{lp},{neutral,45},{forward,11},
        {lp},{neutral,110},{lp},{neutral,11},{down|mk},{neutral,165}};
    for(unsigned i=0;i<7;++i)confirm.insert(confirm.end(),{
        {forward,28},{lp},{neutral,11},{down|hk},{neutral,128}});
    confirm.push_back({neutral,152});
    run(*reopened,"intermediate/hitconfirmation",confirm);
    std::vector<Step> mixups{
        {neutral,10},{forward,118},{up},{neutral,27},{hp},{neutral,9},{down|lk},{down,6},
        {down|lk},{down,6},{down|lk},{down,6},{down|lk},{neutral,115},{forward,75},
        {down|lk},{down,11},{back|hk},{neutral,245}};
    for(unsigned i=0;i<10;++i)mixups.insert(mixups.end(),{
        {forward,110},{up},{neutral,27},{hp},{neutral,9},{down|lk},{down,6},{down|lk},{down,6},
        {down|lk},{down,6},{down|lk},{down,7},{back|hk},{neutral,160}});
    mixups.push_back({neutral,80});
    run(*reopened,"intermediate/mixupoffense",mixups);
    run(*reopened,"combosystem/puttingittogether1",{
        {neutral,10},{forward,23},{hp},{neutral,25},{hp},{neutral,156},{forward,25},{lk},{neutral,12},{mk},
        {neutral,18},{hp},{neutral,150},{forward,32},{lk},{neutral,12},{lk},{neutral,16},{mk},{neutral,17},
        {mk},{neutral,17},{hp},{neutral,24},{hp},{neutral,150}},11);
    // The air dash crosses the dummy. Wait for its launch to align
    // with the heavy Upper Khat before jumping toward the left.
    run(*reopened,"trials/eliza/eliza_01",{
        {neutral,6},{forward,100},{up,7},{hp},{neutral,30},{forward|lp|mp},{forward,7},{lk},{neutral,13},{hp},
        {neutral,40},{down|lk},{down,14},{down|mk},{neutral,33},{hp},{neutral,23},{hp},{neutral,28},{hp},
        {neutral,48},{back},{down},{down|back|hp},{neutral,22},{up|back,18},{mk},{neutral,20},{hk},{neutral,440}},4);
    run(*reopened,"trials/val/val_01",{
        {neutral,6},{forward,94},{lp},{neutral,11},{lp},{neutral,12},{lp},{neutral,14},{lk},{neutral,21},{mp},
        {neutral,24},{mp},{neutral,29},{mk},{neutral,23},{hk},{neutral,24},{hk},{neutral,24},{hk},
        {neutral,34},{down},{down|forward},{forward|hk},{neutral,38},{down},{down|forward},{forward|lk|mk},
        {neutral,600}});
    run(*reopened,"trials/annie/annie_01",{
        {neutral,6},{forward,84},{down|lk},{neutral,13},{mp},{neutral,19},{hp},{neutral,23},{down},
        {down|forward},{forward|mp},{neutral,42},{lk},{neutral,13},{mp},{neutral,20},{mk},{neutral,20},{mk},
        {neutral,22},{hp},{neutral,22},{down},{down|back},{back|hp},{neutral,35},{hp},{neutral,24},{down},
        {down|forward},{forward|lp|mp},{neutral,540}});
    run(*reopened,"combosystem/defensivetechniques",{{neutral,5500}});
    run(*reopened,"trials/para/para_01",{
        {neutral,6},{forward,100},{down|lk},{down,12},{down|mk},{down,18},{down|hp},{down,17},{up|forward,21},
        {mp},{neutral,16},{hp},{neutral,26},{hk},{neutral,66},{lk},{neutral,13},{lk},{neutral,17},{mk},
        {neutral,18},{mk},{neutral,20},{hk},{neutral,27},{down},{down|forward},{forward|lp|mp},{neutral,300}},4);
    run(*reopened,"trials/msf/msf_01",{
        {neutral,6},{forward,100},{down|lk},{neutral,12},{mk},{neutral,18},{down|hp},{down,17},{up|forward,20},
        {mp},{neutral,17},{mk},{neutral,19},{hp},{neutral,20},{down},{down|back},{back|mk},{neutral,24},{down},
        {down|back},{back|lk|mk},{neutral,550}},4);
    run(*reopened,"trials/painwheel/pain_01",{
        {neutral,6},{forward,100},{down|mk},{neutral,19},{hp},{neutral,21},{down},{down|forward},{forward|lp},
        {neutral,73},{forward},{neutral},{forward,17},{mp},{neutral,15},{up|forward,12},{mp},{neutral,54},{hp},
        {neutral,75},{down},{down|back},{back|lk},{up|forward,10},{mk},{neutral,20},{hp},{neutral,35},{down},
        {down|forward},{forward|lk|mk},{neutral,530}},6);
    run(*reopened,"trials/double/dbl_01",{
        {neutral,6},{forward,100},{down|lk},{neutral,12},{mk},{neutral,18},{mk},{neutral,19},{hk},{neutral,33},
        {down},{down|forward},{forward|hp},{neutral,51},{forward},{neutral},{forward,30},{down|lk},{neutral,12},
        {mk},{neutral,20},{hk},{neutral,24},{up|forward,16},{mk},{neutral,30},{down},{down|back},{back|hk},
        {neutral,450}},4);
    run(*reopened,"trials/fukua/fukua_01",{
        {neutral,6},{forward,100},{down|lk},{down,12},{down|mk},{neutral,18},{hp},{neutral,19},{up|forward,12},
        {hk},{neutral,38},{mk},{neutral,20},{hp},{neutral,19},{up|forward,14},{hp},{neutral,19},{hk},{neutral,43},
        {down|lk},{neutral,13},{hp},{neutral,24},{up|forward,15},{mk},{neutral,21},{hk},{neutral,39},{lp},
        {neutral,12},{down|mk},{down,19},{down|hp},{down,23},{down|forward},{forward|hk},{neutral,36},{down},
        {down|forward},{forward|lk|mk},{neutral,480}},9);
    run(*reopened,"trials/robo/robo_01",{
        {neutral,6},{forward,100},{down|lk},{down,12},{down|mk},{down,18},{down|hp},{down,19},{up|forward,26},
        {mp},{neutral,33},{hk},{neutral,70},{up|forward,8},{mk},{neutral,20},{hk},{neutral,67},{lk},{neutral,13},
        {mk},{neutral,19},{down|hp},{down,30},{down|forward},{forward|lk|mk},{neutral,530}},4);
    run(*reopened,"trials/umb/umb_01",{
        {neutral,6},{forward,100},{down|lk},{down,12},{down|mk},{down,18},{down|hp},{down,39},{up|forward,15},
        {hk},{back,87},{back|lp},{back,11},{back|mp},{back,19},{back|mp},{back,31},{forward|mp},{neutral,24},
        {down},{down|forward},{forward|lk|mk},{neutral,510}},4);
    run(*reopened,"trials/marie/marie_01",{
        {neutral,6},{forward,100},{down|lk},{down,12},{down|mk},{down,18},{down|hp},{down,35},{down|forward},
        {forward|lk},{neutral,53},{forward},{neutral},{forward,12},{mp},{neutral,19},{hk},{neutral,24},
        {up|forward,18},{mk},{neutral,19},{hp},{neutral,109},{lk},{neutral,13},{mp},{neutral,21},{hp},
        {neutral,31},{down},{down|back},{back|hp},{neutral,42},{down},{down|forward},{forward|lp|mp},
        {neutral,360}},5);
    run(*reopened,"trials/bigband/big_01",{
        {neutral,6},{forward,286},{down|mp},{down,18},{down|mp},{down,21},{down|back},{back|mk},{neutral,67},
        {back|lp},{back,13},{back|lp},{back,15},{back|mk},{back,24},{back|hk},{back,30},{forward|hk},
        {neutral,580}});
    // Wulf Shoot catches grounded stagger. Empower captures on an
    // unguarded strike and then has to land the follow-up with Flag21.
    run(*reopened,"trials/beo/beo_01",{
        {neutral,6},{forward,100},{down},{down|forward},{forward|lp},{neutral,50},{forward},{neutral},{forward,4},
        {mp},{neutral,30},{hk},{neutral,24},{down},{down|forward},{forward|lp|lk},{neutral,43},{forward|lp},
        {neutral,340}},5);
    run(*reopened,"trials/bdahlia/bdahlia_01",{
        {neutral,6},{forward,100},{down|lp},{down,12},{down|mp},{neutral,18},{hk},{neutral,19},{up|forward,23},
        {mk},{neutral,18},{hp},{neutral,50},{down|lk},{down,13},{down|mp},{down,20},{down|hp},{down,26},
        {down|forward},{forward|lp},{neutral,60},{lp},{neutral,12},{mp},{neutral,20},{hp},{neutral,25},{down},
        {down|forward},{forward|lp|lk},{neutral,480}},4);
    // Hit Peacock and the taunting Robo-Fortune with the same Outtake,
    // then repeat Eliza's crouching pair until the reserve is defeated.
    std::vector<Step> double_snap{
        {neutral,39},{down},{down|forward},{forward|mp|mk},{neutral,216},
        {down},{down|forward},{forward|mp|mk},{neutral,100}};
    for(unsigned i=0;i<36;++i)double_snap.insert(double_snap.end(),{
        {down|mk},{down,16},{down|hp},{down,90}});
    double_snap.insert(double_snap.end(),{{down|mk},{neutral,150}});
    run(*reopened,"combosystem/doublesnaps",double_snap,3);
    run(*reopened,"combosystem/skipping",{
        {neutral,10},{forward,32},{lp},{neutral,10},{lk},{neutral,14},{mp},{neutral,18},{hk},{neutral,365},
        {forward,32},{down|lp},{down,12},{down|lk},{down,12},{down|mk},{down,16},{down|hk},{neutral,365},
        {forward,32},{lp},{neutral,10},{lk},{neutral,14},{mp},{neutral,18},{down|mk},{down,16},{down|hk},
        {neutral,400}},13);
    run(*reopened,"combosystem/puttingittogether2",{
        {neutral,10},{forward,32},{hk},{neutral,17},{down},{down|back},{back|hk},{neutral,550},{forward,32},
        {hk},{neutral,17},{down},{down|back},{back|lk|mk},{neutral,550},{forward,32},{down},{down|back},
        {back|hk},{neutral,32},{down},{down|back},{back|lk|mk},{neutral,550},{forward,52},{lp},{neutral,11},
        {lk},{neutral,13},{mk},{neutral,18},{hk},{neutral,23},{down},{down|back},{back|hk},{neutral,43},
        {down},{down|back},{back|lk|mk},{neutral,600}},12);
    run(*reopened,"combosystem/puttingittogether3",{
        {neutral,10},{forward,30},{hp},{neutral,20},{up|forward,12},{hp},{neutral,365},{forward,30},{hp},
        {neutral,20},{up|forward,12},{lp},{neutral,12},{lk},{neutral,14},{hk},{neutral,365},{forward,30},{hp},
        {neutral,20},{up|forward,12},{lp},{neutral,12},{lk},{neutral,14},{mk},{neutral,20},{down},{down|back},
        {back|hk},{neutral,365},{forward,50},{lp},{neutral,11},{lk},{neutral,13},{mk},{neutral,18},{hp},
        {neutral,20},{up|forward,12},{lp},{neutral,12},{lk},{neutral,14},{mk},{neutral,20},{down},{down|back},
        {back|hk},{neutral,37},{down},{down|back},{back|lk|mk},{neutral,590}},24);
    run(*reopened,"combosystem/airdashcancelling2",{
        {neutral,10},{forward,48},{hp},{neutral,20},{up|forward,12},{mk},{neutral,33},{forward},{neutral},
        {forward},{neutral,7},{lk},{neutral,12},{hk},{neutral,325}},6);
    run(*reopened,"combosystem/blockbustersequels",{
        {neutral,10},{down},{down|back},{back|lk|mk},{neutral,112},{down},{down|forward},{forward|lp|mp},
        {neutral,540}},2);
    run(*reopened,"combosystem/puttingittogether4",{
        {neutral,10},{up|forward,8},{neutral,19},{hk},{neutral,29},{mp},{neutral,365},{forward,49},{mp},
        {neutral,15},{down},{down|back},{back|lp|lk},{neutral,380},{forward,50},{down|hp},{neutral,21},
        {up|forward,14},{mp},{neutral,19},{hk},{neutral,50},{down|lk},{neutral,16},{mk},{neutral,18},{hp},
        {neutral,400},{up|forward,8},{neutral,19},{hk},{neutral,29},{mp},{neutral,15},{down},{down|back},
        {back|lp|lk},{neutral,151},{forward,13},{down|lk},{neutral,16},{mk},{neutral,18},{hp},{neutral,450}},16);
    run(*reopened,"combosystem/alphacounters",{
        {neutral,14},{back,76},{forward|mp|mk},{neutral,626},{lp},{neutral,21},{forward|mp|mk},{neutral,450}},4);
    run(*reopened,"combosystem/combostages",{
        {neutral,105},{forward,54},{up,4},{mk},{neutral,23},{hp},{neutral,38},{lk},{neutral,14},{mk},
        {neutral,16},{down|hp},{neutral,228},{forward,54},{up,4},{mk},{neutral,23},{hp},{neutral,38},{lk},
        {neutral,14},{mk},{neutral,16},{down|hp},{neutral,22},{up|forward,17},{lk},{neutral,15},{mk},
        {neutral,18},{hp},{neutral,300},{forward,54},{up,4},{neutral,23},{hp},{neutral,38},{lk},{neutral,14},
        {mk},{neutral,16},{down|hp},{neutral,22},{up|forward,17},{lk},{neutral,15},{mk},{neutral,18},{hp},
        {neutral,46},{lk},{neutral,14},{mk},{neutral,16},{down|hp},{neutral,450}},23);
    // Parasoul crosses over before the second launcher in all three sections.
    run(*reopened,"combosystem/ips",{
        {neutral,16},
        {forward,40},{down|hp},{neutral,22},{up|forward,8},{lk},{neutral,15},{mk},{neutral,18},{hp},
        {neutral,48},{lk},{neutral,14},{mk},{neutral,16},{down|hp},{neutral,22},
        {up|back,16},{lk},{neutral,196},
        {forward,40},{down|hp},{neutral,22},{up|forward,8},{lk},{neutral,15},{mk},{neutral,18},{hp},
        {neutral,48},{lk},{neutral,14},{mk},{neutral,16},{down|hp},{neutral,22},
        {up|back,16},{lp},{neutral,246},
        {forward,40},{down|hp},{neutral,22},{up|forward,8},{lk},{neutral,15},{mk},{neutral,18},{hp},
        {neutral,48},{lk},{neutral,14},{mk},{neutral,16},{down|hp},{neutral,22},
        {up|forward,16},{lk,4},{neutral,180}},25);
    // The second six-row sequence is the counter-hit version.
    run(*reopened,"combosystem/undizzy",{
        {neutral,55},{forward,18},{up|forward,10},{mk},{neutral,17},{hp},{neutral,120},{forward,12},{lk},
        {neutral,14},{mk},{neutral,16},{hk},{neutral,202},{forward,200},{up|forward,10},{mk},{neutral,17},
        {hp},{neutral,41},{lk},{neutral,14},{mk},{neutral,16},{hk},{neutral,220},{down|hp},{neutral,22},
        {up|forward,8},{mk},{neutral,165},{down|hp},{neutral,22},{up|forward,8},{hp},{neutral,180},
        {down|hp},{neutral,22},{up|forward,12},{lp},{neutral,15},{mk},{neutral,18},{hp},{neutral,220},
        {forward,40},{down|hp},{neutral,29},{up|forward,8},{mp},{neutral,18},{hp},{neutral,20},{hk},
        {neutral,55},{lp},{neutral,14},{mk},{neutral,16},{down|hp},{neutral,22},{up|forward,17},{lp},
        {neutral,15},{mk},{neutral,18},{hp},{neutral,48},{lk},{neutral,14},{mk},{neutral,16},{down|hp},
        {neutral,22},{up|forward,16},{lk},{neutral,265},
        {forward,40},{down|hp},{neutral,29},{up|forward,8},{mp},{neutral,18},{hp},{neutral,20},{hk},
        {neutral,55},{lp},{neutral,14},{mk},{neutral,16},{down|hp},{neutral,22},{up|forward,17},{lp},
        {neutral,15},{mk},{neutral,18},{hp},{neutral,48},{lk},{neutral,14},{mk},{neutral,16},{down|hp},
        {neutral,22},{up|forward,16},{lk},{neutral,265},
        {forward,40},{down|hp},{neutral,29},{up|forward,8},{mp},{neutral,18},{hp},{neutral,23},{hk},
        {neutral,52},{lk},{neutral,14},{mk},{neutral,16},{hk},{neutral,345}},37);
    // Each tap lands in a different IPS hitstop. Normal attacks are
    // locked, so only the defensive reaction can take the edge.
    run(*reopened,"combosystem/infinitybreakers",{
        {neutral,385},{lp},{neutral,431},{lp},{neutral,654},{lp},{neutral,150}},1);
    // Pushblock a two-hit string, jump during the remaining stun, then
    // repeat into Flatliner. The shared guard-cancel window must still
    // be open as the final move starts.
    run(*reopened,"combosystem/pbgc",{
        {neutral,12},{down|back,100},{up|back,75},{neutral,125},
        {down|back,120},{down|back|lp|mp},{down|back,4},{up|back,50},{neutral,126},
        {down|back,110},{down|back|lp|mp},{down|back,37},{down},{down|forward},{forward|lk|mk},
        {neutral,455}},8);
    // Each Hairball and Updo strength must connect. Cancel Airball after
    // its last hit and use the opposite direction for aerial Gregor after
    // the first Gregor switches sides.
    run(*reopened,"specials/filia_tutorial",{
        {neutral,80},{forward,18},{down},{down|back},{back|lk},{forward,182},{down},{down|back},{back|mk},
        {forward,182},{down},{down|back},{back|hk},{forward,278},
        {up|forward,12},{down},{down|back},{back|lk},{neutral,145},
        {up|forward,12},{down},{down|back},{back|mk},{neutral,151},
        {up,16},{down},{down|back},{back|hk},{neutral,170},
        {up|forward,12},{down},{down|back},{back|lk},{neutral,55},{lp|mp},{neutral,217},
        {forward,36},{down},{down|forward},{forward|lp},{neutral,184},
        {down},{down|forward},{forward|mp},{neutral,184},{down},{down|forward},{forward|hp},{neutral,240},
        {down},{down|forward},{forward|lk},{neutral,79},{down},{down|forward},{forward|lk},{neutral,260},
        {forward,45},{down},{down|forward|lp},{forward,193},{down},{down|forward|mp},
        {forward,193},{down},{down|forward|hp},{neutral,260},
        {down},{down|back},{back|lk|mk},{neutral,336},{up|back,6},{down},{down|forward},{forward|lk|mk},
        {neutral,320},{forward,42},{down},{down|forward|lp|mp},{neutral,430},
        {down},{down|back},{back|lp|mp},{neutral,390}},19);
    // Use different ranges for the three item drops. The teleport feint
    // needs a punch during startup. Cancel the throw into Good Fellows.
    run(*reopened,"specials/peacock_tutorial",{
        {neutral,101},{down},{down|back},{back|lp},{neutral,113},{down},{down|back},{back|hp},{neutral,306},
        {down},{down|back},{back|mp},{neutral,199},{down},{down|forward},{forward|lp},{neutral,194},{down},
        {down|forward},{forward|mp},{neutral,232},{down},{down|forward},{forward|hp},{neutral,137},{down},
        {down|forward},{forward|hp},{neutral,20},{hp},{neutral,141},{down},{down|forward},{forward|hp},
        {neutral,20},{hp},{neutral,16},{hp},{neutral,209},{down},{down|forward},{forward|lk},{neutral,116},
        {down},{down|forward},{forward|mk},{neutral,116},{down},{down|forward},{forward|hk},{neutral,116},
        {down},{down|forward},{forward|lk},{neutral,116},{down},{down|forward},{forward|mk},{neutral,116},
        {down},{down|forward},{forward|hk},{neutral,116},{down},{down|forward},{forward|lk},{neutral,116},
        {down},{down|forward},{forward|mk},{neutral,116},{down},{down|forward},{forward|hk},{neutral,145},
        {down},{down|forward},{forward|hk},{neutral,217},{down},{down|back},{back|lk},{neutral,118},{down},
        {down|back},{back|mk},{neutral,118},{down},{down|back},{back|hk},{neutral,187},{down},{down|back},
        {back|mk},{lp,15},{neutral,213},{down},{down|forward},{forward|lp|mp},{neutral,474},{down},
        {down|forward},{forward|lk|mk},{neutral,870},{forward,52},{lp|lk},{neutral,25},{down},{down|back},
        {back|lp|mp},{neutral,640}},20);
    // Wait for Excellebella and the falling Grab Bag. Hold MK through
    // the Kanchou cross-up and follow Diamond Deflector with the supers.
    run(*reopened,"specials/cerebella_tutorial",{
        {neutral,80},{forward,26},{down},{down|forward},{forward|lp|lk},{neutral,372},{down},{down|back},
        {back|lp|lk},{neutral,340},{forward,26},{down},{down|forward|lp|lk},{neutral,392},{forward,11},
        {up|forward,12},{down},{down|forward},{forward|lp|lk},{neutral,290},{forward,33},{down},
        {down|forward},{forward|lp},{neutral,102},{forward,30},{down},{down|forward},{forward|mp},
        {neutral,118},{forward,20},{down},{down|forward},{forward|hp},{neutral,245},{down|back,45},
        {forward|lk},{neutral,12},{lk},{neutral,99},{down|back,45},{forward|lk},{neutral,16},{lp|lk},
        {neutral,573},{down|back,45},{forward|lk},{neutral,17},{mk,58},{neutral,269},{down|back,45},
        {forward|lk},{neutral,17},{hk},{neutral,265},{up,8},{hp,44},{neutral,88},{up,8},{hp,44},
        {neutral,128},{forward},{down},{down|forward|lp},{neutral,221},{forward,56},{down},{down|forward|mp},
        {neutral,316},{forward,49},{down},{down|forward|hp},{neutral,377},{forward,51},{down},{down|forward},
        {forward|lp|mp},{neutral,636},{forward,70},{down},{back},{up|lp|lk},{neutral,611},{forward,44},
        {down},{down|back},{back|lp|mp},{neutral,553}},22);
    // Set six tears. A Jump lock still permits down-charge to Up plus
    // a kick, but Up by itself cannot leave the ground.
    run(*reopened,"specials/parasoul_tutorial",{
        {neutral,78},{down|back,45},{forward|lp},{neutral,100},{down|back,45},{forward|mp},{neutral,100},
        {down|back,45},{forward|hp},{neutral,212},{down},{down|back},{back|lk},{neutral,45},{down},
        {down|back},{back|mk},{neutral,45},{down},{down|back},{back|hk},{neutral,45},{down},{down|back},
        {back|lk},{neutral,45},{down},{down|back},{back|mk},{neutral,45},{down},{down|back},{back|hk},
        {neutral,175},{forward,16},{down},{down|back},{back|lk},{down,73},{up|lk},{neutral,150},{up,8},
        {neutral,20},{forward,22},{down,50},{up|mk},{neutral,212},{forward,27},{down,50},{up|hk},
        {neutral,240},{down|back,50},{forward|lk},{neutral,193},{down|back,50},{forward|mk},{neutral,201},
        {down|back,50},{forward|hk},{neutral,347},{down},{down|forward},{forward|lp|mp},{neutral,323},{down},
        {down|forward},{forward|lk|mk},{neutral,440},{down},{down|back},{back|lp|mp},{neutral,680}},14);
    // Release HP while holding the Zoom direction. Sneeze and Bite
    // use the detached head’s facing. Attack low after each jump for El Gato.
    run(*reopened,"specials/msfortune_tutorial",{
        {neutral,76},{down},{down|back},{back|lp},{neutral,161},{down},{down|back},{back|mp,90},{neutral,50},
        {up|forward,12},{down},{down|back},{back|hp},{neutral,100},{forward|hp},{forward,3},{neutral,218},
        {forward},{down},{down|forward|hp},{neutral,143},{forward},{down},{down|forward|hp},{neutral,95},
        {down},{down|forward},{forward|hp},{neutral,176},{down},{down|back},{back|lp,107},{neutral,120},
        {down},{down|forward},{forward|lp},{neutral,18},{down|lk},{neutral,427},{down},{down|forward},
        {forward|lp},{neutral,18},{lk},{neutral,315},{up,4},{down},{down|back},{back|lk},{neutral,152},
        {up,4},{down},{down|back},{back|mk},{neutral,152},{up,4},{down},{down|back},{back|hk},{neutral,298},
        {forward},{down},{down|forward|lk},{neutral,158},{forward},{down},{down|forward|mk},{neutral,168},
        {forward},{down},{down|forward|hk},{neutral,229},{down},{down|forward},{forward|lp|mp},{neutral,444},
        {down},{down|back},{back|lp},{neutral,180},{down},{down|forward},{forward|lp|mp},{neutral,416},
        {up|forward,8},{down},{down|back},{back|lk|mk},{neutral,443},{forward,53},{down},{down|back},
        {back|lp|mp},{neutral,650}},22);
    // Fly into HP, intercept the approaching dummy with Stingers,
    // then cancel the light Buer Reaper into another flight.
    run(*reopened,"specials/painwheel_tutorial",{
        {neutral,80},{down},{down|back},{back|lk},{neutral,230},{down},{down|back},{back|lk},{forward,22},
        {hp},{neutral,434},{down},{down|forward},{forward|lp},{neutral,110},{down},{down|forward},
        {forward|mp},{neutral,115},{down},{down|forward},{forward|hp},{neutral,211},{forward,43},{down},
        {down|forward},{forward|lk},{neutral,125},{forward,41},{down},{down|forward},{forward|mk},
        {neutral,110},{forward,155},{down},{down|forward},{forward|hk},{neutral,310},{forward,50},{down},
        {down|forward},{forward|lk},{neutral,53},{down},{down|back},{back|lk},{neutral,265},{down},
        {down|forward},{forward|lp|mp},{neutral,423},{up,7},{down},{down|forward},{forward|lk|mk},
        {neutral,301},{down},{down|back},{back|lk|mk},{neutral,169},{forward,55},{hp},{neutral,230},{down},
        {down|back},{back|lp|mp},{neutral,578}},16);
    // Hold the loading punch, then hold LP to launch the syringe.
    // Reverse the aerial Bypass inputs after each ground cross-up.
    // Counter before and after loading a vial, then use both surgeries.
    run(*reopened,"specials/valentine_tutorial",{
        {neutral,85},{down},{down|forward},{forward|lp},{neutral,98},{down},{down|forward},{forward|mp},
        {neutral,98},{down},{down|forward},{forward|hp},{neutral,186},{down},{down|back},{back|lp},{lp,84},
        {neutral,15},{down},{down|forward},{forward|lp},{lp,31},{neutral,198},{down},{down|back},{back|mp},
        {mp,84},{neutral,15},{down},{down|forward},{forward|lp},{lp,31},{neutral,198},{down},{down|back},
        {back|hp},{hp,84},{neutral,15},{down},{down|forward},{forward|lp},{lp,31},{neutral,198},{down},
        {down|forward},{forward|lk},{neutral,103},{back,160},{up,4},{down},{down|back},{back|lk},
        {neutral,130},{down},{down|forward},{forward|mk},{neutral,120},{back,155},{up,4},{down},{down|back},
        {back|mk},{neutral,145},{down},{down|forward},{forward|hk},{neutral,122},{back,155},{up,4},{down},
        {down|back},{back|hk},{neutral,320},{forward,55},{down},{down|back},{back|lp|lk},{neutral,433},
        {down},{down|forward},{forward|lp|mp},{neutral,350},{down},{down|forward},{forward|lk|mk},
        {neutral,590},{back},{down},{down|back|lk|mk},{neutral,212},{lk},{neutral,171},{down},{down|back},
        {back|lp},{lp,84},{neutral,26},{back},{down},{down|back|lk|mk},{neutral,449},{forward,54},{down},
        {down|back},{back|lp|mp},{neutral,1084},{down},{down|back},{back|mp|mk},{neutral,370}},24);
    // Charge both stances, cancel into the two normal chains, then
    // catch the jump with Opera. Build the missing bar for the second
    // Inferno with Drag n Bite before the final quarter-circle back.
    run(*reopened,"specials/squigly_tutorial",{
        {neutral,82},{down},{down|forward},{forward|lp},{neutral,338},{forward,53},{down},{down|forward},
        {forward|lp},{neutral,363},{down},{down|forward},{forward|mp},{neutral,99},{down},{down|forward},
        {forward|mp},{neutral,261},{down},{down|forward},{forward|hp},{neutral,149},{down},{down|forward},
        {forward|hp},{neutral,210},{down},{down|forward},{forward|mp},{mp,65},{neutral,112},{down},
        {down|forward},{forward|mp},{mp,65},{neutral,218},{down},{down|forward},{forward|lp},{lp,63},
        {neutral,202},{down},{down|forward},{forward|mp},{mp,65},{neutral,482},{down},{down|forward},
        {forward|hp},{hp,65},{neutral,305},{down},{down|forward},{forward|lp},{lp,60},{forward|lp,40},
        {back|lp,43},{lp|lk},{neutral,93},{down},{down|forward},{forward|lp},{lp,62},{lp|lk},{neutral,224},
        {forward},{down},{down|forward|lp},{neutral,284},{down},{down|forward},{forward|lp},{lp,64},{lp|lk},
        {neutral,57},{forward},{down},{down|forward|lp},{neutral,321},{down},{down|forward},{forward|lk},
        {lk,62},{forward|lk,43},{back|lk,42},{lp|lk},{neutral,92},{down},{down|forward},{forward|lk},{lk,61},
        {lp|lk},{neutral,184},{down},{down|forward},{forward|lk},{neutral,181},{down},{down|forward},
        {forward|lk},{lk,65},{neutral,328},{down},{down|forward},{forward|mk},{neutral,179},{down},
        {down|forward},{forward|mk},{mk,64},{neutral,304},{down},{down|forward},{forward|hk},{neutral,154},
        {down},{down|forward},{forward|hk},{hk,62},{neutral,309},{down},{down|forward},{forward|lp},{lp,62},
        {lp|lk},{neutral,48},{forward,114},{hp},{neutral,16},{down},{down|forward},{forward|lp|mp},
        {neutral,21},{lp},{neutral,165},{down},{down|forward},{forward|lk},{lk,62},{lp|lk},{neutral,48},
        {forward,114},{mk},{neutral,12},{down},{down|forward},{forward|lk|mk},{neutral,22},{lk},
        {neutral,210},{up|forward,7},{down},{down|forward},{forward|lk},{neutral,130},{up|forward,7},{down},
        {down|forward},{forward|mk},{neutral,164},{up|forward,7},{down},{down|forward},{forward|hk},
        {neutral,243},{up|forward,7},{down},{down|forward},{forward|lk},{neutral,144},{up|forward,7},{down},
        {down|forward},{forward|lk},{neutral,323},{up|forward,8},{down},{down|forward},{forward|lk},
        {neutral,453},{down},{down|back},{back|lk|mk},{neutral,247},{forward,131},{down},{down|back},
        {back|mk|hk},{neutral,577},{down},{down|back},{back|lk|hk},{neutral,329},{forward,26},{down},
        {down|back},{back|lp|lk},{neutral,345},{forward,70},{down},{down|back},{back|lp|lk},{neutral,468},
        {down},{down|back},{back|lp|mp},{neutral,361},{down},{down|forward},{forward|hp},{neutral,111},
        {down},{down|forward},{forward|hp},{neutral,111},{down},{down|forward},{forward|hp},{neutral,111},
        {down},{down|forward},{forward|hp},{neutral,111},{down},{down|forward},{forward|hp},{neutral,111},
        {down},{down|forward},{forward|hp},{neutral,111},{down},{down|forward},{forward|hp},{neutral,111},
        {down},{down|forward},{forward|hp},{neutral,111},{down},{down|forward},{forward|hp},{neutral,111},
        {down},{down|forward},{forward|hp},{neutral,111},{down},{down|forward},{forward|hp},{neutral,111},
        {down},{down|forward},{forward|hp},{neutral,111},{down},{down|forward},{forward|hp},{neutral,111},
        {down},{down|forward},{forward|hp},{neutral,111},{down},{down|forward},{forward|hp},{neutral,111},
        {down},{down|forward},{forward|hp},{neutral,111},{down},{down|forward},{forward|hp},{neutral,111},
        {down},{down|forward},{forward|hp},{neutral,111},{down},{down|forward},{forward|hp},{neutral,111},
        {down},{down|forward},{forward|hp},{neutral,111},{down},{down|back},{back|lp|mp},{neutral,432}},41);
    // Summon each servant twice across separate combos. Use Rebound on
    // contact, jump past the opponent to recover blood, then taunt before
    // Crimson Scourge. Build a third bar again with crouching HP.
    run(*reopened,"specials/eliza_tutorial",{
        {neutral,98},{forward,26},{down},{down|forward|lp},{neutral,20},{mp},{neutral,18},{hp},{neutral,217},
        {forward,17},{down},{down|forward|lp},{neutral,22},{lp},{neutral,195},{forward,41},{down},
        {down|forward|mp},{neutral,21},{hp},{neutral,211},{forward,27},{down},{down|forward|lp},{neutral,23},
        {hp},{neutral,232},{forward},{down},{down|forward|hp},{neutral,24},{up|forward,24},{hk},
        {neutral,284},{forward,47},{down},{down|back},{back|lk},{neutral,153},{forward,42},{down},
        {down|back},{back|mk},{neutral,175},{forward,52},{down},{down|back},{back|hk},{neutral,233},{down},
        {down|forward},{forward|lk},{neutral,190},{down},{down|forward},{forward|lk},{neutral,342},{down},
        {down|forward},{forward|mk},{neutral,210},{down},{down|forward},{forward|mk},{neutral,299},
        {forward,38},{down},{down|forward},{forward|hk},{neutral,236},{down},{down|forward},{forward|hk},
        {neutral,323},{forward,43},{down},{down|back},{back|lp},{neutral,221},{forward,45},{down},
        {down|back},{back|mp},{neutral,232},{forward,46},{down},{down|back},{back|hp},{neutral,330},
        {forward,48},{down},{down|back},{back|lp},{neutral,91},{down},{down|back},{back|lk},{neutral,238},
        {forward,45},{down},{down|back},{back|lp},{neutral,87},{lp},{neutral,254},{down|lp|lk},{neutral,223},
        {mp},{neutral,221},{hp},{neutral,351},{forward,39},{lp},{neutral,17},{back|lp|mp},{neutral,266},
        {up|forward,11},{down},{down|back},{back|lp},{neutral,210},{forward,17},{up|forward,10},{down},
        {down|back},{back|mp},{neutral,328},{up|forward,12},{down},{down|back},{back|hp},{neutral,313},
        {forward,45},{down},{down|back},{back|lp},{neutral,107},{up,11},{lp},{neutral,296},{up,5},{lp},
        {neutral,253},{up,6},{mp},{neutral,342},{back,16},{up,27},{hp},{neutral,397},{forward,45},{down},
        {down|back},{back|mp},{neutral,263},{forward,45},{down},{down|back},{back|lp},{neutral,86},{down},
        {down|forward},{forward|lk|mk},{neutral,492},{forward,45},{down},{down|back},{back|mp},{neutral,149},
        {down},{down|back},{back|lk},{neutral,102},{forward,87},{neutral,239},{up|forward,42},{forward,16},
        {neutral,214},{mk,4},{lp,4},{down,4},{lk,4},{mp,4},{neutral,229},{forward,56},{down},{down|forward},
        {forward|lk|mk},{neutral,495},{forward,44},{down},{down|forward},{forward|lp|mp},{neutral,336},
        {down},{down|back},{back|lk},{neutral,150},{forward,44},{down},{down|forward},{forward|lp|mp},
        {neutral,440},{up|forward,10},{down},{down|forward},{forward|lk|mk},{neutral,662},{up,9},{down},
        {down|forward},{forward|lk|mk},{neutral,678},{down},{down|back},{back|lp|mp},{neutral,604},{down|hp},
        {neutral,99},{down|hp},{neutral,99},{down|hp},{neutral,99},{down|hp},{neutral,99},{down|hp},
        {neutral,99},{down|hp},{neutral,99},{down|hp},{neutral,99},{down|hp},{neutral,99},{down|hp},
        {neutral,99},{down|hp},{neutral,99},{down|hp},{neutral,99},{down|hp},{neutral,146},{down},
        {down|back},{back|lp|mp},{neutral,516}},47);
    // Cancel the aerial HK into HP. Reverse the second throw and super
    // after crossing sides. Gain the missing bar with standing HK before
    // the second Twice Shy, then use a full circle into throw.
    run(*reopened,"specials/fukua_tutorial",{
        {neutral,99},{up|forward,31},{hk},{neutral,183},{up,26},{hk},{neutral,13},{hp},{neutral,177},{down},
        {down|forward},{forward|lp},{neutral,188},{down},{down|forward},{forward|mp},{neutral,201},
        {forward,64},{down},{down|forward},{forward|hp},{neutral,214},{up,7},{down},{down|forward},
        {forward|mp},{neutral,168},{forward,41},{up,6},{down},{down|forward},{forward|lp},{neutral,165},
        {back,85},{up,4},{down},{down|forward},{forward|hp},{neutral,239},{forward,33},{down},{down|forward},
        {forward|lk},{neutral,134},{forward,41},{down},{down|forward},{forward|mk},{neutral,157},
        {forward,53},{down},{down|forward},{forward|hk},{neutral,211},{down},{down|back},{back|lk},
        {neutral,168},{down},{down|back},{back|mk},{neutral,168},{down},{down|back},{back|hk},{neutral,378},
        {forward,50},{down},{down|forward},{forward|lp|lk},{neutral,298},{back,164},{down},{down|back},
        {back|lp|lk},{neutral,400},{forward,53},{down},{down|back},{back|lp|lk},{neutral,313},{back,78},
        {down},{down|forward},{forward|lp|lk},{neutral,384},{down},{down|forward},{forward|lp|mp},
        {neutral,255},{down},{down|forward},{forward|lp|mp},{neutral,374},{up,7},{down},{down|forward},
        {forward|lp|mp},{neutral,259},{up,7},{down},{down|forward},{forward|lp|hp},{neutral,321},
        {forward,144},{up,7},{down},{down|forward},{forward|mp|hp},{neutral,367},{forward,37},{down},
        {down|forward},{forward|lk|mk},{neutral,394},{forward,136},{up|forward,6},{down},{down|forward},
        {forward|lk|mk},{neutral,422},{down},{down|back},{back|lk|mk},{neutral,328},{down},{down|forward},
        {forward|lk|mk},{neutral,418},{forward,45},{down},{down|back},{back|lp|mp},{neutral,457},
        {forward,126},{hk},{neutral,123},{hk},{neutral,156},{hk},{neutral,156},{hk},{neutral,156},{hk},
        {neutral,156},{hk},{neutral,156},{hk},{neutral,156},{hk},{neutral,156},{hk},{neutral,156},{hk},
        {neutral,156},{hk},{neutral,156},{hk},{neutral,156},{hk},{neutral,156},{hk},{neutral,156},{hk},
        {neutral,156},{down},{down|back},{back|lp|mp},{neutral,511},{forward,52},{back},{down|back},{down},
        {down|forward},{forward},{up|forward},{up},{up|back},{back|lp|lk},{neutral,460}},26);
    // Recover the chair on both sides. Chain fresh strikes during Clinch Up,
    // build Hype and push the opponent to the corner before the Moonsault
    // regrab. Finish Wulfamania with two EX slams and Da Grendel Killa.
    run(*reopened,"specials/beowulf_tutorial",{
        {neutral,103},{down},{down|forward},{forward|lp},{neutral,235},{up|forward,56},{forward,44},{lk|mk},
        {neutral,163},{down},{down|forward},{forward|lp},{neutral,137},{up|forward,56},{forward,52},{lk|mk},
        {neutral,183},{down},{down|back},{back|mp},{neutral,164},{up|back,52},{neutral,14},{lk|mk},
        {neutral,151},{forward,16},{lk|mk},{neutral,152},{down},{down|forward},{forward|hp},{neutral,189},
        {up|forward,56},{forward,118},{lk|mk},{neutral,194},{up|forward,14},{down|hk},{neutral,143},{lk|mk},
        {neutral,174},{back,13},{lk|mk},{neutral,184},{forward,46},{down|hp},{neutral,126},{down},
        {down|forward},{forward|lp},{neutral,123},{forward,54},{down|hp},{neutral,416},{forward,46},
        {down|hk},{neutral,126},{down},{down|forward},{forward|lp},{neutral,123},{forward,54},{down|hk},
        {neutral,341},{forward,46},{hp},{neutral,167},{down},{down|forward},{forward|lp},{neutral,141},
        {forward,122},{hp},{neutral,384},{up|forward,28},{hp},{neutral,154},{down},{down|forward},
        {forward|lp},{neutral,152},{forward,29},{up|forward,25},{hp},{neutral,337},{up,24},{hp},
        {neutral,363},{forward,53},{lp|lk},{neutral,244},{forward,85},{lp|lk},{neutral,363},{forward,49},
        {lp|lk},{neutral,27},{forward|lp},{neutral,233},{forward,88},{lp|lk},{neutral,26},{back|lp},
        {neutral,315},{forward,46},{lp|lk},{neutral,27},{lp},{neutral,22},{lp},{neutral,22},{lp},
        {neutral,22},{lp},{neutral,336},{forward,47},{lp|lk},{neutral,27},{lk},{neutral,22},{lk},
        {neutral,22},{lk},{neutral,22},{lk},{neutral,311},{forward,48},{lp|lk},{neutral,27},{lp},
        {neutral,22},{lk},{neutral,22},{lp},{neutral,22},{lk},{neutral,273},{forward,51},{lp|lk},
        {neutral,24},{forward,93},{neutral,212},{forward,84},{lp|lk},{neutral,24},{back,91},{neutral,245},
        {forward,51},{lp|lk},{neutral,27},{up,46},{neutral,268},{forward,41},{lp|lk},{neutral,26},
        {up|forward,46},{neutral,269},{forward,28},{lp|lk},{neutral,26},{up|back,45},{neutral,273},
        {forward,53},{lp|lk},{neutral,26},{up,12},{down|lk},{neutral,258},{forward,53},{lp|lk},{neutral,26},
        {forward|lk},{neutral,267},{back,48},{lp|lk},{neutral,26},{up,12},{back|lk},{neutral,254},
        {forward,52},{lp|lk},{neutral,26},{back|lk},{neutral,263},{back,66},{lp|lk},{neutral,27},{up,12},
        {forward|lk},{neutral,320},{down},{down|forward},{forward|lp},{neutral,171},{forward,58},{lp|lk},
        {neutral,25},{up|forward,18},{down|lk},{neutral,281},{back,89},{neutral,37},{forward,91},{lp|lk},
        {neutral,26},{up|back,14},{down|lk},{neutral,267},{down},{down|forward},{forward|lp},{neutral,161},
        {forward,58},{lp|lk},{neutral,23},{forward|lk},{neutral,261},{down},{down|back},{back|lp},
        {neutral,190},{up|back,54},{back,47},{neutral,20},{lp|lk},{neutral,27},{back|lk},{neutral,347},
        {forward,52},{lp|lk},{neutral,27},{down|lk},{neutral,478},{forward,51},{lp|lk},{neutral,25},{down},
        {down|forward},{forward|mp|mk},{neutral,311},{down},{down|forward},{forward|lk},{neutral,148},{down},
        {down|back},{back|mk},{neutral,177},{down},{down|forward},{forward|hk},{neutral,245},{back,74},
        {down},{down|forward},{forward|lk},{neutral,40},{forward|lk},{neutral,264},{back,74},{down},
        {down|forward},{forward|lk},{neutral,40},{forward|lk},{neutral,20},{forward|lk},{neutral,293},
        {up|forward,6},{down},{down|forward},{forward|lk},{neutral,191},{up,9},{down},{down|back},{back|mk},
        {neutral,237},{up|back,6},{down},{down|back},{back|hk},{neutral,294},{back,74},{up,8},{down},
        {down|forward},{forward|lk},{neutral,40},{forward|lk},{neutral,309},{down},{down|forward},
        {forward|lp|lk},{neutral,269},{forward,49},{down},{down|forward},{forward|lp|lk},{neutral,453},
        {down},{down|forward},{forward|lp|mp},{neutral,296},{down},{down|forward},{forward|lp|mp},
        {neutral,380},{down},{down|back},{back|lk|mk},{neutral,417},{forward,29},{down},{down|back},
        {back|lp|mp},{neutral,727},{lp,163},{neutral,199},{lp,179},{neutral,183},{lp,265},{neutral,229},
        {back,121},{mp,108},{neutral,64},{mp,112},{neutral,64},{mp,136},{neutral,238},{lp,2},{mp,2},
        {forward,2},{lk,2},{mk,2},{neutral,208},{lp,3},{mp,3},{forward,3},{forward|lk,3},{forward|mk,3},
        {neutral,297},{forward,54},{lp|lk},{neutral,25},{forward|lp|mp},{neutral,405},{lp,2},{mp,2},
        {forward,2},{lk,2},{mk,2},{neutral,187},{forward,53},{lp|lk},{neutral,25},{up,13},{down|lk|mk},
        {neutral,348},{lp,2},{mp,2},{forward,2},{lk,2},{mk,2},{neutral,188},{forward,54},{lp|lk},
        {neutral,25},{forward|lk|mk},{neutral,362},{lp,2},{mp,2},{forward,2},{lk,2},{mk,2},{neutral,188},
        {forward,54},{lp|lk},{neutral,25},{back|lk|mk},{neutral,362},{lp,2},{mp,2},{forward,2},{lk,2},{mk,2},
        {neutral,188},{forward,54},{lp|lk},{neutral,25},{down|lk|mk},{neutral,467},{down},{down|forward},
        {forward|lp},{neutral,150},{lp,2},{mp,2},{forward,2},{lk,2},{mk,2},{neutral,198},{up|forward,56},
        {forward,54},{neutral,26},{down|hp},{neutral,21},{lk|mk},{neutral,253},{down},{down|forward},
        {forward|lp},{neutral,150},{lp,2},{mp,2},{forward,2},{lk,2},{mk,2},{neutral,198},{up|forward,56},
        {forward,54},{neutral,26},{down|hk},{neutral,21},{lk|mk},{neutral,253},{lp,2},{mp,2},{forward,2},
        {lk,2},{mk,2},{neutral,197},{down},{down|forward},{forward|lp},{neutral,168},{down},{neutral},
        {down|lk|mk},{neutral,331},{lp,2},{mp,2},{forward,2},{lk,2},{mk,2},{neutral,197},{down},
        {down|forward},{forward|lp},{neutral,168},{down},{neutral},{down|lk|mk},{neutral,7},{lk|mk,75},
        {neutral,263},{lp,83},{neutral,137},{back,74},{down},{down|forward},{forward|lk},{neutral,40},
        {forward|lk},{neutral,20},{forward|lk},{neutral,21},{up|lk|mk},{neutral,316},{lp,83},{neutral,101},
        {back,74},{up,8},{down},{down|forward},{forward|lk},{neutral,40},{forward|lk},{neutral,20},
        {up|lk|mk},{neutral,321},{lp,2},{mp,2},{forward,2},{lk,2},{mk,2},{neutral,182},{forward,56},{hp},
        {neutral,109},{forward,56},{hp},{neutral,109},{forward,56},{hp},{neutral,109},{forward,56},{hp},
        {neutral,109},{forward,56},{hp},{neutral,109},{forward,56},{hp},{neutral,109},{forward,56},{hp},
        {neutral,109},{forward,56},{hp},{neutral,109},{forward,56},{hp},{neutral,109},{forward,93},{down},
        {down|back},{back|lp|mp},{neutral,411},{down|lp|mp},{neutral,514},{forward,54},{back},{down|back},
        {down},{down|forward},{forward},{up|forward},{up},{up|back},{back|lp|lk},{neutral,650},{forward,54},
        {back},{down|back},{down},{down|forward},{forward},{up|forward},{up},{up|back},{back|lp|lk},
        {neutral,194},{lp},{neutral,35},{lp},{neutral,35},{lp},{neutral,35},{lp},{neutral,35},{lp},
        {neutral,385},{forward,54},{back},{down|back},{down},{down|forward},{forward},{up|forward},{up},
        {up|back},{back|lp|lk},{neutral,194},{forward|lp|mp},{neutral,81},{forward|lp|mp},{neutral,81},
        {back|lk|mk},{neutral,338}},143);
    // Jump-cancel the first attack and release the mine. Hold both kicks
    // for Magnetic Trap and use a separate air catch after the launcher.
    run(*reopened,"specials/robofortune_tutorial",{
        {neutral,96},{up|forward,18},{mk},{neutral,17},{up,12},{neutral,174},{forward,34},{down|mk},
        {neutral,18},{down|hp},{neutral,236},{forward,34},{down|mk},{neutral,18},{hp},{neutral,232},
        {forward,49},{hk},{neutral,423},{down|hk},{neutral,119},{down|hk},{neutral,119},{down|hk},
        {neutral,119},{down|hk},{neutral,231},{down|hk},{neutral,79},{down},{down|back},{back|lk},
        {neutral,211},{down|hk},{neutral,79},{down},{down|back},{back|mk},{neutral,740},{down|hk},
        {neutral,81},{down},{down|back},{back|hk},{neutral,529},{down|hk},{neutral,76},{down|hk},
        {neutral,85},{down},{down|back},{back|hk},{neutral,677},{down|hk},{neutral,74},{down|hk},
        {neutral,75},{down|hk},{neutral,78},{down},{down|back},{back|hk},{neutral,687},{down|hk},
        {neutral,87},{forward,36},{hk},{neutral,25},{up|forward,49},{neutral,273},{down},{down|forward},
        {forward|lp},{neutral,145},{down},{down|forward},{forward|mp},{neutral,159},{down},{down|forward},
        {forward|hp},{neutral,268},{up,5},{down},{down|forward},{forward|lp},{neutral,179},{up,5},{down},
        {down|forward},{forward|mp},{neutral,183},{up,5},{down},{down|forward},{forward|hp},{neutral,283},
        {forward,18},{down},{down|forward},{forward|lk},{neutral,298},{forward,46},{down},{down|forward},
        {forward|mk},{neutral,289},{forward,22},{down},{down|forward},{forward|hk},{neutral,346},{hp,2},
        {lk,2},{back,2},{lp,2},{neutral,2},{lp,2},{neutral,175},{hp,2},{lk,2},{back,2},{lp,2},{neutral,2},
        {lp,2},{neutral,277},{hp,2},{lk,2},{back,2},{lp,2},{neutral,2},{lp,2},{neutral,141},{down|hk},
        {neutral,94},{down|hk},{neutral,86},{down|hk},{neutral,225},{down},{down|back},{back|hk},
        {neutral,586},{forward,46},{down},{down|forward},{forward|lk|mk,173},{neutral,367},{forward,364},
        {hk},{neutral,40},{down},{down|forward},{forward|lk|mk,182},{neutral,336},{down},{down|forward},
        {forward|lp|mp},{neutral,597},{down},{down|forward},{forward|lp|mp,98},{neutral,595},{down},
        {down|forward},{forward|lp|mp},{hp,108},{neutral,610},{forward,56},{down},{down|back},{back|lp|mp},
        {neutral,1340},{down},{down|back},{back|lp|mp},{neutral,224},{down|hk},{neutral,110},{down},
        {down|back},{back|lp},{neutral,338}},53);
    // Chain the North Knuckle and Re-Entry followups. Hold each heavy
    // during Star Power, cancel the Sagan Beam, then time Reflection
    // Nebula against the punch after the training partner lands.
    run(*reopened,"specials/annie_tutorial",{
        {neutral,103},{forward,40},{forward|mp},{neutral,239},{forward,46},{forward|hp},{neutral,246},
        {forward,52},{down},{down|forward|lp},{neutral,239},{forward,109},{down},{down|forward|mp},
        {neutral,239},{forward,109},{down},{down|forward|hp},{neutral,359},{down},{down|forward},
        {forward|lp},{neutral,244},{down},{down|forward},{forward|mp},{neutral,244},{down},{down|forward},
        {forward|hp},{neutral,244},{forward,41},{down},{down|back},{back|lp},{neutral,209},{forward,35},
        {down},{down|back},{back|lp},{neutral,19},{lp},{neutral,18},{lp},{neutral,241},{forward,35},{down},
        {down|back},{back|mp},{neutral,248},{forward,34},{down},{down|back},{back|mp},{neutral,20},{mp},
        {neutral,19},{mp},{neutral,298},{forward,35},{down},{down|back},{back|hp},{neutral,248},{forward,34},
        {down},{down|back},{back|hp},{neutral,20},{hp},{neutral,19},{hp},{neutral,298},{forward,38},{up,9},
        {down},{down|forward},{forward|lk},{neutral,247},{forward,17},{up,8},{down},{down|forward},
        {forward|mk},{neutral,171},{forward,7},{up,8},{down},{down|forward},{forward|hk},{neutral,381},
        {forward,36},{up,12},{down},{down|forward},{forward|lk},{neutral,18},{lk},{neutral,13},{lk},
        {neutral,14},{lk},{neutral,10},{lk},{neutral,245},{down},{down|forward},{forward|lp|mp},
        {neutral,376},{up,9},{down},{down|forward},{forward|lp|mp},{neutral,448},{forward,35},{down},
        {down|forward},{forward|lk|mk},{neutral,557},{forward,41},{down},{down|back},{back|lk|mk},
        {neutral,572},{forward,42},{down},{down|back},{back|lp|mp},{neutral,772},{down},{neutral},
        {down|lk|mk},{neutral,279},{forward,64},{neutral},{hp,100},{neutral,39},{forward,76},{neutral},
        {hk,102},{neutral,39},{forward,99},{forward|hp,105},{neutral,270},{down},{neutral},{down|lk|mk},
        {neutral,279},{forward,59},{up,9},{hp,98},{neutral,67},{forward,113},{up,9},{hk,112},{neutral,272},
        {down},{neutral},{down|lk|mk},{neutral,279},{forward,64},{down|hp,101},{neutral,257},{down},
        {neutral},{down|lk|mk},{neutral,281},{down},{down|forward},{forward|lp|mp},{neutral,87},{down|lp|lk},
        {neutral,246},{down},{neutral},{down|lk|mk},{neutral,281},{forward,64},{neutral},{down},{neutral},
        {down|lk|mk},{neutral,488},{down},{neutral},{down|lk|mk},{neutral,281},{forward,64},{up,6},{neutral},
        {down},{neutral},{down|lk|mk},{neutral,488},{forward,64},{back},{neutral},{back},{forward},{down},
        {up|lp|mp},{neutral,402},{back},{neutral},{back},{forward},{down},{up|lp},{neutral,460}},46);
    check(skullgirls::read_progress(session.lesson_file())==finished,"Saved IDs match exactly the keyboard runs");
    std::cout<<"Saved "<<finished.size()<<" complete keyboard runs\n";
}
