// Included inside Menu. ObjectiveList is an InGame.gbs view, separate from
// HUD. Its strike shares the loaded HUD atlas; the dialog and label use the
// same authored controls renderer as the pause and challenge menus.
struct LessonHud {
    skullgirls::ControlsScene layout;
    std::map<unsigned,std::unique_ptr<Texture>> textures;
    std::map<std::pair<unsigned,unsigned>,std::unique_ptr<Texture>> fonts;
    skullgirls::CombatScene::Node strike;
    std::string language;
    struct State {
        unsigned intro=0,details_tick=0,shift_tick=0,strike_tick=0,list_generation=0;
        std::size_t first=0,strike_row=0;
        int direction=0;
        bool details_visible=false,striking=false;
        std::string details,details_text;
        float details_scale=1;
        unsigned explanation_tick=0;
        bool explaining=false;
        std::string explanation_key,explanation_text;
        float explanation_scale=1;
        std::vector<bool> done;
    } state;
    explicit LessonHud(const skullgirls::SpriteBytes& bytes):layout(bytes,"ObjectiveList"){}
};
std::unique_ptr<LessonHud> lesson_hud;
void load_lesson_hud() {
    if(lesson_hud && lesson_hud->language==active_language){lesson_hud->state={};return;}
    lesson_hud.reset();
    try {
        skullgirls::SpriteArchive win(game_data/"ui-win.gfs");
        auto hud=std::make_unique<LessonHud>(win.read("ui/Win/InGame.gbs"));
        auto& scene=hud->layout.scene;
        for(const auto* name:{"ListHolder","PlacingHelperTop","PlacingHelperBottom","DetailsGroup","DetailsLabel","strike"})
            if(!scene.find(name))throw std::runtime_error("Missing ObjectiveList node");
        for(const auto* name:{"Intro","ShowDetails","HideDetails","StrikeOn","StrikeOff",
                "ObjectivesShiftUp","ObjectivesShiftDown","ObjectivesReset"})
            if(!scene.animations.at(name).frames)throw std::runtime_error("Invalid ObjectiveList clip");
        const auto* dialog=scene.find("ExplanationGroup");
        if(!dialog || !scene.find("ExplanationLabel") ||
            !scene.animations.at("ShowExplanation").frames || !scene.animations.at("HideExplanation").frames)
            throw std::runtime_error("Missing ObjectiveList dialog");
        hud->language=active_language;
        hud->strike=*scene.find("strike");
        // training_strike01 has no individual DDS in the installed UI archive.
        scene.nodes.erase(std::remove_if(scene.nodes.begin(),scene.nodes.end(),
            [](const auto& n){return n.name=="StrikeOutGroup";}),scene.nodes.end());
        load_authored_ui_assets(scene,win,hud->textures,hud->fonts);
        lesson_hud=std::move(hud);
    } catch(const std::exception&) {
        // Keep objectives readable if an optional presentation asset is absent.
    }
}
static std::size_t lesson_visible_rows(const skullgirls::LessonProgress& status) {
    return std::min<std::size_t>(std::clamp(status.max_rows,1u,10u),status.rows.size());
}
void set_lesson_explanation(LessonHud& hud,const std::string& key) {
    auto& h=hud.state;
    h.explanation_key=key;
    // These two script keys differ from their localization entries only by case.
    const auto& catalog=ui_localization;
    h.explanation_text=catalog.text(key,key);
    if(h.explanation_text==key) {
        if(key=="BDahliaTut_ReloadDemo2Exp01_Updated")h.explanation_text=catalog.text("BDahliaTut_ReloadDemo2Exp01_UPDATED",key);
        if(key=="Beo_SnapOutExp01")h.explanation_text=catalog.text("Beo_SnapoutExp01",key);
    }
    h.explanation_scale=lesson_label_scale(hud,"ExplanationLabel","ShowExplanation",h.explanation_text);
}
// Both instruction panels wrap to a fixed height. Fit only when the text
// changes so the original glyphs, spacing and animations stay intact.
float lesson_label_scale(const LessonHud& hud,const char* name,const char* animation,const std::string& text) const {
    const auto& scene=hud.layout.scene;
    const auto& label=*scene.find(name);
    const auto t=scene.animations.at(animation).sample(label,0);
    const auto& font=scene.fonts.at(active_language=="jp"?38u:label.font);
    const auto tokens=skullgirls::original_credits_tokens(font,skullgirls::original_credits_text(text));
    for(int percent=100;percent>65;--percent) {
        const float scale=percent*.01f;
        const float width=t.width/(label.text_scale_x*scale);
        const float height=t.height/(label.text_scale_y*scale);
        const auto full=skullgirls::original_text_layout(font,tokens,width,100000.f,
            label.text_leading,label.text_tracking,label.text_fit,active_language=="jp");
        if(full.lines.empty() || (full.lines.back().baseline+font.line_height<height && full.extent<=width))return scale;
    }
    return .65f;
}
void paint_lesson_explanation(Gdiplus::Graphics& dc) const {
    const auto& hud=*lesson_hud;
    const auto& h=hud.state;
    const auto& scene=hud.layout.scene;
    auto group=*scene.find("ExplanationGroup");
    hud.layout.animate(group,h.explaining?"ShowExplanation":"HideExplanation",float(h.explanation_tick));
    auto& label=*skullgirls::OriginalCreditsScene::find(group,"ExplanationLabel");
    label.text=h.explanation_text;
    label.text_scale_x*=h.explanation_scale;label.text_scale_y*=h.explanation_scale;
    paint_authored_controls_node(dc,std::move(group),scene,hud.textures,hud.fonts);
}
void update_lesson_hud(const skullgirls::LessonProgress& status) {
    if(!lesson_hud)return;
    auto& h=lesson_hud->state;
    const auto frames=[&](const char* clip){return lesson_hud->layout.scene.animations.at(clip).frames;};
    if(h.intro<frames("Intro"))++h.intro;
    // 0063B820 switches these clips only on visibility changes. Consecutive
    // pages can hide and show within the same Lua resume.
    if(status.explaining!=h.explaining || (status.explaining&&status.explanation!=h.explanation_key)) {
        h.explaining=status.explaining;h.explanation_tick=0;
        if(h.explaining)set_lesson_explanation(*lesson_hud,status.explanation);
        else h.details_tick=0;
    } else if(h.explanation_tick<frames(h.explaining?"ShowExplanation":"HideExplanation"))++h.explanation_tick;
    const bool show=!h.explaining && !status.details.empty();
    if(h.details_visible!=show){h.details_visible=show;h.details_tick=0;}
    else if(h.details_tick<frames(show?"ShowDetails":"HideDetails"))++h.details_tick;
    if(show&&h.details!=status.details) {
        h.details=status.details;
        h.details_text=ui_localization.text(h.details,h.details);
        h.details_scale=lesson_label_scale(*lesson_hud,"DetailsLabel","ShowDetails",h.details_text);
    }
    const auto limit=status.rows.size()-lesson_visible_rows(status);
    const auto target=std::min<std::size_t>(status.first,limit);
    // clearall replaces every row, even when the next section has
    // exactly the same labels and length as the previous one.
    if(h.list_generation!=status.list_generation || h.done.size()!=status.rows.size()) {
        h.list_generation=status.list_generation;
        h.first=0;h.direction=0;h.striking=false;
        h.done.assign(status.rows.size(),false);
    }
    h.first=std::min(h.first,limit);
    // 0063B0F0 and 0062D7D0 queue one row at a time. Each shift completes
    // before the one-frame reset, even if a dropped combo changes the target.
    if(h.direction) {
        const auto duration=frames(h.direction>0?"ObjectivesShiftUp":"ObjectivesShiftDown");
        if(++h.shift_tick==duration) {
            if(h.direction>0 && h.first<limit)++h.first;
            if(h.direction<0 && h.first)--h.first;
        }
        if(h.shift_tick>=duration+frames("ObjectivesReset"))h.direction=0;
    }
    if(!h.direction && h.first!=target){h.direction=target>h.first?1:-1;h.shift_tick=0;}
    if(h.striking && ++h.strike_tick>=frames(h.done[h.strike_row]?"StrikeOn":"StrikeOff"))h.striking=false;
    for(std::size_t i=0;i<status.rows.size();++i)if(h.done[i]!=status.rows[i].done){
        h.done[i]=status.rows[i].done;
        if(i>=h.first && i<h.first+lesson_visible_rows(status)){
            h.striking=true;h.strike_row=i;h.strike_tick=0;
        }
    }
}
static skullgirls::CombatScene::Node lesson_details_group(const LessonHud& hud) {
    const auto& h=hud.state;
    auto group=*hud.layout.scene.find("DetailsGroup");
    hud.layout.animate(group,"ShowDetails",float(h.details_tick));
    if(!h.details_visible)hud.layout.animate(group,"HideDetails",float(h.details_tick));
    auto& label=*skullgirls::OriginalCreditsScene::find(group,"DetailsLabel");
    label.text=h.details_text;
    label.text_scale_x*=h.details_scale;label.text_scale_y*=h.details_scale;
    return group;
}
void paint_lesson_hud(Gdiplus::Graphics& dc,const skullgirls::LessonProgress& status) const {
    const auto& hud=*lesson_hud;
    const auto& h=hud.state;
    const auto& scene=hud.layout.scene;
    const auto paint=[&](const auto& node,float opacity=1.f){
        paint_authored_controls_node(dc,node,scene,hud.textures,hud.fonts,opacity);
    };
    const auto& hide=scene.animations.at("HideDetails");
    if(!h.details.empty() && (h.details_visible || h.details_tick<hide.frames)) {
        paint(lesson_details_group(hud));
    }
    const auto origin=scene.animations.at("Intro").sample(*scene.find("ListHolder"),float(h.intro?h.intro-1:0));
    auto label=*scene.find("PlacingHelperTop");
    const auto top=label.transform;
    const auto bottom=scene.find("PlacingHelperBottom")->transform;
    // 00639060 clones the top label at 90% scale with horizontal shrink-to-fit.
    label.text_scale_x=label.text_scale_y=.9f;label.text_fit=3;
    const auto visible=lesson_visible_rows(status);
    const auto first=std::min(h.first,status.rows.size()-visible);
    // FUN_006398F0 keeps the completed mark separate from label opacity.
    // The extra label starts one row beyond the list and fades in while
    // the opposite end fades out. The five-tick shift has no position keys.
    const auto row_at=[&](std::size_t i,int slot,float opacity,bool incoming=false) {
        const auto& row=status.rows[i];
        auto& t=label.transform;
        t.x=origin.x+top.x+float(slot)*(bottom.x-top.x);
        t.y=origin.y+top.y+float(slot)*(bottom.y-top.y);
        label.text=lesson_row_label(row);
        auto shadow=label;
        shadow.text_color=0xff000000u;
        shadow.transform.x+=1.5f;shadow.transform.y+=1.5f;
        paint(shadow,.9f*opacity);
        paint(label,opacity);
        const bool changing=!incoming && h.striking && i==h.strike_row;
        if(row.done||changing) {
            const auto& clip=scene.animations.at(row.done?"StrikeOn":"StrikeOff");
            const auto strike=clip.sample(hud.strike,float(changing?h.strike_tick:clip.frames-1));
            draw_combat_tile(dc,hud.strike.texture,{t.x+strike.x,t.y+(incoming?0.f:strike.y),strike.width,strike.height},
                strike.opacity,strike.color);
        }
    };
    float progress=0;
    if(h.direction) {
        const auto frames=scene.animations.at(h.direction>0?"ObjectivesShiftUp":"ObjectivesShiftDown").frames;
        if(h.shift_tick<frames) {
            progress=float(h.shift_tick)/frames;
            if(h.direction>0 && first+visible<status.rows.size())
                row_at(first+visible,int(visible),progress,true);
            if(h.direction<0 && first>0)
                row_at(first-1,-1,progress,true);
        }
    }
    for(std::size_t j=0;j<visible;++j) {
        const bool outgoing=h.direction>0?j==0:j+1==visible;
        row_at(first+j,int(j),outgoing?1-progress:1);
    }
    if(!h.explaining && !h.explanation_text.empty() && h.explanation_tick<scene.animations.at("HideExplanation").frames)
        paint_lesson_explanation(dc);
}
