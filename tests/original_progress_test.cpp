#include "progress_records.hpp"
#include <iostream>

void check(bool value,const char* message){if(!value)throw std::runtime_error(message);}
int main(int argc,char**) try {
    using namespace skullgirls;
    if(argc>1) {
        char kind;
        while(std::cin>>kind) {
            if(kind=='R') {
                int result,mode,session,inhibit;std::string route,unlock;std::array<std::string,3> team;
                std::cin>>result>>mode>>session>>inhibit>>std::quoted(route)>>std::quoted(unlock);
                for(auto& c:team)std::cin>>std::quoted(c);
                const auto records=original_completion_records(result,mode,session!=0,inhibit!=0,route,unlock,team);
                std::cout<<records.size();for(const auto& [key,value]:records)std::cout<<' '<<std::quoted(key)<<' '<<std::quoted(value);
                std::cout<<'\n';
            }else if(kind=='U') {
                std::string criterion,value;unsigned stories,arcades;int all;
                std::cin>>std::quoted(criterion)>>all>>stories>>arcades>>std::quoted(value);
                std::cout<<original_gallery_unlocked(criterion,all!=0,stories,arcades,{{criterion,value}})<<'\n';
            }else if(kind=='G') {
                int available;std::size_t count;std::cin>>available>>count;
                std::vector<std::string> characters(count);for(auto& c:characters)std::cin>>std::quoted(c);
                ProgressRecords records;std::cin>>count;
                for(std::size_t i=0;i<count;++i){std::string key,value;std::cin>>std::quoted(key)>>std::quoted(value);records[key]=value;}
                std::array<std::string,2> notifications;for(auto& n:notifications)std::cin>>std::quoted(n);
                const auto result=original_gallery_full_unlock(available!=0,records,characters,notifications);
                std::cout<<result.writes.size();for(const auto& [key,value]:result.writes)std::cout<<' '<<std::quoted(key)<<' '<<std::quoted(value);
                for(const auto& n:result.notifications)std::cout<<' '<<std::quoted(n);std::cout<<'\n';
            }else throw std::runtime_error("Unknown progress probe");
        }return 0;
    }
    const std::array<std::string,3> team{"Filia","Marie","RoboFortune"};
    check(original_completion_records(1,1,false,false,"Arcade","Arcade",team).size()==3,"Arcade credits the whole selected team");
    check(original_completion_records(4,2,false,false,"Fukua","StoryFukua",team)==ProgressRecords{{"StoryFukua","C"}},"Story uses its marked fight");
    check(original_completion_records(2,2,false,false,"Fukua","StoryFukua",team).empty(),"Defeat cannot grant completion");
    check(original_completion_records(1,8,true,true,"Arcade","Arcade",team).empty(),"Native session inhibition is retained");
    check(!original_gallery_unlocked("AllStory",false,13,0,{}),"Legacy aggregate requires fourteen");
    check(original_gallery_unlocked("AllStory",false,0,0,{{"AllStory","C"}}),"Unsatisfied aggregate retains literal-record fallback");
    const auto full=original_gallery_full_unlock(true,{{"StoryTroll","C"},{"GalleryMarie_Arcade","C"}},{"Filia","Marie"},{"Previous",""});
    check(full.writes.size()==4&&full.writes.at("GalleryTroll")=="C"&&full.notifications[1]=="GalleryFullUnlock","Troll win queues the native unlock without rewriting complete records");
    check(!full.writes.count("StoryMarie")&&!full.writes.count("ArcadeMarie"),"Gallery unlock cannot fabricate mode victories");
    const auto directory=std::filesystem::temp_directory_path()/
        ("rough-cut-progress-test-"+std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    check(std::filesystem::create_directory(directory),"Isolated save directory");
    const auto file=directory/"records.ini";
    auto records=merge_progress_records(file,{{"StoryFilia","C"},{"UnknownFutureKey","value with spaces and \\\"quotes\\\""}});
    records=merge_progress_records(file,{{"ArcadeMarie","C"}});
    check(records.size()==3&&read_progress_records(file)==records,"Merging preserves another consumer and unknown records");
    const auto bytes=[&]{std::ifstream in(file,std::ios::binary);return std::string(std::istreambuf_iterator<char>(in),{});};
    const auto saved=bytes();
    bool rejected=false;try{merge_progress_records(file,{{"bad\nkey","C"}});}catch(...){rejected=true;}
    check(rejected&&bytes()==saved,"Invalid update cannot damage the accepted file");
    rejected=false;
    try{merge_progress_records(file,{{"FutureValue",std::string(40000,'\\')}});}catch(const std::runtime_error&){rejected=true;}
    check(rejected&&bytes()==saved&&read_progress_records(file)==records,
          "Escaped progress rows exceeding the on-disk limit cannot replace readable progress");
    {std::ofstream out(file,std::ios::binary);out<<saved.substr(0,saved.find("\"end\""));}
    rejected=false;try{merge_progress_records(file,{{"StoryMarie","C"}});}catch(...){rejected=true;}
    check(rejected,"Truncated saves cannot be overwritten by a merge");
    rejected=false;try{merge_progress_records(directory,{{"StoryMarie","C"}});}catch(...){rejected=true;}
    check(rejected,"Directory destination reports failure");
    std::filesystem::remove(file);std::filesystem::remove(directory);
    std::cout<<"Original progression decisions and transactional host saves passed\n";
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
