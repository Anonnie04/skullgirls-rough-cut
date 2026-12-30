#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>

namespace {
void check(bool value,const char* message){if(!value)throw std::runtime_error(message);}
bool close_value(float a,float b){return std::abs(a-b)<0.002f;}
int character(std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());}
// Keep independent large fight snapshots out of the 1 MiB Windows test
// stack. A separate capture frame owns the temporary returned by Menu.
#if defined(_MSC_VER)
__declspec(noinline)
#elif defined(__GNUC__)
__attribute__((noinline))
#endif
std::unique_ptr<Menu::PracticeSnapshot> heap_practice_snapshot(Menu& menu) {
    return std::make_unique<Menu::PracticeSnapshot>(menu.capture_practice_state());
}
#if defined(_MSC_VER)
__declspec(noinline)
#elif defined(__GNUC__)
__attribute__((noinline))
#endif
std::unique_ptr<Menu::NetplayState> heap_netplay_snapshot(Menu& menu) {
    return std::make_unique<Menu::NetplayState>(menu.capture_netplay_state());
}
void setup(Menu& m) {
    m.load_movement_frames();m.load_robofortune();m.begin_local_versus();
    m.fighters[0]={character("filia")};m.fighters[1]={character("robofortune")};
    m.locked_colors[0]=m.locked_colors[1]={0};
    for(const auto* name:{"filia","robofortune"})m.palettes[character(name)].push_back({0,skullgirls::CharacterAssets(m.game_data,name).read_default_palette()});
    m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={400,1250};
    skullgirls::SpriteArchive ui(m.game_data/"ui-win.gfs");
    m.combat_scene=skullgirls::read_combat_scene(ui.read("ui/Win/InGame.gbs"));
    for(unsigned i=0;i<2;++i)m.hud_atlas[i].load(ui.read("ui/Win/Textures/TA_1001_"+std::to_string(i+1)+".dds"));
    m.reset_practice();m.practice_presentation={};
    m.prepare_hud_portraits();
}
void border_layers(Menu& m) {
    static const skullgirls::CombatScene::Animation still;
    check(!m.combat_scene.find("P1_Background")->flip_x&&m.combat_scene.find("P2_Background")->flip_x,
        "Original HUD frame keeps its independently authored P2 texture mirror");
    for(unsigned frame:{0u,7u,14u,21u,28u,35u,42u}) {
        Gdiplus::Bitmap actual(1280,180,PixelFormat32bppPARGB),reference(1280,180,PixelFormat32bppPARGB);
        {Gdiplus::Graphics dc(&actual);dc.Clear(Gdiplus::Color(255,45,45,45));
            for(unsigned side=0;side<2;++side){m.practice_players[side].set_meter(500);m.combat_presentation.meters[side].frame=frame;}
            m.paint_practice_hud(dc);}
        {Gdiplus::Graphics dc(&reference);dc.Clear(Gdiplus::Color(255,45,45,45));dc.SetSmoothingMode(Gdiplus::SmoothingModeAntiAlias);
            for(unsigned side=0;side<2;++side) {
                const auto saved=dc.Save();dc.TranslateTransform(side?723.0f:-5.0f,0);
                const auto prefix="P"+std::to_string(side+1);
                // InGame.gbs child order: metal Background, full glow, then
                // PortraitBg. The metal's alpha blends over the meter arc.
                m.draw_combat_node(dc,*m.combat_scene.find(prefix+"_SuperBar_0"),still,0,side);
                m.draw_combat_node(dc,*m.combat_scene.find(prefix+"_SuperBar_5"),m.combat_scene.animations.at(prefix+"_SuperMeter_FullGlow"),float(frame),side);
                m.draw_combat_node(dc,*m.combat_scene.find(prefix+"_Background"),still,0,side);
                m.draw_combat_node(dc,*m.combat_scene.find(prefix+"_SuperBallFull"),m.combat_scene.animations.at(prefix+"_SuperMeter_FullGlow"),float(frame),side);
                m.draw_combat_node(dc,*m.combat_scene.find(prefix+"_PortraitBg"),still,0,side);
                dc.Restore(saved);
            }
        }
        for(const auto point:{std::pair{10,54},std::pair{1274,96}}) {
            Gdiplus::Color a,b;actual.GetPixel(point.first,point.second,&a);reference.GetPixel(point.first,point.second,&b);
            if(std::abs(int(a.GetR())-int(b.GetR()))>3||std::abs(int(a.GetG())-int(b.GetG()))>3||std::abs(int(a.GetB())-int(b.GetB()))>3)
                std::cerr<<"Border phase "<<frame<<" point "<<point.first<<','<<point.second<<" actual "<<std::hex<<a.GetValue()<<" native layers "<<b.GetValue()<<std::dec<<'\n';
            check(std::abs(int(a.GetR())-int(b.GetR()))<=3&&std::abs(int(a.GetG())-int(b.GetG()))<=3&&std::abs(int(a.GetB())-int(b.GetB()))<=3,
                "Full-meter color must remain underneath the original metallic portrait border");
        }
    }
}
void resources(Menu& m) {
    const skullgirls::FoitHit* jab=nullptr;
    for(const auto& frame:m.filia_move_table.animations[97])if(frame.hit){jab=&*frame.hit;break;}
    check(jab&&jab->meter>0,"Read original hit descriptor meter field");
    for(unsigned training=0;training<2;++training)for(unsigned side=0;side<2;++side) {
        m.local_versus=training==0;
        auto& attacker=m.practice_players[side];auto& victim=m.practice_players[1-side];
        // The second s.Hit record adds the base award, then tests the
        // resulting opponent meter against 100. Its variant adds 80% of
        // the same gain when strictly above one stock. Check both sides
        // without waiting for the next tick to refresh the opponent.
        for(auto [start,expected]:std::array{std::pair{0.f,jab->meter},std::pair{100.f-jab->meter,100.f},
                std::pair{99.75f,102.25f},std::pair{125.25f,127.75f}}) {
            attacker.set_meter(start);victim.set_meter(160.75f);
            m.apply_contact_meter(side,*jab,false,jab->damage);
            check(close_value(attacker.exact_meter(),expected),"Hit evaluates the one-stock condition after its first award");
            check(close_value(victim.exact_meter(),160.75f+jab->meter*0.25f),"Hit awards original defender meter");
        }
        attacker.set_meter(125.25f);victim.set_meter(160.75f);
        m.apply_contact_meter(side,*jab,true,0);
        check(close_value(attacker.exact_meter(),125.25f+jab->meter*0.75f),"Blocked hit awards original attacker meter");
        check(close_value(victim.exact_meter(),160.75f+jab->meter*0.1875f),"Blocked hit awards original defender meter");
        attacker.set_meter(499.9f);victim.set_meter(499.9f);m.apply_contact_meter(side,*jab,false,jab->damage);
        check(attacker.exact_meter()==500&&victim.exact_meter()==500,"Combat meter clamps at five stocks");
    }
    m.local_versus=true;
    auto& filia=m.practice_players[0];filia.set_meter(0);
    auto opponent=skullgirls::CerebellaPlayback::defaults();opponent.variables[0x53]=1.0f;
    filia.script_state.opponent_variables=std::make_shared<const decltype(opponent.variables)>(opponent.variables);
    for(const auto& frame:m.filia_move_table.animations[97])filia.apply_attack_script(frame.script);
    check(close_value(filia.exact_meter(),1.3888888f),"Filia preserves authored fractional whiff gain");
    filia.set_meter(125.25f);
    for(const auto& frame:m.filia_move_table.animations[97])filia.apply_attack_script(frame.script);
    check(close_value(filia.exact_meter(),125.25f),"Original whiff gain stops at one stock");
    auto& robo=m.practice_players[1];robo.set_meter(149.25f);
    robo.scripted()->sample(8,0,0,true,robo.tension);
    robo.scripted()->publish_meter(robo.tension);
    check(close_value(robo.exact_meter(),149.25f),"Sampling retains fractional meter");
    const auto snapshot=m.capture_practice_state();robo.set_meter(0);m.load_practice_state(snapshot);
    check(close_value(m.practice_players[1].exact_meter(),149.25f),"Save state restores fractional meter");
    m.fighters[0].push_back(character("robofortune"));m.locked_colors[0].push_back(0);
    m.practice_teams[0].health[1].reset_life(15500);m.practice_players[0].set_meter(249.25f);
    m.tag_practice_fighter(0,1,Menu::PracticeTag::Kind::regular);
    check(close_value(m.practice_players[0].exact_meter(),249.25f),"Tag keeps the team's fractional meter");
}
void scene(Menu& m) {
    for(unsigned side=0;side<2;++side) {
        const auto p="P"+std::to_string(side+1);
        const auto* arc=m.combat_scene.find(p+"_SuperBar_5");check(arc&&arc->arc&&arc->arc_segments==120,"Read original full-stock arc geometry");
        const auto& animation=m.combat_scene.animations.at(p+"_SuperMeter_FullGlow");
        check(animation.frames==43,"Native full-meter loop length");
        const auto a=animation.sample(*arc,0),b=animation.sample(*arc,7);
        check(a.color!=b.color,"Full-meter loop changes original RGB arc colors");
        const auto* ball=m.combat_scene.find(p+"_SuperBallFull");
        check(animation.sample(*ball,0).color!=animation.sample(*ball,35).color,"Original portrait glow retains color tracks");
        const auto* partial=m.combat_scene.find(p+"_SuperBar_1");
        const auto& fill=m.combat_scene.animations.at(p+"_SuperBar1_Anim");
        check(close_value(fill.sample(*partial,0).arc_sweep,155)&&close_value(fill.sample(*partial,999).arc_sweep,0),"Original partial-stock seek timeline");
    }
    auto& meter=m.combat_presentation.meters[0];meter={};meter.advance(500);check(meter.frame==0,"Full meter starts at the first color key");
    for(unsigned i=0;i<43;++i)meter.advance(500);check(meter.frame==0,"RGB effect loops after 43 frames");
    meter.advance(499);check(!meter.full&&meter.frame==0,"Spending meter stops full glow");
    Menu::PracticeLife life;life.life=10000;life.recoverable_life=12000;
    life.advance_life(true);check(life.displayed_life==10000&&life.damage_trail==15500,"Life drops immediately while a living victim's combo holds the red layer");
    life.advance_life();check(close_value(life.damage_trail,15422.5f),"Native red-layer decay advances by half a percent per tick");
    for(unsigned i=0;i<100;++i)life.advance_life();check(life.damage_trail==12000,"Red layer retains recoverable life");
    life.life=15500;life.advance_life();check(life.damage_trail==15500,"Healing restores both health layers");
    life.life=0;life.advance_life(true);
    check(life.damage_trail==15422.5f,"KO starts red-layer decay even with an outstanding combo and recoverable life");
    for(unsigned tick=1;tick<200;++tick)life.advance_life(true);
    check(life.damage_trail==0,"KO clears the full red layer in 200 ticks");
}
void combat(Menu& m) {
    m.fighters[0]={character("filia")};m.fighters[1]={character("robofortune")};m.locked_colors[0]=m.locked_colors[1]={0};
    m.local_versus=true;m.training=Menu::TrainingView::practice;
    const auto old_starts=m.practice_starts;
    for(bool reversed:{false,true}) {
        // Initialize facing, body history and camera at the measured
        // positions. Teleporting after reset leaves the old body history.
        m.practice_starts={reversed?600.0f:500.0f,reversed?500.0f:600.0f};
        m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& attacker=m.practice_players[0];auto& victim=m.practice_players[1];
        attacker.set_meter(125.25f);victim.set_meter(125.25f);
        m.practice_key('A',true);m.practice_tick();m.practice_key('A',false);
        for(unsigned i=0;i<45;++i)m.practice_tick();
        check(m.hud_stats[0].hits>0,reversed?"Live versus jab connects facing left":"Live versus jab connects facing right");
        check(attacker.exact_meter()>125.25f&&victim.exact_meter()>125.25f,"Live versus hit regenerates both teams' special points");
    }
    m.practice_starts=old_starts;
    m.reset_practice();m.practice_presentation={};m.practice_players[0].set_meter(125.25f);
    for(unsigned i=0;i<120;++i)m.practice_tick();
    check(close_value(m.practice_players[0].exact_meter(),125.25f),"Versus uses native combat gain rather than idle regeneration");
    m.practice_players[0].set_meter(500);m.practice_tick();const auto frame=m.combat_presentation.meters[0].frame;
    m.practice_paused=true;m.practice_tick();check(m.combat_presentation.meters[0].frame==frame,"Pause stops the RGB animation");m.practice_paused=false;
    const auto a=m.practice_hud_state();m.practice_tick();const auto b=m.practice_hud_state();
    check(!(a==b),"Full-meter RGB phase invalidates the HUD cache even without a stock change");
    // A capture can accumulate combo hits without entering a normal hurt pose.
    auto& health=m.hud_stats[0];health.life=12000;health.recoverable_life=13000;
    m.practice_players[0].scaling_hits=1;m.practice_tick();
    check(health.damage_trail==15500,"The victim's combo counter holds the trail independently of the hurt pose");
    m.practice_players[0].scaling_hits=0;m.practice_tick();
    check(health.damage_trail==15422.5f,"Resetting the victim's combo counter releases the trail on that tick");
    skullgirls::SpriteArchive metadata(m.game_data/"characters-foits.gfs");
    const auto lines=skullgirls::read_foit_palette_line_colors(metadata.read("characters/filia.foit"));
    check(!lines.empty(),"Read original per-palette outline colors");
    const auto double_lines=skullgirls::read_foit_palette_line_colors(metadata.read("characters/double.foit"));
    const auto marie_lines=skullgirls::read_foit_palette_line_colors(metadata.read("characters/marie.foit"));
    check(double_lines.at(28)==0xffb70000&&marie_lines.at(11)==0xff040922,"Original Double 29 and Marie 12 use colored portrait outlines");
    for(const auto& item:{std::pair<const char*,float>{"P1 Win Pip Frame 1",462},{"P2 Win Pip Frame 1",742}})
        check(m.combat_scene.find(item.first)->transform.x==item.second,"Win frames retain original root coordinates");
}
void timing_and_assists(Menu& m) {
    const auto table=skullgirls::CharacterAssets(m.game_data,"cerebella").read_animations();
    skullgirls::CerebellaPlayback actor;actor.start(228);unsigned stocks=2;
    for(unsigned tick=0;tick<7;++tick) {
        actor.sample(8,0,0,true,stocks);actor.animate(table);actor.publish_meter(stocks);
        check(stocks==(tick<6?2u:1u),"Cerebella spends at the native seventh-tick super-flash record");
    }
    for(unsigned tick=0;tick<20;++tick){actor.sample(8,0,0,true,stocks);actor.animate(table);actor.publish_meter(stocks);}
    check(stocks==1,"Super debit executes once");
    m.local_versus=true;m.fighters[0]={character("filia"),character("filia")};m.locked_colors[0]={0,0};
    m.reset_practice();m.practice_presentation={};m.practice_players[0].set_meter(0);
    m.practice_key('A',true);m.practice_key('X',true);m.practice_tick();
    m.practice_key('A',false);m.practice_key('X',false);
    check(m.practice_teams[0].assist.has_value()&&m.practice_players[0].active_normal<0,"Team chord calls the reserve without a point attack");
    auto& team=m.practice_teams[0];
    auto& reserve=team.health[team.assist->actor.slot];reserve.life=12000;reserve.recoverable_life=13000;
    team.assist->fighter.scaling_hits=1;
    bool acted=false;
    for(unsigned tick=0;tick<180&&m.practice_teams[0].assist;++tick) {
        m.practice_tick();acted|=m.practice_teams[0].assist&&m.practice_teams[0].assist->phase==Menu::PracticeAssist::Phase::acting;
        if(tick==0) {
            check(team.assist && reserve.damage_trail==15500,"The assist's own combo holds its reserve bar");
            team.assist->fighter.scaling_hits=0;
        } else if(tick==1)check(reserve.damage_trail==15422.5f,"The reserve bar releases after its own combo ends");
    }
    check(acted&&m.practice_players[0].exact_meter()>0,"Assist scripts award meter to the active team's bank");
}
void character_resources(Menu& m) {
    using namespace skullgirls;
    check(dahlia_hud_ammo(6654321)==std::array<unsigned,6>{1,2,3,4,5,6},"Dahlia queue reads next shot first, including all six native ammunition types");
    check(dahlia_hud_ammo(2654321)==std::array<unsigned,6>{1,2,0,0,0,0},"Dahlia count hides stale queue digits");
    check(dahlia_hud_ammo(654321)==std::array<unsigned,6>{},"No million digit means an empty magazine");
    const auto full=hunger_hud(1,1000,0),empty=hunger_hud(2,1000,0),step=hunger_hud(3,444,3);
    check(full.full&&full.solid==1000&&!empty.full&&empty.solid==1,"Full Hunger special-case depends on native level");
    check(step.solid==556&&step.transparent==556&&step.teeth==3,"Hunger solid/111-step transparent cover seeks and teeth");
    check(hunger_hud(4,110,0).transparent==1000&&hunger_hud(4,111,0).transparent==889,"Transparent cover crosses native 111-point boundary");
    CombatPresentation::Hunger clock;clock.advance(1,false);clock.advance(2,false);
    check(clock.previous==1&&clock.level==2&&clock.frame==0,"Hunger level transition starts on its first authored key");
    for(unsigned tick=0;tick<14;++tick)clock.advance(2,false);
    check(clock.frame==14,"Hunger transition clock advances on simulation ticks");
    clock.advance(0,false);check(clock.previous==0&&clock.frame==0,"Tagging away clears a Hunger transition");
    const auto find=[](const CombatScene::Node& root,const std::string& name)->const CombatScene::Node* {
        const auto search=[&](auto&& self,const CombatScene::Node& node)->const CombatScene::Node* {
            if(node.name==name)return &node;
            for(const auto& child:node.children)if(const auto* result=self(self,child))return result;
            return nullptr;
        };return search(search,root);
    };
    check(drama_hud(120,240).frame==499&&drama_hud(0,240).frame==0&&drama_hud(240,0).frame==0,
          "Drama uses native one-based cover seeks and handles an absent limit");
    check(!drama_hud(-240,240).full&&drama_hud(-240,240).negative&&drama_hud(-240,240).frame==999,
          "Full negative Drama uses the alternate texture without a glow");
    for(unsigned side=0;side<2;++side) {
        const auto prefix="P"+std::to_string(side+1);
        auto& glow=m.combat_presentation.drama[side];
        glow.advance(false);
        for(unsigned frame=0;frame<100;++frame) {
            check(glow.frame==frame,"Both Drama glows follow the 100-frame clip");
            glow.advance(true);
        }
        check(glow.frame==0,"Drama glow wraps after frame 99");
        auto& total=m.related_fighter_state(m.practice_players[side]).variables[0x26];
        const auto prior=total;
        for(float value:{0.f,120.f,-120.f,240.f,300.f,0.f}) {
            total=value;
            const auto node=m.drama_gauge_art(side);
            check(bool(node),"Both installed Drama groups are present");
            const auto* cover=find(*node,prefix+"_Cover_Frame");
            const auto* gauge=find(*node,prefix+"_Gauge");
            const auto* light=find(*node,prefix+"_Main_Gauge_Glow");
            check(cover&&gauge&&light,"Drama gauge, cover and glow controls are present");
            check(gauge->texture==m.combat_scene.texture_names.at(value<0?"Textures/HUD/stun_gauge03.png":"Textures/HUD/stun_gauge02.png"),
                  "The negative texture resets when Drama becomes positive");
            check((light->transform.opacity>0)==(value>=240),"Only positive full or overfull Drama glows");
            const float remaining=value==0?216.38f:value>=240?0.f:108.4f;
            check(std::abs(cover->transform.width-remaining)<.25f&&
                  std::abs(cover->pivot_x-(side?remaining-216.38f:0.f))<.25f,"Mirrored Drama covers retain the authored pivot");
        }
        total=prior;
    }
    for(unsigned side=0;side<2;++side) {
        m.practice_players={};auto& fighter=m.practice_players[side];fighter.blackdahlia.emplace();
        fighter.blackdahlia->state.variables[0x63]=6654321;
        const auto prefix="P"+std::to_string(side+1);
        const auto node=m.character_resource_art(side);
        check(node.has_value()&&node->transform.x>=0&&node->transform.x<1280,"Dahlia's original Bar_On places both sides on screen");
        check(find(*node,prefix+"_Dahlia_Ammo_06")->texture==m.combat_scene.texture_names.at("Textures/HUD/Dahlia/Ammo_Standard_Big01.png"),"Next shot gets the original large icon");
        check(find(*node,prefix+"_Dahlia_Ammo_01")->texture==m.combat_scene.texture_names.at("Textures/HUD/Dahlia/Ammo_Lightning_Small01.png"),"Last shot gets its small icon on both sides");
        const auto saved=heap_practice_snapshot(m);fighter.blackdahlia->state.variables[0x63]=0;
        check(find(*m.character_resource_art(side),prefix+"_Dahlia_Ammo_06")->texture==m.combat_scene.texture_names.at("Textures/HUD/Dahlia/Ammo_Empty_Big01.png"),"Spent rounds update the rendered queue immediately");
        m.load_practice_state(*saved);
        check(find(*m.character_resource_art(side),prefix+"_Dahlia_Ammo_06")->texture==find(*node,prefix+"_Dahlia_Ammo_06")->texture,"Snapshot restores resource art without a separate UI cache");
        fighter.blackdahlia.reset();fighter.umbrella.emplace();
        const auto hungern=std::to_string(side+1)+"P_Hungern_";
        for(unsigned level=1;level<=4;++level) {
            fighter.umbrella->state.variables[0x68]=float(level);fighter.umbrella->state.variables[0x6a]=444;
            const auto art=m.character_resource_art(side);
            check(art&&art->transform.x>=0&&art->transform.x<1280,"Hungern Bar_On places both original hierarchies on screen");
            for(unsigned bar=1;bar<=4;++bar)
                check((find(*art,hungern+"Energy_Bar_LVL0"+std::to_string(bar))->transform.opacity>0)==(bar==level||(side==0&&level==4&&bar==2)),"Hunger level preserves the authored P1/P2 layer combinations");
            const auto* mask=find(*art,hungern+"Energy_Cover_Solid");
            check(mask&&mask->texture==0xe901ffffu&&mask->transform.width>0&&mask->transform.width<120,"Hunger uses the authored white-texture cover and gauge timeline");
        }
        fighter.umbrella->state.variables[0x64]=1;
        const auto teeth=m.character_resource_art(side);
        check(find(*teeth,hungern+"Energy_Bar_LVL02")->texture==m.combat_scene.texture_names.at("Textures/HUD/Hungern/Energy_LVL02"+std::string(side?"_Right":"")+"_3.png"),"First Ravenous upgrade selects original three-tooth energy art");
        Gdiplus::Bitmap image(1280,180,PixelFormat32bppPARGB);
        {Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color::Transparent);m.paint_character_resources(dc);}
        unsigned pixels=0;for(int y=65;y<160;++y)for(int x=side?1000:0;x<(side?1280:280);++x){Gdiplus::Color color;image.GetPixel(x,y,&color);pixels+=color.GetA()!=0;}
        check(pixels>500,"Character resource art renders visible native pixels on both sides");
        fighter.umbrella.reset();check(!m.character_resource_art(side),"Other characters leave no stale resource bar");
    }
    const auto old_roster=m.fighters;
    const auto old_state=heap_practice_snapshot(m);
    for(unsigned side=0;side<2;++side) {
        m.fighters[side]={character("filia"),character("blackdahlia"),character("blackdahlia")};
        m.practice_teams[side].active_slot=0;
        for(unsigned slot=1;slot<3;++slot)m.practice_teams[side].health[slot].reset_life(14300);
    }
    for(unsigned kind=0;kind<7;++kind) {
        static constexpr const char* types[]={"Empty","Standard","Shotgun","Rail","Fire","Ice","Lightning"};
        for(unsigned side=0;side<2;++side)for(unsigned slot=1;slot<3;++slot)
            m.practice_teams[side].dahlia_ammunition[slot]=float(2000060+kind);
        const auto art=m.reserve_ammunition_art();
        check(art.has_value(),"Original combined reserve ammunition hierarchy is available");
        for(unsigned side=0;side<2;++side)for(unsigned row=1;row<3;++row) {
            const auto name="P"+std::to_string(side+1)+"_Dahlia_Eye_Ammo_0"+std::to_string(row);
            const auto texture="Textures/HUD/Dahlia/Ammo_"+std::string(types[kind])+"_Small01.png";
            check(find(*art,name)->texture==m.combat_scene.texture_names.at(texture),
                  "Both reserve rows select the original small texture for the next chamber");
        }
    }
    for(unsigned side=0;side<2;++side) {
        auto& team=m.practice_teams[side];
        auto& assist=team.assist.emplace();
        assist.actor.slot=1;
        assist.fighter.blackdahlia.emplace().state.variables[0x63]=1000001.f;
        team.effect_owners[1].emplace().variables[0x63]=2000002.f;
        assist.phase=Menu::PracticeAssist::Phase::acting;
        const auto name="P"+std::to_string(side+1)+"_Dahlia_Eye_Ammo_02";
        check(find(*m.reserve_ammunition_art(),name)->texture==m.combat_scene.texture_names.at("Textures/HUD/Dahlia/Ammo_Standard_Small01.png"),
              "An acting assist publishes its live ammunition to the eye overlay");
        assist.phase=Menu::PracticeAssist::Phase::leaving;
        check(find(*m.reserve_ammunition_art(),name)->texture==m.combat_scene.texture_names.at("Textures/HUD/Dahlia/Ammo_Shotgun_Small01.png"),
              "Departure reads the persistent owner a reload helper can still update");
        team.assist.reset();
        team.effect_owners[1].reset();
    }
    const auto saved=heap_practice_snapshot(m);
    const auto before_ammo=heap_netplay_snapshot(m);
    auto after_ammo=std::make_unique<Menu::NetplayState>(*before_ammo);
    after_ammo->simulation.teams[0].dahlia_ammunition[1]=1000001.f;
    check(Menu::online_state_checksum(*before_ammo)!=Menu::online_state_checksum(*after_ammo),
          "The shipping desync checksum includes offscreen ammunition without living children");
    const auto bench_empty_texture=m.combat_scene.texture_names.at("Textures/HUD/Dahlia/Ammo_Empty_Big01.png");
    const auto standard=m.combat_scene.texture_names.at("Textures/HUD/Dahlia/Ammo_Standard_Small01.png");
    const auto lightning=m.combat_scene.texture_names.at("Textures/HUD/Dahlia/Ammo_Lightning_Small01.png");
    for(unsigned side=0;side<2;++side) {
        auto& team=m.practice_teams[side];
        const auto eye="P"+std::to_string(side+1)+"_Dahlia_Eye_Ammo_0";
        team.health[0].reset_life(14300);
        team.dahlia_ammunition[1]=1000001.f;
        team.dahlia_ammunition[2]=1000006.f;
        team.active_slot=2;
        team.regular_order={2,0,1};
        const auto before=m.practice_hud_state();
        team.regular_order={2,1,0}; // Third member tagged in from the initial lineup.
        const auto tagged=m.practice_hud_state();
        check(tagged.second[side].reserve_slots==std::array<std::size_t,2>{1,0} &&
              tagged.second[side].life_bars==before.second[side].life_bars &&
              !(tagged.second[side]==before.second[side]) && tagged.second[1-side]==before.second[1-side],
              "Changing only the reserve order invalidates the affected HUD half, even at equal health");
        const auto swapped=m.reserve_ammunition_art();
        check(find(*swapped,eye+"2")->texture==standard && find(*swapped,eye+"1")->texture==bench_empty_texture,
              "After a third-member tag the first reserve stays on the middle bar");
        team.active_slot=0;
        team.regular_order={0,1,2};
        team.health[1].reset_life(0);
        const auto promoted=m.reserve_ammunition_art();
        check(m.practice_hud_state().second[side].reserve_slots==std::array<std::size_t,2>{2,1} &&
              find(*promoted,eye+"2")->texture==lightning && find(*promoted,eye+"1")->texture==bench_empty_texture &&
              team.regular_order==std::array<std::size_t,3>{0,1,2},
              "A defeated reserve moves to the upper row without changing team order");
        const auto trio=m.fighters[side];
        m.fighters[side].resize(2);
        const auto duo=m.hud_reserve_slots(side);
        check(duo[0]==1 && duo[1]>=2,"A duo keeps its sole reserve in the middle row after KO");
        m.fighters[side].resize(1);
        const auto solo=m.hud_reserve_slots(side);
        check(solo[0]>=1 && solo[1]>=1,"A solo has no reserve rows");
        m.fighters[side]=trio;
        m.load_practice_state(*saved);
    }
    for(unsigned side=0;side<2;++side) {
        m.practice_teams[side].health[1].reset_life(0);
        m.fighters[side][2]=character("filia");
    }
    const auto cleared=m.reserve_ammunition_art();
    for(unsigned side=0;side<2;++side)for(unsigned row=1;row<3;++row)
        check(find(*cleared,"P"+std::to_string(side+1)+"_Dahlia_Eye_Ammo_0"+std::to_string(row))->texture==bench_empty_texture,
              "Defeated and non-Dahlia reserves clear stale eye overlays with the native big Empty texture");
    for(unsigned side=0;side<2;++side)m.fighters[side][2]=character("blackdahlia");
    m.load_practice_state(*saved);
    const auto restored=m.reserve_ammunition_art();
    check(find(*restored,"P1_Dahlia_Eye_Ammo_02")->texture==m.combat_scene.texture_names.at("Textures/HUD/Dahlia/Ammo_Lightning_Small01.png"),
          "Restoring fight state restores the reserve ammunition art without stale HUD caches");
    Gdiplus::Bitmap image(1280,180,PixelFormat32bppPARGB);
    {Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color::Transparent);m.paint_character_resources(dc);}
    for(unsigned side=0;side<2;++side) {
        unsigned pixels=0;
        for(int y=50;y<85;++y)for(int x=side?1090:155;x<(side?1130:190);++x) {
            Gdiplus::Color color;image.GetPixel(x,y,&color);pixels+=color.GetA()!=0;
        }
        check(pixels>0,"Original reserve ammunition hierarchy renders on both sides at the authored eye positions");
    }
    m.fighters=old_roster;
    m.load_practice_state(*old_state);
}
#ifdef _WIN32
void preview(Menu& m,const std::filesystem::path& output) {
    m.fighters[0]={character("filia")};m.fighters[1]={character("robofortune")};m.locked_colors[0]=m.locked_colors[1]={0};
    m.reset_practice();m.practice_presentation={};m.prepare_hud_portraits();
    std::filesystem::create_directories(output);CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
    for(unsigned frame:{0u,7u,14u,21u,28u,35u,42u}) {
        for(unsigned side=0;side<2;++side){m.practice_players[side].set_meter(500);m.combat_presentation.meters[side].frame=frame;}
        Gdiplus::Bitmap image(1280,180,PixelFormat32bppPARGB);
        {Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color(255,45,45,45));m.paint_practice_hud(dc);}
        check(image.Save((output/(L"full-meter-"+std::to_wstring(frame)+L".png")).c_str(),&png)==Gdiplus::Ok,"Render HUD color key");
    }
    for(unsigned side=0;side<2;++side)m.practice_players[side].set_meter(side?475:150);
    Gdiplus::Bitmap image(1280,180,PixelFormat32bppPARGB);
    {Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color(255,45,45,45));m.paint_practice_hud(dc);}
    check(image.Save((output/L"partial-meter.png").c_str(),&png)==Gdiplus::Ok,"Render partial meter");
    skullgirls::SpriteArchive sprites(m.game_data/"sprites.gfs");
    for(const auto& item:{std::pair<const char*,unsigned>{"double",29},{"marie",12}}) {
        m.palettes[character(item.first)].push_back({item.second,skullgirls::read_dds_palette(sprites.read("sprites/"+std::string(item.first)+"_"+std::to_string(item.second)+"p.dds"))});
    }
    m.fighters[0]={character("double")};m.fighters[1]={character("marie")};m.practice_players={};m.practice_teams={};
    m.prepare_hud_portraits();
    Gdiplus::Bitmap outlines(1280,180,PixelFormat32bppPARGB);
    {Gdiplus::Graphics dc(&outlines);dc.Clear(Gdiplus::Color(255,45,45,45));m.paint_practice_hud(dc);}
    check(outlines.Save((output/L"colored-outlines.png").c_str(),&png)==Gdiplus::Ok,"Render selected palette outline colors");
    m.fighters[0]={character("blackdahlia")};m.fighters[1]={character("umbrella")};
    for(const auto* name:{"blackdahlia","umbrella"})if(m.palettes[character(name)].empty())
        m.palettes[character(name)].push_back({0,skullgirls::CharacterAssets(m.game_data,name).read_default_palette()});
    m.prepare_hud_portraits();
    for(unsigned level=1;level<=4;++level) {
        m.practice_players={};m.practice_players[0].blackdahlia.emplace().state.variables[0x63]=6654321;
        auto& umbrella=m.practice_players[1].umbrella.emplace();umbrella.state.variables[0x68]=float(level);umbrella.state.variables[0x6a]=444;
        Gdiplus::Bitmap resources(1280,180,PixelFormat32bppPARGB);
        {Gdiplus::Graphics dc(&resources);dc.Clear(Gdiplus::Color(255,45,45,45));m.paint_practice_hud(dc);}
        check(resources.Save((output/(L"character-resources-"+std::to_wstring(level)+L".png")).c_str(),&png)==Gdiplus::Ok,"Render original character resource art");
    }
    // Synthetic texture/geometry previews; legal resource continuity is tested separately.
    m.fighters[0]={character("filia"),character("blackdahlia"),character("blackdahlia")};
    m.fighters[1]={character("robofortune"),character("blackdahlia"),character("blackdahlia")};
    m.locked_colors[0]=m.locked_colors[1]={0,0,0};
    m.reset_practice();m.practice_presentation={};m.prepare_hud_portraits();
    constexpr unsigned types[2][4]{{1,2,3,4},{5,6,0,1}};
    for(unsigned sample=0;sample<2;++sample) {
        for(unsigned side=0;side<2;++side)for(unsigned row=0;row<2;++row)
            m.practice_teams[side].dahlia_ammunition[row+1]=float(6000000+111111*types[sample][side*2+row]);
        Gdiplus::Bitmap reserves(1280,180,PixelFormat32bppPARGB);
        {Gdiplus::Graphics dc(&reserves);dc.Clear(Gdiplus::Color(255,45,45,45));m.paint_practice_hud(dc);}
        check(reserves.Save((output/(L"reserve-ammunition-"+std::to_wstring(sample)+L".png")).c_str(),&png)==Gdiplus::Ok,
              "Render both original reserve-ammunition rows on both teams");
    }
}
#endif
}
int main(int argc,char** argv) {
    Gdiplus::GdiplusStartupInput startup;ULONG_PTR graphics=0;Gdiplus::GdiplusStartup(&graphics,&startup,nullptr);int result=0;
    try {
        check(argc>=2,"Pass game data directory");auto storage=std::make_unique<Menu>();auto& m=*storage;m.game_data=argv[1];
        setup(m);border_layers(m);resources(m);scene(m);combat(m);timing_and_assists(m);character_resources(m);
#ifdef _WIN32
        if(argc>2)preview(m,argv[2]);
#endif
        std::cout<<"Training/Versus fractional meter, native hit/block gains, tags, snapshots, RGB and life layers passed\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(graphics);return result;
}
