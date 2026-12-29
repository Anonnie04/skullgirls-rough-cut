#pragma once
#include "original_progress.hpp"
#include <algorithm>
#include <set>
#include <sstream>
#include <string_view>

namespace skullgirls {
struct OriginalGalleryTag {
    std::string name;
    std::vector<std::string> subtags;
    bool main=false;
};
struct OriginalGalleryEntry {
    std::string name,thumbnail,description,path,artist,criterion;
    std::set<std::string> tags;
    unsigned type=0,index=0;
    bool locked=false,unviewed=true;
};

// 0051E0E0 strips comments; 00469BB0 separates whitespace and signed-negative
// bytes. Quotes are ordinary characters. Keep that legacy ASCII behavior here.
inline std::vector<std::string> original_gallery_words(std::string_view line) {
    line=line.substr(0,line.find_first_of(std::string_view("#\0",2)));
    std::vector<std::string> words;std::string word;
    for(unsigned char c:line) {
        if(c>=128||c==' '||(c>=9&&c<=13)) {
            if(!word.empty()){words.push_back(std::move(word));word.clear();}
        }else word+=char(c);
    }
    if(!word.empty())words.push_back(std::move(word));
    return words;
}
inline std::string original_gallery_join(const std::vector<std::string>& words,std::size_t first=1) {
    std::string value;
    for(auto i=first;i<words.size();++i){if(i>first)value+=' ';value+=words[i];}
    return value;
}
inline std::vector<std::string> original_gallery_tag_values(const std::vector<std::string>& words) {
    std::vector<std::string> tags;
    for(std::size_t i=1;i<words.size();) {
        std::string value=words[i++];
        while(i<words.size()&&value.back()!=','){value+=' ';value+=words[i++];}
        if(value.back()==',')value.pop_back();
        tags.push_back(std::move(value));
    }
    return tags;
}
// 00622440 finalizes a main category on SubTags, and an auxiliary tag on Tag.
inline std::vector<OriginalGalleryTag> read_original_gallery_tags(const std::string& text) {
    std::vector<OriginalGalleryTag> tags;OriginalGalleryTag current;
    std::istringstream input(text);
    for(std::string line;std::getline(input,line);) {
        const auto words=original_gallery_words(line);if(words.empty())continue;
        if(words[0]=="MainTag:")current={original_gallery_join(words),{},true};
        else if(words[0]=="SubTags:") {
            const auto values=original_gallery_tag_values(words);
            current.subtags.insert(current.subtags.end(),values.begin(),values.end());
            tags.push_back(current);
        }else if(words[0]=="Tag:") {
            current={original_gallery_join(words),{},false};tags.push_back(current);
        }
    }
    return tags;
}

// 006230C0 and 00625540. Type finalizes the record; Name does not reset it.
// Aggregate completion counts are supplied by the independently tested writer.
inline std::vector<OriginalGalleryEntry> read_original_gallery(const std::string& text,
        const std::vector<OriginalGalleryTag>& registered,const ProgressRecords& records,
        unsigned stories,unsigned arcades,bool unlock_all) {
    std::vector<OriginalGalleryEntry> entries;OriginalGalleryEntry current;
    std::istringstream input(text);
    for(std::string line;std::getline(input,line);) {
        const auto words=original_gallery_words(line);if(words.empty())continue;
        const auto& key=words[0];const auto value=original_gallery_join(words);
        if(key=="Name:")current.name=value;
        else if(key=="Description:")current.description=value;
        else if(key=="ArtistName:"&&words.size()>1)current.artist=value;
        else if(key=="Path:"&&words.size()>1)current.path="ui_artgallery/Assets/"+value;
        else if(key=="CSPath:"&&words.size()>1)current.path="arcade/story/"+value;
        else if(key=="RawPath:"&&words.size()>1)current.path=value;
        else if(key=="Thumbnail:"&&words.size()>1)current.thumbnail="ui_artgallery/Assets/"+value;
        else if(key=="Tags:") {
            for(const auto& tag:original_gallery_tag_values(words))
                if(std::any_of(registered.begin(),registered.end(),[&](const auto& r){return r.name==tag;}))current.tags.insert(tag);
        }else if(key=="UnlockCriteria:") {
            current.criterion=value;
            if(!original_gallery_unlocked(current.criterion,unlock_all,stories,arcades,records))current.locked=true;
        }else if(key=="Type:"&&words.size()>1) {
            const auto& type=words[1];
            current.type=type=="Texture"?1:type=="Cutscene"?2:0;
            current.index=unsigned(entries.size());
            if(current.index<1024) {
                const auto page=records.find("GalleryViewed_"+std::to_string(current.index/128+1));
                if(page!=records.end()&&current.index%128<page->second.size()&&page->second[current.index%128]=='1')current.unviewed=false;
            }
            entries.push_back(std::move(current));current={};
        }
    }
    return entries;
}

// 00626490 requires both the main tag and at least one of its authored subtags.
// Entries retain catalog order and are appended only once, even with two matches.
inline std::vector<std::size_t> original_gallery_category(const std::vector<OriginalGalleryEntry>& entries,
        const OriginalGalleryTag& category) {
    std::vector<std::size_t> result;
    if(category.name.empty())return result;
    for(std::size_t i=0;i<entries.size();++i)if(entries[i].tags.count(category.name)) {
        if(std::any_of(category.subtags.begin(),category.subtags.end(),[&](const auto& tag){return entries[i].tags.count(tag)!=0;}))result.push_back(i);
    }
    return result;
}
}
