#pragma once
#include <array>
#include <map>
#include <string>
#include <vector>

namespace skullgirls {
using ProgressRecords=std::map<std::string,std::string>;

// Record-writing component of 005980B0. The route's current node supplies its
// authored ProgessionUnlock (the installed format deliberately spells it so).
// Record storage and the later notifications/achievements are separate services.
inline ProgressRecords original_completion_records(int result,int submode,
        bool session_available,bool session_inhibits,const std::string& route,
        const std::string& unlock,const std::array<std::string,3>& team) {
    ProgressRecords writes;
    if(result!=1&&result!=4)return writes;
    if((submode==1||submode==8)&&session_available&&session_inhibits)return writes;
    if(unlock=="Story"+route)writes[unlock]="C";
    else if(unlock=="StoryTroll")writes[unlock]="C";
    else if(unlock==route)for(const auto& character:team)
        if(!character.empty())writes["Arcade"+character]="C";
    return writes;
}

inline bool original_record_complete(const ProgressRecords& records,const std::string& key) {
    const auto found=records.find(key);
    return found!=records.end()&&found->second=="C";
}

struct OriginalGalleryFullUnlock {
    ProgressRecords writes;
    std::array<std::string,2> notifications;
};
// 005AFB60 at 005B1D27..005B2443: the marked Troll victory unlocks the
// catalog and completes every installed character's Gallery notices. These
// are Gallery records, not fabricated Story or Arcade victories.
inline OriginalGalleryFullUnlock original_gallery_full_unlock(bool available,
        const ProgressRecords& records,const std::vector<std::string>& characters,
        const std::array<std::string,2>& notifications={}) {
    OriginalGalleryFullUnlock result{{},notifications};
    if(!available||!original_record_complete(records,"StoryTroll")||
       original_record_complete(records,"GalleryTroll"))return result;
    result.writes["GalleryTroll"]="C";
    for(const auto& character:characters)for(const auto* suffix:{"_Arcade","_Story"}) {
        const auto key="Gallery"+character+suffix;
        if(!original_record_complete(records,key))result.writes[key]="C";
    }
    result.notifications[result.notifications[0].empty()?0:1]="GalleryFullUnlock";
    return result;
}

// 006230C0 counts the first fourteen character definitions, even when later
// installed characters exist. Pass their actual record identifiers in order.
inline std::array<unsigned,2> original_gallery_completion_counts(
        const ProgressRecords& records,const std::vector<std::string>& characters) {
    std::array<unsigned,2> counts{}; // Story, Arcade.
    for(std::size_t i=0;i<14&&i<characters.size();++i) {
        counts[0]+=original_record_complete(records,"Story"+characters[i]);
        counts[1]+=original_record_complete(records,"Arcade"+characters[i]);
    }
    return counts;
}

// UnlockCriteria decision in 006230C0. Aggregate criteria fall through to a
// literal save-record lookup when their threshold is not met.
inline bool original_gallery_unlocked(const std::string& criterion,bool unlock_all,
        unsigned stories,unsigned arcades,const ProgressRecords& records) {
    if(unlock_all||criterion.empty())return true;
    if(criterion=="OneStory"&&stories>=1)return true;
    if(criterion=="OneArcade"&&arcades>=1)return true;
    if(criterion=="AllStory"&&stories>=14)return true;
    if(criterion=="AllArcade"&&arcades>=14)return true;
    return original_record_complete(records,criterion);
}
} // namespace skullgirls
