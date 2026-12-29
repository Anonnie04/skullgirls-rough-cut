    skullgirls::ProgressRecords progression_records,progression_pending;
    std::filesystem::path progression_loaded_file;
    bool progression_save_failed=false;
    std::array<std::string,2> progression_notifications{};
    void update_gallery_unlock() {
        std::vector<std::string> characters;
        for(const auto& character:skullgirls::story_characters)characters.emplace_back(character.route);
        const auto result=skullgirls::original_gallery_full_unlock(true,progression_records,characters,progression_notifications);
        for(const auto& [key,value]:result.writes){progression_records[key]=value;progression_pending[key]=value;}
        progression_notifications=result.notifications;
    }
    std::filesystem::path progression_file() const {
        return audio_preferences_file.parent_path()/"rough-cut-progress.ini";
    }
    void load_progression() {
        if(progression_loaded_file!=progression_file()) {
            progression_loaded_file=progression_file();progression_records.clear();progression_pending.clear();
            progression_notifications={};
        }
        try {progression_records=skullgirls::read_progress_records(progression_file());progression_save_failed=false;}
        catch(const std::exception&){progression_save_failed=true;}
        for(const auto& [key,value]:progression_pending)progression_records[key]=value;
        update_gallery_unlock();
    }
    void persist_progression() {
        if(progression_pending.empty())return;
        try {
            progression_records=skullgirls::merge_progress_records(progression_file(),progression_pending);
            progression_pending.clear();progression_save_failed=false;
        }catch(const std::exception&){progression_save_failed=true;}
    }
    void record_single_player_win() {
        if(rollback_replaying||!versus_match.match_over||versus_match.wins[0]<=versus_match.wins[1])return;
        std::string route,unlock;int submode=2;
        if(story_fight()) {
            route=story->route_name;unlock=story->route.at(story->route_index).progression_unlock;
            if(story->source==skullgirls::StoryPlayback::Source::extras)submode=3;
        }else if(arcade&&!challenge_match()) {
            route=arcade->route_name;unlock=arcade->current().progression_unlock;
            submode=arcade->mode==skullgirls::ArcadeRun::Mode::endless?8:1;
        }else return;
        std::array<std::string,3> team;
        for(std::size_t slot=0;slot<fighters[0].size();++slot)
            team.at(slot)=skullgirls::story_character(std::string(roster.at(fighters[0][slot]))).route;
        const auto writes=skullgirls::original_completion_records(1,submode,false,false,route,unlock,team);
        if(writes.empty())return;
        load_progression();
        for(const auto& [key,value]:writes){progression_records[key]=value;progression_pending[key]=value;}
        update_gallery_unlock();
        persist_progression();
    }
