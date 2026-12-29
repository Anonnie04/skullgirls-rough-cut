#pragma once
#include <array>
#include <string>

namespace skullgirls {
struct OriginalControlsContext {
    std::string config="buttonconfigCOMP_Desktop.ini",asset,view;
    int kind=15,first_player=0;
    unsigned panes=2;
    std::array<bool,2> activated{true,false};
};
// Context decisions and pane activation from 006832A0. Container allocation,
// scene construction and option lookup are supplied by the enclosing host.
inline OriginalControlsContext original_controls_context(int mode,int submode,
        int menu_owner=-1,int kind=15) {
    OriginalControlsContext result;
    result.kind=(kind==16||kind==17)?15:kind;
    result.activated={kind!=16,kind==16||kind==17};
    result.asset=mode==1||mode==2?"Options.gbs":"InGame.gbs";
    const bool both=mode==1||(mode==2?(submode==0||submode==1):
        (submode==0||submode==1||submode==7));
    result.view=mode==2&&!both?"MediumOptions":"MediumOptions2P";
    result.panes=both?2:1;
    result.first_player=both?0:menu_owner==-1?0:menu_owner;
    if(!both)result.activated[1]=false;
    return result;
}
} // namespace skullgirls
