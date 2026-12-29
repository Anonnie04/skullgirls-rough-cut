#include "original_gallery.hpp"
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>

void check(bool value,const char* message){if(!value)throw std::runtime_error(message);}
std::string read(const std::filesystem::path& path) {
    std::ifstream in(path,std::ios::binary);if(!in)throw std::runtime_error("Cannot read Gallery probe input");
    return {std::istreambuf_iterator<char>(in),{}};
}
int main(int argc,char** argv) try {
    using namespace skullgirls;
    if(argc==7) {
        ProgressRecords records;std::ifstream save(argv[3]);std::string key,value;
        while(save>>std::quoted(key)>>std::quoted(value))records[key]=value;
        // Same order as characters/_char_foits.txt, whose first fourteen rows
        // supply the legacy aggregate in 0044EBF0 -> 006230C0.
        const auto counts=original_gallery_completion_counts(records,{"Filia","Cerebella","Peacock","Parasoul","MsFortune","Painwheel","Valentine","Double","Squigly","BigBand","Fukua","Eliza","Beowulf","RoboFortune","Annie","Umbrella","BlackDahlia","Marie"});
        std::cout<<"C "<<counts[0]<<' '<<counts[1]<<' '<<original_record_complete(records,"GalleryTroll")<<'\n';
        auto tags=read_original_gallery_tags(read(argv[1]));
        for(const auto& tag:tags){std::cout<<"T "<<std::quoted(tag.name)<<' '<<tag.main<<' '<<tag.subtags.size();for(const auto& s:tag.subtags)std::cout<<' '<<std::quoted(s);std::cout<<'\n';}
        const auto entries=read_original_gallery(read(argv[2]),tags,records,unsigned(std::stoul(argv[4])),unsigned(std::stoul(argv[5])),std::stoi(argv[6])!=0);
        for(const auto& e:entries) {
            std::cout<<"E "<<std::quoted(e.name)<<' '<<std::quoted(e.thumbnail)<<' '<<std::quoted(e.description)<<' '<<std::quoted(e.path)<<' '<<std::quoted(e.artist)
                     <<' '<<e.type<<' '<<e.index<<' '<<e.locked<<' '<<e.unviewed<<' '<<e.tags.size();
            for(const auto& tag:e.tags)std::cout<<' '<<std::quoted(tag);std::cout<<'\n';
        }
        return 0;
    }
    const auto tags=read_original_gallery_tags("MainTag: Filia\nSubTags: Action Shot, Poster\nTag: Action Shot\nTag: Poster\n");
    const auto entries=read_original_gallery("Name: One\nTags: Filia, Action Shot, Not Registered\nUnlockCriteria: StoryFilia\nType: Texture\nName: Two\nTags: Filia, Action Shot, Poster\nType: Cutscene\nName: Unfinished\n",tags,{{"StoryFilia","C"},{"GalleryViewed_1","1"}},1,0,false);
    check(tags.size()==3&&tags[0].main&&tags[0].subtags.size()==2,"Main categories retain authored subtags");
    check(entries.size()==2&&!entries[0].locked&&!entries[0].unviewed&&entries[0].tags.size()==2,"Type finalization, registered tags, progress and viewed state");
    check(original_gallery_category(entries,tags[0])==std::vector<std::size_t>({0,1}),"Category intersection preserves order without duplicates");
    check(original_gallery_category(entries,tags[1]).empty(),"Auxiliary tag without subtags is not a browser category");
    std::cout<<"Original Gallery catalog and category checks passed\n";
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
