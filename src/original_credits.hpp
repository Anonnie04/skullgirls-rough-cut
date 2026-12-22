#pragma once
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace skullgirls {
enum class CreditKind { credit, paired, header, blank };
struct OriginalCredit {
    CreditKind kind=CreditKind::credit;
    std::string text, role;
};
struct OriginalCreditsPage {
    std::string layout, image;
    std::vector<OriginalCredit> rows;
};

// FUN_0060d660: capacities are authored slots, including headers and blanks.
inline std::size_t original_credits_capacity(const std::string& layout) {
    if(layout=="Intro")return 7;
    if(layout=="TopImage"||layout=="BottomImage")return 12;
    if(layout=="AllText"||layout=="LeftImage"||layout=="RightImage")return 18;
    throw std::runtime_error("Unknown original credits layout: "+layout);
}
// FUN_0060d8a0 opens an AllText page before appending the overflowing row.
inline bool original_credits_page_full(std::size_t rows,std::size_t capacity) {
    return rows==capacity;
}
inline void append_original_credit(std::vector<OriginalCreditsPage>& pages,OriginalCredit row) {
    if(pages.empty())throw std::runtime_error("Credit precedes its page");
    if(original_credits_page_full(pages.back().rows.size(),original_credits_capacity(pages.back().layout)))
        pages.push_back({"AllText",{}, {}});
    pages.back().rows.push_back(std::move(row));
}

// Port of FUN_0060c590's credits directives and bulk accumulator. Retain the
// original counter across BULK_OFF/ON, and its lack of an EOF partial flush.
// The UI filename override comes from FUN_00654550 -> FUN_005d5120.
inline std::vector<OriginalCreditsPage> read_original_credits(const std::string& text) {
    const auto trim=[](const std::string& value) {
        const auto first=value.find_first_not_of(" \t\r\n");
        return first==value.npos?std::string{}:value.substr(first,value.find_last_not_of(" \t\r\n")-first+1);
    };
    std::vector<std::string> lines;
    std::istringstream input(text);
    for(std::string line;std::getline(input,line);) {
        line=trim(line.substr(0,line.find('#')));
        if(!line.empty())lines.push_back(std::move(line));
    }
    std::vector<OriginalCreditsPage> pages;
    bool bulk=false;
    unsigned bulk_count=0;
    std::string accumulated;
    for(std::size_t i=0;i<lines.size();++i) {
        const auto& line=lines[i];
        const auto split=line.find_first_of(" \t");
        const auto key=line.substr(0,split);
        const auto value=split==line.npos?std::string{}:trim(line.substr(split+1));
        const auto next_line=[&]() -> const std::string& {
            if(i+1==lines.size())throw std::runtime_error("Missing credits row text");
            return lines[++i];
        };
        if(key=="CreditsType:") {
            if(value=="BULK_ON") { bulk=true;accumulated.clear(); }
            else if(value=="BULK_OFF")bulk=false;
        } else if(bulk) {
            if(accumulated.empty())accumulated=line;
            else accumulated+=" {star} "+line;
            if(++bulk_count>2) {
                append_original_credit(pages,{CreditKind::credit,accumulated,{}});
                append_original_credit(pages,{CreditKind::blank,{},{}});
                accumulated.clear();bulk_count=0;
            }
        } else if(key=="CreditsPage:") {
            original_credits_capacity(value);
            pages.push_back({value,{}, {}});
        } else if(key=="Image:") {
            if(pages.empty())throw std::runtime_error("Credits image precedes its page");
            pages.back().image=value;
        } else if(key=="Header:") {
            append_original_credit(pages,{CreditKind::header,next_line(),{}});
        } else if(key=="Credit:") {
            if(value=="Blank")append_original_credit(pages,{CreditKind::blank,{},{}});
            else {
                const auto& content=next_line();
                const auto comma=content.find(" , ");
                if(comma==content.npos)append_original_credit(pages,{CreditKind::credit,content,{}});
                else append_original_credit(pages,{CreditKind::paired,content.substr(0,comma),trim(content.substr(comma+3))+":"});
            }
        }
    }
    return pages;
}
}
