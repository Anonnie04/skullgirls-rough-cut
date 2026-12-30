#pragma once

#include "original_ui_text.hpp"

namespace skullgirls {

// The shot timeline, dialogue overlay and portrait slots have separate clocks.
// Never change a shot's waiting state or replay its events to animate the panel.
struct StoryDialogue {
    CombatScene scene;
    unsigned body_font=0,header_font=0;

    StoryDialogue(const SpriteBytes& bytes,bool japanese)
        :scene(read_combat_scene(bytes,"CutsceneGeneral2013")) {
        const auto font_id=[&](std::string name) {
            if(japanese)name+="_JP";
            for(const auto& [id,font]:scene.fonts)if(font.name==name)return id;
            throw std::runtime_error("Missing story font "+name);
        };
        body_font=font_id("Dialogue Text");
        header_font=font_id("Cutscene Text");
        // Only load the overlay. The editor also contains reference labels,
        // empty slots for shot textures, and a pair of language helpers.
        auto& roots=scene.nodes;
        roots.erase(std::remove_if(roots.begin(),roots.end(),[](const auto& root){
            return root.name!="DialogueGroup" && root.name!="CineDialogueGroup" && root.name!="Dialogue_Arrow";
        }),roots.end());
        const auto fonts=[&](auto&& self,auto& nodes)->void {
            for(auto& n:nodes) {
                if(n.font)n.font=n.name.find("Header")!=std::string::npos?header_font:body_font;
                self(self,n.children);
            }
        };
        fonts(fonts,roots);
        for(const auto* name:{"DialogueGroup","CineDialogueGroup","Dialogue_Arrow",
                              "DialogueLabel","CineDialogueLabel","LeftHeaderLabel","RightHeaderLabel",
                              "CineLeftHeaderLabel","CineRightHeaderLabel"})
            if(!scene.find(name))throw std::runtime_error(std::string("Missing story overlay ")+name);
    }

    // The editor's cinematic box holds one line. Several installed captions
    // contain explicit newlines. Measure without truncation and use the space
    // between the nameplate and the bottom of the frame before shrinking.
    void fit(CombatScene::Node& label,bool cine) const {
        const auto& font=scene.fonts.at(label.font);
        auto& t=label.transform;
        const auto tokens=original_credits_tokens(font,original_credits_text(label.text));
        const float max_height=cine?69.f:136.f;
        const float authored_y=t.y;
        const int tracking=label.text_tracking;
        // Leave the lower right corner clear for the animated arrow.
        if(!cine)t.width=std::min(t.width,964.f);
        for(unsigned i=0;i<=24;++i) {
            const float scale=1.f-float(i)*.025f;
            const float leading=cine?.08f:(i?.12f:label.text_leading);
            const auto layout=original_text_layout(font,tokens,t.width/scale,100000.f,leading,
                                                   tracking,0,font.name.find("_JP")!=std::string::npos);
            float bottom=0;
            for(const auto& line:layout.lines)for(const auto& g:line.glyphs)
                bottom=std::max(bottom,g.bottom*scale);
            if((bottom>max_height||layout.extent*scale>t.width)&&i<24)continue;
            label.text_scale_x=scale;label.text_scale_y=scale;label.text_leading=leading;
            // original_text_layout breaks on equality with the line boundary.
            t.height=std::max(t.height,bottom+font.line_height*scale+1);
            if(cine)t.y=std::min(authored_y,715.f-bottom);
            return;
        }
    }

    CombatScene::Node panel(bool cine,bool right,const std::string& speaker,const std::string& text,
                             unsigned panel_tick,unsigned speaker_tick,unsigned text_tick) const {
        const std::string prefix=cine?"Cine":"";
        auto root=*scene.find(prefix+"DialogueGroup");
        const auto& base=scene.animations.at(prefix+"DialogueIntro");
        const auto& header=scene.animations.at(prefix+(right?"EnableRightHeader":"EnableLeftHeader"));
        const auto& words=scene.animations.at(prefix+"TextOn");
        const auto set=[&](auto&& self,auto& n)->void {
            if(n.name==prefix+(right?"LeftHeaderGroup":"RightHeaderGroup")||
               (speaker.empty()&&n.name.find("HeaderGroup")!=std::string::npos)) {
                n.transform.opacity=0;
                return;
            }
            if(n.name.find("Header")!=std::string::npos) {
                n.transform=header.sample(n,float(speaker_tick));
                if(n.font)n.text=speaker;
            } else if(n.font) {
                n.transform=words.sample(n,float(text_tick));
                n.text=text;
                fit(n,cine);
            } else n.transform=base.sample(n,float(panel_tick));
            for(auto& child:n.children)self(self,child);
        };
        set(set,root);
        return root;
    }
    CombatScene::Node arrow(bool cine,unsigned tick) const {
        auto root=*scene.find("Dialogue_Arrow");
        const auto& clip=scene.animations.at(cine?"CineDialogueArrowAnimate":"DialogueArrowAnimate");
        const float frame=float(tick%std::max(1u,clip.frames));
        root.transform=clip.sample(root,frame);
        for(auto& child:root.children)child.transform=clip.sample(child,frame);
        return root;
    }
};
}
