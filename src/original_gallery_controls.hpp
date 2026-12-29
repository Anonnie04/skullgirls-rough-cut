#pragma once
#include "original_gallery.hpp"
#include <array>
#include <cstdint>

namespace skullgirls {
struct OriginalGallerySelection { int cursor=0,row=1,scroll=1; };

// 00625EF0 entry..00625F73, before UI animation/string work. This deliberately
// retains the original row inconsistency after clamping a partial final row.
inline OriginalGallerySelection original_gallery_selection(OriginalGallerySelection state,int count,char direction) {
    if(direction=='l')--state.cursor;
    else if(direction=='r')++state.cursor;
    else if(direction=='u'){state.cursor-=5;--state.row;}
    else if(direction=='d'){state.cursor+=5;++state.row;}
    const int offset=(state.scroll-1)*5;
    if(std::uint32_t(offset+state.cursor)>=std::uint32_t(count))state.cursor=count-offset-1;
    return state;
}

// 0061F360 caller guards and scroll bounds, with an explicit local repair:
// empty categories cannot select -1, and clamped cursors retain their true row.
inline OriginalGallerySelection gallery_navigation(OriginalGallerySelection state,int count,char direction) {
    if(count<=0)return {};
    const int max_scroll=1+std::max(0,(count-15+4)/5);
    if(direction=='l'&&state.cursor%5==0)return state;
    if(direction=='r'&&state.cursor%5==4)return state;
    if(direction=='u'&&state.row==1)state.scroll=std::max(1,state.scroll-1);
    else if(direction=='d'&&state.row==3)state.scroll=std::min(max_scroll,state.scroll+1);
    else state=original_gallery_selection(state,count,direction);
    state.cursor=std::clamp(state.cursor,0,std::min(14,count-(state.scroll-1)*5-1));
    state.row=state.cursor/5+1;
    return state;
}

struct OriginalGalleryViewer {
    float width=0,height=0,x=0,y=0,base_width=0,base_height=0,max_zoom=3;
};
// 00627480 arithmetic at 006276BC..006277ED. Preserve single-precision order.
inline OriginalGalleryViewer original_gallery_fit(float width,float height) {
    OriginalGalleryViewer v;
    v.max_zoom=width>=3000.f||height>=3000.f?4.f:3.f;
    if(height>635.f){const float scale=635.f/height;width*=scale;height*=scale;}
    if(width>1128.9f){const float scale=1128.9f/width;height*=scale;width*=scale;}
    v.width=v.base_width=width;v.height=v.base_height=height;
    v.x=-542.859f-(width-1280.f)*.5f;v.y=0.f-(height-720.f)*.5f;
    return v;
}
// Viewer arithmetic in 0061F360. Pan is suppressed by accept/cancel/info in
// its caller; zoom still runs. Zoom-in takes priority even when at its limit.
inline void original_gallery_pan(OriginalGalleryViewer& v,int direction) {
    if(direction==0||direction==1||direction==7)v.x=std::min(97.141f,v.x+5.5f);
    if(direction==4||direction==3||direction==5)v.x=std::max(97.141f-v.width,v.x-5.5f);
    if(direction==2||direction==3||direction==1)v.y=std::min(360.f,v.y+5.5f);
    if(direction==6||direction==5||direction==7)v.y=std::max(360.f-v.height,v.y-5.5f);
}
inline void original_gallery_zoom(OriginalGalleryViewer& v,bool zoom_in,bool zoom_out) {
    if(zoom_in) {
        const float width=v.width*1.025f;
        if(width/v.base_width<v.max_zoom) {
            v.x-=(width-v.width)*.5f;v.y-=(v.height*1.025f-v.height)*.5f;
            v.width=width;v.height*=1.025f;
        }
    }else if(zoom_out) {
        const float width=v.width*.975f;
        if(width/v.base_width>.8f) {
            v.x+=(v.width-width)*.5f;v.y+=(v.height-v.height*.975f)*.5f;
            v.width=width;v.height*=.975f;
        }
    }
}

struct OriginalGalleryViewed {
    std::array<std::string,8> pages;
    ProgressRecords writes;
    unsigned viewed=0;
};
// 00622060's eight-page writer. The original achievement/service calls are
// excluded; the count is exposed for comparison. Pages arrive normalized by
// the reader, and cells past the current catalog are preserved.
inline OriginalGalleryViewed original_gallery_viewed(const std::vector<OriginalGalleryEntry>& entries,
        const ProgressRecords& records) {
    OriginalGalleryViewed out;
    for(unsigned page=0;page<8;++page) {
        const auto key="GalleryViewed_"+std::to_string(page+1);
        const auto prior=records.find(key);
        auto& value=out.pages[page];value=prior==records.end()?"":prior->second;
        value.resize(128,'0');
        for(unsigned bit=0;bit<128&&page*128+bit<entries.size();++bit) {
            const bool viewed=!entries[page*128+bit].unviewed;
            value[bit]=viewed?'1':'0';out.viewed+=viewed;
        }
        if(prior==records.end()||prior->second!=value)out.writes[key]=value;
    }
    return out;
}
// Host extension for the 87 installed entries beyond native's 1024 limit.
// Original pages and parsing remain independently comparable.
inline void gallery_extended_viewed(std::vector<OriginalGalleryEntry>& entries,const ProgressRecords& records) {
    for(std::size_t i=1024;i<entries.size();++i) {
        const auto p=records.find("GalleryViewed_"+std::to_string(i/128+1));
        if(p!=records.end()&&i%128<p->second.size()&&p->second[i%128]=='1')entries[i].unviewed=false;
    }
}
inline ProgressRecords gallery_viewed_writes(const std::vector<OriginalGalleryEntry>& entries,const ProgressRecords& records) {
    auto writes=original_gallery_viewed(entries,records).writes;
    for(std::size_t page=8;page*128<entries.size();++page) {
        const auto key="GalleryViewed_"+std::to_string(page+1);const auto prior=records.find(key);
        std::string value=prior==records.end()?"":prior->second;value.resize(128,'0');
        for(std::size_t bit=0;bit<128&&page*128+bit<entries.size();++bit)value[bit]=entries[page*128+bit].unviewed?'0':'1';
        if(prior==records.end()||prior->second!=value)writes[key]=value;
    }
    return writes;
}
}
