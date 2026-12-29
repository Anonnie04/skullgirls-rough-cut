#include "original_ui_text.hpp"
#include <iostream>
#include <iomanip>
#include <stdexcept>

int main(int argc,char** argv) try {
    using namespace skullgirls;
    CombatScene::Font font;font.line_height=30;font.top=25;
    for(unsigned code=9;code<128;++code)font.glyphs[code]={0,0,10+code%4,20,0,18,14+int(code%3),int(code%5)-2};
    font.named_glyphs[0x73746172]={0,0,17,27,0,0,19,0};
    if(argc>1&&std::string(argv[1])=="--compare") {
        float width,height,leading;int tracking;unsigned fit;bool characters;std::string encoded;
        while(std::cin>>width>>height>>leading>>tracking>>fit>>characters>>encoded) {
            std::string text;
            if(encoded!="-")for(std::size_t at=0;at<encoded.size();at+=2)text.push_back(char(std::stoul(encoded.substr(at,2),nullptr,16)));
            const auto layout=original_text_layout(font,original_credits_tokens(font,original_credits_text(text)),width,height,leading,tracking,fit,characters);
            std::cout<<layout.extent<<' '<<layout.lines.size();
            for(const auto& line:layout.lines) {
                std::cout<<' '<<line.baseline<<' '<<line.glyphs.size();
                for(const auto& q:line.glyphs)std::cout<<' '<<q.left<<' '<<q.right<<' '<<q.top<<' '<<q.bottom;
            }
            std::cout<<'\n';
        }
        return 0;
    }
    CombatScene::Node node;node.transform.width=60;node.transform.height=90;node.alignment=1;node.vertical_alignment=1;
    const auto text=original_ui_glyphs(node,font,U"AA\nB");
    if(text.size()!=3||text[2].y-text[0].y!=30||text[2].x<=text[0].x)throw std::runtime_error("Newlines retain independent centered lines and block height");
    node.transform.height=60;
    if(original_ui_glyphs(node,font,U"AA\nB").size()!=2)throw std::runtime_error("Original strict height boundary excludes a line at exact bottom");
    node.transform.height=90;
    if(original_ui_glyphs(node,font,U"AA BB").back().y<=text.front().y)throw std::runtime_error("Words wrap at the original width boundary");
    node.text_fit=3;node.transform.width=10;
    const auto fitted=original_ui_glyphs(node,font,U"AAAA");
    if(fitted.empty()||fitted.back().x+fitted.back().width>10.01f)throw std::runtime_error("Single-line shrink still fits authored labels");
    std::cout<<"Original multiline UI text layout passed\n";
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
