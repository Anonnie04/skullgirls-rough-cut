#include "original_credits.hpp"
#include "original_credits_scene.hpp"
#include "sprite_asset.hpp"
#include <iostream>

void check(bool ok,const char* message) { if(!ok)throw std::runtime_error(message); }
int main(int argc,char** argv) { try {
    using namespace skullgirls;
    const char* layouts[]={"Intro","AllText","TopImage","RightImage","LeftImage","BottomImage"};
    if(argc>1&&std::string(argv[1])=="--start-frames") {
        for(unsigned frames:{1u,2u,30u,594u})for(unsigned requested:{0u,1u,2u,29u,30u,31u,87u,593u,594u,595u,0xffffffffu})
            std::cout<<frames<<' '<<requested<<' '<<original_credits_start_frame(frames,requested)<<' '<<float(frames)-1.f<<'\n';
        return 0;
    }
    if(argc>1&&std::string(argv[1])=="--utf8") {
        std::vector<std::string> samples;
        for(unsigned byte=0;byte<256;++byte)samples.push_back(std::string(1,char(byte)));
        for(const auto* encoded:{"c080","c280","dfbf","e08080","e0a080","ed9fbf","eda080","efb790","efb7af","efb7b0","efbfbd","efbfbe","efbfbf","f0808080","f0908080","f09f9880","f48fbfbd","f48fbfbe","f48fbfbf","f4908080","f5808080","e04180","f0904180","f0908041"}) {
            std::string bytes;const std::string hex=encoded;
            for(std::size_t i=0;i<hex.size();i+=2)bytes.push_back(char(std::stoul(hex.substr(i,2),nullptr,16)));
            samples.push_back(bytes);
        }
        for(std::size_t index=0;index<samples.size();++index)for(std::size_t limit=0;limit<=samples[index].size();++limit) {
            const auto result=original_credits_codepoint(std::string_view(samples[index]).substr(0,limit));
            std::cout<<index<<' '<<limit<<' ';
            for(unsigned char byte:samples[index])std::cout<<unsigned(byte)<<',';
            std::cout<<' '<<result.consumed<<' '<<result.code<<'\n';
        }
        return 0;
    }
    if(argc>1&&std::string(argv[1])=="--tokens") {
        const std::vector<std::u32string> samples={U"",U"ABC",U"?",U"\u2603",U"\u3042",U"{star}",U"{starExtra}",U"{star",U"{a}",U"{ab}",U"{abcd}",U"{unknown}",U"{}",U"{",U"}",U"A {star} B",U"\\{star}",U"\\\\",U"\\",U"A\rB",U"A\nB",U"\\\n",U"\\\r",U"\t",U"{\u0161tar}",std::u32string(U"A\0B",3)};
        for(bool literal:{false,true})for(bool fallback:{false,true}) {
            CombatScene::Font font;
            for(unsigned code=32;code<127;++code)if(code!='?'||fallback)font.glyphs.emplace(code,CombatScene::Glyph{});
            font.glyphs.emplace(0x3042,CombatScene::Glyph{});
            for(unsigned code:{0x73746172u,0x61000000u,0x61620000u,0x61626364u})font.named_glyphs.emplace(code,CombatScene::Glyph{});
            for(std::size_t i=0;i<samples.size();++i) {
                std::cout<<i<<' '<<literal<<' '<<fallback<<' ';
                if(samples[i].empty())std::cout<<'-';
                else for(auto code:samples[i])std::cout<<unsigned(code)<<',';
                std::cout<<' ';
                const auto tokens=original_credits_tokens(font,samples[i],literal);
                if(tokens.empty())std::cout<<'-';
                else for(const auto& token:tokens)std::cout<<token.code<<':'<<token.named<<',';
                std::cout<<'\n';
            }
        }
        return 0;
    }
    if(argc>1&&std::string(argv[1])=="--completions") {
        for(int handle:{-1,44})for(int message:{-0x10000000,-1,44,45})
            for(unsigned next:{0u,1u,358u,359u})for(unsigned initial_phase:{0u,1u,2u}) {
                auto phase=initial_phase;
                const auto action=original_credits_completed(message,handle,next,358,phase);
                std::cout<<handle<<' '<<message<<' '<<next<<' '<<initial_phase<<' '<<int(action)<<' '<<phase<<'\n';
            }
        return 0;
    }
    if(argc>1&&std::string(argv[1])=="--callbacks") {
        for(int handle:{-1,44})for(int message:{-0x10000000,-1,44,45})
            for(unsigned next:{0u,1u,358u})for(bool fast:{false,true})for(bool initial_pause:{false,true}) {
                bool paused=initial_pause;
                const auto action=original_credits_started(message,handle,next,fast,paused);
                std::cout<<handle<<' '<<message<<' '<<next<<' '<<fast<<' '<<initial_pause<<' '<<int(action)<<' '<<paused<<' '
                         <<original_credits_fade_completed(message,handle)<<'\n';
            }
        return 0;
    }
    bool paused=true;
    CombatScene::Font sparse_font;
    sparse_font.glyphs.emplace('?',CombatScene::Glyph{});sparse_font.glyphs.emplace('{',CombatScene::Glyph{});
    sparse_font.named_glyphs.emplace(0x61000000,CombatScene::Glyph{});
    const auto fallback=original_credits_tokens(sparse_font,U"\U0001f600{a}\\{");
    check(fallback.size()==3&&fallback[0].code=='?'&&!fallback[0].named&&fallback[1].code==0x61000000&&fallback[1].named&&fallback[2].code=='{',"Original fallback, right-padded named key and escaped brace");
    check(original_credits_text("\xf0\x9f\x98\x80")==U"\U0001f600","Non-BMP UTF-8 remains one codepoint");
    check(original_credits_text("A\xed\xa0\x80" "B")==U"A","Native UTF-8 conversion stops at invalid surrogate encoding");
    check(original_credits_started(44,44,1,false,paused)==CreditsStartAction::none&&!paused,"Resume clears pause without consuming a page");
    check(original_credits_started(44,44,1,true,paused)==CreditsStartAction::none,"Accelerated animation restart keeps the current page");
    paused=true;
    check(original_credits_started(44,44,0,true,paused)==CreditsStartAction::rotate_pages&&paused,"First page is prepared even while flags are set");
    unsigned phase=0;
    check(original_credits_completed(-0x10000000,44,0,3,phase)==CreditsCompletionAction::start_fade_and_scroll&&phase==1,"Initial completion starts both timelines");
    check(original_credits_completed(-0x10000000,44,0,3,phase)==CreditsCompletionAction::none,"Repeated activation is ignored");
    check(original_credits_completed(45,44,3,3,phase)==CreditsCompletionAction::none,"Unrelated completion cannot exit");
    OriginalCreditsPlayback playback(std::vector<OriginalCreditsPage>(3),594);
    check(playback.current==0&&playback.upcoming==1&&playback.next_page==1,"First two pages prepared together");
    playback.frame=87.5f;playback.toggle_pause();playback.tick();
    check(playback.paused&&playback.frame==87.5f,"Pause stops timeline");
    playback.cancel();
    check(!playback.paused&&playback.frame==86&&playback.next_page==1,"Cancel resumes through native integer and one-based frame conversion");
    playback.frame=585;playback.held_action(true);
    check(playback.current==1&&playback.upcoming==2&&playback.frame==1,"Acceleration wraps one page with native remainder");
    playback.held_action(false);playback.frame=593;playback.tick();
    check(playback.current==2&&playback.upcoming==OriginalCreditsPlayback::absent&&playback.next_page==3,"Final page has no upcoming page");
    playback.frame=590;playback.held_action(true);
    check(playback.frame==590&&playback.phase==1,"Held acceleration cannot wrap past final page");
    for(unsigned i=0;i<4;++i)playback.tick();
    check(playback.phase==2&&playback.frame==593,"Final completion clamps to native end frame before leaving");
    OriginalCreditsPlayback boundary(std::vector<OriginalCreditsPage>(3),594);
    boundary.frame=583;boundary.held_action(true);
    check(boundary.current==0&&boundary.frame==592,"Accelerated target equal to last frame does not wrap");
    boundary.frame=584;boundary.held_action(true);
    check(boundary.current==1&&boundary.frame==0,"Accelerated target beyond last frame wraps modulo 593 then converts one-based start");
    if(argc>1&&std::string(argv[1])=="--boundaries") {
        for(const auto* layout:layouts) {
            const auto capacity=original_credits_capacity(layout);
            for(std::size_t count=0;count<=capacity+1;++count)
                std::cout<<layout<<' '<<capacity<<' '<<count<<' '<<original_credits_page_full(count,capacity)<<'\n';
        }
        return 0;
    }
    for(const auto* layout:layouts) {
        const auto capacity=original_credits_capacity(layout);
        std::string text="CreditsPage: "+std::string(layout)+"\nImage: original.png\nHeader:\nHeading\n";
        for(std::size_t i=1;i<capacity;++i)text+="Credit: Blank\n";
        text+="Credit:\nNext name\n";
        const auto pages=read_original_credits(text);
        check(pages.size()==2&&pages[0].rows.size()==capacity,"Native page slot limit");
        check(pages[0].rows[0].kind==CreditKind::header&&pages[0].rows[1].kind==CreditKind::blank,"Header and blank consume slots");
        check(pages[1].layout=="AllText"&&pages[1].image.empty()&&pages[1].rows[0].text=="Next name","Overflow resets to AllText without carrying image");
    }
    const auto bulk=read_original_credits("CreditsPage: Intro\nCreditsType: BULK_ON\nA\nB\nC\nD\nE\nCreditsType: BULK_OFF\nCredit: Blank\nCreditsType: BULK_ON\nF\nG\nCreditsType: BULK_OFF\n");
    check(bulk.size()==1&&bulk[0].rows.size()==5,"Partial bulk groups are not flushed");
    check(bulk[0].rows[0].text=="A {star} B {star} C"&&bulk[0].rows[3].text=="F","Native bulk separator and counter carry across blocks");
    check(bulk[0].rows[1].kind==CreditKind::blank&&bulk[0].rows[4].kind==CreditKind::blank,"Bulk rows append a blank slot");
    const auto paired=read_original_credits("CreditsPage: AllText\nCredit:\nName ,  Role  \nCredit:\nName, literal comma\nCredit:\nName, literal comma\n");
    check(paired[0].rows[0].kind==CreditKind::paired&&paired[0].rows[0].text=="Name"&&paired[0].rows[0].role=="Role:","Native spaced-comma credit splits role and name");
    check(paired[0].rows[1].text==paired[0].rows[2].text,"Literal names and duplicates preserved");
    bool rejected=false;try{read_original_credits("Credit: Blank\n");}catch(const std::runtime_error&){rejected=true;}
    check(rejected,"Malformed catalog does not access a missing page");
    if(argc>1) {
        SpriteArchive ui(std::filesystem::path(argv[1])/"ui.gfs");
        SpriteArchive win(std::filesystem::path(argv[1])/"ui-win.gfs");
        OriginalCreditsScene scene(win.read("ui/Win/Credits.gbs"));
        check(scene.scene.animations.at("CreditsScroll").frames==594,"Installed native scroll duration");
        const auto& font=scene.scene.fonts.at(66);
        check(font.name=="Credits Names"&&font.named_glyphs.at(0x73746172).width==30&&font.named_glyphs.at(0x73746172).advance==35,"Named star glyph retains original atlas metrics");
        auto header=*scene.scene.find("HeaderTxt");
        check(header.text_fit==3&&header.vertical_alignment==1&&header.text_tracking==0,"Native header shrinks horizontally and centers vertically");
        const auto& heading_font=scene.scene.fonts.at(header.font);
        const auto heading=original_credits_glyphs(header,heading_font,U"ACTIVE DEVELOPMENT");
        check(!heading.empty()&&heading.back().x+heading.back().width<=header.transform.width+.01f,"Long heading fits original winged label bounds");
        const auto centered=*scene.scene.find("CenteredTxt");
        const auto star=original_credits_glyphs(centered,font,U"A {star} B");
        check(star.size()==3&&star[1].glyph==&font.named_glyphs.at(0x73746172),"Named glyph token produces one original star quad");
        const float expected_gap=float(font.glyphs.at('A').advance+font.line_height/3+2*centered.text_tracking-font.glyphs.at('A').bearing);
        check(star[1].x-star[0].x==expected_gap,"Native space uses one third of font height plus tracking");
        const auto first=scene.page_position(1,0),next=scene.page_position(2,0),last=scene.page_position(1,593);
        check(std::abs(first[0])<.001f&&std::abs(first[1]-2)<.001f&&next[1]==720,"Live credits groups use original world positions");
        check(std::abs(last[1]+716.56f)<.001f,"Native scroll reaches authored final position");
        const auto layout=scene.page(read_original_credits("CreditsPage: Intro\nHeader:\nHeading\nCredit:\nName\n").front());
        check(layout.children[layout.children.size()-2].transform.y==440&&layout.children.back().transform.y==520,"Header consumes two original display slots");
        const auto startup=read_combat_scene(win.read("ui/Win/FrontCredits.gbs"),"Credits");
        check(startup.animations.at("Credits").frames==785,"View table remains correct when sound records precede views");
        for(const auto* filename:{"credits_2021.ini","credits_contrib_2013.ini"}) {
            const auto bytes=ui.read("ui/config/Credits/"+std::string(filename));
            const auto pages=read_original_credits(std::string(bytes.begin(),bytes.end()));
            check(!pages.empty()&&pages[0].layout=="Intro","Installed catalog begins with Intro");
            std::size_t rows=0,bulk_rows=0;
            for(const auto& page:pages) {
                check(page.rows.size()<=original_credits_capacity(page.layout),"Every installed page respects native slot limit");
                rows+=page.rows.size();
                for(const auto& row:page.rows)bulk_rows+=row.text.find(" {star} ")!=row.text.npos;
                const auto assembled=scene.page(page);
                check(!assembled.children.empty(),"Every installed page assembles from original templates");
            }
            if(std::string(filename)=="credits_2021.ini")check(pages.back().rows.back().text=="...and You!","Ordinary credits preserve final authored name");
            else check(pages[0].rows.at(4).text=="INDIEGOGO BACKERS"&&bulk_rows>1000,"Contributor catalog retains header and bulk credits");
            std::cout<<filename<<": "<<pages.size()<<" pages, "<<rows<<" slots, "<<bulk_rows<<" bulk rows\n";
        }
    }
    std::cout<<"Original credits parsing checks passed\n";
    return 0;
} catch(const std::exception& error) { std::cerr<<error.what()<<'\n';return 1; } }
