#pragma once
#include <chrono>
#include <filesystem>
#include <fstream>
#include <set>
#include <stdexcept>
#include <string>

namespace skullgirls {
inline std::set<std::string> read_progress(const std::filesystem::path& file) {
    std::set<std::string> records;
    if (!std::filesystem::exists(file)) return records;
    if (!std::filesystem::is_regular_file(file)) throw std::runtime_error("Invalid progress file");
    std::ifstream input(file, std::ios::binary);
    if (!input) throw std::runtime_error("Cannot open progress");
    for (std::string line; std::getline(input, line);) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (!line.empty()) records.insert(line);
    }
    if (input.bad() || !input.eof()) throw std::runtime_error("Cannot read progress");
    return records;
}

inline bool load_progress(const std::filesystem::path& file, std::set<std::string>& records) {
    records.clear();
    try {
        records = read_progress(file);
        return true;
    } catch (const std::exception&) { return false; }
}

inline bool save_progress(const std::filesystem::path& file, const std::string& id) {
    if (id.empty() || id.find_first_of("\r\n") != std::string::npos) return false;
    try {
        // Preserve entries from other catalogs and saves made since the menu opened.
        if (std::filesystem::is_symlink(file)) return false;
        auto records = read_progress(file);
        if (!records.insert(id).second) return true;
        auto staging = file;
        staging += ".tmp-" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count());
        if (!std::filesystem::create_directory(staging)) return false;
        struct Cleanup {
            std::filesystem::path directory, pending;
            ~Cleanup() {
                std::error_code ec;
                std::filesystem::remove(pending, ec);
                std::filesystem::remove(directory, ec);
            }
        } cleanup{staging, staging / "progress.txt"};
        std::ofstream out(cleanup.pending);
        out.exceptions(std::ios::failbit | std::ios::badbit);
        for (const auto& record : records) out << record << '\n';
        out.close();
        std::filesystem::rename(cleanup.pending, file);
        return true;
    } catch (const std::exception&) { return false; }
}

// A final result may get only one simulation tick. Keep its ID until the
// write succeeds and retry on menu transitions, never on every idle frame.
struct ProgressQueue {
    std::filesystem::path path;
    std::set<std::string> pending;
    bool sync(const std::filesystem::path& file,std::set<std::string>& completed,bool reload) {
        if(file!=path) {
            path=file;
            pending.clear();
            completed.clear();
            reload=true;
        }
        while(!pending.empty()) {
            if(!save_progress(file,*pending.begin()))return false;
            pending.erase(pending.begin());
            reload=true;
        }
        if(reload) {
            std::set<std::string> records;
            if(!load_progress(file,records))return false;
            completed.swap(records);
        }
        return true;
    }
};
}
