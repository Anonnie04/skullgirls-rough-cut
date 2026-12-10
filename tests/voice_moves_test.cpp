#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include "../src/audio_playback.hpp"
#include <iostream>

namespace {
void check(bool value,const std::string& message){if(!value)throw std::runtime_error(message);}
int character(std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());}
struct VoiceProbe final:skullgirls::AudioOutput {
    std::map<std::string,skullgirls::SoundBank> banks;
    struct Cue { unsigned actor,id;skullgirls::FoitScriptState context;bool voice; };
    std::vector<Cue> cues;
    void ui(const std::string&)override{} void music(const std::string&,const std::string&)override{}
    void stage_music(const std::string&,const std::string&)override{} void prepare_character(const std::string&)override{}
    void volumes(float,float,float)override{} void pause_combat(bool)override{} void stop_combat()override{} void tick()override{}
    skullgirls::AudioEventResult event(const std::string& name,unsigned id,const skullgirls::FoitScriptState& state,
        float,unsigned actor,const skullgirls::AudioEventNames& names)override {
        const auto bank=banks.find(name);if(bank==banks.end())return {};
        auto found=bank->second.events.find(id);
        if(found==bank->second.events.end())return name=="hitspark"?skullgirls::AudioEventResult{}:event("hitspark",id,state,0,actor,names);
        for(const auto& group:found->second) {
            if(group.choices.empty() || !skullgirls::test_foit_expressions(group.condition,state))continue;
            bool spoken=false;
            for(const auto& choice:group.choices)for(const auto* layer:skullgirls::sound_layers(choice))
                spoken|=skullgirls::sound_voice_bus(layer->mode) && layer->gain_percent && !layer->waves.empty();
            cues.push_back({actor,id,state,spoken});
            return skullgirls::sound_event_result(group.choices.front(),names);
        }
        return {};
    }
    unsigned voices()const{return unsigned(std::count_if(cues.begin(),cues.end(),[](const Cue& cue){return cue.voice;}));}
};
void load(Menu& m,const std::string& name) {
    m.load_movement_frames();
    if(name=="cerebella")m.load_cerebella();else if(name=="peacock")m.load_peacock();
    else if(name=="parasoul")m.load_parasoul();else if(name=="msfortune")m.load_msfortune();
    else if(name=="painwheel")m.load_painwheel();else if(name=="valentine")m.load_valentine();
    else if(name=="squigly")m.load_squigly();else if(name=="fukua")m.load_fukua();
    else if(name=="double")m.load_double_actor();else if(name=="bigband")m.load_bigband();
    else if(name=="eliza")m.load_eliza();else if(name=="beowulf")m.load_beowulf();
    else if(name=="annie")m.load_annie();else if(name=="umbrella")m.load_umbrella();
    else if(name=="marie"){m.load_bigband();m.load_marie();}else if(name=="blackdahlia")m.load_blackdahlia();
    else if(name=="robofortune")m.load_robofortune();
    m.fighters[0]=m.fighters[1]={character(name)};m.locked_colors[0]=m.locked_colors[1]={0};
    m.practice_width=1700;m.practice_height=900;m.practice_floor=145;m.practice_starts={400,1300};
    m.reset_practice();
}
void routes(Menu& m,VoiceProbe& probe) {
    auto& events=probe.banks.at("filia").events;
    skullgirls::SoundGroup forward,voice;
    forward.choices.resize(1);forward.choices[0].mode=3;forward.choices[0].modifiers[0]=12346;
    voice.choices.resize(1);voice.choices[0].mode=1;voice.choices[0].waves={0};
    events[12345]={forward};events[12346]={voice};
    probe.cues.clear();m.hud_stats[1].life=4321;
    m.dispatch_practice_sound(m.filia_move_table,12345,{},1,0,1300,0);
    check(probe.cues.size()==2 && !probe.cues[0].voice && probe.cues[1].voice,"Mode 3 forwards the voice event through the live dispatcher");
    const auto& state=probe.cues.back().context;
    check(state.variables[0x19]==2 && state.variables[0x40]==4321,"P2 sound conditions receive the current side and health");
    const auto encoded=[](std::string name){const auto hash=skullgirls::sound_hash(name);float f;std::memcpy(&f,&hash,4);return f;};
    check(state.variables[0x2f]==encoded("filia") && state.variables[0x32]==encoded("filia"),"Native character-name operands reach sound conditions");
    skullgirls::FoitEffectPlayback effect;effect.root=&m.filia_move_table;effect.entity_id=17;effect.side=1;effect.palette_slot=0;effect.alive=true;
    m.practice_effects.push_back(effect);
    m.dispatch_practice_sound(m.filia_move_table,12346,{},1,0,1300,17);
    check(probe.cues.back().actor!=probe.cues.front().actor && (probe.cues.back().actor&0x80000000u),"A helper's source channel is distinct from its owner's voice channel");
    const auto count=probe.cues.size();m.rollback_replaying=true;
    m.dispatch_practice_sound(m.filia_move_table,12345,{},1,0,1300,0);m.rollback_replaying=false;
    check(probe.cues.size()==count,"Rollback replay suppresses duplicate voices");
    m.practice_effects.clear();m.reset_practice();
}
void playback(Menu& m,VoiceProbe& probe,const std::string& name) {
    probe.cues.clear();
    // The original intentionally leaves some individual jabs unvoiced.
    for(const auto key:{'A','S','D','Z','X','C'}) {
        m.practice_key(key,true);m.practice_tick();m.practice_key(key,false);
        for(unsigned tick=1;tick<180;++tick)m.practice_tick();
    }
    if(!probe.voices()) {
        std::cerr<<name<<" emitted "<<probe.cues.size()<<" matching sound events:";
        for(const auto& cue:probe.cues)std::cerr<<" "<<cue.id;
        std::cerr<<"\n";
    }
    check(probe.voices()>0,"Native normal-attack voice reaches the output: "+name);
    if(name=="filia") {
        m.palettes[character(name)].push_back({1,skullgirls::CharacterAssets(m.game_data,name).read_default_palette()});
        m.bind_practice_palette(m.practice_players[0],0,0);
    }
    probe.cues.clear();m.practice_players[0].take_hit({0,30,3,3},false,-1);
    for(unsigned tick=0;tick<25;++tick)m.practice_tick();
    check(probe.voices()>0,"Native hurt voice reaches the output: "+name);
    if(name=="filia") {
        const auto spoken=std::find_if(probe.cues.begin(),probe.cues.end(),[](const auto& cue){return cue.voice&&cue.actor==0;});
        check(spoken!=probe.cues.end() && spoken->context.palette && spoken->context.palette->number==1,
            "Filia's native hurt voice retains its selected palette for sound conditions");
    }
    const auto count=probe.cues.size();m.practice_paused=true;m.practice_tick();m.practice_paused=false;
    check(probe.cues.size()==count,"Pause does not replay voice events: "+name);
    if(name=="filia") {
        m.reset_practice();probe.cues.clear();auto& fighter=m.practice_players[0];
        fighter.jump_height=250;fighter.jump_velocity=5;fighter.take_hit({0,30,3,3},false,-1);
        for(unsigned tick=0;tick<10;++tick)m.practice_tick();
        check(probe.voices()>0 && fighter.jump_height>0,"Filia's airborne hurt line follows the airborne native timeline");
        check(bool(fighter.reaction_voice),"The native reaction voice clock is live");
        const auto record=fighter.reaction_voice->record,ticks=fighter.reaction_voice->ticks;
        m.save_or_restore_practice(false);m.practice_tick();m.save_or_restore_practice(true);
        check(fighter.reaction_voice && fighter.reaction_voice->record==record && fighter.reaction_voice->ticks==ticks,
            "Training restore rewinds the independent reaction voice clock");
    }
    m.reset_practice();probe.cues.clear();m.start_practice_intro();
    for(unsigned tick=0;tick<900 && m.practice_presentation.phase==Menu::PracticePresentation::Phase::intro;++tick)m.practice_tick();
    check(probe.voices()>0,"Native entrance voice reaches the output: "+name);
    std::cout<<name<<": attack, hurt and intro speech events reached matching voice groups\n";
}
}
int main(int argc,char** argv) {
    if(argc!=2)return 2;
    std::cout<<std::unitbuf;
    try {
        skullgirls::SpriteArchive sounds(std::filesystem::path(argv[1])/"characters-win.gfs");
        for(const auto* name:{"filia","cerebella","peacock","parasoul","msfortune","painwheel","valentine","squigly","fukua","double","bigband","eliza","beowulf","annie","umbrella","marie","blackdahlia","robofortune"}) {
            auto storage=std::make_unique<Menu>();auto& m=*storage;m.game_data=argv[1];load(m,name);
            auto probe=std::make_shared<VoiceProbe>();probe->banks.emplace(name,skullgirls::read_sound_bank(sounds.read("characters/"+std::string(name)+".snd-wav")));
            probe->banks.emplace("hitspark",skullgirls::read_sound_bank(sounds.read("characters/hitspark.snd-wav")));m.audio=probe;
            if(std::string_view(name)=="filia")routes(m,*probe);
            playback(m,*probe,name);
        }
        std::cout<<"All eighteen fighters' native voice paths, forwarding, context, channels and pause passed\n";
    }catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 1;}
}
