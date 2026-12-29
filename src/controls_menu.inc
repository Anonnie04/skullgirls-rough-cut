    skullgirls::ControlsProfile controls_profile;
    skullgirls::ConfiguredKeyboard controls_keyboard;
    skullgirls::ControlsMenuState controls_menu;
    std::filesystem::path controls_file;
    std::unique_ptr<skullgirls::ControlsScene> controls_scene;
    std::map<unsigned,std::unique_ptr<Texture>> controls_textures;
    std::map<std::pair<unsigned,unsigned>,std::unique_ptr<Texture>> controls_fonts;
    bool controls_open=false, dispatching_controller=false;
    unsigned controls_keyboard_side=0, controls_tick=0;
    std::array<unsigned,2> controls_close_ticks{};
    std::string controls_error;
    skullgirls::OriginalControlsContext controls_context=skullgirls::original_controls_context(1,0);
    bool controls_from_game=false;
    bool controls_visible(unsigned side) const {
        return int(side)>=controls_context.first_player&&int(side)<controls_context.first_player+int(controls_context.panes);
    }
    unsigned controls_pane_index(unsigned side) const {return side-unsigned(controls_context.first_player);}
    std::vector<skullgirls::OriginalSetting> pause_help_rows;
    unsigned pause_help_cursor=0;
    bool pause_help_details=false;
    void open_pause_help() {
        if(pause_help_rows.empty()) {
            skullgirls::SpriteArchive ui(game_data/"ui.gfs");
            const auto bytes=ui.read("ui/config/Options/helpInGame.ini");
            pause_help_rows=skullgirls::read_original_settings(std::string(bytes.begin(),bytes.end()));
        }
        pause_page=PauseOption::help;pause_help_cursor=0;pause_help_details=false;
    }
    void open_pause_controls() {
        // 006832A0: local Versus (0) and Training (7) expose both players;
        // other offline game types use the saved menu owner. The single-player
        // types all take the same branch, represented here by value 2.
        const int submode=local_versus&&!cpu_quick_match&&!arcade&&!story_fight()?0:
            !local_versus&&!cpu_quick_match&&!arcade&&!story_fight()&&!lesson_active?7:2;
        // 005A3F00 requests ButtonConfigOwnedByP2 for player two;
        // 005D6979 selects kind 16 before 006832A0 sets pane activation.
        open_controls(skullgirls::original_controls_context(4,submode,int(pause_owner),pause_owner?16:15));
    }
    bool pause_help_input(WPARAM key,bool repeated) {
        if(pause_help_rows.empty())open_pause_help();
        const bool accept=!repeated&&(key==VK_RETURN||key=='A'||key=='Z');
        const bool back=!repeated&&(key==VK_ESCAPE||key=='S'||key=='X');
        if(pause_help_details){if(back||accept)pause_help_details=false;return true;}
        const unsigned count=unsigned(pause_help_rows.size())+1;
        if(back||(accept&&pause_help_cursor+1==count)){pause_page.reset();return true;}
        if(key==VK_UP||key==VK_DOWN){pause_help_cursor=(pause_help_cursor+(key==VK_UP?count-1:1))%count;return true;}
        if(!accept)return true;
        const auto& action=pause_help_rows.at(pause_help_cursor).keyword;
        if(action=="ACT_BUTTONCONFIG")open_pause_controls();
        else if(action=="optionsInGame.ini"){original_settings_open=true;original_settings_cursor=0;}
        else if(action=="ACT_HELPSCREENINGAME")pause_help_details=true;
        return true;
    }
    void paint_pause_help(Gdiplus::Graphics& dc) const {
        draw_text(dc,L"Help & Options",{395,213,490,42},30,Gdiplus::StringAlignmentCenter);
        if(pause_help_details) {
            // Retain the existing host help page; original HowToPlay artwork
            // is a separate presentation requirement from Controls entry.
            draw_text(dc,L"Use Controls to view or change either player's bindings.\nR: reset Training position\nF6 / F7: save / load Training state\nF8 / F9: record / play dummy input",
                {394,266,492,180},23,Gdiplus::StringAlignmentNear);
        }else for(unsigned row=0;row<=pause_help_rows.size();++row) {
            const float y=270.f+row*48.f;
            if(row==pause_help_cursor){Gdiplus::Pen outline(Gdiplus::Color(255,164,20,18),2);dc.DrawRectangle(&outline,388.f,y,504.f,40.f);}
            const auto label=row==pause_help_rows.size()?L"Back":story_wide(ui_localization.text(pause_help_rows[row].text,pause_help_rows[row].text));
            draw_text(dc,label.c_str(),{394,y+2,492,36},26,Gdiplus::StringAlignmentNear);
        }
        draw_text(dc,L"Esc: back",{394,520,492,38},22,Gdiplus::StringAlignmentNear);
    }

    void load_controls_profile() {
        controls_file=audio_preferences_file.parent_path()/"rough-cut-controls.ini";
        controls_profile=skullgirls::ControlsProfile{};
        // Existing preview installations retain their two-player layout.
        if(std::filesystem::exists(audio_preferences_file))controls_profile.migrate_preview_layout();
        if(std::filesystem::exists(controls_file))try {controls_profile.load(controls_file);}
        catch(const std::exception& e){controls_error=e.what();}
    }
    void controls_key_event(WPARAM key,bool down,bool repeated=false) {
        if(!dispatching_controller)controls_keyboard.event(unsigned(key),down,repeated);
    }
    skullgirls::ControlsProfile::Input controls_keyboard_input(unsigned side) const {
        skullgirls::OriginalControlsPad pad;
        pad.assigned=controller_mappers[side].connected;
        return controls_profile.input(side,pad,controls_keyboard.state);
    }
    bool controls_key_binding(unsigned side,unsigned action,WPARAM key) const {
        const auto slot=controls_profile.keyboard_slots.at(side);
        if(slot<0||slot>=2)return false;
        const auto& binding=controls_profile.tables.keyboard[slot][action];
        return !binding.gamepad&&binding.code==int(key);
    }
    WPARAM controls_menu_key(WPARAM key,unsigned side=0,bool second_player_codes=false) const {
        if(dispatching_controller||key==VK_RETURN||key==VK_ESCAPE)return key;
        // 004587A0 combines the configured keyboard directions, LP/LK accept,
        // MP/MK cancel and Start/Select with fixed controller menu buttons.
        constexpr WPARAM logical[]{VK_UP,VK_DOWN,VK_LEFT,VK_RIGHT,VK_UP,VK_DOWN,VK_LEFT,VK_RIGHT,
            'A','S','D','Z','X','C',VK_RETURN,VK_ESCAPE};
        constexpr WPARAM second[]{'I','K','J','L','I','K','J','L',
            'V','B','N','F','G','H',VK_RETURN,VK_ESCAPE};
        for(unsigned action=0;action<16;++action)
            if(controls_key_binding(side,action,key))return second_player_codes?second[action]:logical[action];
        // 004587A0 reads the configured keyboard bank before combining menu
        // actions. An unmapped physical key must not reach a consumer as its
        // former fixed-layout command (for example A after LP moves to Q).
        return 0;
    }
    WPARAM controls_gameplay_command(WPARAM key,bool online=false) const {
        if(dispatching_controller)return key;
        for(unsigned side=0;side<(online?1u:2u);++side) {
            if(controls_key_binding(side,14,key))return VK_RETURN;
            if(controls_key_binding(side,15,key))return online?VK_ESCAPE:VK_BACK;
        }
        return key;
    }
    void open_controls(skullgirls::OriginalControlsContext context=skullgirls::original_controls_context(1,0)) try {
        if(context.first_player<0||context.first_player+int(context.panes)>2)throw std::runtime_error("Invalid Controls owner");
        controls_context=std::move(context);controls_from_game=controls_context.asset=="InGame.gbs";
        skullgirls::SpriteArchive ui(game_data/"ui.gfs"),win(game_data/"ui-win.gfs");
        const auto config=ui.read("ui/config/Options/"+controls_context.config);
        controls_menu={};
        for(unsigned side=0;side<2;++side) {
            controls_menu.panes[side].closed=!controls_visible(side);
            controls_menu.panes[side].touched=controls_visible(side)&&controls_context.activated[controls_pane_index(side)];
        }
        controls_menu.rows=skullgirls::read_original_settings(std::string(config.begin(),config.end()));
        controls_scene=std::make_unique<skullgirls::ControlsScene>(win.read("ui/Win/"+controls_context.asset),controls_context.view);
        controls_textures.clear();controls_fonts.clear();
        std::set<unsigned> used_textures,used_fonts;
        const auto collect=[&](auto&& self,const auto& nodes)->void {
            for(const auto& node:nodes){if(node.texture)used_textures.insert(node.texture);if(node.font)used_fonts.insert(node.font);self(self,node.children);}
        };collect(collect,controls_scene->scene.nodes);
        for(const auto& [name,id]:controls_scene->scene.texture_names) {
            if(!used_textures.count(id)||id==0xf001ffffu||id==0xe901ffffu)continue;
            auto path="ui/Win/"+name;path.replace(path.size()-4,4,".dds");
            auto texture=std::make_unique<Texture>();texture->load(win.read(path));
            controls_textures.emplace(id,std::move(texture));
        }
        if(active_language=="jp")for(auto [from,to]:{std::pair{6u,48u},{15u,38u},{35u,44u},{18u,46u}})
            if(used_fonts.count(from))used_fonts.insert(to);
        for(unsigned id:used_fonts) {
            const auto& font=controls_scene->scene.fonts.at(id);
            for(unsigned page=0;page<font.pages;++page) {
                auto texture=std::make_unique<Texture>();
                texture->load(win.read("ui/Win/Fonts/"+font.name+"_"+std::to_string(page)+".dds"));
                controls_fonts.emplace(std::make_pair(id,page),std::move(texture));
            }
        }
        controls_keyboard_side=unsigned(controls_context.first_player)+unsigned(controls_context.panes==2&&!controls_context.activated[0]&&controls_context.activated[1]);
        controls_tick=0;controls_close_ticks={};controls_open=true;unavailable=false;controls_error.clear();
        // The activating input cannot become the first Config All binding.
        controls_keyboard.next_frame();
    }catch(const std::exception& e){controls_error=e.what();controls_scene.reset();controls_open=true;}

    void controls_close(unsigned side,bool save) {
        if(controls_menu.panes[side].closed)return;
        if(save)try {controls_profile.save(controls_file);controls_error.clear();}
        catch(const std::exception& e){controls_error=e.what();return;}
        controls_menu.close(side);
    }
    void controls_command(unsigned side,WPARAM key) {
        if(controls_menu.panes[side].closed)return;
        if(!controls_scene){if(key==VK_ESCAPE)controls_open=false;return;}
        auto& pane=controls_menu.panes[side];
        if(controls_menu.capturing(side)) {
            if(key==VK_ESCAPE){pane.capture={};pane.capture.waiting=true;pane.prompt.clear();}
            return;
        }
        if(key==VK_ESCAPE){controls_close(side,false);return;}
        if(key==VK_UP||key==VK_DOWN){controls_menu.move(side,key==VK_UP?-1:1);return;}
        if(key==VK_LEFT||key==VK_RIGHT){controls_menu.change(side,key==VK_LEFT?-1:1,controls_profile);return;}
        if(key==VK_RETURN||key=='A'||key=='Z') {
            if(controls_menu.rows[pane.cursor].keyword=="ACT_SET_BUTTONS")controls_close(side,true);
            else controls_menu.activate(side,controls_profile);
        }
    }
    bool controls_input(WPARAM key,bool repeated,bool down=true) {
        if(!controls_open)return false;
        if(!down)return true;
        if(!controls_scene){if(key==VK_ESCAPE){controls_open=false;controls_keyboard.inhibit_held();}return true;}
        if(key==9&&controls_context.panes==2&&!repeated&&!controls_menu.capturing(controls_keyboard_side)) {
            controls_keyboard_side=1-controls_keyboard_side;return true;
        }
        const auto side=controls_keyboard_side;
        if(controls_menu.panes[side].closed)return true;
        if(controls_menu.capturing(side)) {
            if(key==VK_ESCAPE&&!repeated)controls_command(side,key);
            return true;
        }
        const auto row=controls_menu.panes[side].cursor;
        auto command=controls_menu_key(key,side);
        if(command=='S'||command=='X')command=VK_ESCAPE;
        if(repeated&&command!=VK_UP&&command!=VK_DOWN&&command!=VK_LEFT&&command!=VK_RIGHT)return true;
        // Shortcut rows consume configured attacks as macro edits, not cancel.
        if((row==2||row==3)&&key!=VK_ESCAPE&&command==VK_ESCAPE)return true;
        controls_command(side,command);return true;
    }
    void controls_frame(const std::array<skullgirls::ControllerSample,2>& samples,bool focused) {
        ++controls_tick;
        for(unsigned side=0;side<2;++side) {
            auto& mapper=controller_mappers[side];
            const auto frame=mapper.update(samples[side],focused,controls_profile,side);
            if(controls_menu.panes[side].closed) {++controls_close_ticks[side];continue;}
            if(!focused)continue;
            skullgirls::OriginalControlsKeyboard keyboard;
            if(side==controls_keyboard_side)keyboard=controls_keyboard.state;
            const bool was_capturing=controls_menu.capturing(side);
            controls_menu.capture_frame(side,mapper.pad,keyboard,controls_profile);
            if(was_capturing||controls_menu.panes[side].capture.waiting)continue;
            controls_menu.macro_frame(side,mapper.pad,keyboard,controls_profile);
            if(controls_menu.rows.empty())continue;
            const auto row=controls_menu.panes[side].cursor;
            if(frame.pressed&8)controls_command(side,VK_UP);
            else if(frame.pressed&4)controls_command(side,VK_DOWN);
            else if(frame.pressed&1)controls_command(side,VK_LEFT);
            else if(frame.pressed&2)controls_command(side,VK_RIGHT);
            else if(frame.buttons_pressed&(1u<<1)) {
                if(row!=2&&row!=3)controls_command(side,VK_ESCAPE);
            }else if(frame.start_pressed)controls_close(side,true);
            else if((frame.buttons_pressed&1)&&row!=2&&row!=3)controls_command(side,VK_RETURN);
        }
        controls_keyboard.next_frame();
        // 0067D380 starts each authored outro; leave only after both finish.
        bool outros_finished=controls_scene&&controls_menu.finished();
        if(controls_scene)for(unsigned side=0;side<2;++side)if(controls_visible(side))
            outros_finished&=controls_close_ticks[side]>=controls_scene->scene.animations.at(controls_pane_index(side)?"P2MenuOutro":"P1MenuOutro").frames;
        if(outros_finished) {
            controls_open=false;controls_keyboard.inhibit_held();
            controller_held={};for(auto& mapper:controller_mappers)mapper.inhibit();
            practice_keys_held={};practice_keys_previous={};practice_attack_edges={};
        }
    }
    void paint_controls_node(Gdiplus::Graphics& dc,skullgirls::CombatScene::Node node,float opacity=1) const {
        paint_authored_controls_node(dc,std::move(node),controls_scene->scene,controls_textures,controls_fonts,opacity);
    }
    void paint_authored_controls_node(Gdiplus::Graphics& dc,skullgirls::CombatScene::Node node,
            const skullgirls::CombatScene& scene,const std::map<unsigned,std::unique_ptr<Texture>>& textures,
            const std::map<std::pair<unsigned,unsigned>,std::unique_ptr<Texture>>& fonts,float opacity=1) const {
        if(active_language=="jp") {if(node.font==6)node.font=48;else if(node.font==15)node.font=38;else if(node.font==35)node.font=44;else if(node.font==18)node.font=46;}
        const auto& t=node.transform;opacity*=t.opacity;if(opacity<=0)return;
        const auto saved=dc.Save();dc.TranslateTransform(t.x,t.y);dc.RotateTransform(t.rotation);dc.TranslateTransform(-t.pivot_x,-t.pivot_y);
        if(node.flip_x){dc.TranslateTransform(t.width,0);dc.ScaleTransform(-1,1);}
        if(node.flip_y){dc.TranslateTransform(0,t.height);dc.ScaleTransform(1,-1);}
        Gdiplus::ColorMatrix color{};color.m[0][0]=t.color[0];color.m[1][1]=t.color[1];color.m[2][2]=t.color[2];color.m[3][3]=opacity;color.m[4][4]=1;
        if(node.font) {
            color.m[0][0]*=float((node.text_color>>16)&255)/255;
            color.m[1][1]*=float((node.text_color>>8)&255)/255;
            color.m[2][2]*=float(node.text_color&255)/255;
            color.m[3][3]*=float(node.text_color>>24)/255;
            Gdiplus::ImageAttributes attr;attr.SetColorMatrix(&color);
            const auto& font=scene.fonts.at(node.font);
            for(const auto& q:skullgirls::original_credits_glyphs(node,font,skullgirls::original_credits_text(node.text))) {
                const auto& g=*q.glyph;const auto found=fonts.find({node.font,g.page});
                if(found==fonts.end()||!g.width||!g.height)continue;
                const auto& atlas=*found->second;const float sx=float(atlas.width)/font.width,sy=float(atlas.height)/font.height;
                dc.DrawImage(atlas.pixels(),Gdiplus::RectF(q.x,q.y,q.width,q.height),g.x*sx,g.y*sy,g.width*sx,g.height*sy,Gdiplus::UnitPixel,&attr);
            }
        }else if(node.texture==0xf001ffffu||node.texture==0xe901ffffu) {
            Gdiplus::SolidBrush brush(Gdiplus::Color(BYTE(opacity*255),BYTE(t.color[0]*255),BYTE(t.color[1]*255),BYTE(t.color[2]*255)));
            dc.FillRectangle(&brush,0.f,0.f,t.width,t.height);
        }else if(const auto found=textures.find(node.texture);found!=textures.end()) {
            Gdiplus::ImageAttributes attr;attr.SetColorMatrix(&color);
            dc.DrawImage(found->second->pixels(),Gdiplus::RectF(0,0,t.width,t.height),0,0,float(found->second->width),float(found->second->height),Gdiplus::UnitPixel,&attr);
        }
        for(const auto& child:node.children)paint_authored_controls_node(dc,child,scene,textures,fonts,opacity);
        dc.Restore(saved);
    }
    void paint_controls(Gdiplus::Graphics& dc) const {
        if(controls_from_game)paint_practice(dc,false);
        else if(background)dc.DrawImage(background.get(),0,0,1280,720);
        if(controls_scene) {
            auto fade=*controls_scene->scene.find("BGFade");controls_scene->animate(fade,"OnActivate");
            if(controls_menu.finished()&&controls_scene->scene.animations.count("BGFadeout"))controls_scene->animate(fade,"BGFadeout",float(std::min(controls_close_ticks[0],controls_close_ticks[1])));
            paint_controls_node(dc,fade);
            for(unsigned side=0;side<2;++side) {
                if(!controls_visible(side))continue;
                const auto& p=controls_menu.panes[side];
                const auto index=controls_pane_index(side);
                const auto outro=controls_scene->scene.animations.at(index?"P2MenuOutro":"P1MenuOutro").frames;
                if(p.closed&&controls_close_ticks[side]>=outro)continue;
                auto pane=controls_scene->pane(index,p.closed?controls_close_ticks[side]:controls_tick,p.closed);
                const std::string prefix=index?"P2":"P1";
                skullgirls::OriginalCreditsScene::label(pane,controls_scene->single_view?"TitleTxt":prefix+"TitleTxt",ui_localization.text("All_Config_COMP","Controls"));
                skullgirls::OriginalCreditsScene::label(pane,"Header_Text",ui_localization.text(side?"Player 2":"Player 1",side?"Player 2":"Player 1"));
                const unsigned first=p.cursor<11?0:p.cursor-10;
                controls_scene->animate(pane,prefix+(first?"MenuUpOn":"MenuUpOff"),float(controls_tick%55));
                controls_scene->animate(pane,prefix+(first+11<controls_menu.rows.size()?"MenuDownOn":"MenuDownOff"),float(controls_tick%55));
                const std::array<int,5> styles{0,0,7,7,7};
                const auto labels=skullgirls::original_controls_detected_labels(side,unsigned(controller_slots[side]),styles,controls_profile.settings,controls_profile.tables).labels;
                paint_controls_node(dc,pane);
                if(p.closed)continue;
                for(unsigned slot=0;slot<11&&first+slot<controls_menu.rows.size();++slot) {
                    const unsigned index=first+slot;const auto& row=controls_menu.rows[index];
                    std::array<float,2> position{};
                    if(!skullgirls::OriginalCreditsScene::position(pane,prefix+"Slot"+std::to_string(slot+1),0,0,position))continue;
                    std::string value;
                    if(index>=5&&index<=20)value=labels[index-5];
                    else if(index==2||index==3)value=controls_profile.value(index==2?"OPT_STR_MACRO1":"OPT_STR_MACRO2",side);
                    else value=controls_profile.value(row.keyword,side);
                    auto instance=controls_scene->row(row.type=="Advance",index==p.cursor,
                        ui_localization.text(row.text,row.text),ui_localization.text(value,value),controls_menu.capturing(side)&&index==p.cursor);
                    // 00675FE0 copies the slot's absolute position via 006AE310
                    // onto the row instance. Nesting it under the slot applies
                    // the authored 50-pixel pivot twice.
                    instance.transform.x=position[0];instance.transform.y=position[1];
                    paint_controls_node(dc,instance);
                }
                if(!p.prompt.empty())draw_text(dc,story_wide(p.prompt).c_str(),{float(index?660:44),595,576,54},18,Gdiplus::StringAlignmentCenter);
            }
        }
        const auto hint=std::wstring(controls_context.panes==2?L"Tab: keyboard player ":L"Keyboard player ")+std::to_wstring(controls_keyboard_side+1)+L"    Enter: select    Accept: save    Esc: back";
        draw_text(dc,hint.c_str(),{40,660,1200,26},18,Gdiplus::StringAlignmentCenter);
        if(!controls_error.empty())draw_text(dc,story_wide(controls_error).c_str(),{40,690,1200,25},17,Gdiplus::StringAlignmentCenter);
    }
