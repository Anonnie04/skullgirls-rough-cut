#include "original_controls_context.hpp"
#include <iostream>
#include <stdexcept>
#include <iomanip>
int main(int argc,char**argv)try{
 if(argc>1&&std::string(argv[1])=="--compare"){
  int mode,submode,owner,kind;
  while(std::cin>>mode>>submode>>owner>>kind){
   const auto c=skullgirls::original_controls_context(mode,submode,owner,kind);
   std::cout<<std::quoted(c.config)<<' '<<std::quoted(c.asset)<<' '<<std::quoted(c.view)<<' '
    <<c.kind<<' '<<c.first_player<<' '<<c.panes<<' '<<c.activated[0]<<' '<<c.activated[1]<<'\n';
  }return 0;
 }
 const auto check=[](bool value){if(!value)throw std::runtime_error("Original Controls context mismatch");};
 const auto help=skullgirls::original_controls_context(1,5,1);
 check(help.asset=="Options.gbs"&&help.panes==2&&help.first_player==0);
 const auto selection=skullgirls::original_controls_context(2,5,1);
 check(selection.view=="MediumOptions"&&selection.panes==1&&selection.first_player==1);
 const auto game=skullgirls::original_controls_context(4,5,1);
 check(game.asset=="InGame.gbs"&&game.view=="MediumOptions2P"&&game.first_player==1&&game.panes==1);
 const auto both=skullgirls::original_controls_context(4,7,0,16);
 check(both.panes==2&&both.kind==15&&!both.activated[0]&&both.activated[1]);
 std::cout<<"Original Controls context tests passed\n";
}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}
