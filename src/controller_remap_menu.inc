    std::array<int,2> controller_slots{0,1};
    std::array<skullgirls::ControllerSample,5> physical_controllers{};
    std::array<skullgirls::ControllerChoiceSnapshot,5> controller_remap_pads{};
    skullgirls::OriginalControllerRemapState controller_remap;
    std::unique_ptr<skullgirls::CombatScene> controller_remap_scene;
    std::map<unsigned,std::unique_ptr<Texture>> controller_remap_textures;
    std::map<std::pair<unsigned,unsigned>,std::unique_ptr<Texture>> controller_remap_fonts;
    std::array<int,7> controller_remap_roles{-1,-1,-1,-1,-1,-1,-1};
    std::array<bool,2> controller_remap_confirm{};
    bool controller_remap_open=false,controller_remap_closing=false;
    enum class ControllerChoicePurpose { remap,local,tournament };
    ControllerChoicePurpose controller_choice_purpose=ControllerChoicePurpose::remap;
    unsigned controller_remap_tick=0,controller_remap_close_tick=0;
    std::string controller_remap_error;

    void open_controller_remap(ControllerChoicePurpose purpose=ControllerChoicePurpose::remap) try {
        // ACT_CONTROLLERREMAP in 00655200 enters mode 20. The generic
        // MainMenu_New handler owns Controller_Choice from Main.gbs.
        controller_remap_open=true;controller_remap_closing=false;unavailable=false;
        controller_remap_tick=controller_remap_close_tick=0;controller_remap_confirm={};
        controller_remap_roles.fill(-1);controller_remap_error.clear();
        controller_remap={};controller_remap.live={controller_slots,controls_profile.keyboard_slots};
        controller_choice_purpose=purpose;
        // 00655629/0065564D -> 00656B2E share mode 18; 005844E0 requires
        // both sides and hands accepted assignments to mode 22.
        controller_remap.mode=purpose==ControllerChoicePurpose::remap?20:18;
        controller_remap_pads={};
        for(unsigned slot=0;slot<5;++slot)controller_remap_pads[slot].update(physical_controllers[slot],true);
        controls_keyboard.next_frame();
        skullgirls::SpriteArchive win(game_data/"ui-win.gfs");
        auto scene=std::make_unique<skullgirls::CombatScene>(
            skullgirls::read_combat_scene(win.read("ui/Win/Main.gbs"),"Controller_Choice"));
        for(auto& [name,clip]:scene->animations)clip.native_timing=true;
        load_authored_ui_assets(*scene,win,controller_remap_textures,controller_remap_fonts);
        controller_remap_scene=std::move(scene);
    }catch(const std::exception& e){controller_remap_error=e.what();controller_remap_scene.reset();}

    void finish_controller_remap() {
        controller_remap_open=false;controller_remap_closing=false;
        // An accepting button cannot accept another Help row, or become the
        // first gameplay attack after changing which physical pad owns P1.
        controls_keyboard.inhibit_held();controller_held={};practice_keys_held={};practice_attack_edges={};
        for(auto& mapper:controller_mappers)mapper.inhibit();
        for(auto& mapper:intro_loading_pads)mapper.inhibit();
        if(controller_choice_purpose!=ControllerChoicePurpose::remap&&controller_remap.mode==22)
            begin_local_versus(false,controller_choice_purpose==ControllerChoicePurpose::tournament);
        controller_choice_purpose=ControllerChoicePurpose::remap;
    }
    bool controller_remap_input(WPARAM key,bool down) {
        if(!controller_remap_open)return false;
        if(!controller_remap_scene&&down&&key==VK_ESCAPE)finish_controller_remap();
        return true; // Raw edges are consumed together by 005844E0 each frame.
    }
    void controller_remap_frame(bool focused) {
        ++controller_remap_tick;
        if(!focused)controls_keyboard.inhibit_held();
        std::array<skullgirls::OriginalControlsPad,5> pads{};
        for(unsigned slot=0;slot<5;++slot) {
            const auto& sample=physical_controllers[slot];
            auto& snapshot=controller_remap_pads[slot];
            // Only the device that chose a side may hold it. Clear its draft
            // before testing readiness or accepting another claim this poll.
            auto& side=controller_remap_roles[slot+2];
            if(!controller_remap_closing&&side>=0&&(!sample.connected||snapshot.instance_id!=sample.instance_id)) {
                controller_remap.staged.pads[side]=-1;
                side=-1;
            }
            snapshot.update(sample,focused);
            pads[slot]=snapshot.pad;
        }
        if(controller_remap_scene&&controller_remap_closing) {
            if(++controller_remap_close_tick>=controller_remap_scene->animations.at("Outro").frames)
                finish_controller_remap();
        }else if(controller_remap_scene&&focused) {
            // Include presses released while the host drained events. Keep
            // the real held bank untouched for the next poll and the outro.
            auto keys=controls_keyboard.state;
            controls_keyboard.released_taps(keys);
            const auto result=skullgirls::original_controller_remap_step(
                controller_remap,controls_profile.tables,keys,pads);
            for(const auto& change:result.changes)
                controller_remap_roles[change.device+(change.keyboard?0:2)]=change.side;
            if(result.accepted||result.automatic||result.cancelled) {
                // Cancellation leaves live assignments unchanged. Simultaneous
                // accept/cancel retains the native order and published values.
                controller_slots=controller_remap.live.pads;
                controls_profile.keyboard_slots=controller_remap.live.keyboards;
                controller_remap_confirm=result.accepted?result.confirm:std::array<bool,2>{};
                controller_remap_closing=true;controller_remap_close_tick=0;
            }
        }
        controls_keyboard.next_frame();
    }
    const wchar_t* controller_remap_hint() const {
        if(controller_remap.mode==18&&std::none_of(physical_controllers.begin(),physical_controllers.end(),
                [](const auto& pad){return pad.connected;})) {
            // Controller Choice reads the two physical keyboard banks, before
            // assignment. It only checks digital left and right in this mode.
            const auto bound=[&](unsigned bank,unsigned action){
                const auto code=controls_profile.tables.keyboard[bank][action].code;
                return code>0&&code!=223; // Original unmapped-key sentinel.
            };
            if(!(bound(0,2)&&bound(1,3))&&!(bound(1,2)&&bound(0,3)))
                return L"Press Esc and assign left and right for both keyboards in Controls, or connect a controller.";
        }
        return L"Move left or right to choose a side. Confirm with an assigned device. Esc to cancel.";
    }
    void paint_controller_remap(Gdiplus::Graphics& dc) const {
        if(background)dc.DrawImage(background.get(),0,0,1280,720);
        if(controller_remap_scene) {
            const auto& scene=*controller_remap_scene;
            auto nodes=scene.nodes;
            const auto animate=[&](const std::string& name,float tick=0) {
                const auto& clip=scene.animations.at(name);
                const auto apply=[&](auto&& self,auto& children)->void {
                    for(auto& node:children){node.transform=clip.sample(node,tick);self(self,node.children);}
                };apply(apply,nodes);
            };
            animate("OnActivate");
            animate("Intro",float(controller_remap_closing?scene.animations.at("Intro").frames-1:
                std::min(controller_remap_tick,scene.animations.at("Intro").frames-1)));
            for(unsigned slot=0;slot<7;++slot) {
                const auto side=controller_remap_roles[slot];
                animate("SLOT"+std::to_string(slot+1)+(side==0?"_Left_On":side==1?"_Right_On":"_Off"));
                std::string label;
                if(slot<2)label="Keyboard "+std::to_string(slot+1);
                else if(const auto& pad=physical_controllers[slot-2];pad.connected)
                    label=pad.name.empty()?"Controller "+std::to_string(slot-1):pad.name+" ("+std::to_string(slot-1)+")";
                auto slots=std::find_if(nodes.begin(),nodes.end(),[](const auto& node){return node.name=="Slots";});
                if(slots==nodes.end())throw std::runtime_error("Missing controller-choice Slots group");
                skullgirls::OriginalCreditsScene::label(*slots,"SLOT_0"+std::to_string(slot+1),label);
                // SDL names can exceed the authored selected-slot width. Use
                // Otter's recovered 006B6AE0 shrink mode for these host labels.
                // Keep the original frames, positions and vertical text scale.
                for(auto& child:slots->children)if(child.name=="SLOT_0"+std::to_string(slot+1))child.text_fit=3;
            }
            if(controller_remap_closing) {
                for(unsigned side=0;side<2;++side)if(controller_remap_confirm[side])
                    animate(side?"SELECTED_Right":"SELECTED_Left",float(controller_remap_close_tick));
                animate("Outro",float(controller_remap_close_tick));
            }
            for(auto& node:nodes)paint_authored_controls_node(dc,std::move(node),scene,controller_remap_textures,controller_remap_fonts);
        }
        draw_text(dc,controller_remap_hint(),
            {30,675,1220,30},18,Gdiplus::StringAlignmentCenter);
        if(!controller_remap_error.empty())draw_text(dc,story_wide(controller_remap_error).c_str(),
            {80,320,1120,160},22,Gdiplus::StringAlignmentCenter);
    }
