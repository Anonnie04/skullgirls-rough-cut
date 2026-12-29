#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include "../src/audio_playback.hpp"
#include <iostream>
#include <set>

namespace {
void check(bool ok,const std::string& text){if(!ok)throw std::runtime_error(text);}
#include "combat_fixture.inc"
struct SoundProbe final:skullgirls::AudioOutput {
    std::map<std::string,skullgirls::SoundBank> banks;
    std::map<std::pair<std::string,unsigned>,unsigned> events;
    std::map<std::tuple<std::string,unsigned,unsigned>,unsigned> emitters;
    void ui(const std::string&)override{} void music(const std::string&,const std::string&)override{}
    void stage_music(const std::string&,const std::string&)override{} void prepare_character(const std::string&)override{}
    void volumes(float,float,float)override{} void pause_combat(bool)override{} void stop_combat()override{} void tick()override{}
    skullgirls::AudioEventResult event(const std::string& name,unsigned id,const skullgirls::FoitScriptState& state,
        float,unsigned,const skullgirls::AudioEventNames& names)override {
        ++events[{name,id}];
        ++emitters[{name,id,unsigned(state.variables[0x27].value_or(0.f))}];
        const auto bank=banks.find(name);if(bank==banks.end())return {};
        const auto found=bank->second.events.find(id);if(found==bank->second.events.end())return {};
        for(const auto& group:found->second)
            if(!group.choices.empty()&&skullgirls::test_foit_expressions(group.condition,state))
                return skullgirls::sound_event_result(group.choices.front(),names);
        return {};
    }
};

void trace(Menu& m) {
    m.audio.reset();
    std::string key;unsigned side,right,choice,count;int restore;
    std::cout.precision(std::numeric_limits<float>::max_digits10);
    while(std::cin>>key>>side>>right>>choice>>count>>restore) {
        check(side<2&&right<2&&choice<7&&count<=1500,"Valid outro trace");
        m.fighters[side]={character("blackdahlia")};m.fighters[1-side]={character("peacock")};
        m.practice_starts[side]=right?1500.f:2250.f;
        m.practice_starts[1-side]=m.practice_starts[side]+(right?780.f:-780.f);
        m.reset_practice();m.practice_effects.clear();m.next_effect_id=1;
        m.practice_presentation={};auto& scene=m.practice_presentation;
        scene.phase=Menu::PracticePresentation::Phase::knockout;scene.tick=44;
        scene.defeated[choice==6?side:1-side]=true;
        auto& body=*m.practice_players[side].blackdahlia;
        body.state.variables[0xa8]=float(choice%6);body.state.variables[0xa9]=1.f;
        body.state.variables[0x0f]=600.f;body.state.variables[0x10]=3100.f;
        for(unsigned t=0;t<count;++t) {
            if(int(t)==restore) {
                const auto save=m.capture_netplay_state();
                for(unsigned n=0;n<7;++n)m.practice_tick();
                m.load_netplay_state(save);
            }
            m.practice_tick();
            const auto sample=[&](const skullgirls::FoitEffectPlayback& a) {
                std::cout<<' '<<a.move<<' '<<int(a.record)-1<<' '<<a.ticks<<' '<<a.pose
                    <<' '<<a.x<<' '<<a.y<<' '<<a.facing_right;
                for(unsigned slot:{0xa4u,0xa5u,0xa6u,0x87u,0x8bu,0x9eu,0x9fu})std::cout<<' '<<a.value(slot);
            };
            std::cout<<key<<' '<<t;sample(*scene.actors[side].intro);
            for(const auto& e:m.practice_effects)if(e.side==side&&e.alive&&e.root==&m.blackdahlia_assets) {
                for(unsigned cid=0;cid<m.blackdahlia_assets.children.size();++cid)if(e.table==&m.blackdahlia_assets.children[cid]) {
                    std::cout<<' '<<cid<<' '<<e.entity_id<<' '<<e.spawner_id;sample(e);break;
                }
            }
            std::cout<<'\n';
        }
    }
}

void hunt_sounds(Menu& m,SoundProbe& audio) {
    m.fighters[0]={character("peacock")};m.fighters[1]={character("blackdahlia")};
    for(unsigned entry:{106u,108u,109u,110u,111u,114u,115u,116u,117u,118u,123u,127u,172u,178u,
                        182u,185u,190u,191u,192u,205u,212u,225u,229u,236u,239u,240u,245u}) {
        m.reset_practice();m.practice_presentation={};
        for(unsigned n=0;n<10;++n)m.practice_tick();
        auto& f=m.practice_players[1];f.blackdahlia->start(entry);++f.attack_instance;
        for(unsigned t=0;t<1800;++t) {
            if(t<900)m.hud_stats[0].life=100000;
            if(t==600||t==1500){audio.events.clear();audio.emitters.clear();}
            if(t==900) {
                std::cout<<"action "<<entry<<" recovery="<<f.blackdahlia->move<<'\n';
                for(const auto& [key,count]:audio.emitters)if(count>4)
                    std::cout<<"repeat-combat "<<std::get<0>(key)<<' '<<std::get<1>(key)<<" move="<<std::get<2>(key)<<" count="<<count<<'\n';
                m.hud_stats[0].life=0;check(m.begin_practice_knockout(),"Knockout after action");
            }
            m.practice_tick();
        }
        for(const auto& [key,count]:audio.emitters)if(count>4)
            std::cout<<"repeat-outro "<<std::get<0>(key)<<' '<<std::get<1>(key)<<" move="<<std::get<2>(key)<<" count="<<count<<'\n';
        for(const auto& e:m.practice_effects)if(e.root==&m.blackdahlia_assets&&e.table==&m.blackdahlia_assets.children[31]) {
            std::cout<<"bomb-action "<<entry<<" move="<<e.move<<" side="<<e.side<<" contact="<<e.state.last_contact_id
                <<" life="<<m.hud_stats[0].life<<','<<m.hud_stats[1].life;
            if(e.state.last_contact)for(unsigned slot:{0x40u,0x0au,0x27u,0x1bu})
                std::cout<<" contact-"<<slot<<'='<<e.state.last_contact->variables[slot].value_or(-1.f);
            std::cout<<'\n';
        }
    }
}

void hunt_bots(Menu& m,SoundProbe& audio,unsigned first=0,unsigned last=12) {
    skullgirls::SpriteArchive core(m.game_data/"core.gfs");
    for(unsigned seed=first;seed<last;++seed) {
        audio.events.clear();audio.emitters.clear();
        m.training_rng_state=seed+1400;m.reset_practice();m.practice_presentation={};
        std::array<std::unique_ptr<skullgirls::OriginalAi>,2> bots;
        for(auto& bot:bots)bot=std::make_unique<skullgirls::OriginalAi>([&](const std::string& path){return core.read(path);});
        unsigned ticks=0;
        for(;ticks<12000&&m.practice_presentation.phase==Menu::PracticePresentation::Phase::none;++ticks) {
            for(unsigned side=0;side<2;++side) {
                const auto input=bots[side]->tick(m.original_ai_frame(int(seed%6),side),m.training_rng_state);
                check(bots[side]->error().empty(),"Original bot executes");
                m.apply_original_ai_writes(bots[side]->writes());
                m.practice_keys_held[side]=input.held;m.practice_attack_edges[side]=input.pressed;
            }
            m.practice_tick();
        }
        std::cout<<"bot "<<seed<<" combat-ticks="<<ticks<<" phase="<<int(m.practice_presentation.phase)<<'\n';
        if(seed==9)check(audio.events[{"blackdahlia",4115016474u}]>0,"Bomb sonar still plays during combat");
        if(m.practice_presentation.phase==Menu::PracticePresentation::Phase::none) {
            m.hud_stats[0].life=0;m.begin_practice_knockout();
        }
        m.practice_keys_held=m.practice_attack_edges={};
        for(unsigned t=0;t<1200;++t) {
            if(t==600){audio.events.clear();audio.emitters.clear();}
            m.practice_tick();
        }
        check(audio.events[{"blackdahlia",4115016474u}]==0,"No looping bomb sonar on the result screen");
        check(std::none_of(m.practice_effects.begin(),m.practice_effects.end(),[&](const auto& e) {
            return e.root==&m.blackdahlia_assets && e.table==&m.blackdahlia_assets.children[31];
        }),"Bomb and sonar objects finish their authored End record");
        for(const auto& [key,count]:audio.emitters)if(count>4)
            std::cout<<"repeat-outro "<<std::get<0>(key)<<' '<<std::get<1>(key)<<" move="<<std::get<2>(key)<<" count="<<count<<'\n';
        for(const auto& e:m.practice_effects)if(e.root==&m.blackdahlia_assets&&e.table==&m.blackdahlia_assets.children[31]) {
            std::cout<<"bomb "<<seed<<" move="<<e.move<<" side="<<e.side<<" contact="<<e.state.last_contact_id
                <<" life="<<m.hud_stats[0].life<<','<<m.hud_stats[1].life;
            if(e.state.last_contact)for(unsigned slot:{0x40u,0x0au,0x27u,0x1bu})
                std::cout<<" contact-"<<slot<<'='<<e.state.last_contact->variables[slot].value_or(-1.f);
            for(unsigned side=0;side<2;++side)if(const auto& exit=m.practice_players[side].reaction_playback)
                std::cout<<" exit"<<side<<'='<<exit->move<<','<<exit->record;
            std::cout<<'\n';
        }
    }
}
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc<2)return 2;
    Gdiplus::GdiplusStartupInput init;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&init,nullptr);
    int result=0;
    try {
        auto storage=std::make_unique<Menu>();auto& m=*storage;m.game_data=argv[1];
        load_combat_data(m,"peacock");load_combat_data(m,"blackdahlia");
        auto audio=std::make_shared<SoundProbe>();m.audio=audio;
        skullgirls::SpriteArchive sound(m.game_data/"characters-win.gfs");
        for(const auto* name:{"peacock","blackdahlia"}) {
            const auto path=std::string("characters/")+name+".snd-wav";
            audio->banks.emplace(name,skullgirls::read_sound_bank(sound.read(path)));
        }
        m.fighters[0]={character("peacock")};m.fighters[1]={character("blackdahlia")};
        m.locked_colors[0]=m.locked_colors[1]={0};m.local_versus=true;
        m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;m.practice_starts={1450,2200};
        if(argc==3&&std::filesystem::path(argv[2])=="--trace") {
            trace(m);Gdiplus::GdiplusShutdown(token);return 0;
        }
        if(argc==3&&std::filesystem::path(argv[2])=="--sounds") {
            hunt_sounds(m,*audio);Gdiplus::GdiplusShutdown(token);return 0;
        }
        if(argc==3&&std::filesystem::path(argv[2])=="--bots") {
            hunt_bots(m,*audio);Gdiplus::GdiplusShutdown(token);return 0;
        }
        const bool render=argc==4&&std::filesystem::path(argv[2])=="--render";
        if(render) {
            m.load(argv[1]);m.load_peacock();m.load_blackdahlia();m.prepare_practice_bitmaps();
            m.audio=audio;std::filesystem::create_directories(argv[3]);
        }
        m.reset_practice();m.practice_presentation={};
        for(unsigned i=0;i<10;++i)m.practice_tick();
        m.hud_stats[0].life=0;check(m.begin_practice_knockout(),"Begin actual Peacock loss");
        std::set<unsigned> moves;
        for(unsigned t=0;t<1500;++t) {
            m.practice_tick();
            const auto& timeline=m.practice_presentation.actors[1].intro;
            const auto& fighter=*m.practice_players[1].blackdahlia;
            const auto move=timeline?timeline->move:fighter.move;
            const auto record=timeline?timeline->record:fighter.record;
            const auto& state=timeline?timeline->state:fighter.state;
            if(moves.insert(move).second)std::cout<<"tick="<<t<<" move="<<move<<" name="<<m.blackdahlia_assets.names[move]<<'\n';
            if(t%300==0) {
                std::map<unsigned,unsigned> children;
                for(const auto& e:m.practice_effects)if(e.root==&m.blackdahlia_assets&&e.table)
                    ++children[unsigned(e.table-&m.blackdahlia_assets.children[0])];
                std::cout<<"state "<<t<<" record="<<record<<" timer="<<state.variables[0x80].value_or(0)<<" flags="<<state.bits[0].value_or(false);
                for(const auto& [id,count]:children)std::cout<<" child"<<id<<'='<<count;
                std::cout<<'\n';
            }
            if(render&&(t==100||t==180||t==300)) {
                std::cout<<"draw "<<t<<" root-layer="<<unsigned(timeline->draw_layer)<<" pose="<<timeline->pose<<'\n';
                const auto order=m.practice_effect_draw_order();
                for(const auto& pass:{order.behind,order.front})for(const auto* e:pass)if(e->root==&m.blackdahlia_assets)
                    std::cout<<"draw-child "<<unsigned(e->table-&m.blackdahlia_assets.children[0])<<" id="<<e->entity_id
                        <<" parent="<<e->spawner_id<<" layer="<<unsigned(e->draw_layer)<<" pose="<<e->pose
                        <<" behind="<<(std::find(order.behind.begin(),order.behind.end(),e)!=order.behind.end())<<'\n';
                Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppARGB);
                {Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color(255,35,38,45));m.paint_practice(dc,false);}
                const CLSID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
                check(canvas.Save((std::filesystem::path(argv[3])/(std::to_string(t)+".png")).c_str(),&png)==Gdiplus::Ok,"Save outro preview");
            }
        }
        for(const auto& [key,count]:audio->events)std::cout<<"sound "<<key.first<<' '<<key.second<<' '<<count<<'\n';
        check(moves.count(567)!=0,"Dahlia tea-party outro must leave WaitForSignal and start drinking");
        const auto& end=*m.practice_presentation.actors[1].intro;
        check(end.move==570&&end.value(0xa4)==1&&end.value(0xa5)==1&&end.value(0x87)==0,
              "Tea-party result completes with visible body");
        const auto order=m.practice_effect_draw_order();
        for(const auto& e:m.practice_effects)if(e.root==&m.blackdahlia_assets&&e.table==&m.blackdahlia_assets.children[7]&&e.pose==2213)
            check(std::find(order.behind.begin(),order.behind.end(),&e)!=order.behind.end(),"Chair draws behind seated Dahlia");
        if(!render)hunt_bots(m,*audio,9,10);
    } catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
