#include "original_gallery_controls.hpp"
#include "original_gallery_bgm.hpp"
#include "progress_records.hpp"
#include <iomanip>
#include <iostream>
#include <stdexcept>

void check(bool value,const char* message){if(!value)throw std::runtime_error(message);}
int main(int argc,char**) try {
    using namespace skullgirls;
    if(argc>1) {
        std::cout<<std::setprecision(9);
        for(char kind;std::cin>>kind;) {
            if(kind=='N') {
                OriginalGallerySelection s;int count;char direction;std::cin>>s.cursor>>s.row>>s.scroll>>count>>direction;
                s=original_gallery_selection(s,count,direction);std::cout<<s.cursor<<' '<<s.row<<' '<<s.scroll<<'\n';
            }else if(kind=='F') {
                float w,h;std::cin>>w>>h;const auto v=original_gallery_fit(w,h);
                std::cout<<v.width<<' '<<v.height<<' '<<v.x<<' '<<v.y<<' '<<v.base_width<<' '<<v.base_height<<' '<<v.max_zoom<<'\n';
            }else if(kind=='V') {
                std::string bits;std::cin>>std::quoted(bits);std::vector<OriginalGalleryEntry> entries(bits.size());
                for(std::size_t i=0;i<bits.size();++i)entries[i].unviewed=bits[i]!='1';
                ProgressRecords records;for(unsigned i=1;i<=8;++i){std::string value;std::cin>>std::quoted(value);if(value!="missing")records["GalleryViewed_"+std::to_string(i)]=value;}
                const auto r=original_gallery_viewed(entries,records);std::cout<<r.viewed<<' '<<r.writes.size();
                for(const auto& [key,value]:r.writes)std::cout<<' '<<std::quoted(key)<<' '<<std::quoted(value);std::cout<<'\n';
            }else if(kind=='B') {
                OriginalGalleryBgm s;int message;std::string key;std::cin>>message>>std::quoted(key)>>std::quoted(s.intro)>>std::quoted(s.loop)>>s.dialog_open;
                const bool restart=original_gallery_bgm(s,message,key);
                std::cout<<std::quoted(s.intro)<<' '<<std::quoted(s.loop)<<' '<<s.dialog_open<<' '<<restart<<'\n';
            }else if(kind=='P') {
                OriginalGalleryViewer v;int direction;bool in,out;std::cin>>v.width>>v.height>>v.x>>v.y>>v.base_width>>v.max_zoom>>direction>>in>>out;
                original_gallery_pan(v,direction);original_gallery_zoom(v,in,out);
                std::cout<<v.width<<' '<<v.height<<' '<<v.x<<' '<<v.y<<'\n';
            }else throw std::runtime_error("Unknown Gallery control probe");
        }
        return 0;
    }
    const auto original=original_gallery_selection({5,2,1},6,'d');
    check(original.cursor==5&&original.row==3,"Original partial-row defect remains visible in parity component");
    const auto repaired=gallery_navigation({5,2,1},6,'d');
    check(repaired.cursor==5&&repaired.row==2,"Local partial-row correction");
    check(gallery_navigation({},0,'r').cursor==0,"Empty category never selects -1");
    for(int count=0;count<=1111;++count) {
        OriginalGallerySelection s;
        for(int tick=0;tick<2000;++tick) {
            s=gallery_navigation(s,count,"drul"[(tick/500)%4]);
            check(s.row==s.cursor/5+1&&s.cursor>=0&&s.cursor<15,"Navigation row/cursor consistency");
            check(!count||((s.scroll-1)*5+s.cursor<count),"Navigation stays in the catalog");
        }
    }
    std::vector<OriginalGalleryEntry> entries(1111);entries[1023].unviewed=entries[1024].unviewed=entries[1110].unviewed=false;
    const auto old=original_gallery_viewed(entries,{});check(old.viewed==1&&old.writes.size()==8,"Original writer stops at 1024");
    auto writes=gallery_viewed_writes(entries,{});check(writes.size()==9&&writes.at("GalleryViewed_9")[86]=='1',"Extension persists last installed Gallery entry");
    const auto dir=std::filesystem::temp_directory_path()/("rough-cut-gallery-viewed-"+std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    std::filesystem::create_directory(dir);const auto file=dir/"progress.ini";
    writes["UnknownFutureRecord"]="kept";merge_progress_records(file,writes);
    const auto loaded=read_progress_records(file);entries[1024].unviewed=entries[1110].unviewed=true;gallery_extended_viewed(entries,loaded);
    check(!entries[1024].unviewed&&!entries[1110].unviewed&&loaded.at("UnknownFutureRecord")=="kept","Extended viewed state survives actual save/reload");
    check(gallery_viewed_writes(entries,loaded).empty(),"Viewed save is idempotent");
    // A failed first read creates an empty catalog. Restoring the previous
    // save before retry must preserve its original and extended page bits.
    const auto backup=dir/"backup.ini";
    std::filesystem::rename(file,backup);std::filesystem::create_directory(file);
    std::vector<OriginalGalleryEntry> stale(1111);
    stale[1000].unviewed=stale[1040].unviewed=false;
    const auto pending=gallery_viewed_writes(stale,{});
    bool failed=false;try{merge_progress_records(file,pending);}catch(const std::exception&){failed=true;}
    check(failed,"Unavailable profile keeps the Gallery save pending");
    std::filesystem::remove(file);std::filesystem::rename(backup,file);
    auto overlay=read_progress_records(file);apply_progress_updates(overlay,pending);
    const auto restored=merge_progress_records(file,pending);
    check(overlay==restored&&read_progress_records(file)==restored,"Pending overlay agrees with the retried save");
    check(restored.at("GalleryViewed_8")[127]=='1'&&restored.at("GalleryViewed_8")[104]=='1'&&
          restored.at("GalleryViewed_9")[0]=='1'&&restored.at("GalleryViewed_9")[16]=='1'&&
          restored.at("GalleryViewed_9")[86]=='1'&&restored.at("UnknownFutureRecord")=="kept",
          "Retry merges both old and newly viewed entries across the native limit");
    check(!apply_progress_updates(overlay,pending),"Repeating a stale write is idempotent");
    // A second catalog can update the same page after this one was loaded.
    std::string newer(128,'0');newer[22]='1';
    merge_progress_records(file,{{"GalleryViewed_9",newer},{"StoryFilia","C"},{"GalleryViewed_note","old"}});
    stale[1044].unviewed=false;
    auto next=gallery_viewed_writes(stale,restored);next["GalleryViewed_note"]=std::string(128,'0');
    const auto combined=merge_progress_records(file,next);
    check(combined.at("GalleryViewed_9")[22]=='1'&&combined.at("GalleryViewed_9")[20]=='1'&&
          combined.at("StoryFilia")=="C"&&combined.at("GalleryViewed_note")==std::string(128,'0'),
          "Fresh bits on disk survive a stale update and unrelated keys retain normal replacement");
    std::filesystem::remove(file);std::filesystem::remove(dir);
    std::cout<<"Gallery navigation correction and extended viewed storage passed\n";
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
