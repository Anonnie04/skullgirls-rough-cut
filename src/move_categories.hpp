#pragma once

#include <algorithm>
#include <cstdint>
#include <string_view>
#include <vector>

namespace skullgirls {

// FUN_005d4900 hashes authored move categories case-insensitively.
constexpr std::uint32_t category_hash(std::string_view name) {
    std::uint32_t result=0x1505;
    for(unsigned char ch:name) {
        if(ch>='a'&&ch<='z')ch-=32;
        result=result*33u^ch;
    }
    return result;
}

struct MoveCategories {
    std::vector<std::uint32_t> tags;
    void add(std::string_view name) {tags.push_back(category_hash(name));}
    bool contains(std::string_view name) const {
        return std::find(tags.begin(),tags.end(),category_hash(name))!=tags.end();
    }
    bool matches(const std::vector<std::uint32_t>& categories) const {
        for(const auto tag:tags)
            if(std::find(categories.begin(),categories.end(),tag)!=categories.end())return true;
        return false;
    }
};

}
