    bool replay_menu_open=false,replay_ui_active=false,replay_escape=false,replay_enter=false,replay_exit_after_load=false;
    std::vector<unsigned> replay_numbers;
    std::size_t replay_selection=0;
    std::optional<skullgirls::ReplayMetadata> replay_preview;
    std::string replay_menu_error;
    unsigned replay_control_previous=0,replay_direction=8;int replay_repeat=0;
    PracticeInput replay_live_input{};

    void replay_clear_input() {
        controls_keyboard.inhibit_held();for(auto& mapper:controller_mappers)mapper.inhibit();
        replay_control_previous=0;replay_direction=8;replay_repeat=0;
        replay_escape=replay_enter=false;replay_live_input={};controller_held={};practice_attack_edges={};
    }
    void replay_refresh_preview() {
        replay_preview.reset();replay_menu_error.clear();
        if(replay_numbers.empty())return;
        try {
            const auto path=replay_directory()/(skullgirls::replay_basename(replay_numbers.at(replay_selection))+".ini");
            const auto bytes=skullgirls::read_replay_bytes(path,262144);
            replay_preview=skullgirls::read_replay_metadata(std::string(bytes.begin(),bytes.end()));
        }catch(const std::exception& e){replay_menu_error=e.what();}
    }
    const wchar_t* replay_version_warning() const {
        if(!replay_preview)return nullptr;
        using Status=skullgirls::ReplayCompatibility;
        switch(skullgirls::compare_replay_version(replay_preview->version,replay_identity.version())) {
        case Status::same:return nullptr;
        case Status::build:return L"Game build differs. Playback may differ.";
        case Status::data:return L"Game data differs. Playback may differ.";
        case Status::both:return L"Game build and data differ. Playback may differ.";
        case Status::legacy:return L"Older replay. Build and data could not be verified.";
        case Status::external:return L"Game version differs. Playback may differ.";
        default:return L"Replay compatibility could not be verified.";
        }
    }
    void open_replays() {
        replay_retry_saves();replay_menu_open=true;replay_ui_active=false;replay_exit_after_load=false;
        unavailable=false;replay_clear_input();replay_preview.reset();replay_menu_error.clear();
        try {
            // A pending recording can fill an earlier gap between visits.
            // Preserve the selected round, even when its list index changes.
            const auto round=replay_selection<replay_numbers.size()?replay_numbers[replay_selection]:0u;
            replay_numbers=skullgirls::list_replays(replay_directory());
            if(!replay_numbers.empty())replay_identity.resolve(game_data);
            const auto found=std::find(replay_numbers.begin(),replay_numbers.end(),round);
            if(found!=replay_numbers.end())replay_selection=std::size_t(found-replay_numbers.begin());
            else replay_selection=replay_numbers.empty()?0:std::min(replay_selection,replay_numbers.size()-1);
            replay_refresh_preview();
        }catch(const std::exception& e){replay_numbers.clear();replay_menu_error=e.what();}
    }
    void replay_return_to_browser() {
        if(practice_load.valid()){replay_exit_after_load=true;return;}
        replay_stop();replay_menu_open=true;leave_local_versus(false);open_replays();
    }
    void replay_load_selected() {
        if(replay_numbers.empty())return;
        try {
            // 005BF370 loads the selected pair, validates teams, then restores
            // setup/RNGs before entering match loading. A version mismatch is
            // only a warning in 00594D10, not a reason to reject the file.
            replay_install(skullgirls::read_replay_file(replay_directory(),replay_numbers.at(replay_selection)));
            replay_ui_active=true;replay_menu_open=false;replay_exit_after_load=false;replay_clear_input();start_practice();
        }catch(const std::exception& e){
            // A bad file failed before the switch to gameplay. Leave the
            // browser and its menu music alone in that case.
            if(replay_ui_active){replay_stop();replay_menu_open=true;leave_local_versus(false);}
            replay_menu_error=e.what();
        }
    }
    bool replay_input(WPARAM key,bool repeated,bool down=true) {
        if(!replay_menu_open&&!replay_ui_active)return false;
        if(down&&!repeated) {
            if(key==VK_ESCAPE)replay_escape=true;
            if(key==VK_RETURN)replay_enter=true;
        }
        return true; // Mapped keyboard/pad states are consumed together per frame.
    }
    void replay_control_frame(unsigned held,unsigned taps=0) {
        // Consume the poll even when loading or a damaged pair causes an early
        // return. An old accept must not fire again on the next selection.
        const auto previous=std::exchange(replay_control_previous,held);
        const auto mask=held|taps;
        const bool enter=std::exchange(replay_enter,false),escape=std::exchange(replay_escape,false);
        const auto pressed=mask&~previous;
        const auto input=skullgirls::replay_original_input({mask&1023u,pressed&1008u},previous&1023u);
        if(replay_menu_open) {
            if(escape||(pressed&(32u|256u|2048u))) {
                replay_menu_open=false;replay_clear_input();restart_menu_backdrop();return;
            }
            // 00593AD0: directions move by 1/25; repeat after25 every7,
            // multiplied by4 after120. Sparse host numbering uses valid pairs.
            const int delta=skullgirls::original_replay_selection(replay_direction,replay_repeat,input.direction);
            if(!(held&15u))replay_direction=8;
            if(delta&&!replay_numbers.empty()) {
                const int count=int(replay_numbers.size());
                replay_selection=std::size_t((int(replay_selection)+(delta%count)+count)%count);replay_refresh_preview();
            }
            if(enter||(pressed&(16u|128u|1024u))) {
                if(replay_menu_error.empty())replay_load_selected();
                return;
            }
        }else if(replay_ui_active) {
            if(escape){replay_return_to_browser();return;}
            if(practice_load.valid())return;
            if(enter||(pressed&1024u)) {
                if(replay_finished){practice_paused=false;reset_practice();start_practice_intro();replay_clear_input();return;}
                practice_paused=!practice_paused;
            }
            auto controls=input;
            // Configured Select is action15, packet+17 (button14): 00458BBB
            // calls 004545B0 with15; 005A39F0 consumes it for takeover.
            controls.buttons[14]=(mask&2048u)?((previous&2048u)?3:0):(previous&2048u)?1:4;
            if(replay_finished)controls.buttons[14]=4;
            const bool active=!practice_paused&&(replay_finished||practice_presentation.phase==PracticePresentation::Phase::none);
            const auto effects=skullgirls::original_replay_controls(replay_controls,active,false,&controls);
            if(effects.clear_checkpoints)replay_checkpoints.clear_checkpoints();
            // Slow motion polls controls more often than replay_begin_tick
            // consumes input. Keep taps until that tick, but never across a
            // pause or a change of takeover branch.
            replay_live_input.held=held&1023u;
            if(!practice_paused&&replay_controls.has_takeover&&replay_controls.takeover_ticks>0&&!replay_controls.takeover_action)
                replay_live_input.attack_edges|=pressed&1008u;
            else replay_live_input.attack_edges=0;
            replay_apply_actions();
        }
    }
    void replay_frame(const std::array<skullgirls::ControllerSample,2>& samples,bool focused) {
        struct EndFrame {Menu& m;~EndFrame(){m.controls_keyboard.next_frame();}} end{*this};
        if(!focused){replay_clear_input();return;}
        // Both hosts can deliver a keydown and its release before this poll.
        // Preserve those taps without making them held inputs during takeover.
        skullgirls::OriginalControlsKeyboard released;
        const bool has_taps=controls_keyboard.released_taps(released);
        const auto bits=[](const auto& input){return input.held|(input.start?1024u:0u)|(input.select?2048u:0u);};
        unsigned held=0,taps=0;skullgirls::OriginalControlsPad no_pad;
        for(unsigned side=0;side<2;++side) {
            auto& mapper=controller_mappers[side];mapper.update(samples[side],focused,controls_profile,side);
            held|=bits(controls_profile.input(side,mapper.armed?mapper.pad:no_pad,controls_keyboard.state));
            if(has_taps)taps|=bits(controls_profile.input(side,no_pad,released));
        }
        replay_control_frame(held,taps);
    }
    void replay_presentation_tick() {
        // 005A53B0 skips presentation while a Training super owns the
        // freeze. Keep the authored fighter, projectile and sound clocks.
        if(training_room_input()&&!competitive_match()&&training_value("OPT_STR_SKIPSUPERFLASHES")){
            for(unsigned skipped=0;skipped<300&&!practice_paused;++skipped){
                practice_tick();
                if(!practice_super_frozen())break;
            }
            super_flash_amount=0;
            combat_presentation.cutins={};
            return;
        }
        // 005A53B0 suppresses presentation on frame%5==0 (speed1),
        // frame%3==0 (speed2), or frame%5!=0 (speed3). Consume those skipped
        // ticks before yielding to the host presenter, bounded to five.
        for(unsigned burst=0;burst<5;++burst) {
            practice_tick();if(!replay_playing||replay_finished)break;
            const bool skip=skullgirls::original_replay_skip_presentation(replay_controls.speed,int(replay_simulation_frame-1));
            if(!skip)break;
        }
    }
    void paint_replays(Gdiplus::Graphics& dc) const {
        if(background)dc.DrawImage(background.get(),0,0,1280,720);
        training_frame.draw(dc,170,110,940,470);
        const auto title=replay_numbers.empty()?L"Replay Theater":L"Load Which Replay? "+std::to_wstring(replay_numbers[replay_selection]);
        draw_text(dc,title.c_str(),{195,135,890,42},30,Gdiplus::StringAlignmentCenter);
        if(replay_numbers.empty())draw_text(dc,L"No saved replays yet. Complete a Local Versus or CPU Quick Match round.",{225,235,830,85},22,Gdiplus::StringAlignmentCenter);
        if(replay_preview) {
            for(unsigned side=0;side<2;++side) {
                std::wstring team=L"Player "+std::to_wstring(side+1)+L": ";
                for(const auto& fighter:replay_preview->fight.teams[side]) {
                    if(team.back()!=L' ')team+=L" / ";
                    const auto name=std::find_if(skullgirls::story_characters.begin(),skullgirls::story_characters.end(),[&](const auto& c){return c.id==fighter.name;});
                    team+=story_wide(name==skullgirls::story_characters.end()?fighter.name:name->name)+L" (Color "+std::to_wstring(fighter.color)+L")";
                }
                draw_text(dc,team.c_str(),{230,210+float(side)*50,820,43},23,Gdiplus::StringAlignmentCenter);
            }
            const auto found=std::find_if(stages.begin(),stages.end(),[&](const auto& s){return skullgirls::story_fold(s.id)==skullgirls::story_fold(replay_preview->fight.world);});
            const auto stage=L"Stage: "+(found==stages.end()?story_wide(replay_preview->fight.world):found->name);
            draw_text(dc,stage.c_str(),{230,320,820,35},22,Gdiplus::StringAlignmentCenter);
            const auto version=L"Recorded version: "+story_wide(replay_preview->version);
            draw_text(dc,version.c_str(),{230,370,820,32},18,Gdiplus::StringAlignmentCenter);
            if(const auto* warning=replay_version_warning())draw_text(dc,warning,{230,409,820,35},20,Gdiplus::StringAlignmentCenter);
        }
        if(!replay_menu_error.empty())draw_text(dc,story_wide(replay_menu_error).c_str(),{220,465,840,75},19,Gdiplus::StringAlignmentCenter);
        else if(!replay_save_error.empty())draw_text(dc,L"A recording is waiting to be saved. Reopen this menu to retry.",{220,465,840,75},19,Gdiplus::StringAlignmentCenter);
        paint_menu_hint(dc,L"Left / Right: select    Up / Down: 25 replays    LP / Start / Enter: play    MP / Esc: back",615);
    }
    void paint_replay_status(Gdiplus::Graphics& dc) const {
        std::wstring status=replay_finished?L"Replay complete":practice_paused?L"Replay paused":L"Replay";
        if(replay_controls.has_takeover)status+=L" — Takeover P"+std::to_wstring(replay_controls.takeover_side?2:1);
        Gdiplus::SolidBrush backing(Gdiplus::Color(180,12,12,17));
        dc.FillRectangle(&backing,430,174,420,34);dc.FillRectangle(&backing,0,650,1280,70);
        draw_text(dc,status.c_str(),{430,176,420,30},21,Gdiplus::StringAlignmentCenter);
        draw_text(dc,L"LP: boxes   LK: inputs   MP: HUD   MK: 1/4 speed   HP / Left+HP: rewind   hold HK: faster",{30,651,1220,30},17,Gdiplus::StringAlignmentCenter);
        draw_text(dc,L"Select: takeover / restart (Right: P2); hold to clear   Start / Enter: pause or replay again   Esc: replays",{30,686,1220,28},17,Gdiplus::StringAlignmentCenter);
    }
