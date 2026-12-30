    struct GallerySurface {
        std::unique_ptr<skullgirls::ControlsScene> ui;
        std::map<unsigned,std::unique_ptr<Texture>> textures;
        std::map<std::pair<unsigned,unsigned>,std::unique_ptr<Texture>> fonts;
    } gallery_browser,gallery_background,gallery_viewer,gallery_options;
    enum class GalleryPhase { entering,browser,to_viewer,viewer,to_browser,to_movie,movie,leaving,category_out,category_in };
    bool gallery_open=false,gallery_info=true,gallery_bgm_closing=false;
    GalleryPhase gallery_phase=GalleryPhase::entering;
    unsigned gallery_tick=0,gallery_phase_tick=0,gallery_category=0,gallery_pending_category=0,gallery_bgm_cursor=0,gallery_bgm_tick=0;
    std::vector<skullgirls::OriginalGalleryTag> gallery_categories;
    std::vector<skullgirls::OriginalGalleryEntry> gallery_entries;
    std::vector<std::size_t> gallery_filtered;
    std::vector<skullgirls::OriginalSetting> gallery_bgm_rows;
    std::vector<std::string> gallery_bgm_keys;
    skullgirls::OriginalGallerySelection gallery_selection;
    skullgirls::OriginalGalleryViewer gallery_geometry;
    skullgirls::OriginalGalleryBgm gallery_bgm;
    std::array<unsigned,2> gallery_previous{},gallery_repeat{};
    bool gallery_escape=false;
    std::string gallery_error;
    static constexpr unsigned gallery_dynamic_texture=0x70000000;

    void gallery_change_phase(GalleryPhase phase) {gallery_phase=phase;gallery_phase_tick=0;}
    void gallery_clear_input() {
        controls_keyboard.inhibit_held();gallery_previous={};gallery_repeat={};gallery_escape=false;
        for(auto& mapper:controller_mappers)mapper.inhibit();
    }
    void load_gallery_surface(GallerySurface& surface,skullgirls::SpriteArchive& win,const skullgirls::SpriteBytes& bytes,const char* view) {
        surface.ui=std::make_unique<skullgirls::ControlsScene>(bytes,view);
        load_authored_ui_assets(surface.ui->scene,win,surface.textures,surface.fonts);
    }
    void gallery_load_texture(GallerySurface& surface,unsigned id,const std::string& path,skullgirls::SpriteArchive& archive,unsigned limit=4096) try {
        auto texture=std::make_unique<Texture>();texture->load(archive.read(path),Texture::Encoding::rgba,limit,limit);surface.textures[id]=std::move(texture);
    }catch(const std::exception& e){throw std::runtime_error(path+": "+e.what());}
    std::size_t gallery_index() const {return std::size_t((gallery_selection.scroll-1)*5+gallery_selection.cursor);}
    void gallery_refresh_thumbnails() {
        auto& surface=gallery_browser;
        for(unsigned slot=0;slot<15;++slot)surface.textures.erase(gallery_dynamic_texture+slot);
        skullgirls::SpriteArchive art(game_data/"ui-artgallery.gfs");
        const auto first=std::size_t((gallery_selection.scroll-1)*5);
        for(unsigned slot=0;slot<15&&first+slot<gallery_filtered.size();++slot) {
            const auto& entry=gallery_entries.at(gallery_filtered[first+slot]);
            if(!entry.locked&&!entry.thumbnail.empty())gallery_load_texture(surface,gallery_dynamic_texture+slot,entry.thumbnail,art);
        }
    }
    void gallery_set_category(unsigned category) {
        gallery_category=category;gallery_selection={};
        gallery_filtered=skullgirls::original_gallery_category(gallery_entries,gallery_categories.at(category));
        gallery_refresh_thumbnails();
    }
    void open_gallery() try {
        // ACT_ARTGALLERY -> 0061EAA0: use the installed registry/catalog and
        // original three views. The browser remains resident across movies.
        gallery_open=true;unavailable=false;gallery_error.clear();gallery_tick=0;gallery_bgm={};gallery_info=true;
        gallery_change_phase(GalleryPhase::entering);gallery_clear_input();
        load_progression();persist_progression();
        skullgirls::SpriteArchive win(game_data/"ui-win.gfs"),art(game_data/"ui-artgallery.gfs"),ui(game_data/"ui.gfs");
        const auto tags=skullgirls::read_original_gallery_tags(skullgirls::story_text(art.read("ui_artgallery/tags.ini")));
        gallery_categories.clear();for(const auto& tag:tags)if(tag.main)gallery_categories.push_back(tag);
        std::vector<std::string> characters;for(const auto& c:skullgirls::story_characters)characters.emplace_back(c.route);
        const auto counts=skullgirls::original_gallery_completion_counts(progression_records,characters);
        gallery_entries=skullgirls::read_original_gallery(skullgirls::story_text(art.read("ui_artgallery/gallery.ini")),tags,
            progression_records,counts[0],counts[1],skullgirls::original_record_complete(progression_records,"GalleryTroll"));
        skullgirls::gallery_extended_viewed(gallery_entries,progression_records);
        const auto bytes=win.read("ui/Win/ArtGallery.gbs");
        load_gallery_surface(gallery_background,win,bytes,"Posterpile_BG");
        load_gallery_surface(gallery_browser,win,bytes,"ArtGallery");
        load_gallery_surface(gallery_viewer,win,bytes,"ArtGallery_Viewer");
        // 00625690 substitutes these original frames and question thumbnails.
        for(const auto& name:{"art_frame01","art_frame_movie01","thumbnail_question","thumbnail_nothumbnail01"}) {
            const auto key="Textures/ArtGallery/"+std::string(name)+".png";
            gallery_load_texture(gallery_browser,gallery_browser.ui->scene.texture_names.at(key),"ui/Win/Textures/ArtGallery/"+std::string(name)+".dds",win);
        }
        const auto config=skullgirls::story_text(ui.read("ui/config/Options/bgmselect.ini"));
        gallery_bgm_rows=skullgirls::read_original_settings(config);gallery_bgm_keys.clear();
        for(const auto& command:skullgirls::read_story_commands(config))if(command.type=="Description")gallery_bgm_keys.push_back(command.value);
        if(gallery_bgm_keys.size()!=gallery_bgm_rows.size())throw std::runtime_error("Gallery BGM rows do not match selector keys");
        load_gallery_surface(gallery_options,win,win.read("ui/Win/Options.gbs"),"MediumOptions");
        if(gallery_categories.empty())throw std::runtime_error("Gallery has no categories");
        gallery_set_category(0);
    }catch(const std::exception& e){gallery_error=e.what();}

    void gallery_mark_viewed(std::size_t canonical) {
        gallery_entries.at(canonical).unviewed=false;
        for(const auto& [key,value]:skullgirls::gallery_viewed_writes(gallery_entries,progression_records)) {
            progression_records[key]=value;progression_pending[key]=value;
        }
        persist_progression();
    }
    void gallery_open_selected() {
        if(gallery_index()>=gallery_filtered.size())return;
        const auto canonical=gallery_filtered[gallery_index()];const auto& entry=gallery_entries.at(canonical);
        if(entry.locked)return;
        if(entry.type==1) {
            // 00627480 loads one image before applying its native fitted size.
            skullgirls::SpriteArchive art(game_data/"ui-artgallery.gfs");
            if(entry.path.rfind("story_art/",0)==0) {
                skullgirls::SpriteArchive story_archive(game_data/"story_art.gfs");
                const auto bytes=skullgirls::read_story_art(story_archive,entry.path);
                if(!bytes)throw std::runtime_error("Missing Gallery art: "+entry.path);
                auto texture=std::make_unique<Texture>();texture->load(*bytes,Texture::Encoding::rgba,8192,8192);
                gallery_viewer.textures[gallery_dynamic_texture]=std::move(texture);
            }else gallery_load_texture(gallery_viewer,gallery_dynamic_texture,entry.path,art,8192);
            const auto& texture=*gallery_viewer.textures.at(gallery_dynamic_texture);
            gallery_geometry=skullgirls::original_gallery_fit(float(texture.width),float(texture.height));
            gallery_info=true;gallery_mark_viewed(canonical);
            gallery_change_phase(gallery_phase==GalleryPhase::viewer?GalleryPhase::viewer:GalleryPhase::to_viewer);
        }else if(entry.type==2) {
            gallery_change_phase(GalleryPhase::to_movie);
        }
    }
    void gallery_cycle_image(bool forward) {
        if(gallery_filtered.empty())return;
        // 00627D70 stops at either boundary; it never wraps around a category.
        for(int index=int(gallery_index())+(forward?1:-1);index>=0&&index<int(gallery_filtered.size());index+=forward?1:-1) {
            const auto& entry=gallery_entries.at(gallery_filtered[index]);
            if(entry.locked||entry.type!=1)continue;
            // 00627BF0 restores the candidate in the first fifteen slots,
            // subtracting rows only while it is below the visible window.
            gallery_selection.scroll=1;gallery_selection.cursor=index;
            while(gallery_selection.cursor>14){gallery_selection.cursor-=5;++gallery_selection.scroll;}
            gallery_selection.row=gallery_selection.cursor/5+1;
            gallery_open_selected();return;
        }
    }
    void gallery_resume_movie() try {
        if(!gallery_open||gallery_phase!=GalleryPhase::movie)return;
        gallery_change_phase(GalleryPhase::entering);gallery_clear_input();gallery_refresh_thumbnails();
        if(audio)audio->music(gallery_bgm.intro,gallery_bgm.loop);
    }catch(const std::exception& e){gallery_error=e.what();}
    void close_gallery() {
        persist_progression();gallery_open=false;gallery_bgm.dialog_open=false;gallery_clear_input();
        gallery_browser={};gallery_background={};gallery_viewer={};gallery_options={};
        restart_menu_backdrop();
        if(audio)audio->music("menu_intro","menu_loop");
    }
    bool gallery_input(WPARAM key,bool repeated,bool down=true) {
        if(!gallery_open||gallery_phase==GalleryPhase::movie)return false;
        if(down&&!repeated&&key==VK_ESCAPE)gallery_escape=true;
        return true; // Configured input from both players is combined per frame.
    }
    void gallery_frame(const std::array<skullgirls::ControllerSample,2>& samples,bool focused) try {
        if(!gallery_open||gallery_phase==GalleryPhase::movie)return;
        if(!focused){gallery_clear_input();return;}
        ++gallery_tick;++gallery_phase_tick;
        if(!gallery_error.empty()){if(gallery_escape)close_gallery();gallery_escape=false;return;}
        if(gallery_phase==GalleryPhase::entering&&gallery_phase_tick>=31)gallery_change_phase(GalleryPhase::browser);
        else if(gallery_phase==GalleryPhase::to_viewer&&gallery_phase_tick>=11)gallery_change_phase(GalleryPhase::viewer);
        else if(gallery_phase==GalleryPhase::to_browser&&gallery_phase_tick>=15) {
            gallery_viewer.textures.erase(gallery_dynamic_texture);gallery_refresh_thumbnails();gallery_change_phase(GalleryPhase::entering);
        }else if(gallery_phase==GalleryPhase::to_movie&&gallery_phase_tick>=11) {
            const auto canonical=gallery_filtered.at(gallery_index());
            const auto path=gallery_entries.at(canonical).path;
            gallery_clear_input();
            // Only switch off Gallery input and drawing once the movie is ready.
            begin_story("filia",false,skullgirls::StoryPlayback::Source::gallery,path);
            gallery_mark_viewed(canonical);
            gallery_change_phase(GalleryPhase::movie);return;
        }else if(gallery_phase==GalleryPhase::leaving&&gallery_phase_tick>=21){close_gallery();return;}
        else if(gallery_phase==GalleryPhase::category_out&&gallery_phase_tick>=22){gallery_set_category(gallery_pending_category);gallery_change_phase(GalleryPhase::category_in);}
        else if(gallery_phase==GalleryPhase::category_in&&gallery_phase_tick>=22)gallery_change_phase(GalleryPhase::browser);
        if(gallery_bgm.dialog_open) {
            ++gallery_bgm_tick;
            if(gallery_bgm_closing&&gallery_bgm_tick>=gallery_options.ui->scene.animations.at("P1MenuOutro").frames) {
                skullgirls::original_gallery_bgm(gallery_bgm,5,"exit");gallery_bgm_closing=false;gallery_clear_input();
            }
        }
        // Browser, viewer and music selection share one cursor. Consume one
        // command per poll so a second device cannot confirm an unseen row
        // or mark an image viewed before it has been drawn.
        bool command_taken=false;
        skullgirls::OriginalControlsKeyboard released;
        const bool has_taps=controls_keyboard.released_taps(released);
        const auto keyboard_mask=[](const auto& input){
            unsigned mask=input.held&15;
            if(input.held&(16|128))mask|=16;                   // LP or LK
            if((input.held&(32|256))||input.select)mask|=32;   // MP, MK or Select
            if(input.held&64)mask|=64;                         // HP
            if(input.held&512)mask|=128;                       // HK
            if(input.start)mask|=256;
            return mask;
        };
        for(unsigned side=0;side<2;++side) {
            auto& mapper=controller_mappers[side];mapper.update(samples[side],focused,controls_profile,side);
            skullgirls::OriginalControlsPad no_pad;
            const auto held=[&](unsigned slot){return mapper.armed&&mapper.pad.current[slot]>.5f;};
            // 004587A0: fixed A/X accept, B/Y/Back cancel, LT/HP previous,
            // RB/HK next; configured Start supplies packet +10 (BGM/info).
            unsigned mask=keyboard_mask(controls_profile.input(side,no_pad,controls_keyboard.state,{},false,false));
            const auto pad_input=controls_profile.input(side,mapper.armed?mapper.pad:no_pad,{}, {},false,false);mask|=pad_input.held&15;
            if(held(12)||held(14))mask|=16;
            if(held(13)||held(15)||held(5))mask|=32;
            if(held(16))mask|=64;
            if(held(9))mask|=128;
            if(pad_input.start)mask|=256;
            const auto continuous=mask;
            if(has_taps)mask|=keyboard_mask(controls_profile.input(side,no_pad,released,{},false,false));
            if(gallery_escape)mask|=32;
            const auto edges=mask&~gallery_previous[side];const bool was_direction=(gallery_previous[side]&15)!=0;
            const bool direction=(mask&15)!=0;
            if(!direction||!was_direction)gallery_repeat[side]=0;
            else if(++gallery_repeat[side]>225)gallery_repeat[side]=31;
            const bool repeat=direction&&(!was_direction||(gallery_repeat[side]>30&&gallery_repeat[side]%5==0));
            gallery_previous[side]=continuous;
            if(command_taken)continue; // Still sample both players, including held input.
            const int axis=(mask&2)?((mask&8)?7:(mask&4)?1:0):(mask&1)?((mask&8)?5:(mask&4)?3:4):(mask&8)?6:(mask&4)?2:8;
            if(gallery_bgm.dialog_open) {
                if(gallery_bgm_closing)continue;
                const auto count=unsigned(gallery_bgm_rows.size()+1);
                if(edges&32){gallery_bgm_closing=true;gallery_bgm_tick=0;}
                else if(edges&16) {
                    if(gallery_bgm_cursor+1==count){gallery_bgm_closing=true;gallery_bgm_tick=0;}
                    else if(skullgirls::original_gallery_bgm(gallery_bgm,8,gallery_bgm_keys.at(gallery_bgm_cursor))&&audio) {
                        audio->stop_music();audio->music(gallery_bgm.intro,gallery_bgm.loop);
                    }
                }else if(repeat&&(axis==2||axis==6))gallery_bgm_cursor=(gallery_bgm_cursor+(axis==2?1:count-1))%count;
                else continue;
                command_taken=true;
            }else if(gallery_phase==GalleryPhase::browser) {
                if(edges&16)gallery_open_selected();
                else if(edges&32)gallery_change_phase(GalleryPhase::leaving);
                else if(edges&256){gallery_bgm.dialog_open=true;gallery_bgm_cursor=gallery_bgm_tick=0;gallery_bgm_closing=false;}
                else if((edges&(64|128))&&!gallery_categories.empty()) {
                    gallery_pending_category=(gallery_category+((edges&64)?unsigned(gallery_categories.size()-1):1))%unsigned(gallery_categories.size());
                    gallery_change_phase(GalleryPhase::category_out);
                }else if(repeat&&(axis==0||axis==2||axis==4||axis==6)) {
                    const auto old=gallery_selection;
                    gallery_selection=skullgirls::gallery_navigation(old,int(gallery_filtered.size()),axis==0?'r':axis==2?'d':axis==4?'l':'u');
                    if(old.scroll!=gallery_selection.scroll)gallery_refresh_thumbnails();
                }else continue;
                command_taken=true;
            }else if(gallery_phase==GalleryPhase::viewer) {
                command_taken=(edges&(16|32|256))!=0;
                if(edges&32)gallery_change_phase(GalleryPhase::to_browser);
                else if(edges&16)gallery_cycle_image(!(mask&256));
                else if(edges&256)gallery_info=!gallery_info;
                else skullgirls::original_gallery_pan(gallery_geometry,axis);
                skullgirls::original_gallery_zoom(gallery_geometry,(mask&128)!=0,(mask&64)!=0);
            }
        }
        gallery_escape=false;controls_keyboard.next_frame();
    }catch(const std::exception& e){
        if(gallery_phase==GalleryPhase::to_movie) {
            // Loading the first shot can still fail after the script was created.
            if(story) {
                story.reset();story_art.clear();story_error.clear();
                if(audio)audio->stop_story();
            }
            gallery_change_phase(GalleryPhase::browser);gallery_clear_input();
        }
        gallery_error=e.what();
    }

    void paint_gallery(Gdiplus::Graphics& dc) const {
        dc.Clear(Gdiplus::Color(255,0,0,0));
        if(!gallery_error.empty()) {
            draw_text(dc,story_wide(gallery_error+"\nEsc: return").c_str(),{60,280,1160,180},24,Gdiplus::StringAlignmentCenter);
            return;
        }
        const auto paint=[&](const GallerySurface& surface,const auto& transform) {
            if(!surface.ui)return;
            for(auto node:surface.ui->scene.nodes){transform(node);paint_authored_controls_node(dc,std::move(node),surface.ui->scene,surface.textures,surface.fonts);}
        };
        const auto edit=[&](auto&& self,skullgirls::CombatScene::Node& node,const auto& change)->void {change(node);for(auto& child:node.children)self(self,child,change);};
        const auto animate=[](const GallerySurface& surface,auto& node,const std::string& name,unsigned tick) {
            surface.ui->animate(node,name,float(std::min(tick,surface.ui->scene.animations.at(name).frames-1)));
        };
        paint(gallery_background,[&](auto& node){animate(gallery_background,node,"OnActivate",0);animate(gallery_background,node,"Posters_In",gallery_tick);
            if(gallery_phase==GalleryPhase::leaving)animate(gallery_background,node,"Poster_Out",gallery_phase_tick);});
        const bool viewer=gallery_phase==GalleryPhase::viewer||gallery_phase==GalleryPhase::to_browser;
        if(viewer)paint(gallery_viewer,[&](auto& node){
            animate(gallery_viewer,node,"OnActivate",0);animate(gallery_viewer,node,"BG_On",gallery_phase_tick);
            animate(gallery_viewer,node,gallery_info?"Infobar_On":"Infobar_Off",14);
            if(gallery_phase==GalleryPhase::to_browser)animate(gallery_viewer,node,"BG_Off",gallery_phase_tick);
            edit(edit,node,[&](auto& n){
                // This bundle's authored solid-color resource uses FA01FFFF;
                // normalize it to the shared renderer's existing solid ID.
                if(n.texture==0xfa01ffffu)n.texture=0xf001ffffu;
                if(n.name=="Art_Holder"){n.texture=gallery_dynamic_texture;n.transform.x=gallery_geometry.x;n.transform.y=gallery_geometry.y;n.transform.width=gallery_geometry.width;n.transform.height=gallery_geometry.height;}
                if(n.name=="Bottom_Art_Desc_TXT"&&gallery_index()<gallery_filtered.size()){const auto& e=gallery_entries.at(gallery_filtered[gallery_index()]);n.text=e.name+(e.artist.empty()?"":" — "+e.artist);}
                if(n.name=="Help_TXT_1")n.text="Move: pan   HP/HK: zoom   LP/LK: next   Start + LP/LK: previous";
                if(n.name=="Help_TXT_2")n.text="Start: show/hide information   MP/MK/Esc: return";
            });
        });
        else paint(gallery_browser,[&](auto& node){
            animate(gallery_browser,node,"OnActivate",0);animate(gallery_browser,node,"ArtGallery_In",gallery_phase==GalleryPhase::entering?gallery_phase_tick:30);
            animate(gallery_browser,node,"Art_Selector_Animate",gallery_tick%60);
            for(unsigned slot=1;slot<=15;++slot){animate(gallery_browser,node,"A"+std::to_string(slot)+"_On",6);animate(gallery_browser,node,"A"+std::to_string(slot)+(int(slot-1)==gallery_selection.cursor?"_Select":"_Deselect"),4);}
            if(gallery_phase==GalleryPhase::category_out)animate(gallery_browser,node,"Thumbnails_Out",gallery_phase_tick);
            if(gallery_phase==GalleryPhase::category_in)animate(gallery_browser,node,"Thumbnails_In",gallery_phase_tick);
            if(gallery_phase==GalleryPhase::to_viewer||gallery_phase==GalleryPhase::to_movie||gallery_phase==GalleryPhase::leaving)animate(gallery_browser,node,"Art_Gallery_Out",gallery_phase_tick);
            edit(edit,node,[&](auto& n){
                if(n.texture==0xfa01ffffu)n.texture=0xf001ffffu;
                if(n.name=="Header_TXT")n.text=ui_localization.text("ArtGallery","Art Gallery");
                if(n.name=="Art_Desc_TXT"&&!gallery_categories.empty())n.text=ui_localization.text(gallery_categories[gallery_category].name,gallery_categories[gallery_category].name);
                if(n.name=="Top_Right_Data_TXT")n.text="COMPLETE: "+std::to_string(std::count_if(gallery_entries.begin(),gallery_entries.end(),[](const auto& e){return !e.locked;}))+"/"+std::to_string(gallery_entries.size());
                if(n.name=="Help_TXT_1")n.text="LP/LK: view   HP/HK: category   Start: BGM   MP/MK/Esc: return";
                if(n.name=="Bottom_Art_Desc_TXT") {
                    // 00629380 uses the literal entry name, or localized Locked.
                    n.text="";if(gallery_index()<gallery_filtered.size()){const auto& e=gallery_entries.at(gallery_filtered[gallery_index()]);n.text=e.locked?ui_localization.text("Locked","Locked"):e.name;}
                }
                if(n.name=="Scrollknob"){const int range=std::max(0,(int(gallery_filtered.size())-15+4)/5);n.transform.y=10+(range?440.f*float(gallery_selection.scroll-1)/float(range):0);}
                for(unsigned slot=1;slot<=20;++slot) {
                    const auto prefix="A"+std::to_string(slot);const auto index=std::size_t((gallery_selection.scroll-1)*5+int(slot)-1);
                    const bool exists=slot<=15&&index<gallery_filtered.size();
                    if(n.name==prefix+"_Frame_GRP"&&!exists)n.transform.opacity=0;
                    if(!exists)continue;
                    const auto& e=gallery_entries.at(gallery_filtered[index]);
                    if(n.name==prefix+"_Thumbnail")n.texture=e.locked?gallery_browser.ui->scene.texture_names.at("Textures/ArtGallery/thumbnail_question.png"):
                        gallery_browser.textures.count(gallery_dynamic_texture+slot-1)?gallery_dynamic_texture+slot-1:gallery_browser.ui->scene.texture_names.at("Textures/ArtGallery/thumbnail_nothumbnail01.png");
                    if(n.name==prefix+"_Frame")n.texture=gallery_browser.ui->scene.texture_names.at(e.type==2?"Textures/ArtGallery/art_frame_movie01.png":"Textures/ArtGallery/art_frame01.png");
                    if(n.name==prefix+"_Info_TXT") {
                        // 00625690 -> 006AA330 overrides the authored label
                        // color after OnActivate (FFFFFFFF new, 00FFFFFF old).
                        n.text="NEW";n.transform.opacity=e.unviewed&&!e.locked?1.f:0.f;n.text_color=0xffffffff;
                    }
                }
                if(n.name=="Art_Selector_GRP") {
                    // A#_Select already supplies the exact authored position.
                    if(gallery_filtered.empty())n.transform.opacity=0;
                }
            });
        });
        if(gallery_bgm.dialog_open&&gallery_options.ui) {
            const auto& surface=gallery_options;const auto& ui=*surface.ui;
            const auto draw=[&](const auto& node){paint_authored_controls_node(dc,node,ui.scene,surface.textures,surface.fonts);};
            if(const auto* bg=ui.scene.find("BGFade")){auto n=*bg;ui.animate(n,"OnActivate");draw(n);}
            auto pane=ui.pane(0,gallery_bgm_tick,gallery_bgm_closing);
            skullgirls::OriginalCreditsScene::label(pane,"TitleTxt","BGM Select");
            const unsigned first=gallery_bgm_cursor<11?0:gallery_bgm_cursor-10;
            ui.animate(pane,first?"P1MenuUpOn":"P1MenuUpOff",float(gallery_bgm_tick%55));
            ui.animate(pane,first+11<gallery_bgm_rows.size()+1?"P1MenuDownOn":"P1MenuDownOff",float(gallery_bgm_tick%55));draw(pane);
            for(unsigned slot=0;slot<11&&first+slot<=gallery_bgm_rows.size();++slot) {
                const auto i=first+slot;const bool back=i==gallery_bgm_rows.size();
                auto label=back?ui_localization.text("Back","Back"):gallery_bgm_rows[i].text;
                if(label.rfind("_RAW_ ",0)==0)label.erase(0,6);else label=ui_localization.text(label,label);
                auto item=ui.row(true,i==gallery_bgm_cursor,label,"");std::array<float,2> position{};
                if(skullgirls::OriginalCreditsScene::position(pane,"P1Slot"+std::to_string(slot+1),0,0,position)){item.transform.x=position[0];item.transform.y=position[1];draw(item);}
            }
        }
        if(progression_save_failed)draw_text(dc,L"Progress could not be saved. Return to retry.",{40,680,1200,30},18,Gdiplus::StringAlignmentCenter);
    }
