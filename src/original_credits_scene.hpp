#pragma once
#include "original_credits.hpp"
#include "combat_scene.hpp"

namespace skullgirls {
struct OriginalCreditsCodepoint {unsigned code=0xffffffffu;int consumed=0;};
// FUN_006b7150 and its 256-byte lead-length table DAT_00759138. This is the
// bounded variant; the native unbounded caller's trailing NUL also fails a
// truncated multibyte sequence. Noncharacters are rejected by the original.
inline OriginalCreditsCodepoint original_credits_codepoint(std::string_view bytes) {
    if(bytes.empty())return {};
    const auto lead=static_cast<unsigned char>(bytes[0]);
    const unsigned count=lead<128?1:lead<192?0:lead<224?2:lead<240?3:lead<248?4:0;
    if(!count||count>bytes.size())return {0xffffffffu,-3};
    for(unsigned i=1;i<count;++i)if((static_cast<unsigned char>(bytes[i])&0xc0)!=0x80)return {0xffffffffu,-3};
    unsigned code=lead;
    if(count>1) {
        code&=count==2?31u:count==3?15u:7u;
        for(unsigned i=1;i<count;++i)code=code*64+(static_cast<unsigned char>(bytes[i])&63u);
        if((count==2&&code<0x80)||(count==3&&(code<0x800||(code>0xd7ff&&code<0xe000)||(code-0xfdd0<0x20)))||
           (count==4&&(code<0x10000||code>0x10ffff)))return {0xffffffffu,-3};
    }
    if((code&0xffffu)>=0xfffe)return {0xffffffffu,-3};
    return {code,int(count)};
}
// FUN_006ab250 stops on NUL or the first decoder failure. Keep non-BMP values
// as one codepoint on Windows as well as Linux (no UTF-16 surrogate splitting).
inline std::u32string original_credits_text(std::string_view bytes) {
    std::u32string result;
    while(!bytes.empty()) {
        const auto next=original_credits_codepoint(bytes);
        if(next.consumed<=0||!next.code)break;
        result.push_back(char32_t(next.code));bytes.remove_prefix(std::size_t(next.consumed));
    }
    return result;
}
struct OriginalCreditsToken {unsigned code;bool named;};
// FUN_006b5bd0: UTF-32 input here is the result of its UTF-8 decoding call.
// Named keys use the first four low bytes, padded on the right. A backslash
// escapes exactly one codepoint; unknown normal/named entries use '?'.
inline std::vector<OriginalCreditsToken> original_credits_tokens(
        const CombatScene::Font& font,const std::u32string& text,bool literal=false) {
    std::vector<OriginalCreditsToken> result;
    bool escaped=false;
    for(std::size_t at=0;at<text.size()&&text[at];++at) {
        unsigned code=unsigned(text[at]);
        if(!escaped) {
            if(code=='\\'){escaped=true;continue;}
            if(code=='\r')continue;
            if(code=='\n'){result.push_back({code,false});continue;}
            if(code=='{'&&!literal) {
                unsigned key=0;int shift=24;
                for(++at;at<text.size()&&text[at]&&text[at]!='}';++at) {
                    if(shift>=0){key|=(unsigned(text[at])&255u)<<shift;shift-=8;}
                }
                if(font.named_glyphs.count(key)){result.push_back({key,true});escaped=false;continue;}
                code='?';
            }
        }
        if(!font.glyphs.count(code))code='?';
        if(font.glyphs.count(code))result.push_back({code,false});
        escaped=false;
    }
    return result;
}
struct OriginalCreditsGlyphQuad {
    const CombatScene::Glyph* glyph;
    float x,y,width,height;
};
// Single-line path used by the credits templates. Copied from Otter's
// FUN_006b5d60 (spacing and bounds), FUN_006b6ae0 (integer shrink-to-fit),
// FUN_006b6a30 (block height), and FUN_006b51a0 (alignment). In particular,
// spaces use line_height/3, named glyphs start at y=0, and fitting alters
// horizontal integer glyph edges, not the vertical scale.
inline std::vector<OriginalCreditsGlyphQuad> original_credits_glyphs(
        const CombatScene::Node& node,const CombatScene::Font& font,const std::u32string& text) {
    struct Bounds {const CombatScene::Glyph* glyph;int left,right,top,bottom;};
    std::vector<Bounds> bounds;
    int cursor=0,extent=0;
    for(const auto& token:original_credits_tokens(font,text)) {
        const CombatScene::Glyph* glyph=nullptr;const bool named=token.named;
        if(!named) {
            if(token.code==' '){cursor+=font.line_height/3+node.text_tracking;continue;}
            if(token.code=='\t'){cursor+=font.line_height*2-cursor%(font.line_height*2)+node.text_tracking;continue;}
            const auto found=font.glyphs.find(token.code);
            if(found==font.glyphs.end())continue;
            glyph=&found->second;
        }else glyph=&font.named_glyphs.at(token.code);
        const int left=cursor+(named?0:glyph->bearing),right=left+int(glyph->width);
        const int top=named?0:font.top-glyph->top-1;
        bounds.push_back({glyph,left,right,top,top+int(glyph->height)});
        extent=std::max(extent,right);cursor+=glyph->advance+node.text_tracking;
    }
    if(bounds.empty())return {};
    const float sx=node.text_scale_x<=0?.01f:node.text_scale_x,sy=node.text_scale_y<=0?.01f:node.text_scale_y;
    const float scaled_extent=float(extent)*sx;
    if(node.text_fit==2||(node.text_fit==3&&scaled_extent>node.transform.width)) {
        const int first=bounds.front().left;
        for(auto& quad:bounds) {
            quad.left=int(float(quad.left-first)*(node.transform.width/scaled_extent));
            quad.right=int(float(quad.right-first)*(node.transform.width/scaled_extent));
        }
    }
    int left=0,right=0;for(const auto& quad:bounds){left=std::min(left,quad.left);right=std::max(right,quad.right);}
    const float width=float(right-left)*sx;
    const float height=float(int(float(font.line_height)*sy));
    const float x=node.alignment==1?(node.transform.width-width)*.5f:node.alignment==2?node.transform.width-width:0;
    const float y=node.vertical_alignment==1?(node.transform.height-height)*.5f:node.vertical_alignment==2?node.transform.height-height:0;
    std::vector<OriginalCreditsGlyphQuad> result;
    for(const auto& quad:bounds)result.push_back({quad.glyph,x+quad.left*sx,y+quad.top*sy,float(quad.right-quad.left)*sx,float(quad.bottom-quad.top)*sy});
    return result;
}
enum class CreditsStartAction { none, load_catalog, rotate_pages };
// Otter animation-start functor, FUN_0060b3d0. Resuming a paused or accelerated
// timeline must not consume the next page; the initial page always advances.
inline CreditsStartAction original_credits_started(int message,int scroll_handle,
        unsigned next_page,bool accelerated,bool& paused) {
    if(message==-0x10000000)return CreditsStartAction::load_catalog;
    if(message==scroll_handle) {
        if((!accelerated&&!paused)||next_page==0)return CreditsStartAction::rotate_pages;
        paused=false;
    }
    return CreditsStartAction::none;
}
// Otter animation-completion functor, FUN_0060da60.
inline int original_credits_fade_completed(int message,int fade_handle) {
    return message==fade_handle?-1:fade_handle;
}
enum class CreditsCompletionAction { none, start_fade_and_scroll, restart_scroll, leave };
// FUN_006b1d30 forward/default-end range: the public start argument is
// one-based, with zero selecting the default. FUN_006b16f0 returns the
// stored end frame (frame_count - 1), not the number of authored frames.
inline float original_credits_start_frame(unsigned frame_count,unsigned requested) {
    if(!frame_count)throw std::runtime_error("Empty original credits timeline");
    return requested?std::min(float(requested-1),float(frame_count)-1.f):0.f;
}
// FUN_0060b410. The activation sentinel is accepted once; unrelated animation
// completions cannot advance the catalog or leave the handler.
inline CreditsCompletionAction original_credits_completed(int message,int scroll_handle,
        unsigned next_page,unsigned page_count,unsigned& phase) {
    if(message==-0x10000000) {
        if(phase)return CreditsCompletionAction::none;
        phase=1;return CreditsCompletionAction::start_fade_and_scroll;
    }
    if(message!=scroll_handle)return CreditsCompletionAction::none;
    return next_page>=page_count?CreditsCompletionAction::leave:CreditsCompletionAction::restart_scroll;
}
// Platform-independent lifetime adapter for the recovered credits handler.
// Page rotation: FUN_0060c3b0; pause: FUN_0060bfc0; held-action step:
// FUN_0060ae10. Animation handles remain distinct across cancellation/restart.
struct OriginalCreditsPlayback {
    static constexpr std::size_t absent=std::size_t(-1);
    std::vector<OriginalCreditsPage> pages;
    std::size_t current=absent,upcoming=absent;
    unsigned next_page=0,phase=0,duration=0;
    int scroll_handle=-1,serial=0,saved_frame=0;
    float frame=0;
    bool paused=false,accelerated=false;
    OriginalCreditsPlayback(std::vector<OriginalCreditsPage> catalog,unsigned frames)
        :pages(std::move(catalog)),duration(frames) {
        if(pages.empty()||!duration)throw std::runtime_error("Empty original credits catalog or timeline");
        completed(-0x10000000);
    }
    void rotate() {
        if(next_page<pages.size()) {
            current=next_page==0?0:upcoming;
            ++next_page;
        }
        upcoming=next_page<pages.size()?next_page:absent;
    }
    void start(unsigned at) {
        frame=original_credits_start_frame(duration,at);scroll_handle=++serial;
        if(original_credits_started(scroll_handle,scroll_handle,next_page,accelerated,paused)==CreditsStartAction::rotate_pages)rotate();
    }
    void completed(int message) {
        const auto action=original_credits_completed(message,scroll_handle,next_page,unsigned(pages.size()),phase);
        if(action==CreditsCompletionAction::start_fade_and_scroll||action==CreditsCompletionAction::restart_scroll)start(0);
        else if(action==CreditsCompletionAction::leave)phase=2;
    }
    void toggle_pause() {
        if(phase!=1)return;
        if(!paused){saved_frame=int(frame);scroll_handle=0;paused=true;}
        else start(unsigned(saved_frame)); // The original start functor clears pause.
    }
    void cancel() {if(paused)toggle_pause();else phase=2;}
    void held_action(bool held) {
        if(phase!=1)return;
        if(!held){accelerated=false;return;}
        if(!paused)accelerated=true;
        else toggle_pause();
        if(!accelerated)return;
        auto target=int(frame)+10;
        // Native comparison is strict: exactly duration is not wrapped here.
        if(int(duration)-1<target) {
            if(next_page>=pages.size())return;
            rotate();target=duration>1?target%(int(duration)-1):0;
        }
        scroll_handle=-1;start(unsigned(target));
    }
    void tick() {
        if(phase!=1||paused)return;
        frame+=1;
        // FUN_006b2c00 completes strictly after the end frame, then clamps
        // the sampled pose before delivering the completion callback.
        if(frame>float(duration)-1.f){frame=float(duration)-1.f;completed(scroll_handle);}
    }
};
// Copies the page/row setup and position propagation from FUN_0060b8a0 and
// FUN_0060be10. FUN_006ae310 sums parent translations (not bounding-box centers).
class OriginalCreditsScene {
public:
    CombatScene scene;
    explicit OriginalCreditsScene(const SpriteBytes& bytes):scene(read_combat_scene(bytes,"Credits")) {}

    static CombatScene::Node* find(CombatScene::Node& root,const std::string& name) {
        if(root.name==name)return &root;
        for(auto& child:root.children)if(auto* result=find(child,name))return result;
        return nullptr;
    }
    static bool position(const CombatScene::Node& root,const std::string& name,
                         float x,float y,std::array<float,2>& result) {
        x+=root.transform.x;y+=root.transform.y;
        if(root.name==name){result={x,y};return true;}
        for(const auto& child:root.children)if(position(child,name,x,y,result))return true;
        return false;
    }
    CombatScene::Node setup(const std::string& group,const std::string& animation) const {
        const auto* source=scene.find(group);
        const auto clip=scene.animations.find(animation);
        if(!source||clip==scene.animations.end())throw std::runtime_error("Missing original credits template: "+group);
        auto result=*source;
        const auto apply=[&](auto&& self,CombatScene::Node& node)->void {
            node.transform=clip->second.sample(node,0);
            for(auto& child:node.children)self(self,child);
        };
        apply(apply,result);
        return result;
    }
    static void label(CombatScene::Node& root,const std::string& name,const std::string& text) {
        auto* node=find(root,name);
        if(!node)throw std::runtime_error("Missing original credits label: "+name);
        node->text=text;
    }
    CombatScene::Node page(const OriginalCreditsPage& page,unsigned image_texture=0) const {
        static const std::map<std::string,std::pair<std::string,std::string>> layouts{
            {"Intro",{"CreditsIntroGRP","IntroSetup"}},
            {"AllText",{"CreditsAllTextGRP","AllTextSetup"}},
            {"TopImage",{"CreditsHorizontalTopGRP","HorizontalTopSetup"}},
            {"RightImage",{"CreditsVerticalRightGRP","VerticalRightSetup"}},
            {"LeftImage",{"CreditsVerticalLeftGRP","VerticalLeftSetup"}},
            {"BottomImage",{"CreditsHorizontalBottomGRP","HorizontalBottomSetup"}}};
        const auto& layout=layouts.at(page.layout);
        auto result=setup(layout.first,layout.second);
        // The native handler moves the root from its offscreen template to a
        // live CreditsGRP position. Keep local child coordinates unchanged.
        result.transform.x=result.transform.y=0;
        if(image_texture) {
            auto* image=find(result,"Image");
            if(!image)throw std::runtime_error("Credits layout has no image slot");
            image->texture=image_texture;
        }
        const auto capacity=original_credits_capacity(page.layout);
        std::vector<CombatScene::Node> rows;
        std::size_t slot=1,occupied=0;
        for(std::size_t i=0;i<page.rows.size()&&i<capacity;++i) {
            const auto& credit=page.rows[i];
            if(credit.kind!=CreditKind::blank) {
                auto row=credit.kind==CreditKind::header?setup("HeaderGRP","HeaderSetup"):
                    credit.kind==CreditKind::paired?setup("CreditGRP","CreditSetup"):
                    setup("CenteredGRP","CenteredSetup");
                std::array<float,2> point{};
                if(!position(result,"Slot"+std::to_string(slot),0,0,point))
                    throw std::runtime_error("Missing original credits display slot");
                row.transform.x=point[0];row.transform.y=point[1];
                if(credit.kind==CreditKind::header)label(row,"HeaderTxt",credit.text);
                else if(credit.kind==CreditKind::paired) {
                    label(row,"TitleTxt",credit.role);label(row,"NameTxt",credit.text);
                } else label(row,"CenteredTxt",credit.text);
                rows.push_back(std::move(row));
            }
            if(credit.kind==CreditKind::header) {
                ++slot;++occupied;
                if(occupied==capacity)break;
            }
            ++slot;++occupied;
        }
        for(auto& row:rows)result.children.push_back(std::move(row));
        return result;
    }
    // FUN_0060be10 copies the live scroll group's world position onto the
    // prepared page. Two pages coexist during the authored scroll.
    std::array<float,2> page_position(unsigned slot,float frame) const {
        if(slot>2)throw std::runtime_error("Invalid credits page slot");
        const auto* scroll=scene.find("CreditsScrollGRP");
        if(!scroll)throw std::runtime_error("Missing original credits scroll group");
        auto root=*scroll;
        root.transform=scene.animations.at("CreditsScroll").sample(*scroll,frame);
        std::array<float,2> result{};
        if(!position(root,"CreditsGRP"+std::to_string(slot),0,0,result))
            throw std::runtime_error("Missing original live credits group");
        return result;
    }
};
}
