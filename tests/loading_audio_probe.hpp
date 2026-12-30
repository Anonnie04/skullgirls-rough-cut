#pragma once
#include "audio.hpp"
#include <vector>

// Observe host requests before any playback-device deduplication.
struct LoadingAudioProbe final:skullgirls::AudioOutput {
    std::vector<std::string> tracks,announcements;
    unsigned stops=0,voice_clears=0;
    void music(const std::string& first,const std::string&) override{tracks.push_back(first);}
    void stage_music(const std::string& stage,const std::string&) override{tracks.push_back(stage);}
    void announce(const std::string& slot) override{announcements.push_back(slot);}
    void clear_opponent_voices() override{++voice_clears;}
    void stop_combat() override{++stops;}
    void prepare_character(const std::string&) override{}
    void ui(const std::string&) override{}
    void volumes(float,float,float) override{}
    bool paused=false;
    void pause_combat(bool value) override{paused=value;}
    void tick() override{}
    skullgirls::AudioEventResult event(const std::string&,std::uint32_t,const skullgirls::FoitScriptState&,
        float,unsigned,const skullgirls::AudioEventNames&) override{return {};}
};
