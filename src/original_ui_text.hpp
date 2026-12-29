#pragma once
#include "original_credits_scene.hpp"

namespace skullgirls {
struct OriginalTextBounds {
    const CombatScene::Glyph* glyph;
    int left,right,top,bottom;
};
struct OriginalTextLine { std::vector<OriginalTextBounds> glyphs; int baseline=0; };
struct OriginalTextLayout { std::vector<OriginalTextLine> lines; int extent=0; };

// 006B5D60: word/character wrapping, explicit newlines and the strict height
// boundary. The caller has already tokenized text through 006B5BD0. The _JP
// font-name suffix enables character wrapping in constructor 006B4FD0.
inline OriginalTextLayout original_text_layout(const CombatScene::Font& font,
        const std::vector<OriginalCreditsToken>& tokens,float width,float height,
        float leading,int tracking,unsigned fit,bool characters) {
    OriginalTextLayout result;
    OriginalTextLine line;
    int cursor=0,y=0;
    const int step=font.line_height+int(float(font.line_height)*leading);
    const auto glyph=[&](const auto& token)->const CombatScene::Glyph& {
        return token.named?font.named_glyphs.at(token.code):font.glyphs.at(token.code);
    };
    const auto flush=[&]{if(!line.glyphs.empty())result.lines.push_back(std::move(line));line={};};
    const auto newline=[&]{y+=step;cursor=0;flush();line.baseline=y;return height<=float(y+font.line_height);};
    for(std::size_t at=0;at<tokens.size();) {
        std::size_t count=0;
        for(std::size_t end=at;end<tokens.size();++end) {
            const auto& token=tokens[end];
            if(token.named||token.code=='\r'||token.code=='\n'||token.code==' '||token.code=='\t'||characters) {
                if(end==at)count=1;
                break;
            }
            ++count;
        }
        const auto& first=tokens[at];
        if(!first.named&&first.code=='\n') {if(newline())return result;++at;continue;}
        const bool space=!first.named&&(first.code==' '||first.code=='\t');
        int advance=0;
        if(space)advance=(first.code==' '?font.line_height/3:font.line_height*2-cursor%(font.line_height*2))+tracking;
        else for(std::size_t index=0;index<count;++index) {
            if(index){const auto& previous=glyph(tokens[at+index-1]);advance+=previous.advance-int(previous.width)+tracking;}
            const auto& current=glyph(tokens[at+index]);advance+=current.bearing+int(current.width);
        }
        if(fit==0&&cursor!=0&&width<float(cursor+advance)) {
            if(newline())return result;
            if(space)advance=0;
        }
        if(space)cursor+=advance;
        else for(std::size_t index=0;index<count;++index) {
            const auto& token=tokens[at+index];const auto& g=glyph(token);
            const int left=cursor+(token.named?0:g.bearing),right=left+int(g.width);
            const int top=y+(token.named?0:font.top-g.top-1);
            line.glyphs.push_back({&g,left,right,top,top+int(g.height)});
            result.extent=std::max(result.extent,right);cursor+=g.advance+tracking;
        }
        at+=count;
    }
    flush();return result;
}

// 006B6AE0 fitting, 006B6A30 block height and 006B51A0 per-line alignment.
// Modes 0..3 are supported here; the original mode-4 ellipsis remains separate.
inline std::vector<OriginalCreditsGlyphQuad> original_ui_glyphs(
        const CombatScene::Node& node,const CombatScene::Font& font,const std::u32string& text) {
    const float sx=node.text_scale_x<=0?.01f:node.text_scale_x,sy=node.text_scale_y<=0?.01f:node.text_scale_y;
    const bool characters=font.name.size()>3&&font.name.compare(font.name.size()-3,3,"_JP")==0;
    auto layout=original_text_layout(font,original_credits_tokens(font,text),node.transform.width/sx,
        node.transform.height/sy,node.text_leading,node.text_tracking,node.text_fit,characters);
    const float extent=float(layout.extent)*sx;
    if(extent!=0&&(node.text_fit==2||(node.text_fit==3&&extent>node.transform.width)))
        for(auto& line:layout.lines) {
            const int first=line.glyphs.front().left;
            for(auto& quad:line.glyphs) {
                quad.left=int(float(quad.left-first)*(node.transform.width/extent));
                quad.right=int(float(quad.right-first)*(node.transform.width/extent));
            }
        }
    int baseline=0;for(const auto& line:layout.lines)baseline=std::max(baseline,line.baseline);
    const float height=float(int(float(baseline+font.line_height)*sy));
    const float y=node.vertical_alignment==1?(node.transform.height-height)*.5f:node.vertical_alignment==2?node.transform.height-height:0;
    std::vector<OriginalCreditsGlyphQuad> result;
    for(const auto& line:layout.lines) {
        int left=0,right=0;for(const auto& quad:line.glyphs){left=std::min(left,quad.left);right=std::max(right,quad.right);}
        const float width=float(right-left)*sx;
        const float x=node.alignment==1?(node.transform.width-width)*.5f:node.alignment==2?node.transform.width-width:0;
        for(const auto& quad:line.glyphs)result.push_back({quad.glyph,x+quad.left*sx,y+quad.top*sy,float(quad.right-quad.left)*sx,float(quad.bottom-quad.top)*sy});
    }
    return result;
}
}
