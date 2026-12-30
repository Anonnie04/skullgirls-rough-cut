    // CreditsNormal factory, FUN_005d5120 / FUN_00654550. Both Extras actions
    // use the same original handler, with only the catalog filename changed.
    std::unique_ptr<skullgirls::OriginalCreditsScene> credits_scene;
    std::unique_ptr<skullgirls::OriginalCreditsPlayback> credits_playback;
    skullgirls::CombatScene credits_fade;
    std::map<unsigned,std::unique_ptr<Texture>> credits_textures;
    std::map<std::pair<unsigned,unsigned>,std::unique_ptr<Texture>> credits_fonts;
    std::map<std::size_t,skullgirls::CombatScene::Node> credits_nodes;
    std::set<WPARAM> credits_keys;
    std::array<bool,2> credits_pad_held{};
    bool credits_control_edge=false;
    bool credits_from_story=false;
    unsigned credits_fade_frame=0;
    std::string credits_error;

    void open_credits(bool contributors,bool from_story=false) try {
        credits_from_story=from_story;
        skullgirls::SpriteArchive ui(game_data/"ui.gfs"),win(game_data/"ui-win.gfs");
        const auto bytes=win.read("ui/Win/Credits.gbs");
        auto next_scene=std::make_unique<skullgirls::OriginalCreditsScene>(bytes);
        const auto catalog=ui.read(contributors?"ui/config/Credits/credits_contrib_2013.ini":"ui/config/Credits/credits_2021.ini");
        auto playback=std::make_unique<skullgirls::OriginalCreditsPlayback>(
            skullgirls::read_original_credits(std::string(catalog.begin(),catalog.end())),
            next_scene->scene.animations.at("CreditsScroll").frames);
        credits_textures.clear();credits_fonts.clear();credits_nodes.clear();
        for(const auto& [name,id]:next_scene->scene.texture_names) {
            if(id==0xf001ffffu||id==0xe901ffffu)continue;
            auto path="ui/Win/"+name;path.replace(path.size()-4,4,".dds");
            auto texture=std::make_unique<Texture>();texture->load(win.read(path));
            credits_textures.emplace(id,std::move(texture));
        }
        // Credits contain literal names, not localized UI captions. Load the
        // exact fonts referenced by the original row templates.
        for(unsigned id:{35u,66u}) {
            const auto& font=next_scene->scene.fonts.at(id);
            for(unsigned page=0;page<font.pages;++page) {
                auto texture=std::make_unique<Texture>();
                texture->load(win.read("ui/Win/Fonts/"+font.name+"_"+std::to_string(page)+".dds"));
                credits_fonts.emplace(std::make_pair(id,page),std::move(texture));
            }
        }
        credits_fade=skullgirls::read_combat_scene(bytes,"FadeView");
        credits_scene=std::move(next_scene);credits_playback=std::move(playback);
        credits_keys.clear();credits_pad_held={};credits_control_edge=false;credits_fade_frame=0;credits_error.clear();unavailable=false;
        credits_update_pages();
        // FUN_0060a860 starts this intro and continuation for both catalogs.
        if(audio&&!from_story){audio->stop_story();audio->stop_music();audio->music("skull_end_InJustAMomentsTime","sg_s3_extracredit");}
    } catch(const std::exception& error) {credits_error=error.what();}

    void close_credits(bool advance_route=true) {
        const bool from_story=std::exchange(credits_from_story,false);
        credits_playback.reset();credits_scene.reset();credits_nodes.clear();
        credits_textures.clear();credits_fonts.clear();credits_keys.clear();credits_pad_held={};credits_error.clear();
        // FUN_0060b670 advances an enclosing story route before returning to
        // its handler; Extras has no route and returns to the menu stack.
        if(from_story&&advance_route&&story) {
            story->next();story_update_assets();story_audio_update();
        }else if(!from_story) {
            restart_menu_backdrop();
            if(audio)audio->music("menu_intro","menu_loop");
        }
    }
    bool credits_open() const {return credits_playback||!credits_error.empty();}
    void credits_update_pages() {
        if(!credits_playback)return;
        const auto& playback=*credits_playback;
        for(auto it=credits_nodes.begin();it!=credits_nodes.end();) {
            if(it->first!=playback.current&&it->first!=playback.upcoming) {
                credits_textures.erase(0xff000000u+unsigned(it->first));
                it=credits_nodes.erase(it);
            }else ++it;
        }
        for(const auto index:{playback.current,playback.upcoming}) {
            if(index==skullgirls::OriginalCreditsPlayback::absent||credits_nodes.count(index))continue;
            const auto& page=playback.pages.at(index);unsigned image=0;
            if(!page.image.empty()) {
                skullgirls::SpriteArchive win(game_data/"ui-win.gfs");
                auto path="ui/Win/"+page.image;path.replace(path.size()-4,4,".dds");
                auto texture=std::make_unique<Texture>();texture->load(win.read(path));
                image=0xff000000u+unsigned(index);credits_textures.emplace(image,std::move(texture));
            }
            credits_nodes.emplace(index,credits_scene->page(page,image));
        }
    }
    void credits_tick() {
        if(!credits_playback||!credits_error.empty())return;
        try {
            // FUN_0060ae10 returns immediately after pause/cancel. A held
            // attack in that same update must not immediately undo the pause.
            if(!std::exchange(credits_control_edge,false))
                credits_playback->held_action(!credits_keys.empty()||credits_pad_held[0]||credits_pad_held[1]);
            credits_playback->tick();++credits_fade_frame;
            if(credits_playback->phase==2){close_credits();return;}
            credits_update_pages();
        }catch(const std::exception& error){credits_error=error.what();}
    }
    bool credits_input(WPARAM key,bool repeated,bool down=true) {
        if(!credits_open())return false;
        if(!down){credits_keys.erase(key);return true;}
        if(repeated)return true;
        const auto dismiss=[&] {
            // Eight character routes resume a scene after the scroll.
            // The same poll must not skip it or reopen an Extras entry.
            menu_handoff=true;
            close_credits();
        };
        if(!credits_error.empty()){if(key==VK_ESCAPE)dismiss();return true;}
        auto command=controls_menu_key(key);
        if(!command)command=controls_menu_key(key,1);
        if(command==VK_RETURN||command==VK_ESCAPE||command=='X'||command=='S'){
            // FUN_0060ae10 returns after one control edge. Keyboard messages
            // and the following controller poll share the same credits tick.
            if(std::exchange(credits_control_edge,true))return true;
            if(command==VK_RETURN)credits_playback->toggle_pause();
            else credits_playback->cancel();
        }else {
            controls_key_event(key,true);
            skullgirls::OriginalControlsKeyboard pressed;
            if(key<pressed.current.size())pressed.current[key]=1;
            for(unsigned side=0;side<2;++side) {
                // 0060AE10 compares the held key with configured attacks.
                // Do not enlist an unrelated key just because another attack
                // is held, or it can keep acceleration latched after release.
                skullgirls::OriginalControlsPad pad;
                pad.assigned=controller_mappers[side].connected;
                if(controls_profile.input(side,pad,pressed).held&0x3f0u)credits_keys.insert(key);
            }
        }
        if(credits_playback->phase==2)dismiss();
        return true;
    }
    void paint_credits_label(Gdiplus::Graphics& dc,const skullgirls::CombatScene::Node& node,float opacity) const {
        const auto found_font=credits_scene->scene.fonts.find(node.font);
        if(found_font==credits_scene->scene.fonts.end())return;
        const auto& font=found_font->second;
        const auto glyphs=skullgirls::original_credits_glyphs(node,font,skullgirls::original_credits_text(node.text));
        Gdiplus::ColorMatrix color{};for(unsigned i=0;i<5;++i)color.m[i][i]=1;
        color.m[0][0]=node.transform.color[0]*float((node.text_color>>16)&255)/255;
        color.m[1][1]=node.transform.color[1]*float((node.text_color>>8)&255)/255;
        color.m[2][2]=node.transform.color[2]*float(node.text_color&255)/255;
        color.m[3][3]=opacity*float(node.text_color>>24)/255;
        Gdiplus::ImageAttributes attributes;attributes.SetColorMatrix(&color);
        for(const auto& item:glyphs) {
            const auto& glyph=*item.glyph;const auto page=credits_fonts.find({node.font,glyph.page});
            if(page!=credits_fonts.end()&&glyph.width&&glyph.height) {
                const auto& atlas=*page->second;
                const float tx=float(atlas.width)/font.width,ty=float(atlas.height)/font.height;
                dc.DrawImage(atlas.pixels(),Gdiplus::RectF(item.x,item.y,item.width,item.height),
                    glyph.x*tx,glyph.y*ty,glyph.width*tx,glyph.height*ty,Gdiplus::UnitPixel,&attributes);
            }
        }
    }
    void paint_credits_node(Gdiplus::Graphics& dc,const skullgirls::CombatScene::Node& node,float opacity=1) const {
        const auto& t=node.transform;opacity*=t.opacity;if(opacity<=0)return;
        const auto saved=dc.Save();dc.TranslateTransform(t.x,t.y);dc.RotateTransform(t.rotation);dc.TranslateTransform(-t.pivot_x,-t.pivot_y);
        if(node.flip_x){dc.TranslateTransform(t.width,0);dc.ScaleTransform(-1,1);}
        if(node.flip_y){dc.TranslateTransform(0,t.height);dc.ScaleTransform(1,-1);}
        if(node.font)paint_credits_label(dc,node,opacity);
        else if(node.texture==0xf001ffffu||node.texture==0xe901ffffu) {
            const auto byte=[](float n){return BYTE(std::lround(std::clamp(n,0.f,1.f)*255));};
            Gdiplus::SolidBrush brush(Gdiplus::Color(byte(opacity),byte(t.color[0]),byte(t.color[1]),byte(t.color[2])));
            dc.FillRectangle(&brush,0.f,0.f,t.width,t.height);
        }else if(const auto texture=credits_textures.find(node.texture);texture!=credits_textures.end()) {
            Gdiplus::ColorMatrix color{};color.m[0][0]=t.color[0];color.m[1][1]=t.color[1];color.m[2][2]=t.color[2];color.m[3][3]=opacity;color.m[4][4]=1;
            Gdiplus::ImageAttributes attributes;attributes.SetColorMatrix(&color);
            dc.DrawImage(texture->second->pixels(),Gdiplus::RectF(0,0,t.width,t.height),0,0,float(texture->second->width),float(texture->second->height),Gdiplus::UnitPixel,&attributes);
        }
        for(const auto& child:node.children)paint_credits_node(dc,child,opacity);
        dc.Restore(saved);
    }
    void paint_credits(Gdiplus::Graphics& dc) const {
        dc.Clear(Gdiplus::Color(255,0,0,0));
        if(!credits_error.empty()) {
            draw_text(dc,L"Credits could not continue",{80,220,1120,55},32,Gdiplus::StringAlignmentCenter);
            draw_text(dc,story_wide(credits_error).c_str(),{80,290,1120,160},23,Gdiplus::StringAlignmentCenter);
            draw_text(dc,L"Esc: return to menu",{80,695,1120,23},16,Gdiplus::StringAlignmentCenter);return;
        }
        if(const auto* bg=credits_scene->scene.find("BG"))paint_credits_node(dc,*bg);
        for(unsigned slot=1;slot<=2;++slot) {
            const auto index=slot==1?credits_playback->current:credits_playback->upcoming;
            const auto found=credits_nodes.find(index);if(found==credits_nodes.end())continue;
            const auto position=credits_scene->page_position(slot,credits_playback->frame);
            const auto saved=dc.Save();dc.TranslateTransform(position[0],position[1]);paint_credits_node(dc,found->second);dc.Restore(saved);
        }
        const auto& fade=credits_fade.animations.at("FadeIn");
        if(credits_fade_frame<fade.frames)for(auto node:credits_fade.nodes) {
            node.transform=fade.sample(node,float(credits_fade_frame));paint_credits_node(dc,node);
        }
        if(credits_playback->paused)draw_text(dc,story_wide(ui_localization.text("CreditsPaused","Paused")).c_str(),{80,660,1120,40},24,Gdiplus::StringAlignmentCenter);
    }
