    std::optional<skullgirls::ReplayFile> replay_source;
    std::optional<skullgirls::ReplayHostData> replay_host_source;
    skullgirls::OriginalReplayControls replay_controls;
    int replay_cursor=0;unsigned replay_simulation_frame=1;
    bool replay_finished=false,replay_advancing=false,replay_takeover_frame=false;
    std::array<PracticeInput,2> replay_applied_inputs{};
    std::array<std::uint32_t,2> replay_applied_random{};
    struct ReplaySnapshot {NetplayState state;unsigned frame=1;bool finished=false;};
    skullgirls::ReplayCheckpoints<ReplaySnapshot> replay_checkpoints;
    void replay_restore_random(const std::array<std::uint32_t,2>& random) {
        training_rng_state=random[0];training_random.seed(random[1]);
    }
    void replay_install(skullgirls::ReplayFile file) {
        if(file.round.frames.empty())throw std::runtime_error("Replay has no input frames");
        auto host=skullgirls::read_replay_host(file.round.trailer,file.round.frames.size());
        std::array<std::vector<int>,2> teams;std::array<std::vector<std::size_t>,2> colors;
        for(unsigned side=0;side<2;++side) {
            if(file.metadata.fight.teams[side].empty()||file.metadata.fight.teams[side].size()>3)throw std::runtime_error("Invalid replay team");
            for(const auto& member:file.metadata.fight.teams[side]) {
                const auto name=skullgirls::story_fold(member.name);const auto at=std::find(roster.begin(),roster.end(),name);
                if(at==roster.end()||name=="bossmarie")throw std::runtime_error("Replay fighter is not playable: "+member.name);
                const auto id=int(at-roster.begin());
                const auto color=std::find_if(palettes[id].begin(),palettes[id].end(),[&](const auto& p){return p.number==member.color;});
                if(color==palettes[id].end())throw std::runtime_error("Replay palette is unavailable");
                const auto index=std::size_t(color-palettes[id].begin());
                // Local selection advances the palette for each repeated fighter.
                // The host trailer retains each slot's own assist and input state.
                for(std::size_t i=0;i<teams[side].size();++i)
                    if(teams[side][i]==id&&(!host||colors[side][i]==index))
                        throw std::runtime_error("Replay repeats a fighter on one team");
                teams[side].push_back(id);colors[side].push_back(index);
            }
        }
        const auto stage=std::find_if(stages.begin(),stages.end(),[&](const auto& s){return skullgirls::story_fold(s.id)==skullgirls::story_fold(file.metadata.fight.world);});
        if(stage==stages.end())throw std::runtime_error("Replay stage is unavailable");
        if(host)for(const auto& side:host->initial.assists)for(auto choice:side)if(choice>8)throw std::runtime_error("Invalid host replay assist choice");
        replay_record.reset();replay_record_host={};replay_record_tick=false;
        replay_ui_active=false;dummy_recording.reset();dummy_playing.reset();dummy_armed=false;
        if(audio)audio->clear_opponent_voices();
        replay_source=std::move(file);replay_host_source=std::move(host);replay_playing=true;
        local_versus=true;cpu_quick_match=local_tournament=network_mode=false;story.reset();arcade.reset();lesson_active=false;
        fighters=std::move(teams);locked_colors=std::move(colors);for(unsigned side=0;side<2;++side)team_size[side]=int(fighters[side].size());
        stage_selection.reset();stage_selection.resolved=std::size_t(stage-stages.begin());
        practice_paused=false;practice_keys_held={};practice_keys_previous={};practice_attack_edges={};controller_held={};versus_match={};
        replay_restore_random(replay_source->metadata.random);
    }
    void replay_initialize_intro(std::array<unsigned,2>& held) {
        if(!replay_playing||!replay_source)return;
        replay_cursor=0;replay_simulation_frame=1;replay_finished=replay_advancing=false;replay_controls={};replay_checkpoints.clear();
        replay_restore_random(replay_source->metadata.random);
        practice_intro_cycle=practice_win_cycle=0;practice_stage_tick=0;next_effect_id=1;held={};
        if(replay_host_source) {
            const auto& initial=replay_host_source->initial;
            practice_intro_cycle=initial.intro_cycle;practice_win_cycle=initial.win_cycle;practice_stage_tick=initial.stage_tick;next_effect_id=initial.next_entity;
            versus_match.wins=initial.wins;practice_keys_held=initial.held;practice_keys_previous=initial.previous;held=initial.intro_buttons;
        }
        practice_attack_edges={};controller_held={};
    }
    const skullgirls::FoitMoveTable::Assist* replay_assist(unsigned side,unsigned slot)const {
        if(!replay_playing||!replay_source||replay_host_source||side>=2||slot>=fighters[side].size())return nullptr;
        const auto ordinal=replay_source->metadata.transitions[side][slot];if(!ordinal)return nullptr;
        const auto& assists=ai_character_table(roster[fighters[side][slot]]).assists;
        static const skullgirls::FoitMoveTable::Assist invalid{"",0,0};
        return replay_source->metadata.invalid_transitions[side][slot]||*ordinal>=assists.size()?&invalid:&assists[*ordinal];
    }
    void replay_apply_actions() {
        auto random=replay_random_state();
        const auto save=[&](){return std::make_shared<const ReplaySnapshot>(ReplaySnapshot{capture_netplay_state(),replay_simulation_frame,replay_finished});};
        const auto load=[&](const ReplaySnapshot& snapshot){load_netplay_state(snapshot.state);replay_simulation_frame=snapshot.frame;replay_finished=snapshot.finished;if(audio)audio->stop_combat();};
        replay_checkpoints.apply(replay_cursor,random,replay_controls,save,load);replay_restore_random(random);
    }
    bool replay_begin_tick() {
        if(!replay_playing||!replay_source)return true;
        replay_advancing=false;
        replay_apply_actions();
        if(replay_finished)return false;
        const bool active=practice_presentation.phase==PracticePresentation::Phase::none;
        const bool lead_in=replay_controls.has_takeover&&replay_controls.takeover_ticks>2161;
        const auto effects=skullgirls::original_replay_controls(replay_controls,active,!lead_in,nullptr);
        if(effects.clear_checkpoints)replay_checkpoints.clear_checkpoints();
        replay_apply_actions();
        replay_takeover_frame=replay_controls.has_takeover&&replay_controls.takeover_ticks>0;
        const auto index=replay_takeover_frame?std::size_t(replay_cursor):std::size_t(replay_simulation_frame-1);
        const unsigned side=replay_controls.takeover_side?1:0;
        const skullgirls::ReplayHostInput live=replay_ui_active?
            skullgirls::ReplayHostInput{replay_live_input.held,std::exchange(replay_live_input.attack_edges,0u)}:
            skullgirls::ReplayHostInput{practice_keys_held[side]|controller_held[side],practice_attack_edges[side]};
        const auto packet=skullgirls::replay_original_input(live,practice_keys_previous[side]);
        replay_applied_random=replay_random_state();
        const auto step=skullgirls::original_replay_step(replay_cursor,replay_controls,true,true,replay_simulation_frame,replay_source->round,replay_applied_random,packet);
        for(unsigned player=0;player<2;++player) {
            auto input=skullgirls::replay_host_input(step.inputs[player]);
            if(replay_host_source&&index<replay_host_source->frames.size())input=replay_host_source->frames[index].inputs[player];
            if(replay_takeover_frame&&player==side)input=live;
            replay_applied_inputs[player]={input.held,input.edges};
            practice_keys_held[player]=input.held;practice_attack_edges[player]=input.edges;
        }
        controller_held={};
        if(!replay_takeover_frame) {
            if(replay_host_source&&index<replay_host_source->frames.size())replay_restore_random(replay_host_source->frames[index].before_random);
            else replay_restore_random(replay_applied_random);
        }
        if(replay_controls.has_takeover&&replay_controls.takeover_ticks>2160)return false;
        replay_advancing=true;return true;
    }
    void replay_end_tick() {
        if(!replay_playing||!replay_source||!replay_advancing)return;
        ++replay_simulation_frame;
        if(replay_controls.has_takeover&&replay_controls.takeover_ticks<1)replay_controls.takeover_action=1;
        if(!replay_controls.has_takeover&&std::size_t(replay_cursor)>=replay_source->round.frames.size()&&
           (replay_host_source||practice_presentation.phase==PracticePresentation::Phase::results))replay_finished=true;
    }
    void replay_stop() {
        replay_ui_active=false;
        replay_playing=replay_finished=replay_advancing=false;replay_source.reset();replay_host_source.reset();replay_checkpoints.clear();replay_controls={};
    }
