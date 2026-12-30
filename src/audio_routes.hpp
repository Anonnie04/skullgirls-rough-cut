#pragma once
#include "audio_data.hpp"
#include "sprite_asset.hpp"
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <fstream>
#include <cctype>
#include <cmath>
#include <memory>
#include <sstream>
namespace skullgirls {
inline unsigned sound_hash(const std::string& name){unsigned h=5381;for(unsigned char c:name)h=h*33u^unsigned(std::toupper(c));return h;}
struct AudioPreferences {
    float effects=.8f,music=.65f,voices=.85f;
    std::map<std::string,std::string> original_settings;
    bool story_japanese=false;
    unsigned announcer=0;
    std::map<std::string,bool> character_japanese;
    std::map<std::string,unsigned> character_alternate;
    // Fallback only. A saved Controls profile supplies the actual bindings.
    bool preview_controls = false;
};
inline float audio_master_gain(const AudioPreferences& p) {
    const auto saved=p.original_settings.find("OPT_INT_MASTER_VOL");if(saved==p.original_settings.end())return 1;
    try{std::size_t end=0;const auto n=std::stof(saved->second,&end);if(end==saved->second.size()&&std::isfinite(n))return std::clamp(n/100,0.f,1.f);}catch(const std::exception&){}
    return 1;
}
inline bool audio_focus_muted(const AudioPreferences& p,bool focused) {
    const auto setting=p.original_settings.find("OPT_STR_FOCUS_MUTE");
    return !focused&&setting!=p.original_settings.end()&&setting->second=="Yes";
}
inline bool use_opponent_voices(const AudioPreferences& p,unsigned side,unsigned opponent) {
    const auto setting=p.original_settings.find("OPT_STR_ONLINE_OPPONENT_VOICE_CHOICE");
    return side==opponent&&(setting==p.original_settings.end()||setting->second=="Yes");
}
struct AudioBankRoute {std::string path;bool japanese=false;};
inline std::unique_ptr<SpriteArchive> open_optional_audio_archive(const std::filesystem::path& path) {
    std::error_code error;
    if (!std::filesystem::is_regular_file(path, error)) return {};
    try {
        return std::make_unique<SpriteArchive>(path);
    } catch (const std::exception& e) {
        std::fprintf(stderr, "Cannot load %s: %s\n", path.filename().string().c_str(), e.what());
        return {};
    }
}
inline AudioBankRoute announcer_route(unsigned index) {
    // FUN_005ba490 maps Male/Dazed/Female/Soviet to shared banks 0/1/2/3.
    constexpr unsigned alternate[]={0,2,1,3,0,1,2};index=std::min(index,6u);
    const auto n=alternate[index];return {"characters/hitspark"+(n?"_alt"+std::to_string(n):"")+(index>=4?".snd-wav_jpvoice":".snd-wav"),index>=4};
}
// Only dialogue keys with possible recordings produce archive paths. Raw text and punctuation-only
// lines have no lookup.
inline std::string story_voice_path(std::string key,bool japanese) {
    if(key.empty()||key[0]=='{'||key.rfind("_RAW_",0)==0||key.find_first_not_of(".?! \t")==key.npos)return {};
    key.erase(std::remove_if(key.begin(),key.end(),[](unsigned char c){return std::isspace(c)!=0;}),key.end());
    return "story_vo/lang_"+std::string(japanese?"jp/":"en/")+key+(japanese?"_JP.wav":"_EN.wav");
}
inline std::pair<std::string,std::string> story_music_track(const std::string& cue) {
    // Original FUN_006182a0's cue table (intro first, loop second).
    static const std::map<std::string,std::pair<std::string,std::string>> tracks{
        // UICreditsHandler2013 activation (FUN_0060a860) supplies its own pair.
        {"MUSIC_CREDITS",{"skull_end_InJustAMomentsTime","sg_s3_extracredit"}},
        {"MUSIC_CAT",{"sg_cat","blankmusic"}},{"MUSIC_CAT2",{"sg_cat2","blankmusic"}},
        {"MUSIC_F",{"sg_f1_intro","sg_f1_loop"}},{"MUSIC_K",{"sg_k1_intro","sg_k1_loop"}},
        {"MUSIC_O",{"blankmusic","sg_o1_loop"}},{"MUSIC_Q",{"sg_q5_intro","sg_q5_loop"}},
        {"MUSIC_R",{"sg_r2_intro","sg_r2_loop"}},{"MUSIC_S",{"blankmusic","sg_s3_extracredit"}},
        {"MUSIC_U",{"sg_u2_intro","sg_u2_loop"}},{"MUSIC_W",{"sg_w4_intro","sg_w4_loop"}},
        {"MUSIC_Y",{"sg_y1_intro","sg_y1_loop"}},{"MUSIC_NEWS",{"sg_news_intro","sg_news_loop"}},
        {"MUSIC_02",{"blankmusic","sg02_dnb_loop"}},{"MUSIC_03",{"sg03_dnb_loop","sg03_dnb_loop"}},
        {"MUSIC_06",{"sg06_dnb_loop","sg06_dnb_loop"}},{"MUSIC_21",{"sg21_intro","sg21_loop"}},
        {"MUSIC_24",{"sg24_intro","sg24_loop"}},{"MUSIC_31",{"sg31_intro","sg31_loop"}},
        {"MUSIC_BOSS",{"skull_boss_1","skull_boss_2"}},{"MUSIC_BLOODBATH",{"sg_bloody_intro","sg_bloody_loop"}},
        {"MUSIC_ANNIE",{"sg_annie_1","sg_annie_2"}},{"MUSIC_ARRHYTHMIA_NO_INTRO",{"skull_boss_2","skull_boss_2"}},
        {"MUSIC_ATTRACT_INTRO_ONLY",{"sg_attract_c_introonly_intro","sg_attract_c_introonly_loop"}},
    };
    const auto found=tracks.find(cue);if(found==tracks.end())return {};return found->second;
}
inline AudioPreferences read_audio_preferences(const std::filesystem::path& file,bool* load_failed=nullptr) {
    if(load_failed)*load_failed=false;
    AudioPreferences p;
    bool layout_declared = false, effects_saved = false, music_saved = false, voices_saved = false;
    std::ifstream in(file);
    if(!in) {
        std::error_code error;
        if(load_failed)*load_failed=std::filesystem::exists(file,error)||bool(error);
        return p;
    }
    for (std::string line; std::getline(in, line);) {
        std::istringstream row(line);
        std::string key, value;
        if (!(row >> key >> value)) continue;
        try {
            std::size_t end = 0;
            if (key == "controls_layout") {
                layout_declared = true;
                p.preview_controls = value == "preview";
            } else if(key.rfind("setting.",0)==0) {
                p.original_settings[key.substr(8)]=value;
            } else if (key == "effects" || key == "music" || key == "voices") {
                const auto n = std::stof(value, &end);
                if (end == value.size() && std::isfinite(n)) {
                    auto& gain = key == "effects" ? p.effects : key == "music" ? p.music : p.voices;
                    gain = std::clamp(n, 0.f, 1.f);
                    if (key == "effects") effects_saved = true;
                    else if (key == "music") music_saved = true;
                    else voices_saved = true;
                }
            } else if (key == "story_japanese" && (value == "0" || value == "1")) {
                p.story_japanese = value == "1";
            } else if (key.size() > 10 && key.rfind("character.", 0) == 0 && (value == "0" || value == "1")) {
                p.character_japanese[key.substr(10)] = value == "1";
            } else if (key == "announcer" || (key.size() > 10 && key.rfind("alternate.", 0) == 0)) {
                if (value.front() == '-') continue;
                const auto n = std::stoul(value, &end);
                if (end != value.size()) continue;
                if (key == "announcer") p.announcer = static_cast<unsigned>(std::min(n, 6ul));
                else p.character_alternate[key.substr(10)] = static_cast<unsigned>(std::min(n, 3ul));
            }
        } catch (const std::invalid_argument&) {
        } catch (const std::out_of_range&) {
        }
    }
    if(in.bad()||!in.eof()) {
        if(load_failed)*load_failed=true;
        return {};
    }
    // Untagged preview saves always included all three gains. An empty or
    // unrelated file is insufficient evidence for changing the bindings.
    if (!layout_declared) p.preview_controls = effects_saved && music_saved && voices_saved;
    return p;
}
inline void write_audio_preferences(const std::filesystem::path& file,const AudioPreferences& p) {
    auto directory = file;
    directory += ".tmp-" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count());
    if (!std::filesystem::create_directory(directory)) throw std::runtime_error("Cannot stage audio settings");
    struct PendingFile {
        std::filesystem::path directory, file;
        ~PendingFile() {
            std::error_code error;
            std::filesystem::remove(file, error);
            std::filesystem::remove(directory, error);
        }
    } pending{directory, directory / "settings.ini"};
    std::ofstream out;
    out.exceptions(std::ios::failbit | std::ios::badbit);
    out.open(pending.file);
    out<<"controls_layout "<<(p.preview_controls?"preview":"original")<<'\n';
    out<<"effects "<<p.effects<<"\nmusic "<<p.music<<"\nvoices "<<p.voices<<"\nstory_japanese "<<p.story_japanese<<"\nannouncer "<<p.announcer<<'\n';
    for(const auto& [name,jp]:p.character_japanese)out<<"character."<<name<<' '<<jp<<'\n';
    for(const auto& [name,alt]:p.character_alternate)out<<"alternate."<<name<<' '<<alt<<'\n';
    for(const auto& [key,value]:p.original_settings)out<<"setting."<<key<<' '<<value<<'\n';
    out.close();
    std::filesystem::rename(pending.file, file);
}
}
