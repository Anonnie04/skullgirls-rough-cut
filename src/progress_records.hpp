#pragma once
#include "original_progress.hpp"
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <sstream>
#include <stdexcept>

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
inline ProgressRecords merge_progress_records(const std::filesystem::path& file,const ProgressRecords& updates) {
    if(std::filesystem::is_symlink(file))throw std::runtime_error("Invalid progress destination");
    auto records=read_progress_records(file);
    bool changed=false;
    for(const auto& [key,value]:updates) {
        validate_progress_record(key,value);
        const auto found=records.find(key);
        if(found==records.end()||found->second!=value){records[key]=value;changed=true;}
    }
    if(!changed)return records;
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
    std::filesystem::rename(cleanup.file,file);
    return records;
}
} // namespace skullgirls
