// Included inside Menu. Training lessons own their interpreter across combat resets.
std::vector<skullgirls::Lesson> lessons;
std::set<std::string> completed_lessons;
skullgirls::ProgressQueue lesson_progress;
std::size_t lesson_end_cursor=0;
std::size_t lesson_cursor=0;
bool lesson_active=false,lesson_trials=false,lesson_save_failed=false;
std::shared_ptr<skullgirls::OriginalAi> tutor;
std::map<unsigned,std::shared_ptr<const PracticeSnapshot>> lesson_states;
unsigned lesson_checkpoint=0;
bool lesson_throw_break=false,lesson_pushblock=false;
unsigned lesson_roll_edges=0,lesson_burst_edges=0;
void clear_lesson_states(){lesson_states.clear();lesson_checkpoint=0;}

std::filesystem::path lesson_file() const {
    return audio_preferences_file.parent_path()/"rough-cut-lessons.txt";
}
// A finished lesson stops receiving simulation ticks. Retry pending records
// on transitions, including switching between the two catalogs.
void sync_lesson_progress(bool reload=false) {
    lesson_save_failed=!lesson_progress.sync(lesson_file(),completed_lessons,reload||lesson_save_failed);
}
void open_lessons(bool trials) {
    skullgirls::SpriteArchive core(game_data/"core.gfs");
    lessons=skullgirls::Lesson::catalog(core,trials);
    if(lessons.empty()){unavailable=true;return;}
    sync_lesson_progress(true);
    lesson_cursor=0;lesson_trials=trials;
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
    clear_lesson_states();lesson_end_cursor=0;
    load_lesson_hud();
    start_practice();
}
void leave_lesson(bool return_to_menu=true) {
    if(return_to_menu)consume_menu_transition();
    sync_lesson_progress();
    release_practice_inputs();lesson_active=false;clear_lesson_states();tutor.reset();
    original_cpu.reset();practice_paused=false;training=TrainingView::lessons;
    if(audio){audio->stop_combat();if(return_to_menu)audio->music("menu_intro","menu_loop");}
}
void lesson_select(WPARAM key,bool accept,bool cancel) {
    if(cancel){sync_lesson_progress();training=TrainingView::none;restart_menu_backdrop();return;}
    const int delta=(key==VK_DOWN)-(key==VK_UP)+(lesson_trials?4:1)*((key==VK_RIGHT)-(key==VK_LEFT));
    lesson_cursor=(lesson_cursor+lessons.size()+delta)%lessons.size();
    if(accept||key==VK_RETURN)begin_lesson();
}
// ui/config/Options/endgametraining.ini, in its authored order.
enum class LessonEnd {next,again,choose,main_menu};
struct LessonChoice {LessonEnd action;const char* label;};
static constexpr std::array<LessonChoice,4> lesson_choices{{
    {LessonEnd::next,"NextTut"},{LessonEnd::again,"Again"},
    {LessonEnd::choose,"NewTut"},{LessonEnd::main_menu,"GiveUp"}
}};
std::size_t next_unfinished_lesson() const {
    // 00698D30 chooses the nearest unfinished entry after the current
    // one, wrapping to the first. 0059A014 routes a full catalog to Choose.
    for(std::size_t offset=1;offset<lessons.size();++offset) {
        const auto index=(lesson_cursor+offset)%lessons.size();
        const auto& id=lessons[index].script;
        if(!completed_lessons.count(id)&&!lesson_progress.pending.count(id))return index;
    }
    return lessons.size();
}
bool lesson_modal() const {
    return tutor->lesson().explaining||tutor->lesson().finished||
           !tutor->error().empty()||!tutor->diagnostic().empty();
}
WPARAM lesson_retry_key() const {
    for(unsigned action=0;action<20;++action)if(controls_key_binding(0,action,'R'))return VK_F6;
    return 'R';
}
std::wstring lesson_retry_hint() const {return lesson_retry_key()=='R'?L"R":L"F6";}
bool lesson_input(WPARAM key,bool repeated) {
    if(repeated)return false;
    auto& status=tutor->lesson();
    const bool stopped=!tutor->error().empty()||!tutor->diagnostic().empty();
    const auto action=lesson_modal()?controls_menu_key(key,0):0;
    if(key==VK_ESCAPE||action==VK_ESCAPE||action=='S'||action=='X'){leave_lesson();return true;}
    const bool accept=action==VK_RETURN||action=='A'||action=='Z';
    auto choice=LessonEnd::again;
    if(key!=lesson_retry_key()) {
        if(stopped) {
            if(!accept)return true;
        } else if(status.finished) {
            if(action==VK_UP||action==VK_DOWN) {
                const auto count=lesson_choices.size();
                lesson_end_cursor=(lesson_end_cursor+(action==VK_UP?count-1:1))%count;
            }
            if(!accept)return true;
            choice=lesson_choices[lesson_end_cursor].action;
        } else if(status.explaining) {
            if(accept) {
                status.explaining=false;
                // A held confirm must not become a combat button on the next
                // controller poll or when another keyboard key changes.
                controls_keyboard.inhibit_held();controller_mappers[0].inhibit();
                controller_held[0]=practice_keys_held[0]=practice_attack_edges[0]=0;
            }
            return true;
        } else {
            // Keep physical key state like a polled controller. The tutor
            // may lift a one-tick input lock in this very update. lesson_inputs
            // applies the resulting lock after the script advances.
            practice_key(key,true);
            return false;
        }
    }
    if(choice==LessonEnd::next) {
        const auto next=next_unfinished_lesson();
        if(next==lessons.size())choice=LessonEnd::choose;
        else lesson_cursor=next;
    }
    // Retrying or moving directly to another lesson never visits a menu.
    leave_lesson(choice==LessonEnd::choose||choice==LessonEnd::main_menu);
    if(choice==LessonEnd::choose)return true;
    if(choice==LessonEnd::main_menu){training=TrainingView::none;restart_menu_backdrop();return true;}
    try{begin_lesson();}catch(const std::exception& e){leave_lesson();MessageBoxA(nullptr,e.what(),"Lesson",MB_OK|MB_ICONERROR);}
    return true;
}
void lesson_inputs(std::array<PracticeInput,2>& inputs) {
    auto& status=tutor->lesson();
    original_cpu=tutor;
    inputs[1]=original_cpu_input(3);
    original_cpu.reset();
    update_lesson_hud(status);
    if(status.checkpoint>lesson_checkpoint) {
        for(auto it=lesson_states.begin();it!=lesson_states.end();) {
            if(it->first!=status.restore&&!tutor->lesson_checkpoint_live(it->first))it=lesson_states.erase(it);
            else ++it;
        }
        const auto saved=std::make_shared<const PracticeSnapshot>(capture_practice_state());
        while(lesson_checkpoint<status.checkpoint)lesson_states[++lesson_checkpoint]=saved;
    }
    // Movement locks the walk action. Guards and command motions still
    // need the real horizontal direction, even in a stationary lesson.
    for(unsigned side=0;side<2;++side) {
        auto& team=practice_teams[side];
        const auto base=1+3*side;
        native_fighter_state(practice_players[side]).locked=status.locks(base+team.active_slot);
        if(team.assist)native_fighter_state(team.assist->fighter).locked=status.locks(base+team.assist->actor.slot);
        for(auto& carrier:team.regular_departures)if(carrier)
            carrier->playback.state.locked=status.locks(base+carrier->slot);
    }
    for(auto& effect:practice_effects)effect.state.locked=status.locks(0x100000000ull+effect.entity_id);
    lesson_roll_edges=lesson_burst_edges=0;
    lesson_throw_break=lesson_pushblock=false;
    if(status.disabled||status.explaining||status.finished)inputs[0]={};
    else {
        const auto& locked=status.locks(1+practice_teams[0].active_slot);
        // Tag, assist and snapback chords must reach the team and move
        // selectors even when the lesson forbids individual attacks.
        const auto buttons=(inputs[0].held|inputs[0].attack_edges)>>4;
        // An Attack lock prevents starting a move, but defensive chords
        // still need to reach the throw contact and blockstun checks.
        if(locked.contains("Attack")) {
            const auto edges=inputs[0].attack_edges>>4, punches=buttons&7u;
            lesson_throw_break=(buttons&9u)==9u && (edges&9u) && !(inputs[0].held&4u) && !locked.contains("ThrowTech");
            if(!locked.contains("GroundTech"))lesson_roll_edges=edges;
            // An Infinity Breaker is a defensive reaction. The lesson forbids
            // starting attacks but explicitly asks for a button on the spark.
            if(practice_players[0].burst_available && !locked.contains("Burst"))
                lesson_burst_edges=edges&63u;
            lesson_pushblock=(punches&(punches-1)) && (edges&7u) && !locked.contains("Pushblock");
        }
        const bool team_chord=fighters[0].size()>1&&(buttons&7)&&(buttons&56)&&(buttons&~9u);
        if(locked.contains("Attack")&&!team_chord)inputs[0]={inputs[0].held&15u,0};
        // Scripted JumpStart links honor the category lock. The command
        // sampler still needs Up for down-charge specials like Napalm Trigger.
        if(locked.contains("Jump") && !practice_players[0].scripted())inputs[0].held&=~8u;
    }
    if(status.finished && tutor->error().empty() && tutor->diagnostic().empty()) {
        const auto& id=lessons[lesson_cursor].script;
        if(!completed_lessons.count(id)&&lesson_progress.pending.insert(id).second)
            sync_lesson_progress();
    }
}
std::string lesson_row_label(const skullgirls::LessonProgress::Row& row) const {
    // The English catalog maps an empty key to "players". A text-only
    // tutorial section intentionally leaves its objective label blank.
    if(row.text.empty())return {};
    auto label=ui_localization.text(row.text,row.text);
    const auto replace=[&](const std::string& token,const std::string& value) {
        for(std::size_t i=0;(i=label.find(token,i))!=std::string::npos;i+=value.size())
            label.replace(i,token.size(),value);
    };
    replace("{1}",std::to_string(row.count));
    replace("{2}",std::to_string(row.goal));
    if(!row.argument.empty())replace("[1]",ui_localization.text(row.argument,row.argument));
    return label;
}
static void lesson_diamond(Gdiplus::Graphics& dc,Gdiplus::SolidBrush& brush,
                           float x,float y,float rx,float ry) {
    const Gdiplus::PointF diamond[]={{x,y-ry},{x-rx,y},{x,y+ry},{x+rx,y}};
    dc.FillPolygon(&brush,diamond,4);
}
static void paint_lesson_input_history(Gdiplus::Graphics& dc,const HudInputs& history) {
    // 005CA650 and 005CBBB0. The newest input occupies the rightmost slot.
    const auto state=dc.Save();
    Gdiplus::SolidBrush shade(Gdiplus::Color(0x80000000u));
    dc.FillRectangle(&shade,0,605,1280,90);
    dc.SetSmoothingMode(Gdiplus::SmoothingModeAntiAlias);
    Gdiplus::SolidBrush black(Gdiplus::Color(0xff000000u)),white(Gdiplus::Color(0xffffffffu));
    Gdiplus::Pen stem(Gdiplus::Color(255,226,194,42),6);
    constexpr std::array<Gdiplus::ARGB,6> palette{
        0xffe2c22a,0xffd27229,0xffce3823,0xff79bdc7,0xff617fb5,0xff996aa4};
    for(std::size_t i=0;i<history.count;++i) {
        const auto input=history.entries[i];
        const float x=1187.f-100.f*i,y=650.f;
        if(input&0x3f0u) {
            for(unsigned b=0;b<palette.size();++b) {
                const bool pressed=(input&(16u<<b))!=0;
                const float cx=x-18.f+22.f*(b%3),cy=y-11.f+22.f*(b/3);
                const auto rgb=pressed?palette[b]:0xff000000u|((palette[b]&0xfefefeu)>>1);
                Gdiplus::SolidBrush color{Gdiplus::Color(rgb)};
                lesson_diamond(dc,pressed?white:black,cx,cy,11,11);
                lesson_diamond(dc,color,cx,cy,8,8);
            }
        } else {
            const int dx=int(bool(input&2))-int(bool(input&1));
            const int dy=int(bool(input&4))-int(bool(input&8));
            const float length=dx&&dy?30.f*.70710678f:30.f;
            const float end_x=x+dx*length,end_y=y+dy*length;
            lesson_diamond(dc,shade,x,y,12,12);
            dc.DrawLine(&stem,x,y,end_x,end_y);
            lesson_diamond(dc,black,end_x,end_y,12,12);
            lesson_diamond(dc,white,end_x,end_y,9,9);
        }
    }
    dc.Restore(state);
}
static void paint_lesson_fade(Gdiplus::Graphics& dc,const skullgirls::LessonProgress::Fade& fade) {
    if(fade.progress<=0||!fade.alpha)return;
    Gdiplus::SolidBrush black(Gdiplus::Color(static_cast<BYTE>(fade.alpha),0,0,0));
    for(unsigned row=0;row<=20;++row) {
        const float scale=fade.scale(row);
        if(!scale)continue;
        const float y=row*36.f,rx=scale*64.f,ry=scale*36.f;
        for(unsigned col=0;col<=20;++col) {
            lesson_diamond(dc,black,col*64.f,y,rx,ry);
        }
    }
}
std::wstring lesson_text(const std::string& key) const {
    auto value=ui_localization.text(key,key);
    for(auto& c:value)if(c=='{'||c=='}')c=' ';
    return story_wide(value);
}
std::wstring lesson_title(const skullgirls::Lesson& entry) const {
    auto title=lesson_text(entry.title);
    // Japanese chapter headings include breaks for the original multi-line
    // cells. Both the flat list and the result header have a single line.
    if(active_language=="jp")title.erase(std::remove(title.begin(),title.end(),L'\n'),title.end());
    if(entry.trial_character.empty())return title;
    return lesson_text(entry.trial_character)+L"  /  "+title;
}
static float lesson_caption_size(Gdiplus::Graphics& dc,const std::wstring& text,float size,float width) {
    while(size>12&&settings_text_width(dc,text.c_str(),size)>width)--size;
    return size;
}
std::wstring lesson_prompt(bool directions) const {
    const bool pad=controller_mappers[0].connected;
    std::wstring nav,accept=pad?L"A / Start":L"Enter",cancel=pad?L"B":L"Esc";
    if(pad)nav=L"Stick / Pad";
    else {
        const auto add=[&](std::wstring& out,unsigned action) {
            auto name=menu_key_name(0,action);
            if(name.empty()&&action<4)name=menu_key_name(0,action+4);
            if(!name.empty())out+=(out.empty()?L"":L" / ")+name;
        };
        add(nav,0);add(nav,1);
        add(accept,8);add(accept,11);add(cancel,9);add(cancel,12);
    }
    std::wstring text;
    if(directions&&!nav.empty())text=nav+L"  "+lesson_text("Navigate")+L"     ";
    return text+accept+L"  "+lesson_text("Accept")+L"     "+cancel+L"  "+lesson_text("Back");
}
void paint_lessons(Gdiplus::Graphics& dc) const {
    Gdiplus::SolidBrush panel(Gdiplus::Color(235,16,14,24));
    Gdiplus::SolidBrush highlight(Gdiplus::Color(235,105,49,44));
    const auto center=Gdiplus::StringAlignmentCenter;
    const auto left=Gdiplus::StringAlignmentNear;
    if(!lesson_active) {
        dc.DrawImage(background.get(),0,0,1280,720);
        dc.FillRectangle(&panel,220.f,50.f,840.f,620.f);
        const auto heading=active_language=="en"?(lesson_trials?L"Combo Trials":L"Tutorials"):
            lesson_text(lesson_trials?"Trials":"Tutorials");
        draw_text(dc,heading.c_str(),{230,74,820,50},36,center);
        const auto start=lesson_cursor/8*8;
        for(auto i=start;i<std::min(start+8,lessons.size());++i) {
            const float y=145+float(i-start)*52;
            if(i==lesson_cursor)dc.FillRectangle(&highlight,249.f,y,782.f,46.f);
            const auto title=lesson_title(lessons[i]);
            const auto size=lesson_caption_size(dc,title,25,590);
            draw_text(dc,title.c_str(),{270,y+6+(25-size)*.5f,590,40},size,left);
            if(completed_lessons.count(lessons[i].script)) {
                const auto badge=lesson_text("Complete");
                const auto fitted=lesson_caption_size(dc,badge,20,156);
                draw_text(dc,badge.c_str(),{860,y+9+(20-fitted)*.5f,156,34},fitted,center);
            } else if(lesson_progress.pending.count(lessons[i].script))draw_text(dc,L"Pending",{860,y+9,156,34},20,center);
        }
        const auto footer=std::to_wstring(lesson_cursor+1)+L" / "+std::to_wstring(lessons.size())+
            L"     "+lesson_prompt(true);
        if(lesson_save_failed)draw_text(dc,L"Progress unavailable. Check your save folder.",{230,564,820,34},19,center);
        draw_text(dc,footer.c_str(),{230,604,820,54},footer.size()>72?16:19,center);
        return;
    }
    const auto& status=tutor->lesson();
    const auto error=tutor->error().empty()?tutor->diagnostic():tutor->error();
    if(lesson_hud && status.explaining && !status.finished && error.empty()) {
        paint_lesson_explanation(dc);
        const auto retry=(controller_mappers[0].connected?L"Y":lesson_retry_hint())+L"  "+lesson_text("TryAgain");
        const auto prompt=lesson_prompt(false)+L"      "+retry;
        draw_text(dc,prompt.c_str(),{34.f,686.f,1212.f,32.f},prompt.size()>100?15.f:19.f,center);
        return;
    }
    if(status.explaining||status.finished||!error.empty()) {
        dc.FillRectangle(&panel,145.f,104.f,990.f,510.f);
        const auto title=lesson_title(lessons[lesson_cursor]);
        draw_text(dc,title.c_str(),{160,128,960,46},30,center);
        const bool complete=error.empty()&&status.finished;
        if(complete) {
            draw_text(dc,lesson_text("Complete").c_str(),{160,183,960,42},26,center);
            for(std::size_t i=0;i<lesson_choices.size();++i) {
                const auto y=238.f+50.f*i;
                if(i==lesson_end_cursor)dc.FillRectangle(&highlight,239.f,y,802.f,45.f);
                draw_text(dc,lesson_text(lesson_choices[i].label).c_str(),{244,y+5,792,38},24,center);
            }
            if(lesson_save_failed)draw_text(dc,L"Progress could not be saved. Leaving this screen will retry.",
                {175,450,930,36},19,center);
        } else {
            const auto message=!error.empty()?L"Lesson stopped. "+story_wide(error):lesson_text(status.explanation);
            draw_text(dc,message.c_str(),{190,188,900,310},22,center);
        }
        const auto prompt=lesson_prompt(complete);
        draw_text(dc,prompt.c_str(),{175,505,930,48},prompt.size()>78?16:19,center);
        const auto retry=(controller_mappers[0].connected?L"Y":lesson_retry_hint())+L"  "+lesson_text("TryAgain");
        draw_text(dc,retry.c_str(),{175,560,930,36},19,center);
        return;
    }
    if(lesson_hud)paint_lesson_hud(dc,status);
    else {
        const auto visible=lesson_visible_rows(status);
        const auto start=std::min<std::size_t>(status.first,status.rows.size()-visible);
        if(visible)dc.FillRectangle(&panel,693.f,184.f,524.f,12.f+float(visible)*38);
        for(std::size_t j=0;j<visible;++j) {
            const auto& row=status.rows[start+j];
            const auto label=(row.done?L"[x]  ":L"[  ]  ")+story_wide(lesson_row_label(row));
            draw_text(dc,label.c_str(),{705.f,196.f+float(j)*38,500.f,38.f},18,left);
        }
        if(!status.details.empty()){
            dc.FillRectangle(&panel,43.f,217.f,512.f,256.f);
            draw_text(dc,lesson_text(status.details).c_str(),{76.f,245.f,445.f,210.f},20,left);
        }
    }
    const auto retry=(controller_mappers[0].connected?L"Y":lesson_retry_hint())+L"  "+lesson_text("TryAgain");
    draw_text(dc,retry.c_str(),{345.f,694.f,590.f,26.f},17,center);
}
