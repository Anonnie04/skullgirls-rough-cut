#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>

namespace {
void check(bool value,const char* message) { if(!value)throw std::runtime_error(message); }
using Stage=skullgirls::CombatPresentation::MatchStart::Stage;
void sampler() {
    using Animation=skullgirls::CombatScene::Animation;
    // Reference outputs from x86 FUN_006b7820, with its CRT pow call using
    // the same double-in/float-out contract as FUN_006af560.
    struct Reference { float t; int mode,strength; float expected; };
    for(const auto& value:std::array<Reference,7>{{
        {.333f,0,0,.3330000043f},{.333f,1,3,.2918350995f},
        {.333f,2,3,.3646384478f},{.333f,3,3,.3171474040f},
        {.666f,3,3,.6817857027f},{.125f,1,100,.000030517578125f},
        {.8f,2,100,.9996799827f}}})
        check(std::abs(Animation::ease(value.t,value.mode,value.strength)-value.expected)<0.00000012f,"Match native power easing branches");
    skullgirls::CombatScene::Node node;node.id=1;
    Animation animation;animation.native_timing=true;
    skullgirls::CombatScene::Transform a,b;b.x=100;b.pivot_x=60;
    animation.tracks[1]={{0,a},{3,b}};
    const auto sample=animation.sample(node,1);
    check(std::abs(sample.x-33.3f)<0.00001f && std::abs(sample.pivot_x-19.98f)<0.00001f,
        "Native thousandth quantization also applies to animated pivots");
}
void assets(Menu& menu) {
    skullgirls::SpriteArchive ui(menu.game_data/"ui-win.gfs");
    menu.load_match_start_art(ui);
    const std::array<unsigned,4> lengths{130,85,89,89};
    for(unsigned i=0;i<lengths.size();++i) {
        const auto& scene=menu.match_start_scenes[i];
        check(scene.animations.at("Intro Animation").frames==lengths[i],"Original intro timeline lengths");
        check(scene.animations.at("OnActivate").frames==1,"Original activation state");
        const auto* fade=scene.find("First Fade up");
        check(fade && fade->transform.opacity==0,"Activation hides the full-screen editor sprite");
    }
    const auto& show=menu.match_start_scenes[2];
    const auto* shiny=show.find("Shiny");
    check(shiny && shiny->transform.opacity==0,"Activation hides controls omitted from later tracks");
    const auto* anim=show.find("Anim 01");
    const auto& timeline=show.animations.at("Intro Animation");
    check(anim && timeline.sample(*anim,23).opacity==0 && timeline.sample(*anim,24).opacity==1 &&
        timeline.sample(*anim,27).opacity==0,"Authored flipbook frames enter and leave on their original keys");
    for(unsigned round=1;round<=7;++round)
        check(menu.match_start_textures.count(0xf0010034u+round)==1,"All seven original round-number textures");
    const auto& result=menu.match_start_scenes[4];
    check(result.animations.at("Fight Win Animation").frames==208&&result.animations.at("Fight Win Animation Perfect").frames==208,"Original normal/perfect result timeline lengths");
    check(result.find("Posthud_Header")&&result.texture_names.count("Textures/Posthud/posthud_pefect_large01.png"),"Native result header and Perfect replacement texture");
    auto truncated=ui.read("ui/Win/PrePostHud.gbs");truncated.resize(truncated.size()/2);
    bool rejected=false;
    try { skullgirls::read_combat_scene(truncated,"Action Animation"); }
    catch(const std::runtime_error&) { rejected=true; }
    check(rejected,"Reject truncated match-start records");
}
void lifecycle(Menu& menu) {
    menu.load_movement_frames();
    menu.fighters[0]=menu.fighters[1]={9}; // Filia, loaded by load_movement_frames.
    menu.locked_colors[0]=menu.locked_colors[1]={0};
    menu.practice_width=1700;menu.practice_height=900;menu.practice_floor=145;menu.practice_starts={700,1000};
    menu.reset_practice();menu.start_practice_intro();
    auto& graphic=menu.combat_presentation.match_start;
    check(graphic.stage==Stage::intro && graphic.frame==0,"Character entrances start the match graphics");
    menu.practice_tick();
    const auto clock=graphic.frame;
    menu.practice_paused=true;menu.practice_tick();menu.practice_paused=false;
    check(graphic.frame==clock,"Pause freezes the overlay clock");
    menu.save_or_restore_practice(false);menu.practice_tick();menu.save_or_restore_practice(true);
    check(graphic.frame==clock && graphic.stage==Stage::intro,"Training restore rewinds the graphics with the entrance");
    menu.practice_attack_edges[0]=1;menu.practice_tick();
    check(menu.practice_presentation.phase==Menu::PracticePresentation::Phase::none &&
        graphic.stage==Stage::showtime && graphic.frame==0,"Skipping entrances replaces the previous overlay with Showtime");
    for(unsigned i=0;i<89;++i)menu.advance_match_graphics();
    check(!graphic.visible(),"Completion removes the overlay");
    menu.local_versus=true;menu.versus_match.wins={1,0};
    menu.start_match_graphics(true);
    check(graphic.stage==Stage::round_intro && graphic.round==2,"Later solo rounds select Take and the correct number");
    menu.announce_practice_start();check(graphic.stage==Stage::action,"Later solo rounds select Action");
    menu.fighters[1].push_back(9);menu.start_match_graphics(true);
    check(graphic.stage==Stage::intro,"Team matches use the match-intro pair");
    menu.reset_practice();check(!graphic.visible(),"Reset clears the previous match graphics");
    menu.fighters[0]=menu.fighters[1]={9};menu.reset_practice();
    menu.hud_stats[1].life=0;
    check(menu.begin_practice_knockout()&&menu.practice_presentation.perfect,"An undamaged winning team selects Perfect");
    menu.hud_stats[0].life--;
    menu.practice_presentation={};
    check(menu.begin_practice_knockout()&&!menu.practice_presentation.perfect,"Any damage to the winner selects the ordinary result");
    menu.practice_presentation.phase=Menu::PracticePresentation::Phase::results;
    menu.practice_presentation.tick=35;menu.save_or_restore_practice(false);
    menu.practice_presentation.tick=100;menu.save_or_restore_practice(true);
    check(menu.practice_presentation.tick==35&&!menu.practice_presentation.perfect,"Result timeline and Perfect selection restore with the fight snapshot");
}
#ifdef _WIN32
void preview(Menu& menu,const std::filesystem::path& output) {
    std::filesystem::create_directories(output);
    CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
    const std::array<Stage,4> stages{Stage::intro,Stage::round_intro,Stage::showtime,Stage::action};
    const std::array<const wchar_t*,4> names{L"ladies-gentlemen",L"take",L"showtime",L"action"};
    for(unsigned i=0;i<stages.size();++i)for(unsigned frame:{0u,8u,24u,45u,70u,88u}) {
        auto& graphic=menu.combat_presentation.match_start;graphic={stages[i],frame,3};
        Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);
        { Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color(255,45,60,75));menu.paint_match_start(dc); }
        check(image.Save((output/(std::wstring(names[i])+L"-"+std::to_wstring(frame)+L".png")).c_str(),&png)==Gdiplus::Ok,"Render match-start preview");
        if(frame==45) {
            unsigned changed=0;
            for(int y=0;y<720;y+=8)for(int x=0;x<1280;x+=8) {
                Gdiplus::Color pixel;image.GetPixel(x,y,&pixel);
                changed+=pixel.GetR()!=45 || pixel.GetG()!=60 || pixel.GetB()!=75;
            }
            check(changed>100,"Match-start renderer draws the original graphics");
        }
    }
    for(bool perfect:{false,true})for(unsigned frame:{0u,24u,60u,120u,207u,208u}) {
        menu.practice_presentation.perfect=perfect;menu.practice_presentation.tick=frame;
        Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);
        {Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color(255,45,60,75));
            check(menu.paint_match_result(dc)==(frame<208),"Native result overlay completes after 208 ticks");}
        check(image.Save((output/((perfect?std::wstring(L"perfect-"):std::wstring(L"thats-a-wrap-"))+std::to_wstring(frame)+L".png")).c_str(),&png)==Gdiplus::Ok,"Render native result preview");
    }
}
#endif
}
int main(int argc,char** argv) {
    Gdiplus::GdiplusStartupInput startup;ULONG_PTR graphics=0;Gdiplus::GdiplusStartup(&graphics,&startup,nullptr);int result=0;
    try {
        check(argc>=2,"Pass game data directory");auto storage=std::make_unique<Menu>();auto& menu=*storage;menu.game_data=argv[1];
        sampler();assets(menu);lifecycle(menu);
#ifdef _WIN32
        if(argc>2)preview(menu,argv[2]);
#endif
        std::cout<<"Native match-start assets, timelines, solo rounds, skips, pause and save/restore passed\n";
    }catch(const std::exception& error){std::cerr<<error.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(graphics);return result;
}
