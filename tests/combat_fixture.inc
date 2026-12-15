int character(std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());}
// Simulation-only traces need sprite metadata (including all boxes), the
// move tables and every child. The regular movement and rendering tests
// still exercise the full pixel loader.
void load_combat_data(Menu& m,const std::string& name) {
    if(name=="filia") {
        auto data=skullgirls::CharacterAssets(m.game_data,name).read_animations(true);
        m.combat_metadata=std::move(data.sprites);
        m.filia_move_table=std::move(data);
        return;
    }
    using Asset=skullgirls::FoitAnimationAsset Menu::*;
    static constexpr std::pair<std::string_view,Asset> tables[]={
        {"cerebella",&Menu::cerebella_assets}, {"peacock",&Menu::peacock_assets},
        {"parasoul",&Menu::parasoul_assets}, {"msfortune",&Menu::msfortune_assets},
        {"painwheel",&Menu::painwheel_assets}, {"valentine",&Menu::valentine_assets},
        {"squigly",&Menu::squigly_assets}, {"fukua",&Menu::fukua_assets},
        {"double",&Menu::double_assets}, {"bigband",&Menu::bigband_assets},
        {"eliza",&Menu::eliza_assets}, {"beowulf",&Menu::beowulf_assets},
        {"annie",&Menu::annie_assets}, {"umbrella",&Menu::umbrella_assets},
        {"marie",&Menu::marie_assets}, {"blackdahlia",&Menu::blackdahlia_assets},
        {"robofortune",&Menu::robofortune_assets},
    };
    for(const auto& [key,member]:tables)if(key==name) {
        auto& data=m.*member;
        if(data.animations.empty())data=skullgirls::CharacterAssets(m.game_data,name).read_animations(true);
        return;
    }
    throw std::runtime_error("Missing combat table for "+name);
}
