    // Recording is enabled by application entry points after runtime setup;
    // isolated fixtures opt in explicitly so ordinary tests never write replays
    // beside the user's installed game data.
    bool replay_record_enabled=false,replay_playing=false,replay_record_tick=false;
    std::optional<skullgirls::ReplayFile> replay_record;
    skullgirls::ReplayHostData replay_record_host;
    std::array<unsigned,2> replay_record_previous{};
    std::vector<skullgirls::ReplayFile> replay_pending;
    std::string replay_save_error;
    unsigned replay_last_saved=0;
    std::filesystem::path replay_directory()const{return audio_preferences_file.parent_path()/"rough-cut-replays";}
    std::array<std::uint32_t,2> replay_random_state()const {
        std::ostringstream stream;stream<<training_random;
        return {training_rng_state,std::uint32_t(std::stoul(stream.str()))};
    }
    void replay_retry_saves() {
        while(!replay_pending.empty()) {
            try {replay_last_saved=skullgirls::save_replay_file(replay_directory(),replay_pending.front());}
            catch(const std::exception& e){replay_save_error=e.what();return;}
            replay_pending.erase(replay_pending.begin());replay_save_error.clear();
        }
    }
    void replay_begin_recording(const std::array<unsigned,2>& intro_buttons) {
        replay_record.reset();replay_record_host={};replay_record_tick=false;
        if(!replay_record_enabled||replay_playing||!local_versus||network_mode)return;
        replay_retry_saves();
        try {
            skullgirls::ReplayFile file;auto& m=file.metadata;
            m.version="rough-cut-replay-1";m.random=replay_random_state();
            if(!stage_selection.resolved)throw std::runtime_error("Replay stage is unresolved");
            m.fight.world=stages.at(*stage_selection.resolved).id;
            m.fight.rounds=rounds_to_win()*2-1;m.fight.seconds=original_time_limit();
            auto& initial=replay_record_host.initial;
            initial.stage_tick=practice_stage_tick;initial.next_entity=next_effect_id;
            initial.intro_cycle=practice_intro_cycle;initial.win_cycle=practice_win_cycle;
            initial.wins=versus_match.wins;initial.held=practice_keys_held;initial.previous=practice_keys_previous;initial.intro_buttons=intro_buttons;
            // start_practice_intro ignores the CPU side's held intro buttons.
            // Playback has human slot types (005BF370); save the applied choice
            // so that ignored physical buttons cannot select a different intro.
            if(cpu_quick_match)initial.intro_buttons[1]=0;
            for(unsigned side=0;side<2;++side)for(unsigned slot=0;slot<fighters[side].size();++slot) {
                const auto id=fighters[side][slot];
                m.fight.teams[side].push_back({std::string(roster[id]),palettes[id].at(locked_colors[side].at(slot)).number});
                const auto voice=practice_voice_choice(side,slot);m.voices[side][slot]=voice<0?129:voice?1:128;
                initial.assists[side][slot]=unsigned(training_value(practice_assist_options[side*3+slot],std::array<unsigned,3>{2,4,6}[slot]));
                const auto command=practice_assist_move(side,slot);
                const int target=practice_slot_is_filia(side,slot)?(command.assist_source>=0?command.assist_source:command.move==skullgirls::updo_light?161:-1):command.move;
                const auto& assists=ai_character_table(roster[id]).assists;
                const auto at=std::find_if(assists.begin(),assists.end(),[&](const auto& a){return a.move==target;});
                if(at!=assists.end())m.transitions[side][slot]=unsigned(at-assists.begin());
            }
            skullgirls::write_replay_metadata(m);replay_record=std::move(file);replay_record_previous=practice_keys_previous;
        }catch(const std::exception& e){replay_save_error=e.what();replay_record.reset();}
    }
    void replay_record_inputs(const std::array<PracticeInput,2>& inputs) {
        if(!replay_record_tick||!replay_record)return;
        auto& frame=replay_record->round.frames.back();auto& host=replay_record_host.frames.back();
        for(unsigned side=0;side<2;++side) {
            host.inputs[side]={inputs[side].held,inputs[side].attack_edges};
            frame.inputs[side]=skullgirls::replay_original_input(host.inputs[side],replay_record_previous[side]);
        }
        // 005BF6C0 restores the recorded RNG streams when it supplies applied
        // input. Preserve the pre-tick host states separately for intro/effects.
        frame.random=replay_random_state();
    }
    void replay_record_begin_tick() {
        replay_record_tick=false;if(!replay_record||replay_playing||practice_paused||network_mode)return;
        if(replay_record->round.frames.size()>=1000000){replay_save_error="Replay frame limit reached";replay_record.reset();replay_record_host={};return;}
        replay_record->round.frames.emplace_back();replay_record_host.frames.emplace_back();replay_record_tick=true;
        replay_record_host.frames.back().before_random=replay_random_state();
        replay_record_inputs({PracticeInput{practice_keys_held[0]|controller_held[0],practice_attack_edges[0]},PracticeInput{practice_keys_held[1]|controller_held[1],practice_attack_edges[1]}});
    }
    void replay_record_abort_tick() {
        if(replay_record_tick&&replay_record){replay_record->round.frames.pop_back();replay_record_host.frames.pop_back();}
        replay_record_tick=false;
    }
    void replay_record_end_tick() {
        if(!replay_record_tick||!replay_record)return;
        replay_record_tick=false;
        for(unsigned side=0;side<2;++side)replay_record_previous[side]=replay_record_host.frames.back().inputs[side].held;
        // 005BFE90/005C0040 save settled ordinary-versus rounds. Abandoned
        // rounds never become completed recordings; playback cannot record itself.
        if(versus_match.round_awarded&&practice_presentation.phase==PracticePresentation::Phase::results) {
            try {replay_record->round.trailer=skullgirls::write_replay_host(replay_record_host);replay_pending.push_back(std::move(*replay_record));}
            catch(const std::exception& e){replay_save_error=e.what();return;}
            replay_record.reset();replay_record_host={};replay_retry_saves();
        }
    }
