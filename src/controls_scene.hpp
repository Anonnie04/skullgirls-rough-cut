#pragma once
#include "combat_scene.hpp"
#include "original_credits_scene.hpp"

namespace skullgirls {
// Reuse the authored MediumOptions2P templates, IDs, glyph fonts and clips.
struct ControlsScene {
    CombatScene scene;
    bool single_view=false;
    explicit ControlsScene(const SpriteBytes& bytes,std::string_view view="MediumOptions2P"):
            scene(read_combat_scene(bytes,view)),single_view(view=="MediumOptions") {
        for (auto& [name, clip] : scene.animations) clip.native_timing = true;
    }
    void animate(CombatScene::Node& node, const std::string& name, float tick=0) const {
        const auto& clip = scene.animations.at(name);
        const auto apply = [&](auto&& self, CombatScene::Node& n)->void {
            n.transform = clip.sample(n, tick);
            for (auto& child : n.children) self(self, child);
        };
        apply(apply, node);
    }
    CombatScene::Node pane(unsigned side, unsigned tick, bool closing) const {
        const auto name = std::string(side ? "P2" : "P1");
        auto node = *scene.find(single_view?"Menu":name+"Menu");
        animate(node,"OnActivate");
        animate(node,name+"MenuIntro",float(scene.animations.at(name+"MenuIntro").frames-1));
        const auto clip=name+(closing?"MenuOutro":"MenuIntro");
        animate(node,clip,float(std::min(tick,scene.animations.at(clip).frames-1)));
        return node;
    }
    CombatScene::Node row(bool advance, bool selected, const std::string& label,
            const std::string& value, bool capture=false) const {
        const auto type=std::string(advance?"Adv":"Choice");
        auto node=*scene.find(advance?"AdvanceGRP":"ChoiceGRP");
        animate(node,type+"Setup");
        animate(node,type+(selected?"Select":"Deselect"));
        if(!advance) {
            animate(node,"HideLArrow");animate(node,"HideRArrow");
            if(capture)animate(node,"ChoiceHighlightOn",10);
            OriginalCreditsScene::label(node,"ChoiceOptTxt",value);
        }
        OriginalCreditsScene::label(node,advance?"AdvTxt":"ChoiceTxt",label);
        node.transform.x=node.transform.y=0;
        return node;
    }
};
} // namespace skullgirls
