// Included inside Menu. Training lessons own their interpreter across combat resets.
std::vector<skullgirls::Lesson> lessons;
std::set<std::string> completed_lessons;
std::size_t lesson_cursor=0;
bool lesson_active=false,lesson_trials=false,lesson_save_failed=false;
std::shared_ptr<skullgirls::OriginalAi> tutor;
std::map<unsigned,std::shared_ptr<const PracticeSnapshot>> lesson_states;
unsigned lesson_checkpoint=0;
void clear_lesson_states(){lesson_states.clear();lesson_checkpoint=0;}

std::filesystem::path lesson_file() const {
    return audio_preferences_file.parent_path()/"rough-cut-lessons.txt";
}
void open_lessons(bool trials) {
    skullgirls::SpriteArchive core(game_data/"core.gfs");
    lessons=skullgirls::Lesson::catalog(core,trials);
    if(lessons.empty()){unavailable=true;return;}
    completed_lessons.clear();
    std::ifstream saved(lesson_file());
    for(std::string id;std::getline(saved,id);)completed_lessons.insert(id);
    lesson_cursor=0;lesson_trials=trials;lesson_save_failed=false;
    dummy_recording.reset();dummy_playing.reset();dummy_armed=false;
    local_versus=false;network_mode=false;player=0;
    training=TrainingView::lessons;
}
void begin_lesson() {
    const auto& entry=lessons.at(lesson_cursor);
    auto core=std::make_shared<skullgirls::SpriteArchive>(game_data/"core.gfs");
    auto script=std::make_shared<skullgirls::OriginalAi>([core](const auto& name){return core->read(name);});
    script->load_lesson(entry.script);
    if(!script->error().empty())throw std::runtime_error(script->error());
    const auto stage=std::find_if(stages.begin(),stages.end(),[&](const auto& item){
        return skullgirls::story_fold(item.id)==skullgirls::story_fold(entry.world);
    });
    if(stage==stages.end())throw std::runtime_error("Missing lesson stage: "+entry.world);
    for(unsigned side=0;side<2;++side) {
        fighters[side].clear();locked_colors[side].clear();
        for(const auto& name:entry.teams[side]) {
            const auto found=std::find(roster.begin(),roster.end(),skullgirls::story_fold(name));
            if(found==roster.end()||fighters[side].size()>=3)throw std::runtime_error("Unsupported lesson fighter: "+name);
            const auto id=int(found-roster.begin());
            const auto number=entry.colors[side].at(fighters[side].size());
            const auto& colors=palettes[id];
            const auto match=std::find_if(colors.begin(),colors.end(),[&](const auto& c){return c.number==number;});
            fighters[side].push_back(id);
            locked_colors[side].push_back(match==colors.end()?0:std::size_t(match-colors.begin()));
        }
        team_size[side]=int(fighters[side].size());
    }
    story_release_combat_assets();
    stage_selection.reset();stage_selection.resolved=std::size_t(stage-stages.begin());
    training=TrainingView::stage_confirmed;lesson_active=true;tutor=std::move(script);
    clear_lesson_states();lesson_save_failed=false;
    start_practice();
}
void leave_lesson() {
    release_practice_inputs();lesson_active=false;clear_lesson_states();tutor.reset();
    original_cpu.reset();practice_paused=false;training=TrainingView::lessons;
    if(audio){audio->stop_combat();audio->music("menu_intro","menu_loop");}
}
void lesson_select(WPARAM key,bool accept,bool cancel) {
    if(cancel){training=TrainingView::none;return;}
    const int delta=(key==VK_DOWN)-(key==VK_UP)+(lesson_trials?4:1)*((key==VK_RIGHT)-(key==VK_LEFT));
    lesson_cursor=(lesson_cursor+lessons.size()+delta)%lessons.size();
    if(accept||key==VK_RETURN)begin_lesson();
}
bool lesson_input(WPARAM key,bool repeated) {
    if(repeated)return false;
    auto& status=tutor->lesson();
    if(key==VK_ESCAPE){leave_lesson();return true;}
    if(key=='R' || (key==VK_RETURN && status.finished)) {
        const bool advance=key==VK_RETURN;
        leave_lesson();
        if(advance && ++lesson_cursor==lessons.size()){lesson_cursor=0;return true;}
        try{begin_lesson();}catch(const std::exception& e){leave_lesson();MessageBoxA(nullptr,e.what(),"Lesson",MB_OK|MB_ICONERROR);}
        return true;
    }
    if(status.explaining){
        if(key==VK_RETURN||key=='A'||key=='Z')status.explaining=false;
        return true;
    }
    if(!status.finished&&!status.disabled)practice_key(key,true);
    return false;
}
void lesson_inputs(std::array<PracticeInput,2>& inputs) {
    auto& status=tutor->lesson();
    original_cpu=tutor;
    inputs[1]=original_cpu_input(3);
    original_cpu.reset();
    if(status.checkpoint>lesson_checkpoint) {
        for(auto it=lesson_states.begin();it!=lesson_states.end();) {
            if(it->first!=status.restore&&!tutor->lesson_checkpoint_live(it->first))it=lesson_states.erase(it);
            else ++it;
        }
        const auto saved=std::make_shared<const PracticeSnapshot>(capture_practice_state());
        while(lesson_checkpoint<status.checkpoint)lesson_states[++lesson_checkpoint]=saved;
    }
    if(status.disabled||status.explaining||status.finished)inputs[0]={};
    else for(const auto& tag:status.forbidden) {
        if(tag=="Attack")inputs[0]={inputs[0].held&15u,0};
        if(tag=="Jump")inputs[0].held&=~8u;
        if(tag=="Movement")inputs[0].held&=~3u;
    }
    if(status.finished && tutor->error().empty() && tutor->diagnostic().empty()) {
        const auto& id=lessons[lesson_cursor].script;
        if(completed_lessons.insert(id).second) {
            std::ofstream out(lesson_file(),std::ios::app);
            out<<id<<'\n';out.close();
            lesson_save_failed=!out;
            if(lesson_save_failed)completed_lessons.erase(id);
        }
    }
}
std::wstring lesson_text(const std::string& key) const {
    auto value=ui_localization.text(key,key);
    for(auto& c:value)if(c=='{'||c=='}')c=' ';
    return story_wide(value);
}
void paint_lessons(Gdiplus::Graphics& dc) const {
    Gdiplus::SolidBrush panel(Gdiplus::Color(235,16,14,24));
    Gdiplus::SolidBrush highlight(Gdiplus::Color(235,105,49,44));
    const auto center=Gdiplus::StringAlignmentCenter;
    const auto left=Gdiplus::StringAlignmentNear;
    if(!lesson_active) {
        dc.DrawImage(background.get(),0,0,1280,720);
        dc.FillRectangle(&panel,220.f,50.f,840.f,620.f);
        draw_text(dc,lesson_trials?L"Combo Trials":L"Tutorials",{230,74,820,50},36,center);
        const auto start=lesson_cursor/8*8;
        for(auto i=start;i<std::min(start+8,lessons.size());++i) {
            const float y=145+float(i-start)*52;
            if(i==lesson_cursor)dc.FillRectangle(&highlight,249.f,y,782.f,46.f);
            const auto title=lesson_text(lessons[i].title);
            draw_text(dc,title.c_str(),{270,y+6,590,40},25,left);
            if(completed_lessons.count(lessons[i].script))draw_text(dc,L"Complete",{860,y+9,156,34},20,center);
        }
        const auto footer=std::to_wstring(lesson_cursor+1)+L" / "+std::to_wstring(lessons.size())+
            L"     Up / Down   Choose     Enter   Start     Esc   Back";
        draw_text(dc,footer.c_str(),{230,604,820,40},20,center);
        return;
    }
    const auto& status=tutor->lesson();
    const auto error=tutor->error().empty()?tutor->diagnostic():tutor->error();
    if(status.explaining||status.finished||!error.empty()) {
        dc.FillRectangle(&panel,145.f,104.f,990.f,510.f);
        const auto title=lesson_text(lessons[lesson_cursor].title);
        draw_text(dc,title.c_str(),{160,128,960,46},30,center);
        const std::wstring message=!error.empty()?L"Lesson stopped. "+story_wide(error):
            status.finished?(lesson_save_failed?L"Complete. Progress could not be saved.":L"Lesson complete"):lesson_text(status.explanation);
        draw_text(dc,message.c_str(),{190,200,900,320},22,center);
        draw_text(dc,!error.empty()?L"R   Retry      Esc   Lessons":status.finished?L"Enter   Next      R   Retry      Esc   Lessons":L"Enter   Continue      Esc   Lessons",
            {175,550,930,38},21,center);
        return;
    }
    const auto start=std::min<std::size_t>(status.first,status.rows.size()>7?status.rows.size()-7:0);
    const auto end=std::min(start+7,status.rows.size());
    dc.FillRectangle(&panel,24.f,138.f,510.f,56.f+float(end-start)*33);
    for(auto i=start;i<end;++i) {
        const auto& row=status.rows[i];
        auto label=(row.done?L"[x]  ":L"[  ]  ")+lesson_text(row.text);
        if(row.goal>0)label+=L"  "+std::to_wstring(row.count)+L"/"+std::to_wstring(row.goal);
        draw_text(dc,label.c_str(),{36,148+float(i-start)*33,488,32},18,left);
    }
    draw_text(dc,L"R   Retry      Esc   Lessons",{36,151+float(end-start)*33,488,32},17,left);
    if(!status.details.empty()){
        dc.FillRectangle(&panel,80.f,600.f,1120.f,92.f);
        draw_text(dc,lesson_text(status.details).c_str(),{95,608,1090,80},20,center);
    }
}
