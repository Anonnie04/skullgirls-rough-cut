#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif


#include "../src/main_menu.cpp"
#include <iostream>
#include <iomanip>

namespace {
void check(bool ok, const std::string& message) {
    if (!ok) throw std::runtime_error(message);
}
int character(std::string_view name) {
    return int(std::find(roster.begin(), roster.end(), name) - roster.begin());
}

void super_momentum(const Menu& menu) {
    using namespace skullgirls;
    for(bool right:{false,true})for(int move:{gregor_start,gregor_air_start,fenrir_start}) {
        const auto entry_x=[&](float incoming) {
            Menu::PracticeFighter fighter;
            fighter.practice_x=800.f;
            fighter.jump_height=move==gregor_air_start?200.f:0.f;
            fighter.active_normal=move;
            fighter.normal_facing_right=right;
            fighter.script_state.variables[0x9e]=incoming;
            fighter.tick_blockbuster(menu.filia_move_table,95,1505,right?1200.f:400.f,menu.practice_floor);
            return fighter.practice_x;
        };
        const auto stationary=entry_x(0);
        for(float speed:{-8.f,6.f})
            check(entry_x(speed)-stationary==(right?1.f:-1.f)*speed*.25f,
                  "Filia quarters her incoming speed on super entry");
    }
}

// Mirror matches from the paired original replay, including the first
// input accepted during hitstop and the one-tick release pose.
void filia_super_contacts(Menu& m) {
    m.practice_width=3750;
    m.local_versus=true;
    m.training_options.clear();
    m.fighters[0]=m.fighters[1]={character("filia")};
    for(bool right:{true,false}) {
        const unsigned forward=right?2u:1u, back=right?1u:2u;
        const float sign=right?1.f:-1.f;
        const auto reset=[&](float gap) {
            const float x=right?1500.f:2250.f;
            m.practice_starts={x,x+sign*gap};
            m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
            m.practice_stage_tick=0;m.next_effect_id=1;
            m.reset_practice();
            for(auto& p:m.practice_players)p.set_meter(500.f);
        };
        const auto step=[&](unsigned mask){m.practice_keys_held[0]=mask;m.practice_tick();};
        auto& attacker=m.practice_players[0];
        auto& victim=m.practice_players[1];
        reset(95.f);
        for(int t=0;t<=239;++t) {
            step(t==4?forward:t==5?4:t==6?forward|4|16|32:0);
            if(t==82)check(m.hud_stats[0].hits==3 && victim.recoil_x==20*sign &&
                victim.hurt_facing_right!=right,"Fenrir turns the impulse independently of the impact pose");
            if(t==189)check(victim.fenrir_captured && victim.sprite()==827,"Fenrir did not bind Filia");
            if(t==238)check(!victim.fenrir_captured && victim.sprite()==827 &&
                victim.jump_velocity==-18 && victim.recoil_x==18*sign &&
                m.hud_stats[1].life==12219,"Fenrir released Filia before the final selector");
            if(t==239)check(victim.sprite()==742 && victim.jump_velocity==18,
                "Fenrir launch did not enter the landing bounce");
        }
        reset(95.f);
        for(int t=0;t<=90;++t) {
            step(t==4?4:t==5?back|4:t==6?back|16|32:0);
            const auto& shot=attacker.tricobezoar;
            if(t==56)check(shot && !shot->can_hit() && shot->y==495.5f && victim.recoil_x==60*sign,
                "Tricobezoar impact discarded the projectile or missed the impulse");
            if(t==89)check(shot && shot->y==1295.5f,"Tricobezoar stopped before leaving the viewport");
            if(t==90)check(!shot && m.hud_stats[0].hits==1 && m.hud_stats[1].life==10750,
                "Tricobezoar exit or duplicate contact");
        }
        reset(95.f);
        for(int t=0;t<=17;++t)step(t==4?16:t==10?forward:t==11?4:t==12?forward|4|16|32:0);
        check(attacker.blockbuster_playback && attacker.blockbuster_playback->move==182,
            "Jab hitstop lost the buffered super command");
        // Both cancels enter Gregor on the same kick chord. A preexisting
        // Ringlet pauses in the flash. Airball crosses sides before landing
        // against the camera and floor in the same step.
        for(bool air:{false,true}) {
            reset(95.f);
            for(int t=0;t<=(air?122:132);++t) {
                const unsigned jump=air && t>=4 && t<8 ? 8u : 0u;
                m.practice_keys_held[1]=jump;
                const unsigned special=air ? (t==12?4:t==13?4|back:t==14?back|128:0) :
                    (t==4?4:t==5?4|forward:t==6?forward|16:0);
                step(jump|special|(t==26?4:t==27?4|back:t==28?back|128|256:0));
                if (!air && t == 131)
                    check(m.hud_stats[0].hits==1 && victim.hit_stop==27 && victim.sprite()==757 &&
                          victim.jump_height==0 && victim.jump_velocity==16 && victim.recoil_x==9*sign,
                          "Ringlet must still have a pending launch before Gregor");
            }
            if(air)check(attacker.jump_height==0 &&
                attacker.practice_x==(right?1166.66748046875f:2576.001708984375f),
                "Air Gregor must clip the viewport before its diagonal landing");
            // The original 0049f165 selector takes the air response
            // before takeoff. See test_filia_ringlet_gregor_branch.
            else check(m.hud_stats[0].hits==2 && victim.hit_stop==4 && victim.sprite()==729 &&
                victim.jump_height==0 && victim.jump_velocity==8 && victim.recoil_x==24*sign &&
                m.hud_stats[1].life==14750,"Gregor did not replace Ringlet's pending launch");
        }
        if(right) {
            reset(300.f);
            for(int t=0;t<=82;++t)step(t==4?forward:t==5?4:t==6?forward|4|16|32:0);
            check(int(attacker.practice_x)==int(victim.practice_x) && victim.recoil_x==20.f,
                "Equal integer origins must use the victim's pre-impact orientation");
        }
    }
}

// The wall trace keeps its original 48 cases. The Fenrir trace also
// sweeps the two entry boundaries and later follow-ups.
void gregor_wall(Menu& m, bool fenrir_trace=false) {
    m.load_movement_frames();m.load_robofortune();
    m.practice_height=2000;m.practice_floor=64;
    super_momentum(m);
    m.locked_colors[0]=m.locked_colors[1]={0};
    std::cout<<std::setprecision(9);
    for(unsigned side:{0u,1u})for(bool right:{true,false})for(int width:{1700,3750})
    for(int gap:{180,850})for(int delay:{0,16,17,18,19,20,21,22,23,24,25}) {
        if(gap==180 && delay)continue;
        if(!fenrir_trace && delay && (delay<18 || delay>21))continue;
        m.fighters[side]={character("filia")};m.fighters[1-side]={character("robofortune")};
        m.practice_width=float(width);
        m.practice_starts[side]=right?400.f:width-400.f;
        m.practice_starts[1-side]=right?400.f+gap:width-400.f-gap;
        m.practice_keys_held={};m.practice_keys_previous={};m.practice_attack_edges={};
        m.reset_practice();m.practice_presentation={};
        auto& attacker=m.practice_players[side];auto& victim=m.practice_players[1-side];
        auto& stats=m.hud_stats[side];
        victim.robofortune->facing_right=!right;
        m.update_practice_camera(true);
        int fifth=-1,forward=0,second=-1,wait=0,impact=-1,sixth=-1,maximum=0,recovered=-1;
        int catch_tick=-1, release_tick=-1;
        bool captured=false, tested_miss=false;
        const unsigned back=right?1u:2u;
        std::cout<<"G "<<side<<' '<<right<<' '<<width<<' '<<gap<<' '<<delay<<'\n';
        for(int t=-2;t<600+delay;++t) {
            if(second<0 && fifth>=0 && attacker.active_normal<0 && wait++==delay) {
                second=t;forward=attacker.practice_x<victim.practice_x?2:1;
            }
            m.practice_keys_held[side]=t==-2?4u:t==-1?4u|back:t==0?back|128u|256u:
                second<0?0u:t==second?forward:t==second+1?4u:t==second+2?4u|forward|16u|32u:0u;
            const auto [low,high]=m.practice_horizontal_limits();
            const float x=victim.practice_x,y=victim.jump_height;
            const auto& super=attacker.blockbuster_playback;
            if(gap==180 && super && super->move==188 && super->record==3 && !super->ticks) {
                // Branch immediately before the bite. The throw selector
                // alone cannot pull in a victim that the hitbox missed.
                m.save_or_restore_practice(false);
                victim.practice_x=attacker.practice_x>width/2.f?float(low):float(high);
                victim.jump_height=0.f;
                m.practice_tick();
                check(!victim.fenrir_captured && !super->captured_target,"Fenrir bite missed the target");
                m.save_or_restore_practice(true);
                tested_miss=true;
            }
            m.practice_tick();
            if(t==0)check(attacker.active_normal==skullgirls::gregor_start,"Gregor command");
            if(second>=0 && t==second+2)check(attacker.active_normal==skullgirls::fenrir_start,"Fenrir command");
            if(fifth<0 && stats.hits==5) {
                fifth=t;
                if(!fenrir_trace)std::cout<<"H "<<t<<' '<<victim.practice_x<<' '<<victim.jump_height<<' '<<victim.recoil_x<<' '
                    <<victim.jump_velocity<<' '<<victim.hit_stop<<' '<<victim.hurt_hold<<' '<<victim.reaction_code<<'\n';
            }
            if(fifth>=0 && stats.hits==5 && victim.reaction_playback && sixth<0) {
                const auto& r=*victim.reaction_playback;
                if(impact<0 && r.table->names[r.move]=="Wallbounce_ForReal")impact=t;
                if(!fenrir_trace && r.move>=305 && r.move<=310)std::cout<<"R "<<t-fifth<<' '<<low<<' '<<high<<' '<<x<<' '<<y<<' '
                    <<r.move<<' '<<r.record<<' '<<r.ticks<<' '<<r.value(0x38)<<' '<<r.value(0x0d)<<' '
                    <<r.x<<' '<<r.y<<' '<<r.value(0x9e)<<' '<<r.value(0x9f)<<' '<<r.value(0x36)<<' '<<r.value(0x3b)<<'\n';
            }
            if(stats.hits>=6 && sixth<0)sixth=t;
            maximum=std::max(maximum,int(stats.hits));
            if(victim.fenrir_captured) {
                if(catch_tick<0)catch_tick=t;
                const auto* state=m.captured_visual_state(1-side);
                check(super && super->captured_target && state && state->variables[0xa4]==0.f &&
                    victim.sprite()==795 && victim.jump_velocity==0 && victim.recoil_x==0,
                    "Robo-Fortune uses her hidden Throw_Stun frame during the bite");
                check(skullgirls::foit_capture_offset(&m.combat_metadata.at(attacker.sprite()-1),6)==
                    std::array<float,2>{},"Unexpected Fenrir attachment anchor");
            } else if(captured && release_tick<0) {
                release_tick=t;
                check(super && !super->captured_target && super->value(0x6f)==-4 &&
                    victim.reaction_playback && victim.reaction_code==7 &&
                    victim.jump_height==0 && victim.jump_velocity==-18 &&
                    victim.recoil_x==(super->facing_right?18.f:-18.f),
                    "Fenrir lands and releases through the floor-bounce dispatcher");
            }
            captured|=victim.fenrir_captured;
            if(fenrir_trace && captured && recovered<0) {
                const auto& r=victim.reaction_playback;
                const auto& v=*victim.robofortune;
                // Compare each recovery step before point separation. The
                // next sample starts at the corrected world position.
                std::cout<<"F "<<t<<' '<<attacker.practice_x<<' '<<attacker.jump_height<<' '
                    <<(super?super->value(0x38):0)<<' '<<(super?super->move:0)<<' '
                    <<(super?super->record:0)<<' '<<(super?super->ticks:0)<<' '
                    <<(super?super->value(0x6f):0)<<' '<<(super?super->value(0xaf):0)<<' '
                    <<(super?super->capture_state.variables[0x53].value_or(0.f):0)<<' '
                    <<(r?r->x:victim.practice_x)<<' '<<victim.jump_height<<' '<<victim.jump_velocity<<' '
                    <<victim.recoil_x<<' '<<victim.sprite()<<' '<<victim.fenrir_captured<<' '
                    <<victim.hurt_group<<' '<<victim.hurt_hold<<' '<<v.facing_right<<' '
                    <<(r?r->move:v.move)<<' '<<(r?r->record:v.record)<<' '<<(r?r->ticks:v.ticks)<<' '
                    <<stats.hits<<' '<<stats.damage<<' '<<low<<' '<<high<<' '<<x<<' '<<y<<'\n';
            }
            if(stats.hits==15 && recovered<0 && !victim.fenrir_captured && victim.hurt_group<0)recovered=t;
        }
        std::cout<<"L "<<fifth<<' '<<impact<<' '<<second<<' '<<sixth<<' '<<maximum<<' '<<captured<<' '<<stats.damage<<'\n';
        check(fifth>=0 && impact>fifth && second>=0 && !victim.fenrir_captured,"Incomplete Gregor/Fenrir attempt");
        // After the walk input, crouch carries the previous step's speed
        // and Fenrir retains one quarter of the remaining velocity.
        const bool link=gap==180 || delay>=(width==1700?19:17);
        if(gap==180)check(tested_miss,"Missing separated bite branch");
        if(link)check(catch_tick==(gap==180?391:405+delay) && release_tick-catch_tick==49 &&
            recovered-release_tick==116,"Bite, release and wakeup timing");
        check(captured==link && (sixth>=0)==link && maximum==(link?15:5) &&
              stats.damage==(link?4524:2501),"Gregor into Fenrir timing, capture or damage");
    }
    filia_super_contacts(m);
}

void setup(Menu& menu) {
    menu.load_movement_frames();
    menu.load_robofortune();
    for (const auto* name : {"filia", "robofortune"}) {
        const auto id = character(name);
        menu.palettes[id].push_back({0, skullgirls::CharacterAssets(menu.game_data, name).read_default_palette()});
    }
    menu.fighters[0] = {character("filia")};
    menu.fighters[1] = {character("robofortune")};
    menu.locked_colors[0] = menu.locked_colors[1] = {0};
    menu.practice_width = 1700;
    menu.practice_height = 2000;
    menu.practice_floor = 64;
    menu.practice_starts = {400, 1250};
    skullgirls::SpriteArchive ui_win(menu.game_data/"ui-win.gfs"), ui(menu.game_data/"ui.gfs");
    menu.combat_scene=skullgirls::read_combat_scene(ui_win.read("ui/Win/InGame.gbs"));
    for (unsigned i=0;i<2;++i) menu.hud_atlas[i].load(ui_win.read("ui/Win/Textures/TA_1001_"+std::to_string(i+1)+".dds"));
    for (const auto* name:{"filia","robofortune"}) {
        const auto id=character(name);
        auto portrait=std::make_unique<Texture>();
        portrait->load(ui.read("ui/true_color_hud/super_"+std::string(name)+"01.dds"));
        menu.super_portraits[id]=std::move(portrait);
    }
    menu.practice_background=std::make_unique<Texture>();
    menu.practice_background->load(skullgirls::read_sprite_asset(menu.game_data/"stages-textures2d.gfs","stages/textures/2D/stage_class_notes-alt.dds"),Texture::Encoding::stage_rgb);
    menu.load_practice_effects();
    skullgirls::SpriteArchive sprites(menu.game_data/"sprites.gfs");
    const char* sparks[]={"hitspark_omni_l","hitspark_omni_m","hitspark_omni_h"};
    for (unsigned i=0;i<3;++i) menu.combat_effects[i].load(sprites,sparks[i],sparks[i]);
    menu.prepare_hud_portraits();
    menu.prepare_practice_bitmaps();
    menu.reset_practice();
}
#ifdef _WIN32
void combat_art_cache(Menu& menu) {
    skullgirls::SelectFrame pixel_fixture{};pixel_fixture.width=2;pixel_fixture.height=1;
    auto premultiplied=menu.make_fighter_bitmap(pixel_fixture,[](std::size_t i){return i?0x00ffffffu:0x80c86432u;});
    Gdiplus::BitmapData pixel_data{};Gdiplus::Rect pixel_region(0,0,2,1);
    check(premultiplied && premultiplied->LockBits(&pixel_region,Gdiplus::ImageLockModeRead,
        PixelFormat32bppPARGB,&pixel_data)==Gdiplus::Ok,"Read prepared premultiplied sprite pixels");
    const auto* prepared=static_cast<const unsigned*>(pixel_data.Scan0);
    const bool correct_pixels=prepared[0]==0x80643219u && prepared[1]==0;
    premultiplied->UnlockBits(&pixel_data);
    check(correct_pixels,"Prepare alpha once and remove hidden RGB from transparent sprite pixels");
    menu.prepare_combat_art();
    const auto count=menu.combat_tiles.size();
    check(count>0,"Prepare blockbuster art before combat");
    for (auto& entry:menu.combat_tiles) {
        check(bool(entry.second),"Blockbuster tile cache contains decoded art");
        for (float opacity:{1.0f,0.45f}) {
            Gdiplus::Bitmap cached(256,160,PixelFormat32bppPARGB), atlas(256,160,PixelFormat32bppPARGB);
            const auto draw=[&](Gdiplus::Bitmap& image) {
                Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color(255,0,0,0));
                dc.SetInterpolationMode(Gdiplus::InterpolationModeBilinear);
                dc.SetPixelOffsetMode(Gdiplus::PixelOffsetModeHalf);
                dc.TranslateTransform(128,80);dc.RotateTransform(11);
                menu.draw_combat_tile(dc,entry.first,{-90,-45,180,90},opacity);
            };
            draw(cached);
            auto image=std::move(entry.second); // Null entry exercises the uncropped atlas fallback.
            draw(atlas);entry.second=std::move(image);
            unsigned difference=0,samples=0;
            for(int y=4;y<156;y+=8)for(int x=4;x<252;x+=8) {
                Gdiplus::Color a,b;cached.GetPixel(x,y,&a);atlas.GetPixel(x,y,&b);
                for(unsigned shift:{0u,8u,16u,24u}) {
                    difference+=unsigned(std::abs(int((a.GetValue()>>shift)&255)-int((b.GetValue()>>shift)&255)));++samples;
                }
            }
            check(difference<samples*3,"Cropped blockbuster art preserves rotated and faded atlas rendering");
        }
    }
    menu.prepare_combat_art();
    check(menu.combat_tiles.size()==count,"Blockbuster art cache stays bounded across repeated preparation");
    unsigned sprite=2;
    while(sprite<menu.movement_frames.size() && !menu.movement_frames[sprite].width)++sprite;
    Gdiplus::Bitmap warm(640,480,PixelFormat32bppPARGB);
    { Gdiplus::Graphics dc(&warm);menu.draw_practice_frame(dc,0,sprite,320,400,false,false); }
    auto& cached=menu.practice_palette_cache.at({character("filia"),0,sprite});
    const auto overlay=menu.jab_overlays.find(sprite);
    auto original=menu.make_practice_bitmap(menu.movement_frames[sprite],
        overlay==menu.jab_overlays.end()?nullptr:&overlay->second,
        menu.practice_palette_lookups.at({character("filia"),0}));
    for(bool shadow:{false,true}) {
        Gdiplus::Bitmap baked(640,480,PixelFormat32bppPARGB), direct(640,480,PixelFormat32bppPARGB);
        const auto draw=[&](Gdiplus::Bitmap& target,Menu::CachedPracticeBitmap* variants) {
            Gdiplus::Graphics dc(&target);dc.Clear(Gdiplus::Color(255,0,0,0));
            dc.SetInterpolationMode(Gdiplus::InterpolationModeBilinear);dc.SetPixelOffsetMode(Gdiplus::PixelOffsetModeHalf);
            dc.ScaleTransform(0.75f,0.75f);
            menu.draw_fighter_bitmap(dc,variants?*cached.bitmap:*original,
                menu.movement_frames[sprite],400,450,false,shadow,
                0.4f,std::array<float,3>{0.65f,1,0.26f},variants);
        };
        draw(baked,&cached);const auto variants=cached.variants.size();draw(direct,nullptr);
        unsigned difference=0,samples=0;
        for(int y=0;y<480;y+=8)for(int x=0;x<640;x+=8) {
            Gdiplus::Color a,b;baked.GetPixel(x,y,&a);direct.GetPixel(x,y,&b);
            for(unsigned shift:{0u,8u,16u,24u}) {
                difference+=unsigned(std::abs(int((a.GetValue()>>shift)&255)-int((b.GetValue()>>shift)&255)));++samples;
            }
        }
        check(difference<samples*3,"Cached shadows and afterimages preserve transformed color-matrix rendering");
        draw(baked,&cached);check(cached.variants.size()==variants,"Reuse the same shadow/afterimage variant");
    }
    check(menu.practice_variant_bytes<=64*1024*1024,"Translucent sprite cache respects its memory budget");
    const auto presentation=menu.combat_presentation;
    for(bool cutin:{false,true}) {
        menu.combat_presentation.cutins[0].frozen=cutin;
        menu.combat_presentation.cutins[0].frame=40;
        menu.combat_presentation.cutins[0].exit_frame=cutin?0:11;
        Gdiplus::Bitmap cpu(1280,720,PixelFormat32bppPARGB),gpu(1280,720,PixelFormat32bppPARGB);
        menu.sprite_renderer.reset();menu.sprite_renderer_failed=true;
        {Gdiplus::Graphics dc(&cpu);dc.Clear(Gdiplus::Color(255,0,0,0));menu.paint_practice(dc);}
        menu.sprite_renderer_failed=false;menu.prepare_sprite_renderer();
        if(menu.sprite_renderer) {
            {Gdiplus::Graphics dc(&gpu);dc.Clear(Gdiplus::Color(255,0,0,0));menu.paint_practice(dc);}
            unsigned difference=0,samples=0;
            for(int y=0;y<720;y+=4)for(int x=0;x<1280;x+=4) {
                Gdiplus::Color a,b;cpu.GetPixel(x,y,&a);gpu.GetPixel(x,y,&b);
                for(unsigned shift:{0u,8u,16u,24u}) {
                    difference+=unsigned(std::abs(int((a.GetValue()>>shift)&255)-int((b.GetValue()>>shift)&255)));++samples;
                }
            }
            check(difference<samples*3,"GPU fighter and cut-in layers preserve the complete CPU scene composition");
        }
    }
    menu.combat_presentation=presentation;
}
#endif
#ifdef _WIN32
void direct_composition(Menu& menu) {
    menu.prepare_sprite_renderer();if(!menu.sprite_renderer)return;
    auto background=std::move(menu.practice_background);
    auto scene=std::move(menu.practice_scene);
    const auto presentation=menu.combat_presentation;
    menu.practice_scene=std::make_unique<PracticeScene>(menu.game_data,"class_notes_3d",3750.0f,2000.0f,
        menu.practice_floor,66.0f,200.0f,24000.0f);
    for(auto& mesh:menu.practice_scene->meshes)for(auto& v:mesh.vertices)v.x+=(menu.practice_width-3750)*0.5f;
    menu.practice_scene->initialize_gpu(nullptr,menu.sprite_renderer.get());
    check(bool(menu.practice_scene->gpu),"Initialize the shared GPU stage for presentation");
    for(bool super:{false,true}) {
        menu.combat_presentation.cutins[0].frozen=super;
        menu.combat_presentation.cutins[0].frame=40;
        menu.combat_presentation.cutins[0].exit_frame=super?0:11;
        Gdiplus::Bitmap expected(1280,720,PixelFormat32bppPARGB);
        {Gdiplus::Graphics dc(&expected);dc.Clear(Gdiplus::Color(255,0,0,0));
         dc.SetInterpolationMode(Gdiplus::InterpolationModeBilinear);dc.SetPixelOffsetMode(Gdiplus::PixelOffsetModeHalf);
         menu.paint_practice(dc);}
        std::vector<unsigned> pixels(1280*720);
        Gdiplus::Bitmap overlay(1280,720,1280*4,PixelFormat32bppPARGB,reinterpret_cast<BYTE*>(pixels.data()));
        Gdiplus::Graphics dc(&overlay);dc.Clear(Gdiplus::Color::Transparent);
        dc.SetInterpolationMode(Gdiplus::InterpolationModeBilinear);dc.SetPixelOffsetMode(Gdiplus::PixelOffsetModeHalf);
        const auto sprite_reads=menu.sprite_renderer->readback_count(),stage_reads=menu.practice_scene->gpu->readbacks;
        menu.practice_scene->has_drawn=false;
        menu.sprite_renderer->begin_frame(nullptr,reinterpret_cast<const BYTE*>(pixels.data()),1280*4);
        menu.paint_practice(dc);menu.sprite_renderer->flush_overlay(dc);
        check(menu.sprite_renderer->readback_count()==sprite_reads && menu.practice_scene->gpu->readbacks==stage_reads,
            "Complete GPU frame keeps stage, fighters and cut-ins on the GPU");
        auto& actual=menu.sprite_renderer->capture_frame();unsigned difference=0,samples=0;
        for(int y=0;y<720;y+=4)for(int x=0;x<1280;x+=4) {
            Gdiplus::Color a,b;actual.GetPixel(x,y,&a);expected.GetPixel(x,y,&b);
            for(unsigned shift:{0u,8u,16u,24u}) {
                difference+=unsigned(std::abs(int((a.GetValue()>>shift)&255)-int((b.GetValue()>>shift)&255)));++samples;
            }
        }
        menu.sprite_renderer->abort_frame();
        check(difference<samples*3,"Direct GPU frame preserves stage, teacher, sprites, cut-ins and HUD composition");
    }
    menu.combat_presentation=presentation;
    menu.practice_scene=std::move(scene);menu.practice_background=std::move(background);
}
#endif

void robo_commands(Menu& menu) {
    constexpr unsigned normals[2][6]={{108,111,114,110,112,115},{119,122,124,121,123,125}};
    for (bool facing:{false,true}) for (unsigned stance=0;stance<2;++stance) for (unsigned button=0;button<6;++button) {
        Menu::PracticeFighter fighter;
        fighter.robofortune.emplace().facing_right=facing;
        fighter.practice_x=800;fighter.practice_down=stance!=0;
        fighter.pressed_punches=button<3?1u<<button:0;
        fighter.pressed_kicks=button>=3?1u<<(button-3):0;
        fighter.held_attack_buttons=1u<<button;
        menu.tick_robofortune(fighter,facing?1500.0f:100.0f,0,1700,facing);
        check(fighter.robofortune->move==normals[stance][button],"Robo-Fortune uses her own normal commands in both facings");
    }
}

void sequence(Menu& menu, const std::filesystem::path& output = {}, bool mirrored=false) {
    const auto step = [&](std::initializer_list<WPARAM> keys) {
        for (auto key : keys) menu.practice_key(key, true);
        menu.practice_tick();
        for (auto key : keys) menu.practice_key(key, false);
    };
    const WPARAM back=mirrored?VK_RIGHT:VK_LEFT;
    step({VK_DOWN}); step({VK_DOWN,back}); step({back,'Z','X'});
    check(menu.practice_players[0].active_normal == skullgirls::gregor_start, "Quarter-circle back + two kicks starts Gregor");
    // At this distance the victim travels behind Filia before returning.
    // --rebound also checks the same input at delays 0, 18, 20 and 21.
    unsigned old_hits = 0, recovery = 0;
    bool second = false, captured=false, pause_checked=false, snapshot_checked=false;
    unsigned freezes=0; bool frozen=false;
    constexpr unsigned neutral_ticks = 19;
    for (unsigned tick = 0; tick < 600 + neutral_ticks; ++tick) {
        auto& filia = menu.practice_players[0];
        auto& robo = menu.practice_players[1];
        if (!second && filia.active_normal < 0 && menu.hud_stats[0].hits && recovery++ == neutral_ticks) {
            const WPARAM forward = filia.practice_x < robo.practice_x ? VK_RIGHT : VK_LEFT;
            step({forward}); step({VK_DOWN}); step({VK_DOWN, forward, 'A', 'S'});
            second = true;
            check(filia.active_normal==skullgirls::fenrir_start,"Dragon-punch + two punches starts the Fenrir follow-up");
        }
        const bool was_frozen=menu.practice_super_frozen();
        const auto ghost_count=menu.combat_presentation.ghosts[0].size();
        menu.practice_tick();
        if (was_frozen) check(menu.combat_presentation.ghosts[0].size()==ghost_count,
            "Super-freeze holds existing afterimages without adding stationary duplicates");
        const bool freeze=filia.visual.freeze!=0;
        if (freeze && !frozen) ++freezes;
        frozen=freeze;
        captured|=robo.fenrir_captured;
        if (second && menu.hud_stats[0].hits<5) throw std::runtime_error("The combo dropped between supers");
        if (freeze && !pause_checked) {
            const auto before=filia.blockbuster_playback->record;
            const auto stage_tick=menu.practice_stage_tick;
            const auto presentation_tick=menu.combat_presentation.tick;
            menu.practice_paused=true;
            for (unsigned i=0;i<10;++i) menu.practice_tick();
            check(filia.blockbuster_playback->record==before && menu.practice_stage_tick==stage_tick &&
                menu.combat_presentation.tick==presentation_tick,"Pause freezes combat, camera presentation and effects together");
            menu.practice_paused=false;pause_checked=true;
        }
        if (freeze && second && !snapshot_checked) {
            const auto record=filia.blockbuster_playback->record;
            const auto ticks=filia.blockbuster_playback->ticks;
            const auto presentation=menu.combat_presentation.tick;
            menu.save_or_restore_practice(false);
            for (unsigned i=0;i<12;++i) menu.practice_tick();
            menu.save_or_restore_practice(true);
            check(filia.blockbuster_playback->record==record && filia.blockbuster_playback->ticks==ticks &&
                menu.combat_presentation.tick==presentation,"Save states restore an independent live super timeline and cut-in clock");
            snapshot_checked=true;
        }
#ifdef _WIN32
        if (!output.empty() && tick%3==0) {
            Gdiplus::Bitmap canvas(1280,720,PixelFormat32bppPARGB);
            { Gdiplus::Graphics dc(&canvas);dc.Clear(Gdiplus::Color(255,0,0,0));menu.paint_practice(dc); }
            CLSID png;
            CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
            auto file=output/("frame-"+std::to_string(1000+tick/3)+".png");
            check(canvas.Save(file.c_str(),&png)==Gdiplus::Ok,"Render reference-sequence preview");
        }
#endif
        if (menu.hud_stats[0].hits != old_hits) {
            old_hits = menu.hud_stats[0].hits;
            // Gregor writes -24 to the target's local X velocity on its
            // four ordinary contacts. The fifth hit starts the wall bounce.
            if (old_hits>=1 && old_hits<=4)
                check(robo.recoil_x==(mirrored?-24.f:24.f),"Gregor pushes the victim away in both facings");
            if (old_hits==5)
                check(robo.heavy_reaction==skullgirls::HeavyReaction::wall_bounce &&
                      robo.recoil_x==(mirrored?35.f:-35.f),"Gregor wall launch uses the unblocked hit script");
        }
    }
    if (!captured || freezes!=2) std::cerr<<"Sequence hits="<<menu.hud_stats[0].hits<<" freezes="<<freezes<<" captured="<<captured<<" damage="<<menu.hud_stats[0].damage<<"\n";
    check(captured && freezes==2,"Both super freezes and Fenrir capture occur during the sequence");
    check(second, "Gregor recovers for the Fenrir follow-up");
    check(menu.hud_stats[0].hits==15,"Gregor into Fenrir reproduces the reference clip's 15 hits");
    check(menu.practice_players[0].tension==3,"The two level-one supers spend two bars");
    check(menu.practice_players[0].active_normal<0 && !menu.practice_players[0].blockbuster_playback,"Filia recovers after the slam");
    check(!menu.practice_players[1].fenrir_captured && menu.practice_players[1].hurt_group<0,"Robo-Fortune is released and gets up");
}
}

#ifdef _WIN32
int wmain(int argc, wchar_t** argv)
#else
int main(int argc, char** argv)
#endif
{
    if (argc < 2 || argc > 3) return 2;
    Gdiplus::GdiplusStartupInput input;
    ULONG_PTR graphics = 0;
    if (Gdiplus::GdiplusStartup(&graphics, &input, nullptr) != Gdiplus::Ok) return 2;
    int result = 0;
    try {
        auto menu_storage = std::make_unique<Menu>(); auto& menu = *menu_storage;
        menu.game_data = argv[1];
        if(argc==3 && (std::filesystem::path(argv[2])=="--rebound" || std::filesystem::path(argv[2])=="--fenrir")) {
            gregor_wall(menu,std::filesystem::path(argv[2])=="--fenrir");
        } else {
            setup(menu);
#ifdef _WIN32
            combat_art_cache(menu);
            direct_composition(menu);
#endif
            const auto output=argc==3?std::filesystem::path(argv[2]):std::filesystem::path{};
            if (!output.empty()) {
                std::filesystem::create_directories(output);
                menu.practice_background.reset();
                menu.practice_scene=std::make_unique<PracticeScene>(menu.game_data,"class_notes_3d",
                    3750,2000,menu.practice_floor,66,200,24000);
                // Keep the compact combat fixture, but preserve the authored scenery proportions.
                for(auto& mesh:menu.practice_scene->meshes) for(auto& vertex:mesh.vertices)
                    vertex.x+=(menu.practice_width-3750)*0.5f;
                menu.practice_scene->initialize_gpu(nullptr);
            }
            robo_commands(menu);
            sequence(menu,output);
            menu.reset_practice();
            for(auto& p:menu.practice_players)p.practice_x=menu.practice_width-p.practice_x;
            menu.update_practice_camera(true);
            sequence(menu,{},true);
            std::cout << "Filia/Robo-Fortune 15-hit sequence, both facings, two meter spends, capture/release, recovery, pause and presentation passed\n";
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        result = 1;
    }
    Gdiplus::GdiplusShutdown(graphics);
    return result;
}
