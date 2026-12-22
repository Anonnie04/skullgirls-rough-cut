#pragma once
#include <algorithm>
#include <sstream>
#include <map>
#include <string>
#include <vector>
#include <array>
#include <deque>
#include <cstdlib>
#include "stage_select.hpp"
namespace skullgirls {
struct OriginalSetting {
    std::string text, keyword, type;
    bool restart=false;
    std::vector<std::string> choices;
    std::size_t default_choice=0;
};
// Adapted from FUN_00678fd0: choices retain file order, including defaults.
inline std::vector<OriginalSetting> read_original_settings(const std::string& config,bool japanese=true) {
    std::vector<OriginalSetting> rows;
    std::istringstream input(config);
    for(std::string line;std::getline(input,line);) {
        const auto first=line.find_first_not_of(" \t\r");
        if(first==line.npos||line[first]=='#')continue;
        line=line.substr(first,line.find_last_not_of(" \t\r")-first+1);
        if(line=="Option:"){rows.emplace_back();continue;}
        if(rows.empty())continue;
        const auto colon=line.find(':');if(colon==line.npos)continue;
        const auto key=line.substr(0,colon);auto value=line.substr(colon+1);
        const auto start=value.find_first_not_of(" \t");value=start==value.npos?"":value.substr(start);
        auto& row=rows.back();
        if(key=="Restart")row.restart=value=="Yes";
        else if(key=="Text")row.text=value;
        else if(key=="Keyword")row.keyword=value;
        else if(key=="Type")row.type=value;
        else if(key=="Choice"||key=="DefaultChoice"||
                (japanese&&(key=="Choice_JPVoice"||key=="DefaultChoice_JPVoice"))||
                (!japanese&&key=="DefaultChoice_ENVoice")) {
            if(key.rfind("DefaultChoice",0)==0)row.default_choice=row.choices.size();
            row.choices.push_back(value);
        }
    }
    rows.erase(std::remove_if(rows.begin(),rows.end(),[](const auto& row){return row.keyword.empty();}),rows.end());
    return rows;
}
struct OriginalVideoSettings {
    unsigned fullscreen_width=1280,fullscreen_height=720,window_width=1280,window_height=720;
    unsigned mode=0;bool flat_backgrounds=false;
};
inline std::string video_resolution(unsigned width,unsigned height){return std::to_string(width)+"x"+std::to_string(height);}
inline std::array<unsigned,2> read_video_resolution(const std::string& text) {
    const auto split=text.find('x');if(split==text.npos)throw std::invalid_argument("Invalid video resolution");
    std::size_t a=0,b=0;const auto width=std::stoul(text.substr(0,split),&a),height=std::stoul(text.substr(split+1),&b);
    if(a!=split||b!=text.size()-split-1||width<320||height<180||width>16384||height>16384)throw std::invalid_argument("Invalid video dimensions");
    return {unsigned(width),unsigned(height)};
}
struct SettingsViewport {float x,y,width,height;};
// FUN_005b4c70 (output/SkullGirls.cpp): retain the original aspect branches
// and operation order; fitting first changes rounding at odd resolutions.
inline SettingsViewport settings_viewport(float width,float height,float percent) {
    const float requested=percent/100.f;
    float scale=.7f;
    if (.7f<=requested) {
        scale=1.f;
        if (requested<=1.f) scale=requested;
    }
    constexpr float aspect=1.7777778f;
    float w,h;
    if (aspect<width/height) {
        h=scale*height;
        w=h*aspect;
    } else if (width/height<aspect) {
        w=scale*width;
        h=w/aspect;
    } else {
        w=scale*width;
        h=scale*height;
    }
    return {(width-w)*.5f,(height-h)*.5f,w,h};
}
inline std::string settings_language_code(const std::string& language,std::string system="en") {
    static const std::map<std::string,std::string> codes{{"English","en"},{"Japanese","jp"},{"Spanish","es"},{"German","de"},{"French","fr"},{"Italian","it"},{"Portuguese","pt"}};
    const auto found=codes.find(language);if(found!=codes.end())return found->second;
    if(system.size()>2)system.resize(2);if(system=="ja")system="jp";
    for(const auto& [name,code]:codes)if(system==code)return code;
    return "en";
}
// Raw input history is outside rollback; GGPO receives the already delayed local sample.
template<class Input> struct SettingsInputDelay {
    std::deque<Input> history;
    unsigned frames=0;
    void reset(){history.clear();}
    Input sample(Input input,unsigned delay) {
        delay=std::min(delay,10u);
        if(frames!=delay){reset();frames=delay;}
        history.push_back(std::move(input));
        if(history.size()<=frames)return {};
        auto result=std::move(history.front());history.pop_front();return result;
    }
};
inline unsigned settings_offline_delay(unsigned offline,bool online,unsigned ggpo) {
    return online?(offline>ggpo?offline-ggpo:0):offline;
}
struct SettingsLocalization {
    std::string code="en",json;
    std::map<std::string,std::string> by_key;
    std::map<std::string,std::string> by_english;
    void load(const std::string& selected,const std::string& english) {
        json=selected;by_key.clear();by_english.clear();
        const auto read=[](const std::string& json){
            std::map<std::string,std::string> values;std::istringstream input(json);
            for(std::string line;std::getline(input,line);){
                const auto begin=line.find('"');if(begin==line.npos)continue;
                const auto end=line.find('"',begin+1);if(end==line.npos)continue;
                const auto key=line.substr(begin+1,end-begin-1);
                if(auto value=stage_localized_name(line,key))values.emplace(key,*value);
            }
            return values;
        };
        by_key=read(selected);
        for(const auto& [key,en]:read(english))if(!en.empty()){
            const auto value=by_key.find(key);if(value!=by_key.end())by_english.emplace(en,value->second);
        }
    }
    std::string text(const std::string& key,const std::string& fallback) const {
        const auto value=by_key.find(key);return value==by_key.end()?fallback:value->second;
    }
};
inline std::wstring original_setting_label(const std::string& key) {
    static const std::map<std::string,std::wstring> labels{
        {"GameOptions",L"GAME SETTINGS"},{"voiceSettings",L"VOICE SETTINGS"},
        {"MasterVolume",L"Master Volume"},{"MuteWhenNotFocused",L"Mute When Unfocused"},
        {"MusicVolume",L"Music Volume"},{"VoiceVolume",L"Voice Volume"},{"EffectsVolume",L"Effects Volume"},
        {"FullscreenResolution",L"Fullscreen Resolution"},{"WindowedResolution",L"Windowed Resolution"},{"ScreenMode",L"Screen Mode"},{"StageBackgrounds",L"Stage Backgrounds"},{"ApplySettings",L"Apply Settings"},{"BorderlessFullScreen",L"Borderless Fullscreen"},{"FullScreen",L"Fullscreen"},{"VoiceSettings",L"Voice Settings"},{"ScreenSizePct",L"Screen Size"},{"TourneyHUD",L"Tournament HUD"},
        {"NumRounds",L"Rounds (Solo)"},{"NumRoundsTeams",L"Rounds (Teams)"},
        {"TimeLimit",L"Time Limit (Solo)"},{"TimeLimitTeams",L"Time Limit (Teams)"},
        {"GGPOdelay",L"GGPO Delay"},{"OfflineFrameDelay",L"Offline Frame Delay"},
        {"RestoreDefaults",L"Restore Defaults"},{"UseOpponentVOSetting",L"Opponent Voice Settings"},
        {"StoryAuto",L"Story Autoplay"},{"StoryLanguage",L"Story Voice Language"},
        {"AnnouncerVoice",L"Announcer"},{"BigBand",L"Big Band"},{"MsFortune",L"Ms. Fortune"},{"RoboFortune",L"Robo-Fortune"},
        {"AnnouncerMale",L"Male (English)"},{"AnnouncerFemale",L"Female (English)"},
        {"AnnouncerDazed",L"Dazed (English)"},{"AnnouncerSoviet",L"Soviet"},
        {"AnnouncerMaleJP",L"Male (Japanese)"},{"AnnouncerFemaleJP",L"Female (Japanese)"},{"AnnouncerDazedJP",L"Dazed (Japanese)"}};
    const auto found=labels.find(key);return found==labels.end()?std::wstring(key.begin(),key.end()):found->second;
}
}
