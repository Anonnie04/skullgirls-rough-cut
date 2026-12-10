#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>

namespace {
void check(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
int character(std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());}
std::uint32_t hash(const char* name){std::uint32_t h=0x1505;while(*name){unsigned ch=*name++;if(ch>='a'&&ch<='z')ch-=32;h=h*33u^ch;}return h;}
void setup(Menu& m,bool versus){
    m.local_versus=versus;m.fighters[0]={character("filia")};m.fighters[1]={character("parasoul")};
    m.locked_colors[0]=m.locked_colors[1]={0};m.practice_width=1700;m.practice_height=900;
    m.practice_floor=64;m.practice_starts={400,1200};m.reset_practice();m.practice_presentation={};
    m.hud_stats[1].reset_life(5000);m.practice_players[1].parasoul->bind_defaults(m.parasoul_assets);
}
void damage(Menu& m,bool versus){
    struct Case{unsigned raw,expected;float scaling,minimum,undizzy,timer=0,stage=0;};
    for(const auto c:{Case{999,199,0,0,0},Case{1000,275,0,0,0},Case{1000,700,0,0.7f,0},
        Case{1000,1000,1,0,0},Case{1000,550,1,0,240},Case{1000,450,1,0,240,1},
        Case{1000,225,1,0,240,1,2}}){
        setup(m,versus);auto& state=m.practice_players[1].parasoul->state;
        state.variables[0x53]=c.scaling;state.variables[0x26]=c.undizzy;
        state.variables[0x83]=c.timer;state.variables[0x16]=c.stage;
        skullgirls::FoitHit hit{};hit.minimum_scaling=c.minimum;
        m.record_practice_damage(0,c.raw,-1,0,&hit);
        check(m.hud_stats[0].last_hit==c.expected && m.hud_stats[1].life==5000-c.expected,
            "Native scaled damage must reach combo stats and life in Training/Versus");
    }
    // Read the body's live move category rather than its last idle category.
    setup(m,versus);m.practice_players[1].parasoul->state.variables[0x53]=0.0f;
    auto& table=m.filia_move_table;
    const auto lv3=std::find_if(table.categories.begin(),table.categories.end(),[](const auto& tags){return std::find(tags.begin(),tags.end(),hash("Lv3"))!=tags.end();});
    check(lv3!=table.categories.end(),"Original Filia has a Lv3 move");
    m.practice_players[0].visual.source=int(lv3-table.categories.begin());
    skullgirls::FoitHit hit{};m.record_practice_damage(0,1000,-1,0,&hit);
    check(m.hud_stats[0].last_hit==450,"Body super uses original Lv3 minimum");
    // A helper's source context overrides its owner's current super category.
    for(bool flagged:{false,true}){
        setup(m,versus);m.practice_players[0].visual.source=int(lv3-table.categories.begin());
        m.practice_players[1].parasoul->state.variables[0x53]=0.0f;
        skullgirls::FoitScriptState helper;helper.move_categories=std::vector<std::uint32_t>{hash("Lv3IfFlag25")};helper.bits[25]=flagged;
        m.record_practice_damage(0,1000,-1,0,&hit,&helper);
        check(m.hud_stats[0].last_hit==(flagged?375:275),"Helper minimum uses its own category and flag 25");
    }
    setup(m,versus);auto captured=m.effect_parent_state(m.practice_players[1]);
    captured.variables[0x53]=0.1f;captured.variables[0x0a]=1.0f;
    skullgirls::FoitScriptState controller;controller.move_categories=std::vector<std::uint32_t>{hash("RespectMinScalingAtMaxUndizzy")};
    controller.variables[0x78]=-0.8f;
    m.record_practice_damage(0,1000,-1,0,&hit,&controller,&captured);
    check(m.hud_stats[0].last_hit==800,"Captured damage uses live victim scaling and negative controller minimum");
    setup(m,versus);skullgirls::CerebellaPlayback request;request.captured_target=true;request.throw_damage_slot=0x73;
    request.target_state=m.effect_parent_state(m.practice_players[1]);request.target_state.variables[0x0a]=1.0f;
    const auto literal=[](float f){std::uint32_t bits;std::memcpy(&bits,&f,4);return bits;};
    request.apply({{1,false,{0,literal(1)},{0,0},{1,0x73}}, {1,false,{0,literal(2000)},{0,0},{1,0x74}}});
    request.apply({{1,false,{0,literal(0.55f)},{0,0},{0x41,0x53}}});
    request.captured_target=false;
    m.record_capture_damage(0,request.throw_damage,request.throw_damage_requests,m.filia_move_table,
        request.state,request.target_state,nullptr);
    check(m.hud_stats[0].last_hit==2000 && m.hud_stats[1].life==3000 &&
        request.throw_damage==0 && request.throw_damage_requests.empty(),
        "Produced damage settles with its original inputs even after a later proration write or release");
    setup(m,versus);m.practice_players[1].parasoul->state.variables[0x53]=0.4f;
    const auto saved=m.capture_practice_state();m.record_practice_damage(0,1000,-1,0,&hit);
    const auto expected=m.hud_stats[1].life;m.load_practice_state(saved);m.record_practice_damage(0,1000,-1,0,&hit);
    check(m.hud_stats[1].life==expected&&m.hud_stats[0].damage==400,"Damage inputs and life replay identically after a snapshot");
}
void definitions(Menu& m){
    unsigned descriptors=0;
    for(const char* name:{"filia","cerebella","peacock","parasoul","msfortune","painwheel","valentine","squigly","fukua","double","bigband","eliza","beowulf","annie","umbrella","marie","blackdahlia","robofortune"}){
        const auto table=skullgirls::CharacterAssets(m.game_data,name).read_animations_for_preview(false);
        for(const auto& clip:table.animations)for(const auto& frame:clip){
            if(frame.hit){check(std::isfinite(frame.hit->minimum_scaling),"Original descriptor minimum is finite");++descriptors;}
            for(const auto& variant:frame.variants)if(variant.hit){check(std::isfinite(variant.hit->minimum_scaling),"Original variant minimum is finite");++descriptors;}
        }
        if(std::string_view(name)=="eliza"){
            skullgirls::ElizaPlayback fresh;fresh.bind_defaults(table);
            check(fresh.value(0x26)==0 && fresh.script_defaults().variables[0x26]==240,
                "Native spawn clears live undizzy while retaining the original definition limit");
            fresh.state.variables[0x26]=127;fresh.bind_defaults(table);
            check(fresh.value(0x26)==127,"Rebinding must preserve live undizzy");
        }
    }
    check(descriptors>1000,"All eighteen original root hit tables were decoded");
    std::cout<<descriptors<<" original root descriptors decoded with minimum scaling\n";
}
}
int main(int argc,char** argv){if(argc!=2)return 2;
    try{auto storage=std::make_unique<Menu>();auto& m=*storage;m.game_data=argv[1];
        m.load_movement_frames();m.load_parasoul();definitions(m);damage(m,false);damage(m,true);
        std::cout<<"Native damage scaling, owner/helper/capture contexts, Training/Versus and snapshot replay passed\n";
    }catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 1;}
}
