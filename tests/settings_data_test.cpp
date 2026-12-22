#include "original_settings.hpp"
#include "audio_routes.hpp"
#include "combat_scene.hpp"
#include <iostream>
void check(bool ok,const char* text){if(!ok)throw std::runtime_error(text);}
int main(int argc,char** argv){if(argc<2)return 2;try{
 using namespace skullgirls;
 const auto wide=settings_viewport(1920,1080,75),tall=settings_viewport(1000,1000,75);
 check(wide.width==1440&&wide.height==810&&wide.x==240&&wide.y==135,"Native screen percent and centered widescreen viewport");
 check(tall.width==750&&tall.height==421.875f&&tall.x==125,"Native aspect fit on square display");
 check(settings_viewport(1280,720,1).width==896,"Native minimum screen percent clamp");
 // Binary32 values from the original FUN_005b4c70 wide-aspect arithmetic.
 // Reconstructing height from the fitted width rounds to 597.60003662109375.
 const auto ultrawide=settings_viewport(3441,720,83);
 check(ultrawide.width==1062.4000244140625f&&ultrawide.height==597.5999755859375f&&
       ultrawide.x==1189.300048828125f&&ultrawide.y==61.20001220703125f,
       "Original wide viewport preserves scale-before-aspect arithmetic");
 check(settings_viewport(1920,1080,101).height==1080,"Native maximum screen percent clamp");
 check(settings_language_code("Default","ja_JP")=="jp"&&settings_language_code("Default","fr_FR")=="fr"&&settings_language_code("Default","xx")=="en","Default language fallback");
 SettingsInputDelay<unsigned> delay;check(delay.sample(16,2)==0&&delay.sample(0,2)==0&&delay.sample(0,2)==16,"Short input taps survive delay");
 check(delay.sample(0,2)==0,"Delayed input edge is emitted once");delay.sample(32,2);delay.reset();check(delay.sample(0,2)==0,"Focus reset discards queued attacks");
 check(settings_offline_delay(6,true,2)==4&&settings_offline_delay(1,true,2)==0&&settings_offline_delay(6,false,2)==6,"Native online/offline delay subtraction");
 AudioPreferences p;p.original_settings["OPT_INT_MASTER_VOL"]="50";check(audio_master_gain(p)==.5f,"Percent master gain");
 p.original_settings["OPT_INT_MASTER_VOL"]="nan";check(audio_master_gain(p)==1,"Nonfinite saved master gain rejected");
 p.original_settings["OPT_STR_FOCUS_MUTE"]="Yes";check(audio_focus_muted(p,false)&&!audio_focus_muted(p,true),"Focus mute preserves focused audio");
 check(use_opponent_voices(p,1,1)&&!use_opponent_voices(p,0,1),"Default uses peer voice only for opponent actors");
 p.original_settings["OPT_STR_ONLINE_OPPONENT_VOICE_CHOICE"]="No";check(!use_opponent_voices(p,1,1),"No uses local voice preference for opponent");
 SpriteArchive ui(std::filesystem::path(argv[1])/"ui-win.gfs"),core(std::filesystem::path(argv[1])/"core.gfs");
 const auto scene=read_combat_scene(ui.read("ui/Win/InGame.gbs"));
 for(const auto* title:{"Tournament_Mode_On","Tournament_Mode_Off"}){
  const bool on=std::string(title)=="Tournament_Mode_On";
  const auto found=scene.animations.find(title);
  check(found!=scene.animations.end()&&found->second.tracks.size()==4,"Two group and two label tracks per tournament animation");
  for(unsigned side=1;side<=2;++side){
   const auto prefix="P"+std::to_string(side);
   const auto* group=scene.find(prefix+"_Match_Win_GRP");
   const auto* tag=scene.find(prefix+" Gamertag");
   check(group&&tag&&found->second.tracks.count(group->id)&&found->second.tracks.count(tag->id),"Both HUD nodes are animated");
   const auto win_y=found->second.sample(*group,1).y;
   const auto tag_y=found->second.sample(*tag,1).y;
   check(on?win_y>120:win_y<6,"Native tournament win-label placement");
   check(std::abs(tag_y-(on?17.34f:128.1111f))<0.01f,"Native tournament gamertag placement");
  }
 }
 const auto en=core.read("core/localization/en_loc.json");
 for(const auto* code:{"en","jp","es","de","fr","it","pt"}){
  const auto bytes=core.read("core/localization/"+std::string(code)+"_loc.json");SettingsLocalization localization;
  localization.load(std::string(bytes.begin(),bytes.end()),std::string(en.begin(),en.end()));
  check(!localization.text("MasterVolume","").empty()&&localization.by_key.size()>100,"Installed localization parsed and available");
 }
 std::cout<<"Native viewport, localization, input delay, mute, opponent routing and tournament asset checks passed\n";return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
