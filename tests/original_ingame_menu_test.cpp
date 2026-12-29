#include "original_ingame_help.hpp"
#include "original_ingame_settings.hpp"
#include <iostream>
#include <iomanip>
#include <stdexcept>

int main(int argc,char**argv)try{
 if(argc>1&&std::string(argv[1])=="--compare"){
  char kind;
  while(std::cin>>kind){
   if(kind=='S'){
    skullgirls::OriginalHelpState s;int active,assignment,connected,activity,accept,cancel,animation;
    std::cin>>active>>s.phase>>s.owner>>assignment>>connected>>activity>>accept>>cancel>>s.exit_animation>>animation;
    s.active=active!=0;
    const auto close=skullgirls::original_help_step(s,assignment,connected!=0,activity!=0,std::uint8_t(accept),std::uint8_t(cancel),animation);
    std::cout<<s.phase<<' '<<s.exit_animation<<' '<<close<<'\n';
   }else if(kind=='C'){
    skullgirls::OriginalHelpState s;int event;std::cin>>s.exit_animation>>event;
    std::cout<<skullgirls::original_help_animation_finished(s,event)<<'\n';
   }else if(kind=='L'){
    for(const auto& [name,key]:skullgirls::original_help_labels)std::cout<<std::quoted(name)<<' '<<std::quoted(key)<<' ';
    std::cout<<'\n';
   }else if(kind=='D'){
    std::map<std::string,std::string> settings;unsigned count;std::cin>>count;
    for(unsigned i=0;i<count;++i){std::string key,value;std::cin>>std::quoted(key)>>std::quoted(value);settings[key]=value;}
    skullgirls::original_restore_ingame_settings(settings);
    for(const auto& [key,value]:settings)std::cout<<std::quoted(key)<<' '<<std::quoted(value)<<' ';
    std::cout<<'\n';
   }else throw std::runtime_error("Unknown comparison command");
  }return 0;
 }
 const auto check=[](bool value){if(!value)throw std::runtime_error("Original in-game menu mismatch");};
 skullgirls::OriginalHelpState s{true,0,1,-1};
 check(!skullgirls::original_help_step(s,0,true,true,0,4,91)&&s.phase==0);
 check(!skullgirls::original_help_step(s,0,true,false,4,4,91)&&s.phase==1);
 check(skullgirls::original_help_step(s,0,true,false,4,0,91)&&s.phase==2);
 check(!skullgirls::original_help_animation_finished(s,90)&&skullgirls::original_help_animation_finished(s,91));
 std::map<std::string,std::string> settings{{"OPT_INT_MASTER_VOL","12"},{"OPT_INT_NUM_ROUNDS","7"},{"OPT_STR_GAME_LANGUAGE","Spanish"}};
 skullgirls::original_restore_ingame_settings(settings);
 check(settings.at("OPT_INT_MASTER_VOL")=="100"&&settings.at("OPT_INT_NUM_ROUNDS")=="7"&&settings.at("OPT_STR_GAME_LANGUAGE")=="Spanish");
 std::cout<<"Original in-game Help and settings tests passed\n";
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}
