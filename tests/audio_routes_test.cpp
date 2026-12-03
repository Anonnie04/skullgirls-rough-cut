#include "audio_routes.hpp"
#include <cstring>
#include "audio_playback.hpp"
#include "story_scene.hpp"
#include <iostream>
#include <set>
using namespace skullgirls;
static void check(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
static bool has_announcement(const SoundBank& bank, const char* event, const std::string& slot) {
    FoitScriptState state;
    for (auto& value : state.variables) value = 0.f;
    for (auto& bit : state.bits) bit = false;
    const auto hash = sound_hash(slot);
    float value;
    std::memcpy(&value, &hash, sizeof(value));
    state.variables[0x98] = value;
    const auto& groups = bank.events.at(sound_hash(event));
    const auto group = std::find_if(groups.begin(), groups.end(), [&](const SoundGroup& candidate) {
        return !candidate.choices.empty() && test_foit_expressions(candidate.condition, state);
    });
    if (group == groups.end()) return false;
    return std::all_of(group->choices.begin(), group->choices.end(), [](const SoundChoice& choice) {
        const auto layers = sound_layers(choice);
        return std::any_of(layers.begin(), layers.end(), [](const SoundChoice* layer) {
            return layer->gain_percent && !layer->waves.empty();
        });
    });
}
int main(int argc,char** argv){try{
    if(argc<2)return 2;const std::filesystem::path data=argv[1];
    SpriteArchive en(data/"characters-win.gfs"),jp(data/"characters_jp-win.gfs"),ui(data/"ui-win.gfs"),music(data/"music-win.gfs");
    unsigned banks=0,waves=0;
    for(auto* archive:{&en,&jp})for(const auto& entry:archive->entries())if(entry.name.find(".snd-wav")!=std::string::npos){
        auto bank=read_sound_bank(archive->read(entry.name));check(!bank.events.empty(),"Empty bank: "+entry.name);++banks;waves+=unsigned(bank.waves.size());
    }
    const std::string expected[]={"characters/hitspark.snd-wav","characters/hitspark_alt2.snd-wav","characters/hitspark_alt1.snd-wav","characters/hitspark_alt3.snd-wav","characters/hitspark.snd-wav_jpvoice","characters/hitspark_alt1.snd-wav_jpvoice","characters/hitspark_alt2.snd-wav_jpvoice"};
    for(unsigned i=0;i<7;++i){const auto route=announcer_route(i);check(route.path==expected[i],"Native announcer bank mapping");
        auto bank=read_sound_bank((route.japanese?jp:en).read(route.path));
        for(const auto* slot:{"MatchIntro","MatchStart","RoundAction","CutNormal","CutDoubleKO","CutTimeOut",
                              "VictoryP1Generic","VictoryP2Generic","VictoryDraw","PauseGame","UnpauseGame"}){
            check(has_announcement(bank, "Announcer", slot), "Missing or silent announcer slot: " + route.path + " / " + slot);
        }
    }
    unsigned confirmations=0,missing_jp_confirmations=0,missing_en_confirmations=0;
    for(unsigned i=0;i<7;++i){const auto route=announcer_route(i);auto bank=read_sound_bank((route.japanese?jp:en).read(route.path));
        for(const auto& entry:ui.entries())if(entry.name.find("UISound/charconfirm.")!=std::string::npos&&entry.name.size()>4&&entry.name.substr(entry.name.size()-4)==".txt") {
            const auto bytes=ui.read(entry.name);std::istringstream in(std::string(bytes.begin(),bytes.end()));std::string line,slot;
            while(std::getline(in,line)){if(line.rfind("SoundSlot:",0)==0){auto first=line.find('"'),last=line.rfind('"');slot=line.substr(first+1,last-first-1);}}
            check(!slot.empty(),"Missing native character confirmation slot");
            if (has_announcement(bank, "AnnouncerCharSelect", slot)) ++confirmations;
            else if (i == 0 || entry.name.find(".marie.boss.txt") == std::string::npos)
                throw std::runtime_error("Missing playable character confirmation: " + route.path + " / " + entry.name);
            else if (route.japanese) ++missing_jp_confirmations;
            else ++missing_en_confirmations;
        }
    }
    std::cout<<confirmations<<" native announcer confirmation slots; "<<missing_jp_confirmations<<" JP slots try EN fallback; "<<missing_en_confirmations<<" optional EN slots absent in the installed banks\n";
    check(story_voice_path("Filia Pre-Midboss 500",true)=="story_vo/lang_jp/FiliaPre-Midboss500_JP.wav","Native VO whitespace and punctuation");
    check(story_voice_path("...",false).empty()&&story_voice_path("{hn01}",false).empty(),"Unvoiced literal dialogue");
    unsigned lines=0;
    for(const auto* pack:{"story_vo-win.gfs","story_vo_jp-win.gfs"}){SpriteArchive voices(data/pack);for(const auto& entry:voices.entries())if(entry.name.size()>4&&entry.name.substr(entry.name.size()-4)==".wav"){
        auto wave=read_audio_wave(voices.read(entry.name));check(wave.frames>0,"Empty story recording");++lines;
    }}
    const auto scene=read_story_scene(ui.read("ui/Win/CutsceneCommon.gbs"));unsigned effects=0,cues=0;
    for(const auto& [id,path]:scene.sounds){check(read_audio_wave(ui.read("ui/Win/"+path)).frames>0,"Missing scene sound: "+path);++effects;}
    const auto credits=story_music_track("MUSIC_CREDITS");
    check(credits.first=="skull_end_InJustAMomentsTime"&&credits.second=="sg_s3_extracredit","Native credits music pair");
    std::set<std::string> songs{credits.first,credits.second};
    for(const auto& [id,name]:scene.messages)if(name.rfind("MUSIC_",0)==0&&name!="MUSIC_OFF"&&name!="MUSIC_STOP"){
        const auto track=story_music_track(name);check(!track.first.empty(),"Unmapped scene music: "+name);songs.insert(track.first);songs.insert(track.second);
    }
    for(const auto& [name,view]:scene.views)for(const auto& [clip_name,clip]:view.clips)for(const auto& event:clip.events)if(event.sound){
        check(scene.sounds.count(event.message)&&std::isfinite(event.gain)&&event.gain>=0&&event.gain<=1,"Invalid scene sound event: "+name+" / "+clip_name+" id="+std::to_string(event.message)+" gain="+std::to_string(event.gain));++cues;
    }
    for(const auto& song:songs)check(read_audio_wave(music.read("music/"+song+".wav")).frames>0,"Missing music: "+song);
    // A malformed personal settings file must not send NaN gains to the mixer.
    const auto settings=std::filesystem::temp_directory_path()/"skullgirls-audio-routes-test.ini";
    {std::ofstream out(settings);out<<"effects nan\neffects .2oops\nmusic 7\norphan\nvoices -1\nannouncer 99\nannouncer -1\n";}
    auto p=read_audio_preferences(settings);check(p.effects==.8f&&p.music==1&&p.voices==0&&p.announcer==6,"Invalid gains bounded");
    p.story_japanese=true;p.character_japanese["filia"]=true;p.character_alternate["parasoul"]=1;write_audio_preferences(settings,p);
    const auto roundtrip=read_audio_preferences(settings);std::filesystem::remove(settings);
    check(roundtrip.story_japanese&&roundtrip.character_japanese.at("filia")&&roundtrip.character_alternate.at("parasoul")==1,"Settings persist");
    std::cout<<banks<<" EN/JP banks, "<<waves<<" bank waves, 7 announcers, "<<lines<<" story recordings, "<<effects<<" scene sounds, "<<cues<<" timed cues, "<<songs.size()<<" music assets validated\n";
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
