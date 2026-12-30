    // Main.gbs / MainMenu_BG. 0064ED90 starts BG and Lights together.
    // 006B2C00 wraps after each clip's inclusive end, independently.
    struct MenuBackdrop {
        using Scene=skullgirls::CombatScene;
        Scene::Node root;
        Scene::Animation city,lights;
        std::optional<Clock::time_point> reactivated;
        std::vector<std::unique_ptr<Texture>> owned;
        std::map<unsigned,const Texture*> textures;

        Scene::Transform sample(const Scene::Node& node,std::uint64_t tick) const {
            const auto& clip=lights.tracks.count(node.id)?lights:city;
            return clip.sample(node,float(tick%(clip.loop_end+1)));
        }
    };
    std::unique_ptr<MenuBackdrop> menu_backdrop;

    // MainMenu_New +8 (00652480) releases MainMenu_BG in 0064ECA0.
    // On return 0064ED90 starts both clips again. Title, options and
    // Controller Choice cancellation keep the original instance alive.
    void restart_menu_backdrop() {
        if(menu_backdrop)menu_backdrop->reactivated=Clock::now();
    }

    void load_menu_backdrop(skullgirls::SpriteArchive& win,const skullgirls::SpriteBytes& bytes) try {
        auto scene=skullgirls::read_combat_scene(bytes,"MainMenu_BG");
        auto next=std::make_unique<MenuBackdrop>();
        const auto* root=scene.find("Background Frame");
        if(!root||!scene.find("Moving City")||!scene.find("Spotlights"))
            throw std::runtime_error("Incomplete main menu background");
        next->root=*root;
        next->city=std::move(scene.animations.at("BG"));
        next->lights=std::move(scene.animations.at("Lights"));
        for(const auto* clip:{&next->city,&next->lights})
            if(clip->loop_start!=0||clip->loop_end>=clip->frames||clip->tracks.empty())
                throw std::runtime_error("Invalid menu background loop");

        // Only the background subtree belongs here. Globe and online film
        // strips are separate siblings. Blue and Fade Up are solid fills.
        const auto load=[&](auto&& self,const auto& node)->void {
            const auto id=node.texture;
            if(id&&node.name!="Blue"&&node.name!="Fade Up"&&!next->textures.count(id)) {
                const auto asset=std::find_if(scene.texture_names.begin(),scene.texture_names.end(),
                    [id](const auto& pair){return pair.second==id;});
                if(asset==scene.texture_names.end()||scene.tiles.at(id).page!=id)
                    throw std::runtime_error("Missing menu background texture");
                auto path=std::filesystem::path(asset->first).replace_extension(".dds").generic_string();
                if(path=="Textures/charselect/background_main_art_deco_frame02.dds")next->textures[id]=&frame;
                else if(path=="Textures/MainMenu/bg_fading01.dds")next->textures[id]=&fade;
                else {
                    auto texture=std::make_unique<Texture>();
                    texture->load(win.read("ui/Win/"+path));
                    next->textures[id]=texture.get();
                    next->owned.push_back(std::move(texture));
                }
            }
            for(const auto& child:node.children)self(self,child);
        };
        load(load,next->root);
        menu_backdrop=std::move(next);
    }catch(const std::exception& error) {
        menu_backdrop.reset();
        std::fprintf(stderr,"Using static menu background: %s\n",error.what());
    }

    void paint_menu_backdrop(Gdiplus::Graphics& dc,std::uint64_t tick) const {
        const auto& bg=*menu_backdrop;
        const auto draw=[&](auto&& self,const auto& node)->void {
            const auto t=bg.sample(node,tick);
            if(t.opacity<=0)return;
            const auto state=dc.Save();
            dc.TranslateTransform(t.x,t.y);
            if(t.rotation)dc.RotateTransform(t.rotation);
            if(t.pivot_x||t.pivot_y)dc.TranslateTransform(-t.pivot_x,-t.pivot_y);
            if(node.flip_x){dc.TranslateTransform(t.width,0);dc.ScaleTransform(-1,1);}
            if(node.flip_y){dc.TranslateTransform(0,t.height);dc.ScaleTransform(1,-1);}
            if(node.texture) {
                const auto at=bg.textures.find(node.texture);
                if(at==bg.textures.end())draw_ui_fill(dc,{0,0,t.width,t.height},{t.color[0],t.color[1],t.color[2],t.opacity});
                else draw_select_art(dc,*at->second,0,0,t.width,t.height,BYTE(std::lround(t.opacity*255)));
            }
            for(const auto& child:node.children)self(self,child);
            dc.Restore(state);
        };
        draw_ui_fill(dc,{0,0,1280,720},{0,0,0,1});
        draw(draw,bg.root);
    }
