#include "progress.hpp"
#include <iostream>

int main() {
    namespace fs = std::filesystem;
    using namespace skullgirls;
    const auto root = fs::temp_directory_path() /
        ("rough-cut-progress-" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    if (!fs::create_directory(root)) return 1;
    struct Cleanup {
        fs::path root;
        ~Cleanup() { std::error_code ec; fs::remove_all(root, ec); }
    } cleanup{root};
    const auto file = root / "progress.txt";
    std::set<std::string> loaded{"stale"};
    if (!load_progress(file, loaded) || !loaded.empty()) return 2;
    if (!save_progress(file, "lesson")) return 3;
    std::ofstream(file, std::ios::binary | std::ios::app) << "trial\r\ntrial\nlegacy";
    if (!save_progress(file, "next") || !save_progress(file, "next")) return 4;
    if (save_progress(file, "bad\nkey") || save_progress(file, "")) return 5;
    if (!load_progress(file, loaded) ||
        loaded != std::set<std::string>{"lesson","trial","legacy","next"}) return 6;
    if (save_progress(root, "invalid") || load_progress(root, loaded) || !loaded.empty()) return 7;
    if (save_progress(root / "missing" / "file", "entry")) return 8;
    for (const auto& item : fs::directory_iterator(root)) if (item.path() != file) return 9;
    return 0;
}
