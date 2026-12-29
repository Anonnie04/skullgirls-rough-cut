#include "story_scene.hpp"
#include "original_gallery.hpp"
#include <iostream>
#include <set>

int main(int argc,char** argv) try {
    using namespace skullgirls;
    if(argc<2)return 2;
    const auto whitespace=read_story_commands("\fText: ending\v\r\n\vHeader: Right Samson\f");
    if(whitespace.size()!=2||whitespace[0].type!="Text"||whitespace[0].value!="ending"||whitespace[1].type!="Header")
        throw std::runtime_error("Native ASCII control whitespace lost a command");
    const std::filesystem::path data=argv[1];
    SpriteArchive core(data/"core.gfs"),ui(data/"ui.gfs"),win(data/"ui-win.gfs"),art(data/"story_art.gfs"),gallery(data/"ui-artgallery.gfs");
    const auto tags=read_original_gallery_tags(story_text(gallery.read("ui_artgallery/tags.ini")));
    const auto catalog=read_original_gallery(story_text(gallery.read("ui_artgallery/gallery.ini")),tags,{},0,0,true);
    StoryPlayback story;const auto first=std::find_if(catalog.begin(),catalog.end(),[](const auto& entry){return entry.type==2;});
    if(first==catalog.end())throw std::runtime_error("Missing installed cutscenes");
    story.load([&](const auto& p){return core.read(p);},[&](const auto& p){return ui.read(p);},
        win.read("ui/Win/CutsceneCommon.gbs"),"filia","en",StoryPlayback::Source::gallery,first->path);
    unsigned scenes=0,lines=0,total_ticks=0,failures=0,patches=0;std::set<std::string> assets;
    for(const auto& entry:catalog)if(entry.type==2)try {
        story.select_gallery_cutscene(entry.path);
        const bool patched=entry.path=="arcade/story/hatworks.ini";
        if(story.local_script_patches!=unsigned(patched))throw std::runtime_error("Unexpected local script patch scope");
        patches+=story.local_script_patches;
        if(story.route.size()!=1||!story.route_name.empty()||!story.route[0].progression_unlock.empty())
            throw std::runtime_error("Gallery movie retained a character route or completion award");
        std::set<std::string> expected,seen;
        for(const auto& c:read_story_commands(story_text(core.read("core/"+entry.path))))if(c.type=="Text")expected.insert(c.value);
        unsigned ticks=0;
        while(story.phase!=StoryPlayback::Phase::complete&&++ticks<1000000) {
            if(story.phase!=StoryPlayback::Phase::scene)throw std::runtime_error("Gallery movie entered a fight or credits: "+entry.path);
            for(const auto& [slot,path]:story.shots)if(!path.empty())assets.insert(path);
            for(const auto& path:story.portraits)if(!path.empty())assets.insert(path);
            if(!story.text.empty()){seen.insert(story.text_key);++lines;story.advance();}else story.tick();
        }
        if(ticks>=1000000||seen!=expected)throw std::runtime_error("Gallery movie stalled or lost dialogue: "+entry.path);
        if(entry.path=="arcade/story/SquiglyTrollOutro.ini"&&!seen.count("Squigly Troll Ending 1500"))
            throw std::runtime_error("Original form-feed-prefixed Samson line was dropped");
        ++scenes;total_ticks+=ticks;
    }catch(const std::exception& e){++failures;std::cerr<<entry.path<<": "<<e.what()<<'\n';}
    if(failures)throw std::runtime_error(std::to_string(failures)+" Gallery movies failed");
    if(scenes!=181)throw std::runtime_error("Expected 181 installed Gallery movies");
    for(const auto& path:assets)read_story_art(art,path);
    std::cout<<scenes<<" isolated Gallery movies, "<<lines<<" dialogue lines, "<<assets.size()<<" art references, "<<total_ticks<<" ticks, "<<patches<<" separately counted local script patch passed\n";
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
