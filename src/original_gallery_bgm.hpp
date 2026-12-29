#pragma once
#include <string>
#include <string_view>
namespace skullgirls {
struct OriginalGalleryBgm { std::string intro="menu_intro",loop="menu_loop";bool dialog_open=false; };
// 006203E0 through its 00481120 audio-stop boundary. Exact, case-sensitive
// selector keys; unknown message-8 values still restart the previous pair.
inline bool original_gallery_bgm(OriginalGalleryBgm& state,int message,std::string_view key) {
    if(message==5){if(key=="exit")state.dialog_open=false;return false;}
    if(message!=8)return false;
    struct Row {std::string_view key,intro,loop;};
    static constexpr Row rows[]{
        {"Menu", "menu_intro", "menu_loop"},
        {"SplashIntro", "blankmusic", "sg_intrologos"},
        {"Intro", "blankmusic", "sg_attract_c"},
        {"CharaSelect", "select_intro", "select_loop"},
        {"Story1", "sg_news_intro", "sg_news_loop"},
        {"Story2", "sg_k1_intro", "sg_k1_loop"},
        {"Story3", "sg21_intro", "sg21_loop"},
        {"Story4", "sg24_intro", "sg24_loop"},
        {"Story5", "sg_q5_intro", "sg_q5_loop"},
        {"Story6", "blankmusic", "sg_o1_loop"},
        {"Story7", "sg31_intro", "sg31_loop"},
        {"Story8", "sg_w4_intro", "sg_w4_loop"},
        {"Story9", "blankmusic", "sg_cat"},
        {"Story10", "sg_r2_intro", "sg_r2_loop"},
        {"Story11", "blankmusic", "sg_cat2"},
        {"Story12", "sg_u2_intro", "sg_u2_loop"},
        {"Story13", "sg_y1_intro", "sg_y1_loop"},
        {"Story14", "blankmusic", "sg_s3_extracredit"},
        {"Story15", "blankmusic", "sg02_dnb_loop"},
        {"Story16", "blankmusic", "sg03_dnb_loop"},
        {"Story17", "blankmusic", "sg06_dnb_loop"},
        {"Story18", "sg_f1_intro", "sg_f1_loop"},
        {"Training", "skull01_1", "skull01_2"},
        {"NewMeridian", "skull02_1", "skull02_2"},
        {"Medici", "skull03_1", "skull03_2"},
        {"Lab8", "skull04_1", "skull04_2"},
        {"Innsmouth", "skull06_1", "skull06_2"},
        {"Maplecrest", "skull_maple_1", "skull_maple_2"},
        {"Cathedral", "skull05_1", "skull05_2"},
        {"FinalAtrium", "skull_boss_1", "skull_boss_2"},
        {"Casino", "skull_casino_1", "skull_casino_2"},
        {"Rooftops", "skull_rooftops_1", "skull_rooftops_2"},
        {"RooftopsNight", "skull_nighttime_1", "skull_nighttime_2"},
        {"UnderBridge", "skull_underthebridge_1", "skull_underthebridge_2"},
        {"GlassyCanopy", "skull_glasswaltz_1", "skull_glasswaltz_2"},
        {"NightmareCrest", "skull_nmc_1", "skull_nmc_2"},
        {"BathHouse", "skull_eliza_1_long", "skull_eliza_2"},
        {"BloodBath", "sg_bloody_intro_full", "sg_bloody_loop"},
        {"Gehenna", "sg_gehenna_1", "sg_gehenna_2"},
        {"Arena", "sg_arena_intro", "sg_arena_loop"},
        {"ArenaEmpty", "sg_emptyarena_intro", "sg_emptyarena_loop"},
        {"MART", "sg_train_intro", "sg_train_loop"},
        {"SoundStage", "sg_annie_1", "sg_annie_2"},
        {"Boardwalk", "SG_umbrella_intro", "SG_umbrella_loop"},
        {"BunnyBurrow", "BunnyBurrow_Intro", "BunnyBurrow_Loop"},
        {"HilgardCastle", "HilgardCastle_Intro", "HilgardCastle_Loop"},
        {"CastleNightmare", "HilgardCastleNightmare_Intro", "HilgardCastleNightmare_Loop"},
        {"EndThemeEN", "blankmusic", "skull_end_InJustAMomentsTime"},
        {"EndThemeJP", "blankmusic", "skull_end_HitomiNoKioku"},
    };
    for(const auto& row:rows)if(row.key==key){state.intro=row.intro;state.loop=row.loop;break;}
    return true;
}
}
