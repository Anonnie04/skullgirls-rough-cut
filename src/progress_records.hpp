#pragma once
#include "original_progress.hpp"
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <sstream>
#include <stdexcept>
#include <string_view>

namespace skullgirls {
// Host-owned storage. It never opens or changes the original game's save file.
// Preserve unknown records, reject incomplete files, and replace only after a
// complete staged write. Read before every merge to retain other consumers.
inline void validate_progress_record(const std::string& key,const std::string& value) {
    if(key.empty()||key=="end"||key.size()>4096||value.size()>65536||
       key.find_first_of("\r\n\0",0,3)!=std::string::npos||
       value.find_first_of("\r\n\0",0,3)!=std::string::npos)
        throw std::runtime_error("Invalid progress record");
}
inline ProgressRecords read_progress_records(const std::filesystem::path& file) {
    if(!std::filesystem::exists(file))return {};
    if(!std::filesystem::is_regular_file(file))throw std::runtime_error("Invalid progress file");
    std::ifstream in(file,std::ios::binary);
    std::string line;
    if(!std::getline(in,line)||line!="rough-cut-progress 1")throw std::runtime_error("Unsupported progress file");
    ProgressRecords records;bool complete=false;unsigned rows=0;
    while(std::getline(in,line)) {
        if(complete||line.size()>70000||++rows>100000)throw std::runtime_error("Invalid progress file");
        std::istringstream row(line);std::string key,value;
        if(!(row>>std::quoted(key)>>std::quoted(value)))throw std::runtime_error("Invalid progress row");
        row>>std::ws;if(!row.eof())throw std::runtime_error("Trailing progress data");
        if(key=="end"&&value=="1"){complete=true;continue;}
        validate_progress_record(key,value);
        if(!records.emplace(key,value).second)throw std::runtime_error("Duplicate progress record");
    }
    if(in.bad()||!in.eof()||!complete)throw std::runtime_error("Incomplete progress file");
    return records;
}
// A Gallery page is a set of seen entries. A stale catalog or a failed
// initial read can leave zeros for entries already viewed on disk. Merge
// those pages on both the pending overlay and the final read before save.
inline bool apply_progress_updates(ProgressRecords& records,const ProgressRecords& updates) {
    constexpr std::string_view prefix="GalleryViewed_";
    bool changed=false;
    for(const auto& [key,value]:updates) {
        validate_progress_record(key,value);
        auto [it,inserted]=records.try_emplace(key,value);
        if(inserted){changed=true;continue;}
        auto& prior=it->second;
        if(prior==value)continue;
        if(key.rfind(prefix,0)==0&&key.size()>prefix.size()&&key[prefix.size()]!='0'&&
           key.find_first_not_of("0123456789",prefix.size())==std::string::npos&&
           value.size()==128&&value.find_first_not_of("01")==std::string::npos) {
            if(prior.size()<128){prior.resize(128,'0');changed=true;}
            for(std::size_t i=0;i<128;++i)
                if(value[i]=='1'&&prior[i]!='1'){prior[i]='1';changed=true;}
        }else {prior=value;changed=true;}
    }
    return changed;
}
inline ProgressRecords merge_progress_records(const std::filesystem::path& file,const ProgressRecords& updates) {
    if(std::filesystem::is_symlink(file))throw std::runtime_error("Invalid progress destination");
    auto records=read_progress_records(file);
    if(!apply_progress_updates(records,updates))return records;
    auto staging=file;
    staging+=".tmp-"+std::to_string(std::chrono::steady_clock::now().time_since_epoch().count());
    if(!std::filesystem::create_directory(staging))throw std::runtime_error("Cannot stage progress file");
    struct Cleanup {
        std::filesystem::path directory,file;
        ~Cleanup(){std::error_code e;std::filesystem::remove(file,e);std::filesystem::remove(directory,e);}
    } cleanup{staging,staging/"progress.ini"};
    std::ofstream out;out.exceptions(std::ios::failbit|std::ios::badbit);
    out.open(cleanup.file,std::ios::binary);out<<"rough-cut-progress 1\n";
    for(const auto& [key,value]:records)out<<std::quoted(key)<<' '<<std::quoted(value)<<'\n';
    out<<"\"end\" \"1\"\n";out.close();
    // Escaping expands rows and the end marker also counts toward the
    // reader's limit. Never publish a replacement we could not reload.
    if(read_progress_records(cleanup.file)!=records)throw std::runtime_error("Incomplete staged progress");
    std::filesystem::rename(cleanup.file,file);
    return records;
}
} // namespace skullgirls
