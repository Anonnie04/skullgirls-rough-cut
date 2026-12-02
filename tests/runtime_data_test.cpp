#include "runtime_data.hpp"

#include <chrono>
#include <fstream>
#include <iostream>
#include <string>

int main()
{
    const auto root = std::filesystem::temp_directory_path() /
        ("rough-cut-paths-" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    struct Cleanup {
        std::filesystem::path directory;
        ~Cleanup() { std::error_code error; std::filesystem::remove_all(directory, error); }
    } cleanup{root};
    try {
        const auto data = root / "runtime/data02";
        std::filesystem::create_directories(data);
        const auto check = [](bool passed) { if (!passed) throw std::runtime_error("Runtime path resolution failed"); };
        for (const auto* name : {"core.gfs", "ui.gfs", "ui-win.gfs", "sprites.gfs", "characters-foits.gfs",
                                 "characters-art.gfs", "stages.gfs", "stages-textures.gfs", "stages-textures2d.gfs"})
            std::ofstream{data / name};
        check(skullgirls::resolve_runtime_data(root / "runtime/skullgirls-main-menu.exe") == data);
        check(skullgirls::resolve_runtime_data(root / "build/Release/skullgirls-main-menu.exe") == data);
        check(skullgirls::resolve_runtime_data(root / "unused.exe", data) == data);
        check(skullgirls::resolve_runtime_data(root / "unused.exe", root / "runtime") == data);
        bool rejected = false;
        try { skullgirls::resolve_runtime_data(root / "unused.exe", root / "missing"); }
        catch (const std::runtime_error&) { rejected = true; }
        check(rejected);
        std::filesystem::rename(data, root / "runtime/data01");
        check(skullgirls::resolve_runtime_data(root / "runtime/skullgirls-main-menu") == root / "runtime/data01");
        check(skullgirls::resolve_runtime_data(root / "unused", root / "runtime") == root / "runtime/data01");
        std::filesystem::rename(root / "runtime/data01", data);
        std::filesystem::remove(data / "core.gfs");
        check(!skullgirls::is_runtime_data(data));
        std::ofstream{data / "core.gfs"};
        const auto other = root / std::filesystem::u8path("Original Game - \xc3\xa9/data01");
        std::filesystem::create_directories(other);
        for (const auto& file : std::filesystem::directory_iterator(data))
            std::filesystem::copy_file(file.path(), other / file.path().filename());
        const auto installed = root / "Installed Game";
        std::filesystem::create_directories(installed);
        const auto config = installed / "game-data.ini";
        const auto write_config = [&](const std::filesystem::path& first, const std::filesystem::path& second) {
            std::ofstream out(config, std::ios::binary);
            out << "\xef\xbb\xbf[GameData]\r\nData01=" << first.u8string()
                << "\r\nData02=" << second.u8string() << "\r\n";
        };
        write_config(other, data);
        check(skullgirls::resolve_runtime_data(installed / "game.exe") == data);
        // Explicit overrides still work for diagnostics and portable tools.
        check(skullgirls::resolve_runtime_data(installed / "game.exe", other) == other);
        for (const auto& invalid : {root / "missing", data, std::filesystem::path("relative")}) {
            write_config(invalid, data);
            rejected = false;
            try { skullgirls::resolve_runtime_data(installed / "game.exe"); }
            catch (const std::runtime_error&) { rejected = true; }
            check(rejected);
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
