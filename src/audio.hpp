#pragma once
#include "foit_script.hpp"
#include "audio_routes.hpp"
#include <filesystem>
#include <memory>
#include <string>

namespace skullgirls {
struct StoryVoiceStatus {bool available=false,playing=false;double seconds=0,duration=0;};
struct AudioEventResult {
    std::array<std::uint32_t, 5> forwarded{};
    std::optional<float> script_value;
};
// Character names for source operands: self, opponent, opponent's opponent,
// and the current target. Empty entries retain the literal hash.
using AudioEventNames = std::array<std::string, 4>;
// Shared audio routing; Windows uses XAudio2 and Linux uses FAudio.
// Tests can attach a recording implementation without an output device.
class AudioOutput {
public:
    virtual ~AudioOutput() = default;
    virtual void ui(const std::string& name) = 0;
    virtual void music(const std::string& intro, const std::string& loop) = 0;
    virtual void stage_music(const std::string& stage, const std::string& parent) = 0;
    virtual void prepare_character(const std::string& name) = 0;
    virtual AudioEventResult event(const std::string& bank, std::uint32_t id, const FoitScriptState& context, float pan, unsigned actor, const AudioEventNames& names = {}) = 0;
    virtual void volumes(float effects, float music, float voices) = 0;
    virtual void pause_combat(bool paused) = 0;
    virtual void stop_combat() = 0;
    virtual void tick() = 0;
    virtual void configure(const AudioPreferences&) {}
    virtual void focus(bool) {}
    virtual void opponent_voices(const AudioPreferences&,unsigned) {}
    virtual void clear_opponent_voices() {}
    virtual AudioEventResult event_for_side(unsigned,const std::string& bank,std::uint32_t id,const FoitScriptState& state,float pan,unsigned actor,const AudioEventNames& names={}) {
        return event(bank,id,state,pan,actor,names);
    }
    virtual StoryVoiceStatus story_voice_status() {return {};}

    virtual void reset_banks() {}
    virtual void announce(const std::string&) {}
    virtual void story_voice(const std::string&) {}
    virtual void story_sound(const std::string&,float=1) {}
    virtual void story_music(const std::string&) {}
    virtual void stop_story() {}
    virtual void stop_music() {}

};
std::shared_ptr<AudioOutput> create_game_audio(const std::filesystem::path& data);
std::shared_ptr<AudioOutput> create_linux_audio(const std::filesystem::path& data);
void run_audio_settings_test(const std::filesystem::path& data);
void run_audio_smoke_test(const std::filesystem::path& data, bool muted=false);
}
