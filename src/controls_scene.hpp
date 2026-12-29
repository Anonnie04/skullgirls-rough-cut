#pragma once
#include "combat_scene.hpp"
#include "original_credits_scene.hpp"

namespace skullgirls {
// Reuse the authored MediumOptions2P templates, IDs, glyph fonts and clips.
struct ControlsScene {
    CombatScene scene;
    explicit ControlsScene(const SpriteBytes& bytes):scene(read_combat_scene(bytes,"MediumOptions2P")) {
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
        auto node = *scene.find(name+"Menu");
        animate(node,"OnActivate");
        animate(node,name+"MenuIntro",5);
        animate(node,name+(closing?"MenuOutro":"MenuIntro"),float(std::min(tick,5u)));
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
