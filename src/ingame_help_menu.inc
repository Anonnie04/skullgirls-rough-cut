    std::vector<skullgirls::OriginalSetting> pause_help_rows,original_ingame_settings_rows;
    std::unique_ptr<skullgirls::ControlsScene> pause_options_scene,help_screen_scene;
    std::map<unsigned,std::unique_ptr<Texture>> pause_options_textures,help_screen_textures;
    std::map<std::pair<unsigned,unsigned>,std::unique_ptr<Texture>> pause_options_fonts,help_screen_fonts;
    unsigned pause_help_cursor=0,pause_panel_tick=0,pause_panel_close_tick=0,help_screen_tick=0,help_screen_close_tick=0;
    bool original_settings_ingame=false,pause_panel_closing=false,help_screen_accept=false,help_screen_cancel=false;
    skullgirls::OriginalHelpState help_screen;
    std::array<skullgirls::ControllerSample,5> help_screen_previous{};
    std::string pause_help_error;

    void load_authored_ui_assets(const skullgirls::CombatScene& scene,skullgirls::SpriteArchive& win,
            std::map<unsigned,std::unique_ptr<Texture>>& textures,
            std::map<std::pair<unsigned,unsigned>,std::unique_ptr<Texture>>& fonts) {
        textures.clear();fonts.clear();std::set<unsigned> used_textures,used_fonts;
        const auto collect=[&](auto&& self,const auto& nodes)->void {
            for(const auto& node:nodes){if(node.texture)used_textures.insert(node.texture);if(node.font)used_fonts.insert(node.font);self(self,node.children);}
        };collect(collect,scene.nodes);
        for(const auto& [name,id]:scene.texture_names)if(used_textures.count(id)&&id!=0xf001ffffu&&id!=0xe901ffffu) {
            auto path="ui/Win/"+name;path.replace(path.size()-4,4,".dds");
            auto texture=std::make_unique<Texture>();texture->load(win.read(path));textures.emplace(id,std::move(texture));
        }
        if(active_language=="jp")for(auto [from,to]:{std::pair{6u,48u},{15u,38u},{35u,44u},{18u,46u}})
            if(used_fonts.count(from))used_fonts.insert(to);
        for(unsigned id:used_fonts){const auto& font=scene.fonts.at(id);for(unsigned page=0;page<font.pages;++page){
            auto texture=std::make_unique<Texture>();texture->load(win.read("ui/Win/Fonts/"+font.name+"_"+std::to_string(page)+".dds"));
            fonts.emplace(std::make_pair(id,page),std::move(texture));
        }}
    }
    void load_pause_options() {
        if(pause_options_scene)return;
        skullgirls::SpriteArchive ui(game_data/"ui.gfs"),win(game_data/"ui-win.gfs");
        const auto bytes=ui.read("ui/config/Options/helpInGame.ini");
        pause_help_rows=skullgirls::read_original_settings(std::string(bytes.begin(),bytes.end()));
        // 0067B6D0 kind 7 selects InGame.gbs / PauseOptions. Submenus keep
        // that view and replace their option rows (0066FBB0).
        auto scene=std::make_unique<skullgirls::ControlsScene>(win.read("ui/Win/InGame.gbs"),"PauseOptions");
        load_authored_ui_assets(scene->scene,win,pause_options_textures,pause_options_fonts);
        pause_options_scene=std::move(scene);
    }
    void open_pause_help() {
        load_pause_options();pause_page=PauseOption::help;pause_help_cursor=0;
        pause_panel_tick=pause_panel_close_tick=0;pause_panel_closing=false;pause_help_error.clear();
        consume_menu_transition();
    }
    void open_original_settings(bool in_game=false) {
        if(in_game)load_pause_options();
        original_settings_ingame=in_game;original_settings_open=true;original_settings_cursor=0;
        pause_panel_tick=pause_panel_close_tick=0;pause_panel_closing=false;
    }
    const std::vector<skullgirls::OriginalSetting>& active_original_settings_rows() const {
        return original_settings_ingame?original_ingame_settings_rows:original_settings_rows;
    }
    void close_pause_panel() {pause_panel_closing=true;pause_panel_close_tick=0;}
    void pause_panel_frame() {
        if(!pause_options_scene||(!original_settings_ingame&&pause_page!=PauseOption::help))return;
        ++pause_panel_tick;
        if(pause_panel_closing&&++pause_panel_close_tick>=pause_options_scene->scene.animations.at("P1MenuOutro").frames){
            pause_panel_closing=false;
            if(original_settings_ingame){original_settings_open=false;original_settings_ingame=false;pause_panel_tick=30;}
            else pause_page.reset();
            controls_keyboard.inhibit_held();controller_held={};practice_keys_held={};practice_attack_edges={};
            for(auto& mapper:controller_mappers)mapper.inhibit();
        }
    }
    void open_help_screen() try {
        if(!help_screen_scene){
            skullgirls::SpriteArchive win(game_data/"ui-win.gfs");
            // 0043B640 initializes Help.gbs; 005D6A16 builds its handler.
            auto scene=std::make_unique<skullgirls::ControlsScene>(win.read("ui/Win/Help.gbs"),"Help");
            load_authored_ui_assets(scene->scene,win,help_screen_textures,help_screen_fonts);
            help_screen_scene=std::move(scene);
        }
        help_screen={true,0,pause_owner,-1};help_screen_tick=help_screen_close_tick=0;
        help_screen_accept=help_screen_cancel=false;pause_panel_tick=30;
        help_screen_previous=physical_controllers;controls_keyboard.next_frame();pause_help_error.clear();
    }catch(const std::exception& e){pause_help_error=e.what();help_screen.active=false;}
    bool help_screen_input(WPARAM key,bool repeated,bool down=true) {
        if(!help_screen.active)return false;
        if(!down||repeated||help_screen.phase==2)return true;
        if(dispatching_controller){help_screen_accept|=key=='A'||key=='Z';help_screen_cancel|=key==VK_ESCAPE||key=='S'||key=='X';}
        else {
            // 0062BAF0 uses the combined menu packet, not only the owner bank.
            help_screen_cancel|=key==VK_ESCAPE;
            for(unsigned side=0;side<2;++side){
                help_screen_accept|=controls_key_binding(side,8,key)||controls_key_binding(side,11,key);
                help_screen_cancel|=controls_key_binding(side,9,key)||controls_key_binding(side,12,key)||controls_key_binding(side,15,key);
            }
        }
        return true;
    }
    void help_screen_frame(const std::array<skullgirls::ControllerSample,2>& samples,bool focused) {
        if(!focused){help_screen_accept=help_screen_cancel=false;for(auto& mapper:controller_mappers)mapper.inhibit();return;}
        ++help_screen_tick;
        for(unsigned side=0;side<2;++side){
            const auto frame=controller_mappers[side].update(samples[side],focused,controls_profile,side);
            help_screen_accept|=(frame.buttons_pressed&1)!=0;
            help_screen_cancel|=(frame.buttons_pressed&((1u<<1)|(1u<<4)))!=0;
        }
        const auto owner=help_screen.owner;
        const auto& physical=physical_controllers.at(owner);
        const auto& previous=help_screen_previous.at(owner);
        // Native XInput activity (0051EF00): held digital buttons or a changed
        // trigger above 15/255. The original owner-index lookup is retained.
        bool activity=physical.buttons!=0;
        for(unsigned axis=4;axis<6;++axis)activity|=physical.axes[axis]>1927&&physical.axes[axis]!=previous.axes[axis];
        skullgirls::original_help_step(help_screen,controller_slots.at(owner),physical.connected,activity,
            help_screen_accept?0:4,help_screen_cancel?0:4,1);
        help_screen_accept=help_screen_cancel=false;help_screen_previous=physical_controllers;controls_keyboard.next_frame();
        if(help_screen.phase==2&&++help_screen_close_tick>=help_screen_scene->scene.animations.at("Intro").frames&&
                skullgirls::original_help_animation_finished(help_screen,1)){
            help_screen.active=false;controls_keyboard.inhibit_held();controller_held={};practice_keys_held={};practice_attack_edges={};
            for(auto& mapper:controller_mappers)mapper.inhibit();
        }
    }
    bool pause_help_input(WPARAM key,bool repeated) {
        if(pause_panel_closing)return true;
        const bool accept=!repeated&&(key==VK_RETURN||key=='A'||key=='Z');
        const bool back=!repeated&&(key==VK_ESCAPE||key=='S'||key=='X');
        const unsigned count=unsigned(pause_help_rows.size())+1;
        if(back||(accept&&pause_help_cursor+1==count)){close_pause_panel();return true;}
        if(key==VK_UP||key==VK_DOWN){pause_help_cursor=(pause_help_cursor+(key==VK_UP?count-1:1))%count;return true;}
        if(!accept)return true;
        const auto& action=pause_help_rows.at(pause_help_cursor).keyword;
        if(action=="ACT_BUTTONCONFIG"){pause_panel_tick=30;open_pause_controls();}
        else if(action=="optionsInGame.ini")open_original_settings(true);
        else if(action=="ACT_HELPSCREENINGAME")open_help_screen();
        consume_menu_transition();
        return true;
    }
    void paint_pause_options(Gdiplus::Graphics& dc,const std::vector<skullgirls::OriginalSetting>& rows,unsigned cursor,const char* title) const {
        if(!pause_options_scene)return;
        const auto& ui=*pause_options_scene;
        const auto paint=[&](const auto& node){paint_authored_controls_node(dc,node,ui.scene,pause_options_textures,pause_options_fonts);};
        auto fade=*ui.scene.find("BGFade");ui.animate(fade,"OnActivate");paint(fade);
        auto pane=ui.pane(0,pause_panel_closing?pause_panel_close_tick:pause_panel_tick,pause_panel_closing);
        skullgirls::OriginalCreditsScene::label(pane,"Header_Text",ui_localization.text(pause_owner?"Player 2":"Player 1","Player"));
        skullgirls::OriginalCreditsScene::label(pane,"P1TitleTxt",ui_localization.text(title,title));
        const unsigned first=cursor<8?0:cursor-7;
        ui.animate(pane,first?"P1MenuUpOn":"P1MenuUpOff",float(pause_panel_tick%55));
        ui.animate(pane,first+8<rows.size()+1?"P1MenuDownOn":"P1MenuDownOff",float(pause_panel_tick%55));paint(pane);
        for(unsigned slot=0;slot<8&&first+slot<=rows.size();++slot){
            const unsigned index=first+slot;const bool back=index==rows.size();
            const auto* row=back?nullptr:&rows[index];const bool advance=back||row->choices.empty();
            const auto text=back?ui_localization.text("Back","Back"):ui_localization.text(row->text,row->text);
            const auto value=advance?std::string{}:original_setting_value(row->keyword);
            auto item=ui.row(advance,index==cursor,text,ui_localization.text(value,value));
            if(!advance){ui.animate(item,"ShowLArrow");ui.animate(item,"ShowRArrow");}
            std::array<float,2> position{};
            if(!skullgirls::OriginalCreditsScene::position(pane,"P1Slot"+std::to_string(slot+1),0,0,position))continue;
            item.transform.x=position[0];item.transform.y=position[1];paint(item);
        }
        if(!pause_help_error.empty())draw_text(dc,story_wide(pause_help_error).c_str(),{40,685,1200,28},18,Gdiplus::StringAlignmentCenter);
    }
    void paint_pause_help(Gdiplus::Graphics& dc) const {paint_pause_options(dc,pause_help_rows,pause_help_cursor,"Help");}
    void paint_help_screen(Gdiplus::Graphics& dc) const {
        paint_practice(dc,false);
        const auto& ui=*help_screen_scene;
        const unsigned last=ui.scene.animations.at("Intro").frames-1;
        const auto tick=help_screen.phase==2?last-std::min(help_screen_close_tick,last):std::min(help_screen_tick,last);
        for(auto node:ui.scene.nodes){
            for(const auto& [name,key]:skullgirls::original_help_labels){
                const auto replace=[&](auto&& self,auto& target)->void{
                    if(target.name==name)target.text=ui_localization.text(key,key);
                    for(auto& child:target.children)self(self,child);
                };replace(replace,node);
            }
            ui.animate(node,"OnActivate");ui.animate(node,"Intro",float(tick));
            paint_authored_controls_node(dc,node,ui.scene,help_screen_textures,help_screen_fonts);
        }
    }
