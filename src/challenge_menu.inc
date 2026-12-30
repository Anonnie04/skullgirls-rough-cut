// Included inside Menu. UIChallengeMenuHandler uses Main.gbs / Challenges.
// The scene is reused across attempts. No match settings are stored in it.
struct ChallengePanel {
    skullgirls::CombatScene scene;
    std::map<unsigned,std::unique_ptr<Texture>> textures;
    std::map<std::pair<unsigned,unsigned>,std::unique_ptr<Texture>> fonts;
    enum class Phase {enter, idle, slide_out, slide_in, leave, launch};
    Phase phase=Phase::enter;
    unsigned tick=0, idle=0, comment=0;
    std::array<unsigned,2> held{};
    skullgirls::ArcadeRandom comments;
    std::map<std::string,std::string> labels;
    std::string pose;
    unsigned status=0;
};
std::unique_ptr<ChallengePanel> challenge_panel;
std::set<std::string> failed_challenges;
using ChallengePhase=ChallengePanel::Phase;

void load_challenge_panel() {
    if(challenge_panel)return;
    skullgirls::SpriteArchive win(game_data/"ui-win.gfs");
    auto panel=std::make_unique<ChallengePanel>();
    auto& scene=panel->scene;
    scene=skullgirls::read_combat_scene(win.read("ui/Win/Main.gbs"),"Challenges");
    for(const auto* clip:{"Challenges_In","Challenges_Out","Challenge_Data_In","Challenge_Data_Out",
            "Arrow_Left_Right_Animate","Status_Animator","Andy_Status_Thumbsup_SET",
            "Andy_Status_Thumbsdown_SET","Andy_Status_Neutral_SET","Andy_Fade_In_TXT","Andy_Fade_Out_TXT"})
        if(!scene.animations.at(clip).frames)throw std::runtime_error("Invalid Challenges timeline");
    // The Main scene has menu-specific JP font pairs alongside the common
    // Dialogue Text and Big Options pairs used by the shared renderer.
    if(active_language=="jp") {
        const auto fonts=[&](auto&& self,auto& nodes)->void {
            for(auto& node:nodes) {
                if(node.font==60)node.font=63;
                else if(node.font==61)node.font=64;
                else if(node.font==72)node.font=73;
                else if(node.font==71)node.font=74;
                self(self,node.children);
            }
        };
        fonts(fonts,scene.nodes);
    }
    load_authored_ui_assets(scene,win,panel->textures,panel->fonts);
    // Only the default Doit texture is referenced by the initial node.
    for(const auto* state:{"Again","Clear"}) {
        const auto name=std::string("Textures/Challenges/Status_")+state+"01";
        auto texture=std::make_unique<Texture>();
        texture->load(win.read("ui/Win/"+name+".dds"));
        panel->textures.emplace(scene.texture_names.at(name+".png"),std::move(texture));
    }
    panel->comments.state=std::uint32_t(Clock::now().time_since_epoch().count());
    challenge_panel=std::move(panel);
}

// FUN_005E4450. Preserve the installed order of locked and damage tags. The
// handler suppresses AlphaCounter in the text only; combat still enforces it.
void refresh_challenge_panel() {
    auto& panel=*challenge_panel;
    const auto& e=challenge_list.at(challenge_cursor);
    const auto text=[&](const std::string& key){return ui_localization.text(key,key);};
    const auto format=[&](std::string key,const std::vector<std::string>& values) {
        for(std::size_t i=0;i<values.size();++i)key+=" {"+std::to_string(i+1)+"}";
        auto result=text(key);
        for(std::size_t i=0;i<values.size();++i) {
            const auto tag="{"+std::to_string(i+1)+"}";
            const auto at=result.find(tag);
            if(at!=std::string::npos)result.replace(at,tag.size(),values[i]);
        }
        return result;
    };
    const auto list=[&](const std::vector<std::string>& values) {
        return values.size()==1?values.front():format("MultiString",values);
    };
    auto& l=panel.labels;
    l["Header_TXT"]=text("Chal_Header");
    l["Challenge_Name_TXT"]=text(e.challenge);
    l["Challenge_Number_TXT"]=std::to_string(challenge_cursor+1)+"/"+std::to_string(challenge_list.size());
    l["Challenger_Parameters_TXT"]=format("SuccessCond",{
        text(e.goal==skullgirls::ArcadeEncounter::Goal::survive?"TIME":"KO"),std::to_string(e.seconds)});
    l["Header_Column_01"]=text("PlayerColumn");
    l["Header_Column_02"]=text("EnemyColumn");
    l["Health_Title_01"]=text("Health");
    l["Meter_Title_01"]=text("Meter");
    l["Drama_Title_01"]=text("Drama");
    l["Locked_Title_01"]=text("Locked");
    l["Damage_Title_01"]=text("AllowedDmg");
    for(unsigned side=0;side<2;++side) {
        const auto& rules=e.sides[side];
        std::vector<std::string> team,locked,damage;
        for(const auto& fighter:rules.team)team.push_back(text(fighter));
        if(team.empty())team.push_back(text("AnyChar"));
        l[side?"Enemy_Team_TXT":"Player_Team_TXT"]=format(side?"EnemyTeam:":"PlayerTeam:",team);
        for(const auto& tag:rules.locked_labels)if(tag!="AlphaCounter")locked.push_back(text("Locked_"+tag));
        for(const auto& tag:rules.damage_labels)damage.push_back(text("AllowedDmg_"+tag));
        const std::string suffix=side?"_Column_02":"_Column_01";
        l["Locked"+suffix]=locked.empty()?text("Locked_None"):list(locked);
        l["Damage"+suffix]=damage.empty()?text("AllowedDmg_All"):list(damage);
        const auto resource=[&](const std::string& key,skullgirls::ResourceRule rule) {
            using Rule=skullgirls::ResourceRule;
            if(rule==Rule::regen||rule==Rule::drain)
                return format("MultiString",{text(key),text(rule==Rule::regen?"Health_Regen":"Health_Drain")});
            return text(key);
        };
        const auto percent=std::lround(100*(side?e.health:e.player_health));
        const auto meter=side?e.meter:e.player_meter;
        l["Health"+suffix]=resource("Health_"+std::to_string(percent),rules.health);
        l["Meter"+suffix]=rules.meter==skullgirls::ResourceRule::hold?
            text(meter>=5?"Meter_Infinite":"Meter_"+std::to_string(meter)+"_Hold"):
            resource("Meter_"+std::to_string(meter),rules.meter);
        l["Drama"+suffix]=text("Health_0");
    }
    // FUN_005E6FA0 picks one of seven responses, avoiding the last one.
    const bool clear=cleared_challenges.count(e.challenge)!=0;
    const bool retry=!clear&&failed_challenges.count(e.challenge);
    panel.pose=clear?"Andy_Status_Thumbsup_SET":retry?"Andy_Status_Thumbsdown_SET":"Andy_Status_Neutral_SET";
    const auto state=clear?"Clear":retry?"Again":"Doit";
    panel.status=panel.scene.texture_names.at(std::string("Textures/Challenges/Status_")+state+"01.png");
    unsigned next=0;
    for(unsigned i=0;i<100;++i) {
        next=1+panel.comments.index(7);
        if(next!=panel.comment)break;
    }
    panel.comment=next;
    l["Andy_Comments"]=text(std::string(clear?"AndyCleared":retry?"AndyLost":"AndyNew")+std::to_string(next));
}

void enter_challenge_panel() {
    auto& p=*challenge_panel;
    p.phase=ChallengePhase::enter;p.tick=p.idle=0;p.held={};
    refresh_challenge_panel();
    training=TrainingView::challenges;
}
void open_challenges() try {
    skullgirls::SpriteArchive ui(game_data/"ui.gfs");
    challenge_list=skullgirls::ArcadeRun::challenges(ui.read("ui/config/MainMenu/challenges.ini"));
    if(challenge_list.empty()){unavailable=true;return;}
    load_challenge_panel();
    sync_challenge_progress(true);
    challenge_cursor=0;enter_challenge_panel();
} catch(const std::exception& e) {
    std::fprintf(stderr,"Cannot open Challenges: %s\n",e.what());unavailable=true;
}

// FUN_005E3360 / FUN_005E41E0. Left and Right wrap. Keep the previous
// Up/Down bindings as aliases. The incoming data replaces the old labels
// when their outgoing clip finishes, or immediately on another page turn.
void challenge_input(WPARAM key,bool accept,bool cancel) {
    auto& p=*challenge_panel;
    using Phase=ChallengePhase;
    if(p.phase==Phase::enter||p.phase==Phase::launch||p.phase==Phase::leave)return;
    if(cancel||accept||key==VK_RETURN) {
        p.phase=cancel?Phase::leave:Phase::launch;p.tick=0;
    } else if(key==VK_LEFT||key==VK_UP||key==VK_RIGHT||key==VK_DOWN) {
        const auto count=challenge_list.size();
        challenge_cursor=(challenge_cursor+((key==VK_LEFT||key==VK_UP)?count-1:1))%count;
        if(p.phase==Phase::idle){p.phase=Phase::slide_out;p.tick=0;}
        else {
            refresh_challenge_panel();p.phase=Phase::slide_in;
            p.tick=p.scene.animations.at("Challenge_Data_In").frames/2;
        }
    }
}
void challenge_tick() {
    auto& p=*challenge_panel;
    using Phase=ChallengePhase;
    const auto done=[&](const char* clip){return ++p.tick>=p.scene.animations.at(clip).frames;};
    switch(p.phase) {
    case Phase::enter:
        if(done("Challenges_In")){p.phase=Phase::idle;p.idle=0;}
        break;
    case Phase::idle:++p.idle;break;
    case Phase::slide_out:
        if(done("Challenge_Data_Out")){refresh_challenge_panel();p.tick=0;p.phase=Phase::slide_in;}
        break;
    case Phase::slide_in:
        if(done("Challenge_Data_In")){p.phase=Phase::idle;p.idle=0;}
        break;
    case Phase::leave:case Phase::launch:
        if(done("Challenges_Out")) {
            if(p.phase==Phase::leave){sync_challenge_progress();training=TrainingView::none;}
            else begin_challenge(challenge_list.at(challenge_cursor));
        }
        break;
    }
}
void challenge_frame(const std::array<skullgirls::ControllerSample,2>& pads,bool focused) {
    auto& p=*challenge_panel;
    for(unsigned side=0;side<2;++side) {
        const auto frame=controller_mappers[side].update(pads[side],focused,controls_profile,side);
        if(!focused){p.held[side]=0;continue;}
        const auto pressed=frame.buttons_pressed;
        if(pressed&((1u<<1)|(1u<<4)))challenge_input(VK_ESCAPE,false,true);
        else if(pressed&(1u|(1u<<6)))challenge_input(VK_RETURN,true,false);
        else {
            const auto direction=(frame.held|controls_keyboard_input(side).held)&15;
            auto& ticks=p.held[side];
            if(!direction){ticks=0;continue;}
            // Keyboard edges arrive through training_input. Ignore platform
            // auto-repeat and use the same frame counter as the pad.
            const bool first=!ticks&&(frame.held&15);
            if(first||(ticks>30&&ticks%5==0)) {
                if(direction==1||direction==8)challenge_input(VK_LEFT,false,false);
                if(direction==2||direction==4)challenge_input(VK_RIGHT,false,false);
            }
            if(++ticks>225)ticks=31;
        }
    }
    challenge_tick();
}
void paint_challenges(Gdiplus::Graphics& dc)const {
    dc.DrawImage(background.get(),0,0,1280,720);
    const auto& p=*challenge_panel;
    using Phase=ChallengePhase;
    const auto sample=[&](skullgirls::CombatScene::Node& node,const std::string& name,unsigned tick) {
        node.transform=p.scene.animations.at(name).sample(node,float(tick));
    };
    const auto bind=[&](auto&& self,skullgirls::CombatScene::Node& node)->void {
        if(const auto label=p.labels.find(node.name);label!=p.labels.end())node.text=label->second;
        if(node.name=="Status_Info")node.texture=p.status;
        // The host bitmap-font path does not fit vertically. Keep this
        // single-line title inside its 37.5px box, above the condition.
        if(node.name=="Challenge_Name_TXT") {
            node.text_scale_x*=.70f;node.text_scale_y*=.70f;node.transform.y-=6.f;
        }
        sample(node,"Challenges_In",p.phase==Phase::enter?p.tick:p.scene.animations.at("Challenges_In").frames-1);
        sample(node,p.pose,0);
        if(p.phase==Phase::idle) {
            for(const auto* name:{"Arrow_Left_Right_Animate","Status_Animator"})
                sample(node,name,p.idle%p.scene.animations.at(name).frames);
        } else if(p.phase==Phase::slide_out||p.phase==Phase::slide_in) {
            const bool out=p.phase==Phase::slide_out;
            sample(node,out?"Challenge_Data_Out":"Challenge_Data_In",p.tick);
            sample(node,out?"Andy_Fade_Out_TXT":"Andy_Fade_In_TXT",p.tick);
        } else if(p.phase==Phase::launch||p.phase==Phase::leave)sample(node,"Challenges_Out",p.tick);
        for(auto& child:node.children)self(self,child);
    };
    for(auto node:p.scene.nodes) {
        if(node.name.rfind("JP_HELPER_",0)==0)continue;
        bind(bind,node);
        paint_authored_controls_node(dc,std::move(node),p.scene,p.textures,p.fonts);
    }
    if(challenge_save_failed)draw_text(dc,L"Progress unavailable. Check your save folder.",{170,680,940,34},19,Gdiplus::StringAlignmentCenter);
}
