#pragma once
#include <array>
#include <map>
#include <string>
#include <utility>

namespace skullgirls {
// 005B2470 when the game manager's paused flag is nonzero. Its later branch
// for main-menu rule/language/voice defaults is deliberately a separate scope.
inline constexpr std::array<std::pair<const char*,const char*>,10> original_ingame_defaults{{
    {"OPT_INT_MASTER_VOL","100"},{"OPT_STR_FOCUS_MUTE","No"},{"OPT_INT_MUSIC","100"},
    {"OPT_INT_EFFECTS","100"},{"OPT_INT_VOICE","100"},{"OPT_INT_VOICECHAT","100"},
    {"OPT_STR_UI_SAFE_ZONE","Full"},{"OPT_INT_SCREEN_SIZE","100"},
    {"OPT_INT_OFFLINE_FRAME_DELAY","0"},{"OPT_STR_TOURNEY_HUD","Off"}
}};
inline void original_restore_ingame_settings(std::map<std::string,std::string>& settings) {
    for(const auto& [key,value]:original_ingame_defaults)settings[key]=value;
}
} // namespace skullgirls
