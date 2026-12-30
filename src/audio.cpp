#include "audio.hpp"
#include "audio_data.hpp"
#include "audio_playback.hpp"
#include "sprite_asset.hpp"
#include "audio_native.hpp"
#include "audio_routes.hpp"
#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <map>
#include <random>
#include <thread>
#include <iomanip>
#include <sstream>

namespace skullgirls {
namespace {
void check_audio(std::uint32_t result,const char* operation) {
    if(result)throw std::runtime_error(std::string("Audio ")+operation+" failed ("+std::to_string(result)+")");
}

class GameAudio final : public AudioOutput {
    enum class Bus { effects, music, voices };
    using Clock = std::chrono::steady_clock;
    struct Voice {
        FAudioSourceVoice* handle=nullptr;
        std::vector<std::shared_ptr<AudioWave>> waves;
        Bus bus=Bus::effects;
        bool combat=false, retiring=false;
        unsigned actor=unsigned(-1);
        bool detached=false;
        float gain=1, fade=1, fade_origin=1;
        Clock::time_point changed;
    };
    FAudioApi api;
    FAudio* engine=nullptr;
    FAudioMasteringVoice* master=nullptr;
    SpriteArchive ui_archive, music_archive, character_archive;
    std::unique_ptr<SpriteArchive> japanese_archive,story_archive,story_japanese_archive;
    AudioPreferences preferences,opponent_preferences;
    std::optional<unsigned> opponent_side,event_side;
    bool window_focused=true;
    StoryVoiceStatus story_status;

    static constexpr unsigned announcer_actor=10000,story_voice_actor=10001,story_fx_actor=10002;
    static constexpr unsigned selection_actor=10010,selection_announcer_actor=10012;
    std::map<std::string,SoundBank> japanese_banks;
    std::map<std::string,bool> use_japanese;
    std::vector<MusicTrack> tracks;
    std::map<std::string,std::shared_ptr<AudioWave>> ui_cache;
    std::map<std::uint32_t,std::string> ui_sound_paths;
    std::map<std::string,SoundBank> banks;
    std::map<const SoundGroup*,std::size_t> previous_choices;
    std::vector<Voice> playing;
    std::mt19937 generator{std::random_device{}()};
    std::string music_key;
    std::array<float,3> gains{0.8f,0.65f,0.85f};
    bool combat_paused=false;
    std::atomic<std::uint64_t> rendered_samples{0}, nonzero_samples{0};
    unsigned quantum=0;

    float volume(const Voice& voice)const {return audio_focus_muted(preferences,window_focused)?0:voice.gain*voice.fade*gains[unsigned(voice.bus)];}
    static float music_fade(const Voice& voice, Clock::time_point now) {
        const auto progress = std::clamp(std::chrono::duration<float>(now - voice.changed).count() / .25f, 0.f, 1.f);
        return voice.retiring ? voice.fade_origin * (1.f - progress) : progress;
    }
    void retire_music(FAudioSourceVoice* keep = nullptr) {
        const auto now = Clock::now();
        for (auto& voice : playing) {
            if (!voice.handle || voice.handle == keep || voice.bus != Bus::music || voice.retiring) continue;
            voice.fade_origin = music_fade(voice, now);
            voice.changed = now;
            voice.retiring = true;
        }
    }
    void destroy(Voice& voice) {
        if(voice.handle)api.FAudioVoice_DestroyVoice(voice.handle);
        voice.handle=nullptr; voice.waves.clear();
    }
    void cleanup() {
        for(auto& voice:playing)destroy(voice);
        playing.clear();
        if(master)api.FAudioVoice_DestroyVoice(master);
        master=nullptr;
        if(engine)api.FAudio_Release(engine);
        engine=nullptr;
    }
    FAudioSourceVoice* submit(std::vector<std::shared_ptr<AudioWave>> waves,Bus bus,bool combat,
                              float gain,float pan,unsigned actor,bool loop) {
        tick();
        if(playing.size()>=80) {
            const auto oldest=std::find_if(playing.begin(),playing.end(),[](const Voice& v){return v.bus!=Bus::music;});
            if(oldest==playing.end())return nullptr;
            destroy(*oldest);playing.erase(oldest);
        }
        Voice voice;
        voice.waves=std::move(waves);voice.bus=bus;voice.combat=combat;voice.gain=gain;voice.actor=actor;
        const auto& format=voice.waves.back()->format;
        check_audio(api.FAudio_CreateSourceVoice(engine,&voice.handle,
            reinterpret_cast<const FAudioWaveFormatEx*>(format.data()),0,2,nullptr,nullptr,nullptr),"create source voice");
        try {
            for(std::size_t i=0;i<voice.waves.size();++i) {
                const auto& wave=*voice.waves[i];
                if(wave.channels!=voice.waves.back()->channels || wave.format.size()!=format.size() ||
                   !std::equal(wave.format.begin(),wave.format.begin()+4,format.begin()) ||
                   !std::equal(wave.format.begin()+12,wave.format.end(),format.begin()+12))
                    throw std::runtime_error("Intro and loop audio formats do not match");
                FAudioBuffer buffer{};
                buffer.AudioBytes=wave.data.size();buffer.pAudioData=wave.data.data();
                buffer.PlayLength=wave.frames;
                if(loop && i+1==voice.waves.size()) {
                    buffer.LoopBegin=wave.loop_begin;buffer.LoopLength=wave.loop_length;
                    buffer.LoopCount=FAUDIO_LOOP_INFINITE;
                } else if(i+1==voice.waves.size())buffer.Flags=FAUDIO_END_OF_STREAM;
                check_audio(api.FAudioSourceVoice_SubmitSourceBuffer(voice.handle,&buffer,nullptr),"submit sound buffer");
            }
            if(bus==Bus::music) { voice.fade=0;voice.changed=Clock::now(); }
            check_audio(api.FAudioVoice_SetVolume(voice.handle,volume(voice),0),"set voice volume");
            if(combat && voice.waves.front()->channels==1) {
                pan=std::clamp(pan,-1.0f,1.0f);
                const float matrix[]={std::sqrt((1-pan)*0.5f),std::sqrt((1+pan)*0.5f)};
                check_audio(api.FAudioVoice_SetOutputMatrix(voice.handle,master,1,2,matrix,0),"pan sound");
            }
            if(!combat || !combat_paused)check_audio(api.FAudioSourceVoice_Start(voice.handle,0,0),"start voice");
            const auto handle=voice.handle;
            playing.push_back(std::move(voice));return handle;
        } catch(...) {destroy(voice);throw;}
    }
    void play_choice(const SoundChoice& selected,const SoundBank& bank,float pan,unsigned actor,bool combat=true) {
        const auto layers=sound_layers(selected);
        for (std::size_t i=0;i<layers.size();++i) {
            const auto& choice=*layers[i];
            const auto bus=sound_voice_bus(choice.mode)?Bus::voices:Bus::effects;
            const bool detached=i!=0 || choice.detached;
            if (!detached)
                for (auto& voice:playing)
                    if(voice.combat==combat && !voice.detached && voice.actor==actor && (voice.bus==bus || sound_interrupts(choice.mode))) destroy(voice);
            std::vector<std::shared_ptr<AudioWave>> waves;
            for(auto index:choice.waves) waves.push_back(bank.waves.at(index));
            if(waves.empty()) continue;
            if(submit(std::move(waves),bus,combat,std::min(choice.gain_percent,100u)/100.f,pan,actor,false))
                playing.back().detached=detached;
        }
    }
    #ifndef _WIN32
    static void capture(FAudioEngineCallEXT render,FAudio* audio,float* output,void* user) {
        render(audio,output);
        auto& self=*static_cast<GameAudio*>(user);
        std::uint64_t audible=0;
        for(unsigned i=0;i<self.quantum*2;++i)if(std::abs(output[i])>0.00001f)++audible;
        self.rendered_samples.fetch_add(self.quantum*2,std::memory_order_relaxed);
        self.nonzero_samples.fetch_add(audible,std::memory_order_relaxed);
    }
    #endif
public:
    explicit GameAudio(const std::filesystem::path& data,bool diagnostic=false)
        : api(data),ui_archive(data/"ui-win.gfs"),music_archive(data/"music-win.gfs"),character_archive(data/"characters-win.gfs") {
        try {
            japanese_archive = open_optional_audio_archive(data / "characters_jp-win.gfs");
            story_archive = open_optional_audio_archive(data / "story_vo-win.gfs");
            story_japanese_archive = open_optional_audio_archive(data / "story_vo_jp-win.gfs");
            tracks=read_music_tracks(SpriteArchive(data/"core.gfs").read("core/music.ini"));
            for(const auto& entry:ui_archive.entries())
                if(entry.name.rfind("ui/Win/UISound/",0)==0 && entry.name.size()>4 && entry.name.substr(entry.name.size()-4)==".wav")
                    ui_sound_paths.emplace(sound_hash(entry.name.substr(7)),entry.name.substr(7));
            // Newer installed stages carry their track override in their .lvl file.
            check_audio(api.FAudioCreate(&engine,0,FAUDIO_DEFAULT_PROCESSOR),"create engine");
            check_audio(api.FAudio_CreateMasteringVoice(engine,&master,2,48000,0,0,nullptr),"open audio device");
            #ifndef _WIN32
            if(diagnostic) {
                if(!api.FAudio_SetEngineProcedureEXT || !api.FAudio_GetProcessingQuantum)throw std::runtime_error("FAudio diagnostic capture is unavailable");
                unsigned rate=0;api.FAudio_GetProcessingQuantum(engine,&quantum,&rate);
                api.FAudio_SetEngineProcedureEXT(engine,capture,this);
            }
            #else
            (void)diagnostic;
            #endif
            std::fprintf(stderr,"Audio: native engine, stereo 48000 Hz\n");
        }catch(...){cleanup();throw;}
    }
    ~GameAudio() override {cleanup();}
    void ui(const std::string& name) override {
        // Original UISound aliases route character confirmations through the
        // selected announcer bank and SoundSlot condition, including JP voices.
        auto wave_name = name;
        if(name.rfind("charconfirm.",0)==0) {
            const auto dot=name.rfind(".p");
            if(dot!=std::string::npos && dot>12) {
                auto character=name.substr(12,dot-12);
                if(character=="marie")character="marie.playable";
                if(character=="bossmarie")character="marie.boss";
                const bool p2=name.substr(dot,3)==".p2";
                if(auto alias=ui_archive.read_if_present("ui/Win/UISound/charconfirm."+std::string(p2?"b.":"a.")+character+".txt")) {
                    std::istringstream in(std::string(alias->begin(),alias->end()));std::string line,event_name,slot;
                    while(std::getline(in,line)){std::istringstream row(line);std::string key;row>>key;if(key=="Event:")row>>event_name;else if(key=="SoundSlot:")row>>std::quoted(slot);}
                    if(!event_name.empty()&&!slot.empty()){
                        announce_event(event_name,slot,"UISound/charconfirm."+character+name.substr(dot));return;
                    }
                }
                wave_name = "charconfirm." + character + name.substr(dot);
            }
        }
        auto& wave=ui_cache[wave_name];
        if (!wave) {
            auto bytes = ui_archive.read_if_present("ui/Win/UISound/" + wave_name);
            if (!bytes) return;
            wave = std::make_shared<AudioWave>(read_audio_wave(*bytes));
        }
        const bool voice=name.rfind("charconfirm.",0)==0 || name.rfind("selectconfirm.",0)==0;
        submit({wave},voice?Bus::voices:Bus::effects,false,1,0,0,false);
    }
    void music(const std::string& intro,const std::string& loop) override {
        const auto key=intro+"|"+loop;
        if(key==music_key)return;
        auto first=std::make_shared<AudioWave>(read_audio_wave(music_archive.read("music/"+intro+".wav")));
        auto repeat=std::make_shared<AudioWave>(read_audio_wave(music_archive.read("music/"+loop+".wav")));
        if (auto* started = submit({first,repeat},Bus::music,false,1,0,0,true)) {
            retire_music(started);
            music_key=key;
        }
    }
    void stage_music(const std::string& stage,const std::string& parent) override {
        for (const auto& id : {stage, parent}) for(const auto& track:tracks)
            if(!id.empty() && std::find(track.stages.begin(),track.stages.end(),id)!=track.stages.end()) {
                music(track.intro,track.loop);return;
            }
        // The caller prefers stage-authored Music_Intro / Music_Loop overrides.
        music("blankmusic","blankmusic");
    }
    void prepare_character(const std::string& name) override {prepare_character_route(name,preferences,name);}
    void focus(bool focused) override {
        if(window_focused==focused)return;window_focused=focused;
        for(const auto& voice:playing)if(voice.handle)api.FAudioVoice_SetVolume(voice.handle,volume(voice),0);
    }
    void clear_opponent_voices() override {
        opponent_side.reset();previous_choices.clear();
        for(auto it=banks.begin();it!=banks.end();)if(it->first.find("@opponent")!=std::string::npos)it=banks.erase(it);else ++it;
        for(auto it=japanese_banks.begin();it!=japanese_banks.end();)if(it->first.find("@opponent")!=std::string::npos)it=japanese_banks.erase(it);else ++it;
    }
    void opponent_voices(const AudioPreferences& p,unsigned side) override {
        if(side>1)throw std::invalid_argument("Opponent side must be 0 or 1");
        clear_opponent_voices();opponent_preferences=p;opponent_side=side;
    }
    AudioEventResult event_for_side(unsigned side,const std::string& name,std::uint32_t id,const FoitScriptState& state,float pan,unsigned actor,const AudioEventNames& names={}) override {
        const auto previous=event_side;event_side=side;
        try {const auto result=event(name,id,state,pan,actor,names);event_side=previous;return result;}
        catch(...){event_side=previous;throw;}
    }
    void prepare_character_route(const std::string& name,const AudioPreferences& route_preferences,const std::string& cache) {
        if(banks.count(cache))return;
        unsigned alternate=route_preferences.character_alternate.count(name)?route_preferences.character_alternate.at(name):0;
        bool jp=route_preferences.character_japanese.count(name)&&route_preferences.character_japanese.at(name);
        std::string stem="characters/"+name+(alternate?"_alt"+std::to_string(alternate):"");
        if(name=="hitspark") {auto route=announcer_route(route_preferences.announcer);jp=route.japanese;stem=route.path.substr(0,route.path.find(".snd-wav"));}
        const auto japanese_stem=stem;
        if(name=="hitspark"&&jp) {const auto route=announcer_route(route_preferences.announcer-4);stem=route.path.substr(0,route.path.find(".snd-wav"));}
        auto bytes=character_archive.read_if_present(stem+".snd-wav");
        if(!bytes){stem="characters/"+name;bytes=character_archive.read_if_present(stem+".snd-wav");}
        if(!bytes)throw std::runtime_error("Missing sound bank: "+name);
        banks.emplace(cache,read_sound_bank(*bytes));use_japanese[cache]=jp;
        if(jp&&japanese_archive) {
            auto voice=japanese_archive->read_if_present(japanese_stem+".snd-wav_jpvoice");
            if(!voice)voice=japanese_archive->read_if_present("characters/"+name+".snd-wav_jpvoice");
            if(voice)japanese_banks.emplace(cache,read_sound_bank(*voice));
        }
    }
    AudioEventResult event(const std::string& name,std::uint32_t id,const FoitScriptState& context,float pan,unsigned actor,const AudioEventNames& names = {}) override {
        const bool remote=name!="hitspark"&&event_side&&opponent_side&&use_opponent_voices(preferences,*event_side,*opponent_side);
        const auto cache=remote?name+"@opponent":name;
        if(remote)prepare_character_route(name,opponent_preferences,cache);
        const auto base=banks.find(cache);if(base==banks.end())return {};
        const auto jp=japanese_banks.find(cache);
        const SoundBank* selected=use_japanese[cache]&&jp!=japanese_banks.end()?&jp->second:&base->second;
        auto event=selected->events.find(id);
        if(event==selected->events.end()&&selected!=&base->second){selected=&base->second;event=selected->events.find(id);}
        if(event==selected->events.end())return name!="hitspark"?this->event("hitspark",id,context,pan,actor,names):AudioEventResult{};
        for(const auto& group:event->second) {
            if(group.choices.empty() || !test_foit_expressions(group.condition,context))continue;
            const auto previous=previous_choices.find(&group);
            const auto index=select_sound_choice(group,generator,previous==previous_choices.end()?std::nullopt:std::optional<std::size_t>(previous->second));
            previous_choices[&group]=index;play_choice(group.choices[index],*selected,pan,actor);
            auto sources=names;if(sources[0].empty())sources[0]=name;
            return sound_event_result(group.choices[index],sources);
        }return {};
    }
    void configure(const AudioPreferences& p) override {
        // The pause menu saves on each slider step. Resetting the cast there
        // drops held sounds and makes the next poll announce PauseGame again.
        if (p.announcer!=preferences.announcer ||
            p.character_japanese!=preferences.character_japanese ||
            p.character_alternate!=preferences.character_alternate ||
            use_opponent_voices(p,0,0)!=use_opponent_voices(preferences,0,0))
            reset_banks();
        preferences=p;
        const float master=audio_master_gain(p);
        volumes(p.effects*master,p.music*master,p.voices*master);
    }
    void announce_event(const std::string& event_name,const std::string& slot,const std::string& fallback_sound={}) {
        prepare_character("hitspark");FoitScriptState state;for(auto& v:state.variables)v=0;for(auto& bit:state.bits)bit=false;
        const auto hash=sound_hash(slot);float value;std::memcpy(&value,&hash,4);state.variables[0x98]=value;
        const SoundBank* bank=&banks.at("hitspark");if(use_japanese["hitspark"]&&japanese_banks.count("hitspark"))bank=&japanese_banks.at("hitspark");
        const auto play_bank=[&](const SoundBank& selected) {
            auto found=selected.events.find(sound_hash(event_name));if(found==selected.events.end())return false;
            for(const auto& group:found->second)if(!group.choices.empty()&&test_foit_expressions(group.condition,state)) {
                const auto previous=previous_choices.find(&group);
                const auto index=select_sound_choice(group,generator,previous==previous_choices.end()?std::nullopt:std::optional<std::size_t>(previous->second));
                previous_choices[&group]=index;
                const auto& choice=group.choices[index];
                // Arcade starts loading immediately after a one-button pick.
                // Keep the selection callout alive through reset_banks(), and
                // replace only this player's previous selection on a new pick.
                const unsigned side=slot.size()>=3 && slot.compare(slot.size()-3,3,"_P2")==0;
                const auto speaker=fallback_sound.empty()?announcer_actor:selection_announcer_actor+side;
                if(speaker!=announcer_actor)
                    for(auto& voice:playing)if(voice.actor==speaker)destroy(voice);
                play_choice(choice,selected,0,speaker,false);
                // The native UI sound callback resolves the fifth forwarding
                // operand against the GBS sound paths. Character confirmations
                // use it to play the fighter's quote alongside the announcer.
                const auto result=sound_event_result(choice,{});
                const auto path=ui_sound_paths.find(result.forwarded[4]);
                // Older announcer banks reference Marie's pre-playable WAV
                // name. Retain the selected announcer and use the shipped
                // character confirmation when that legacy path is absent.
                const auto& wave_path=path!=ui_sound_paths.end()?path->second:fallback_sound;
                if(!wave_path.empty()) {
                    auto& wave=ui_cache[wave_path];
                    if(!wave)wave=std::make_shared<AudioWave>(read_audio_wave(ui_archive.read("ui/Win/"+wave_path)));
                    const unsigned actor=selection_actor+side;
                    for(auto& voice:playing)if(voice.actor==actor)destroy(voice);
                    submit({wave},Bus::voices,false,1,0,actor,false);
                }
                return true;
            }return false;
        };
        if(!play_bank(*bank)&&bank!=&banks.at("hitspark"))play_bank(banks.at("hitspark"));
    }

    void announce(const std::string& slot) override {announce_event("Announcer",slot);}
    void stop_story() override {story_status={};for(auto& v:playing)if(v.actor==story_voice_actor||v.actor==story_fx_actor)destroy(v);}
    // Keep one spoken story line active. Look for the English recording if the selected Japanese
    // line is unavailable.
    void story_voice(const std::string& key) override {
        story_status={};
        for(auto& v:playing)if(v.actor==story_voice_actor)destroy(v);
        auto path=story_voice_path(key,preferences.story_japanese);if(path.empty())return;
        std::optional<SpriteBytes> bytes;
        if(preferences.story_japanese&&story_japanese_archive)bytes=story_japanese_archive->read_if_present(path);
        if(!bytes&&story_archive)bytes=story_archive->read_if_present(story_voice_path(key,false));
        if(bytes){auto wave=std::make_shared<AudioWave>(read_audio_wave(*bytes));story_status={true,true,0,double(wave->frames)/wave->sample_rate};submit({wave},Bus::voices,false,1,0,story_voice_actor,false);}
    }
    StoryVoiceStatus story_voice_status() override {
        auto status=story_status;status.playing=false;
        for(const auto& voice:playing)if(voice.handle&&voice.actor==story_voice_actor){
            FAudioVoiceState state{};api.FAudioSourceVoice_GetState(voice.handle,&state,0);
            status.playing=state.BuffersQueued!=0;
            if(!voice.waves.empty())status.seconds=double(state.SamplesPlayed)/voice.waves.front()->sample_rate;
            return status;
        }
        if(status.available)status.seconds=status.duration;
        return status;
    }
    void story_sound(const std::string& path,float gain=1) override {
        const auto name=path.rfind("ui/Win/",0)==0?path:"ui/Win/"+path;
        auto& wave=ui_cache[name];
        if(!wave)if(auto bytes=ui_archive.read_if_present(name))wave=std::make_shared<AudioWave>(read_audio_wave(*bytes));
        if(wave)submit({wave},Bus::effects,false,gain,0,story_fx_actor,false);
    }
    void stop_music() override {
        music_key.clear();
        retire_music();
    }
    void story_music(const std::string& cue) override {
        if(cue=="MUSIC_OFF"||cue=="MUSIC_STOP"){stop_music();return;}
        const auto track=story_music_track(cue);if(!track.first.empty())music(track.first,track.second);
    }
    void volumes(float effects,float music,float voices) override {
        gains={std::clamp(effects,0.f,1.f),std::clamp(music,0.f,1.f),std::clamp(voices,0.f,1.f)};
        for(const auto& voice:playing)if(voice.handle)api.FAudioVoice_SetVolume(voice.handle,volume(voice),0);
    }
    void pause_combat(bool paused) override {
        if(paused==combat_paused)return;
        combat_paused=paused;
        announce(paused?"PauseGame":"UnpauseGame");
        for(auto& voice:playing)if(voice.handle && voice.combat) {
            if(paused)api.FAudioSourceVoice_Stop(voice.handle,0,0);
            else api.FAudioSourceVoice_Start(voice.handle,0,0);
        }
    }
    void stop_combat() override {
        for(auto& voice:playing)if(voice.combat||voice.actor==announcer_actor)destroy(voice);combat_paused=false;
        // A new match prepares only its current cast, avoiding an ever-growing
        // bank cache while traversing all story campaigns on Win32.
    }
    void reset_banks() override {stop_combat();banks.clear();japanese_banks.clear();use_japanese.clear();previous_choices.clear();}
    void tick() override {
        const auto now=Clock::now();
        for(auto& voice:playing) {
            if(!voice.handle)continue;
            if(voice.bus==Bus::music) {
                voice.fade = music_fade(voice, now);
                if (voice.retiring && voice.fade <= 0) {destroy(voice);continue;}
                api.FAudioVoice_SetVolume(voice.handle,volume(voice),0);
            }
            FAudioVoiceState state{};api.FAudioSourceVoice_GetState(voice.handle,&state,0);
            // Release the source voice after its last queued buffer has finished.
            if(!state.BuffersQueued)destroy(voice);
        }
        playing.erase(std::remove_if(playing.begin(),playing.end(),[](const Voice& v){return !v.handle;}),playing.end());
    }
    // Use the device's source counters to verify that the cue played.
    void rendered_actor(unsigned actor, const std::string& cue) {
        auto found=std::find_if(playing.begin(),playing.end(),[&](const Voice& v){return v.handle&&v.actor==actor;});
        if (found == playing.end()) throw std::runtime_error("No audio source for " + cue);
        const auto deadline = Clock::now() + std::chrono::milliseconds(300);
        do {
            FAudioVoiceState rendered{};
            api.FAudioSourceVoice_GetState(found->handle, &rendered, 0);
            if (rendered.SamplesPlayed) return;
            std::this_thread::sleep_for(std::chrono::milliseconds(5));
        } while (Clock::now() < deadline);
        throw std::runtime_error("No audio samples processed for " + cue);
    }
    void verify_settings() {
        const auto check=[](bool ok,const char* text){if(!ok)throw std::runtime_error(text);};
        AudioPreferences p;p.effects=p.music=p.voices=1;p.original_settings["OPT_INT_MASTER_VOL"]="50";p.original_settings["OPT_STR_FOCUS_MUTE"]="Yes";
        configure(p);
        auto silence=std::make_shared<AudioWave>();silence->channels=1;silence->sample_rate=48000;silence->frames=48000;
        const std::uint8_t format[]={1,0,1,0,0x80,0xbb,0,0,0,0x77,1,0,2,0,16,0,0,0};silence->format.assign(format,format+18);silence->data.resize(96000);
        const auto handle=submit({silence},Bus::effects,false,1,0,90000,false);
        const auto gain=[&]{for(const auto& voice:playing)if(voice.handle==handle)return volume(voice);return -1.f;};
        check(gain()==.5f,"Native master percent reaches a live source");focus(false);check(gain()==0,"Focus mute silences a live source");
#ifdef _WIN32
        float actual=1;handle->GetVolume(&actual);check(actual==0,"XAudio2 source receives focus mute");
#endif
        focus(true);check(gain()==.5f,"Focus restores the configured master gain");
        p.original_settings["OPT_INT_MASTER_VOL"]="0";configure(p); // Keep all fixture speech silent.
        prepare_character("filia");
        pause_combat(true);
        const auto held=submit({silence},Bus::effects,true,1,0,42,false);
        check(held!=nullptr,"Paused effect is queued");
        for(float gain:{.99f,.98f,1.f}) {
            p.music=gain;
            configure(p);
            check(combat_paused,"Changing volume must not re-arm the pause announcement");
            check(banks.count("filia")&&banks.count("hitspark"),"Changing volume keeps the live cast loaded");
            check(std::any_of(playing.begin(),playing.end(),[&](const Voice& v){return v.handle==held;}),
                  "Changing volume preserves a paused effect");
            pause_combat(true); // Next host poll while the settings panel is still open.
        }
        pause_combat(false);
        FAudioVoiceState resumed{};
        for(int i=0;i<60 && !resumed.SamplesPlayed;++i) {
            std::this_thread::sleep_for(std::chrono::milliseconds(5));
            api.FAudioSourceVoice_GetState(held,&resumed,0);
        }
        check(resumed.SamplesPlayed>0,"Paused effect resumes after changing volume");
        stop_combat();
        prepare_character("filia");AudioPreferences peer;peer.character_japanese["filia"]=true;opponent_voices(peer,1);
        FoitScriptState context;event_for_side(1,"filia",0,context,0,3);
        check(banks.count("filia@opponent")&&use_japanese["filia@opponent"]&&!use_japanese["filia"],"Peer character voice uses an independent bank route");
        p.original_settings["OPT_STR_ONLINE_OPPONENT_VOICE_CHOICE"]="No";configure(p);prepare_character("filia");event_for_side(1,"filia",0,context,0,3);
        check(!banks.count("filia@opponent")&&!use_japanese["filia"],"Opponent switch restores local voice preference");
        story_voice("Filia Intro 100");const auto status=story_voice_status();check(status.available&&status.duration>0,"Story autoplay observes real recording duration");
        stop_story();check(!story_voice_status().available,"Story stop clears speech status");
        // Keep master volume at zero while checking real selection voices.
        const auto active=[&](unsigned actor) {
            return std::count_if(playing.begin(),playing.end(),[&](const Voice& v){return v.handle&&v.actor==actor;});
        };
        ui("charconfirm.filia.p1.wav");
        ui("charconfirm.filia.p2.wav");
        ui("charconfirm.filia.p1.wav");
        reset_banks();
        for(unsigned side=0;side<2;++side) {
            check(active(selection_actor+side)==1 && active(selection_announcer_actor+side)==1,
                  "Rapid selection must leave one quote and announcement per side through loading");
            rendered_actor(selection_actor+side,"selection quote during load");
            rendered_actor(selection_announcer_actor+side,"selection announcement during load");
        }
        announce("MatchStart");
        rendered_actor(announcer_actor,"match announcement");
        stop_combat();
        check(!active(announcer_actor),"Combat reset clears match announcements");
        std::fprintf(stderr,"Selection: one announcement and one fighter quote per side survived bank reset\n");
        std::fprintf(stderr,"Native audio settings: live master gain, focus mute/restore, paused volume and resume, independent peer banks and story speech status passed\n");
    }
    void verify(bool muted) {
        // Mute only this engine. Adjusting bus gains would be undone by
        // the language and announcer changes exercised below.
        if(muted)check_audio(api.FAudioVoice_SetVolume(master,0.f,0),"mute diagnostic output");
        for(const auto* name:{"filia","cerebella","peacock","parasoul","msfortune","painwheel","hitspark"})prepare_character(name);
        ui("menu.select.wav");
        for (const auto& pair : std::vector<std::pair<std::string,std::string>>{
                {"menu_intro","menu_loop"}, {"select_intro","select_loop"},
                {"sg_train_intro","sg_train_loop"}, {"skull02_1","skull02_2"}}) {
            music(pair.first,pair.second);
            for (auto& voice : playing) if (voice.bus==Bus::music) destroy(voice);
        }
        music_key.clear(); music("menu_intro","menu_loop");
        auto fading = std::find_if(playing.begin(), playing.end(), [](const Voice& voice) {
            return voice.handle && voice.bus == Bus::music;
        });
        if (fading == playing.end()) throw std::runtime_error("Music did not create a source");
        fading->changed = Clock::now() + std::chrono::seconds(10);
        stop_music();
        const auto fade_started = fading->changed;
        if (!fading->retiring || fading->fade_origin != 0)
            throw std::runtime_error("Stopping music during fade-in raised its volume");
        stop_music();
        if (fading->changed != fade_started) throw std::runtime_error("Repeated music stop restarted the fade-out");
        music("menu_intro","menu_loop");
        FoitScriptState context;for(auto& value:context.variables)value=0;for(auto& bit:context.bits)bit=false;
        event("filia",banks.at("filia").events.begin()->first,context,-0.5f,0);
        // Exercise the same queue path with a short intro followed by an endless
        // loop, so the test can observe multiple wraps without waiting for a song.
        auto tone=std::make_shared<AudioWave>();tone->channels=1;tone->sample_rate=48000;tone->frames=2400;
        const std::uint8_t format[]={1,0,1,0,0x80,0xbb,0,0,0,0x77,1,0,2,0,16,0,0,0};tone->format.assign(format,format+18);
        for(unsigned i=0;i<tone->frames;++i){const auto sample=std::int16_t(std::sin(i*0.0576)*1000);tone->data.push_back(sample&255);tone->data.push_back(unsigned(std::uint16_t(sample))>>8);}
        const auto loop=submit({tone,tone},Bus::effects,false,0.1f,0,0,true);
        for(unsigned i=0;i<30;++i){std::this_thread::sleep_for(std::chrono::milliseconds(20));tick();}
        FAudioVoiceState state{};api.FAudioSourceVoice_GetState(loop,&state,0);
        if(state.SamplesPlayed<tone->frames*3 || state.BuffersQueued!=1
#ifndef _WIN32
            || !nonzero_samples.load()
#endif
        )
            throw std::runtime_error("Audio smoke check did not render samples or sustain the loop");
        const auto combat=submit({tone},Bus::effects,true,0.1f,0,1,true);
        std::this_thread::sleep_for(std::chrono::milliseconds(60));
        pause_combat(true);
        FAudioVoiceState paused{};api.FAudioSourceVoice_GetState(combat,&paused,0);
        std::this_thread::sleep_for(std::chrono::milliseconds(60));
        FAudioVoiceState still{};api.FAudioSourceVoice_GetState(combat,&still,0);
        if(still.SamplesPlayed!=paused.SamplesPlayed)throw std::runtime_error("Paused combat audio advanced");
        pause_combat(false);
        std::this_thread::sleep_for(std::chrono::milliseconds(60));
        api.FAudioSourceVoice_GetState(combat,&still,0);
        if(still.SamplesPlayed<=paused.SamplesPlayed)throw std::runtime_error("Combat audio did not resume");
        stop_combat();
        for(const auto& voice:playing)if(voice.combat && voice.handle)throw std::runtime_error("Combat audio survived reset");
        SoundBank layered_bank; layered_bank.waves={tone};
        SoundChoice layered; layered.waves={0,0}; layered.children.resize(2);
        for(auto& child:layered.children) child.waves={0};
        play_choice(layered,layered_bank,0,2);
        unsigned layers=0;
        for(const auto& voice:playing) if(voice.combat && voice.handle) {
            ++layers; FAudioVoiceState queued{};api.FAudioSourceVoice_GetState(voice.handle,&queued,0);
            if(!voice.detached && queued.BuffersQueued!=2)throw std::runtime_error("Sound wave sequence was not queued in order");
        }
        if(layers!=3)throw std::runtime_error("Sound child layers did not all play");
        stop_combat();
        SoundChoice effect;effect.waves={0};play_choice(effect,layered_bank,0,2);
        SoundChoice voice=effect;voice.mode=4;play_choice(voice,layered_bank,0,2);
        const auto attached=[&] { return std::count_if(playing.begin(),playing.end(),[](const Voice& v){return v.combat && v.handle && !v.detached;}); };
        if(attached()!=2)throw std::runtime_error("Mode 4 interrupted the other sound channel");
        play_choice(effect,layered_bank,0,2);
        if(attached()!=1)throw std::runtime_error("Replacement sound did not interrupt the actor channels");
        stop_combat();
        SoundBank forwarding_bank;forwarding_bank.waves={tone};
        SoundChoice forwarding;forwarding.waves={0};forwarding.script_value=255;
        forwarding.modifiers[4]=1234;
        SoundGroup forwarding_group;forwarding_group.choices={forwarding};
        forwarding_bank.events[123]={forwarding_group};
        banks.emplace("diagnostic",std::move(forwarding_bank));
        const auto forwarded=event("diagnostic",123,context,0,2);
        if(forwarded.forwarded[2]!=1234 || forwarded.script_value!=-1)
            throw std::runtime_error("Sound forwarding or script write was lost during playback");
        stop_combat();
        banks.at("diagnostic").events.at(123).front().choices.front().mode=3;
        const auto silent_forwarded=event("diagnostic",123,context,0,2);
        if(silent_forwarded.forwarded[2]!=1234 || silent_forwarded.script_value!=-1 ||
            std::any_of(playing.begin(),playing.end(),[](const Voice& v){return v.combat&&v.handle;}))
            throw std::runtime_error("Silent sound events must forward without creating a source voice");
        stop_combat();
        const std::string prefix = "ui/Win/UISound/charconfirm.";
        std::vector<std::string> confirmations;
        for (const auto& entry : ui_archive.entries()) {
            const auto& path = entry.name;
            if (path.size() <= prefix.size() + 6 || path.compare(path.size() - 4, 4, ".txt") != 0) continue;
            const bool p2 = path.compare(0, prefix.size() + 2, prefix + "b.") == 0;
            if (!p2 && path.compare(0, prefix.size() + 2, prefix + "a.") != 0) continue;
            auto fighter = path.substr(prefix.size() + 2, path.size() - prefix.size() - 6);
            if (fighter == "marie.boss") continue; // Story's boss is a checkpoint.
            if (fighter == "marie.playable") fighter = "marie";
            confirmations.push_back("charconfirm." + fighter + (p2 ? ".p2.wav" : ".p1.wav"));
        }
        if (confirmations.size() != 36) throw std::runtime_error("Expected two confirmations per playable fighter");
        const auto clear_announcer = [&] {
            for (auto& voice : playing)
                if (voice.actor == announcer_actor || voice.actor==selection_actor || voice.actor==selection_actor+1 ||
                    voice.actor==selection_announcer_actor || voice.actor==selection_announcer_actor+1) destroy(voice);
        };
        const unsigned announcers = japanese_archive ? 7 : 4;
        for (unsigned i = 0; i < announcers; ++i) {
            AudioPreferences p;
            p.announcer = i;
            p.voices = .1f;
            configure(p);
            const auto bank = announcer_route(i).path;
            for (const auto& confirmation : confirmations) {
                clear_announcer();
                ui(confirmation);
                const unsigned side=confirmation.find(".p2.wav")!=std::string::npos;
                rendered_actor(selection_announcer_actor+side, confirmation + " in " + bank);
                rendered_actor(selection_actor+side,
                    "fighter selection quote: "+confirmation+" in "+bank);
            }
            for (const auto* slot : {"MatchIntro", "MatchStart", "RoundAction", "CutNormal", "CutDoubleKO", "CutTimeOut",
                                     "VictoryP1Generic", "VictoryP2Generic", "VictoryDraw"}) {
                clear_announcer();
                announce(slot);
                rendered_actor(announcer_actor, std::string(slot) + " in " + bank);
            }
            clear_announcer();
            pause_combat(true);
            rendered_actor(announcer_actor, "PauseGame in " + bank);
            clear_announcer();
            pause_combat(true);
            if (std::any_of(playing.begin(), playing.end(), [](const Voice& voice) {
                return voice.handle && voice.actor == announcer_actor;
            })) throw std::runtime_error("Held pause state replayed the announcement in " + bank);
            pause_combat(false);
            rendered_actor(announcer_actor, "UnpauseGame in " + bank);
        }
        std::fprintf(stderr, "Announcer and fighter playback: %zu character confirmations and %u match/pause cues across %u banks\n",
                     confirmations.size() * announcers, 11 * announcers, announcers);
        if(story_archive)for(bool jp:{false,true}){if(jp&&!story_japanese_archive)continue;
            AudioPreferences p;p.story_japanese=jp;configure(p);story_voice("Filia Intro 100");rendered_actor(story_voice_actor,"story dialogue");
            story_voice("");for(const auto& v:playing)if(v.handle&&v.actor==story_voice_actor)throw std::runtime_error("Story voice survived advance");
        }
        unsigned character_checks=0;
        for(const auto& entry:character_archive.entries()) {
            const auto file=std::filesystem::path(entry.name).filename().string();const auto suffix=file.find(".snd-wav");
            if(suffix==std::string::npos||file.find("_alt")!=std::string::npos)continue;
            auto name=file.substr(0,suffix);if(name=="boss_marie")name="bossmarie";if(name=="hitspark")continue;
            for(bool jp:{false,true}) {
                const auto jp_file=name+".snd-wav_jpvoice";
                const auto legacy_jp_file=(name=="bossmarie"?"boss_marie":name)+".snd-wav_jpvoice";
                if(jp&&(!japanese_archive||std::none_of(japanese_archive->entries().begin(),japanese_archive->entries().end(),[&](const auto& e){const auto f=std::filesystem::path(e.name).filename().string();return f==jp_file||f==legacy_jp_file;})))continue;
                AudioPreferences p;p.character_japanese[name]=jp;configure(p);prepare_character(name);
                const auto& bank=jp?japanese_banks.at(name):banks.at(name);bool sounded=false;
                for(const auto& [id,groups]:bank.events) {
                    for(const auto& group:groups)if(!group.choices.empty()&&test_foit_expressions(group.condition,context)) {
                        const bool audible=std::all_of(group.choices.begin(),group.choices.end(),[](const SoundChoice& c){
                            const auto layers=sound_layers(c);return std::any_of(layers.begin(),layers.end(),[](auto* layer){return sound_voice_bus(layer->mode) && !layer->waves.empty();});
                        });
                        if(audible){event(name,id,context,0,9999);rendered_actor(9999,name);sounded=true;++character_checks;}
                        break;
                    }
                    if(sounded)break;
                }
                if(!sounded)throw std::runtime_error("No playable character voice cue: "+name);
            }
        }
        std::fprintf(stderr,"Audio character voice playback: %u EN/JP character banks processed speech samples\n",character_checks);
        for(bool japanese:{false,true}) {
            if(japanese&&!japanese_archive)continue;
            AudioPreferences p;p.character_japanese["msfortune"]=japanese;configure(p);prepare_character("msfortune");
            event("msfortune",1528162272u,context,0,9998);
            rendered_actor(9998,"Ms. Fortune Nom Nom Nom");
        }
        std::fprintf(stderr,"Ms. Fortune Nom Nom Nom voice: EN/JP output verified\n");
        stop_story();stop_combat();
#ifdef _WIN32
        std::fprintf(stderr,"Audio smoke passed: original banks, announcers, EN/JP story voices, PCM/ADPCM, intro/loop queue, pause/resume/reset, layers and forwarding; %llu processed frames\n",static_cast<unsigned long long>(state.SamplesPlayed));
#else
        std::fprintf(stderr,"Audio smoke passed: seven original sound banks, PCM/ADPCM, intro/loop queue, pause/resume/reset, layered sequences, actor channels and forwarding, %llu nonzero output samples\n",
            static_cast<unsigned long long>(nonzero_samples.load()));
#endif
    }
};
}

std::shared_ptr<AudioOutput> create_game_audio(const std::filesystem::path& data) {
    return std::make_shared<GameAudio>(data);
}
std::shared_ptr<AudioOutput> create_linux_audio(const std::filesystem::path& data) {return create_game_audio(data);}
void run_audio_settings_test(const std::filesystem::path& data) {GameAudio audio(data);audio.verify_settings();}
void run_audio_smoke_test(const std::filesystem::path& data,bool muted) {GameAudio audio(data,true);audio.verify(muted);}
}
