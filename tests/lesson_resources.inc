// Use short test callbacks in real lesson encounters. Neither callback
// completes the lesson or changes the player's saved progress.
void check_lesson_resources(Menu& m) {
    const auto start=[&](const std::string& script,const char* update) {
        m.open_lessons(false);
        const auto found=std::find_if(m.lessons.begin(),m.lessons.end(),
            [&](const auto& entry){return entry.script==script;});
        check(found!=m.lessons.end(),"Resource lesson missing: "+script);
        m.lesson_cursor=found-m.lessons.begin();
        m.begin_lesson();
        m.finish_practice(nullptr);
        m.tutor->load(std::string("setInit(function() end) setUpdate(function() ")+update+" end)");
        m.practice_tick();
        check(m.tutor->error().empty()&&m.tutor->diagnostic().empty(),"Resource callback failed: "+script);
    };
    const auto leave=[&] {
        check(!m.tutor->lesson().finished,"Resource probe did not submit a completion");
        m.leave_lesson();
        m.training_input(VK_ESCAPE,false,true);
    };
    start("core/training/combosystem/doublesnaps.lua",R"(
        getChar(0).SuperBar = 100
        getChar(3).Lifebar = 500
        getChar(4).Lifebar = 0
        getChar(4).SuperBar = 300
    )");
    check(m.practice_players[0].exact_meter()==100&&m.practice_players[1].exact_meter()==300,
          "Lesson meter writes reach the correct team even through a reserve");
    check(m.hud_stats[1].exact_life()==500&&m.practice_teams[1].health[1].exact_life()==0,
          "Point and offscreen reserve own distinct lesson life values");
    const auto frame=m.original_ai_frame(3);
    check(frame.characters.at(3).value().state.variables[0x40]==500&&
          frame.characters.at(4).value().state.variables[0x40]==0&&
          frame.characters.at(4).value().state.variables[0x42]==300,
          "The next script frame sees lesson resource writes");
    leave();

    start("core/training/specials/robofortune_tutorial.lua",R"(
        local player = getChar(0)
        player.SuperBar = 100
        if player:hasTag("Super") then player.SuperBar = 0 end
    )");
    // Quarter-circle forward, then keep LP+MP held through the upgrade window.
    for(unsigned i=0;i<85;++i) {
        m.practice_keys_held[0]=i==0?4:i==1?6:i==2?(2|48):48;
        m.practice_tick();
    }
    const auto& player=m.practice_players[0];
    check(player.robofortune&&player.robofortune->move==181&&player.robofortune->value(0xa8)==0&&
          player.exact_meter()==0,"Holding both punches cannot upgrade the one-bar tutorial beam");
    leave();

    // The installed Blocking lesson bans movement, attacks and jumps. Back
    // must still reach the guard test without walking away from the jab.
    m.open_lessons(false);
    m.lesson_cursor=1;
    check(m.lessons.at(1).script=="core/training/beginner/blocking.lua","Blocking lesson entry");
    m.begin_lesson();
    m.finish_practice(nullptr);
    auto& ui=m.tutor->lesson();
    for(unsigned i=0;i<5;++i) {
        if(ui.explaining)m.practice_input(VK_RETURN,false);
        m.practice_tick();
    }
    const float start_x=player.practice_x;
    m.practice_input(VK_LEFT,false);
    m.practice_input(VK_UP,false);
    m.practice_input('A',false);
    for(unsigned i=0;i<45;++i)m.practice_tick();
    check(player.practice_x==start_x&&player.practice_left&&!player.practice_up&&
          player.jump_height==0&&player.active_normal<0&&m.practice_keys_previous[0]==1,
          "Blocking keeps the back direction without walking, jumping or attacking");
    for(unsigned i=0;i<75;++i)m.practice_tick();
    check(!ui.rows.empty()&&ui.rows.front().done&&m.tutor->error().empty(),
          "An actual blocked jab earns credit while movement is restricted");
    leave();

    // After two real tags, Parasoul and Filia are reserves one and two.
    // Only the called member's exit taunt should appear in the lesson API.
    m.open_lessons(false);
    m.lesson_cursor=5;
    check(m.lessons.at(5).script=="core/training/beginner/teamdynamics.lua","Team Dynamics lesson entry");
    m.begin_lesson();
    m.finish_practice(nullptr);
    auto& team_ui=m.tutor->lesson();
    const auto advance=[&](unsigned ticks,unsigned buttons=0) {
        for(unsigned i=0;i<ticks;++i) {
            if(m.tutor->lesson().explaining)m.practice_input(VK_RETURN,false);
            m.practice_keys_held[0]=i==0?buttons:0;
            m.practice_tick();
        }
    };
    advance(55);
    advance(301,(1u<<5)|(1u<<8)); // MP+MK
    advance(301,(1u<<6)|(1u<<9)); // HP+HK
    const auto& team=m.practice_teams[0];
    check(team.active_slot==2&&team_ui.locks(3).contains("TagOut"),
          "Team Dynamics locks the new point during the assist objectives");
    for(unsigned tag:{32u|256u,64u|512u}) {
        advance(3,tag); // MP+MK, HP+HK
        check(team.active_slot==2&&!team.tag&&!team.assist&&player.active_normal<0,
              "A forbidden tag leaves Cerebella on point without starting an attack");
    }
    const auto taunt=skullgirls::OriginalAi::hash("AssistTaunt");
    for(unsigned slot=0;slot<2;++slot) {
        advance(1,(1u<<4)|(1u<<(8+slot))); // LP+MK, then LP+HK
        bool saw_taunt=false;
        for(unsigned i=0;i<360;++i) {
            if(team.assist) {
                check(team.assist->actor.slot==slot,"Called the expected reserve");
                const auto view=m.original_ai_frame(3);
                const auto& sprite=view.characters[1+slot].value();
                const auto& other=view.characters[2-slot].value();
                check(std::find(other.tags.begin(),other.tags.end(),taunt)==other.tags.end(),
                      "Assist exit cannot credit the other reserve");
                check(bool(team.regular_departures[slot]),"Called member retains its reserve actor");
                const auto& p=team.regular_departures[slot]->playback;
                const bool exiting=p.table->names.at(p.move)=="NotPoint_ExitScreen_Taunt";
                check((std::find(sprite.tags.begin(),sprite.tags.end(),taunt)!=sprite.tags.end())==exiting,
                      "AssistTaunt follows the installed exit animation only");
                saw_taunt|=exiting&&p.pose>1;
            }
            advance(1);
        }
        check(saw_taunt&&!team.assist,"The called member displayed its taunt and returned offscreen");
    }
    check(team_ui.rows.at(0).text=="Snapback 1"&&m.tutor->error().empty(),
          "Both authored assist exits advance Team Dynamics to Snapbacks");
    leave();

    // Stunt Double forbids the reserve's ordinary assist, but needs the
    // forward tag chord to select AlphaCounter during blockstun.
    m.open_lessons(false);
    m.lesson_cursor=23;
    check(m.lessons.at(23).script=="core/training/combosystem/alphacounters.lua","Stunt Double lesson entry");
    m.begin_lesson();
    m.finish_practice(nullptr);
    advance(15);
    const auto& lesson=m.tutor->lesson();
    check(lesson.locks(1).contains("TagOut")&&lesson.locks(2).contains("AssistCalled")&&
          !lesson.locks(2).contains("AlphaCounter"),"Stunt Double installs separate point and reserve locks");
    advance(15,16u|256u); // LP+MK
    check(!team.assist&&!team.tag&&team.active_slot==0,"Locked Big Band cannot be called as an assist");
    // EnemyAhead must reach the near-edge threshold before Parasoul
    // stops walking and throws the jab. Keep Back held until it arrives.
    for(unsigned i=0;i<60;++i)advance(1,1u);
    check(lesson.rows.size()==2&&lesson.rows[0].done&&!lesson.rows[1].done&&player.blockstun,
          "Standing guard blocks the installed Stunt Double jab");
    const float meter=player.exact_meter();
    advance(1,2u|32u|256u); // Forward + MP+MK
    check(team.tag&&team.tag->kind==Menu::PracticeTag::Kind::guard&&team.tag->incoming.slot==1&&
          player.exact_meter()==meter-100.f,"Stunt Double spends one bar and selects Big Band");
    advance(20);
    check(team.active_slot==1&&lesson.rows.at(1).done&&m.tutor->error().empty()&&m.tutor->diagnostic().empty(),
          "The real guard handoff earns both first-section objectives");
    leave();
}
