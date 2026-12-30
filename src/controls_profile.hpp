#pragma once

#include "original_controls_input.hpp"
#include "original_controls_macros.hpp"
#include "original_controls_sequence.hpp"
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <sstream>
#include <stdexcept>

namespace skullgirls {

// Host-owned persistence and composition of the recovered Controls functions.
// This is a Rough Cut profile, not an original Steam save-file decoder.
struct ControlsProfile {
    OriginalControlsSettings settings;
    OriginalControlBindingTables tables;
    OriginalControlsMacroBindings macros;
    std::array<int, 2> keyboard_slots{0, 1};

    ControlsProfile() {
        // Initialize both banks before Restore Defaults publishes both sides.
        original_controls_reset_keyboard_table(1, tables);
        original_controls_reset_keyboard_table(0, tables);
        for (unsigned side = 0; side < 2; ++side) {
            original_controls_reset_pad_table(side, tables);
            original_controls_publish_tables(side, settings, tables);
        }
        restore(0);
        restore(1);
    }

    std::string value(std::string_view key, unsigned side) const {
        const auto found = settings.find(std::string(key) + std::to_string(side));
        return found == settings.end() ? std::string{} : found->second;
    }

    void reload_macros() {
        // Loading a profile starts a new input context. Subsequent edits use
        // the original publisher, including its keyboard-append behavior.
        macros = {};
        for (unsigned side = 0; side < 2; ++side)
            for (unsigned macro = 0; macro < 2; ++macro)
                original_controls_publish_macro(side, macro,
                    original_controls_parse_macro(value(macro ? "OPT_STR_MACRO2" : "OPT_STR_MACRO1", side)), macros);
    }

    void restore(unsigned side) {
        original_controls_restore_and_sync(side, unsigned(keyboard_slots.at(side)), settings, tables);
        reload_macros();
    }

    // Explicit migration of the preview's fixed layout. A fresh profile uses
    // the original defaults above; an existing preview user can retain their
    // current two-player keyboard and controller layout until they edit it.
    void migrate_preview_layout() {
        constexpr int keyboard[2][10] = {
            {38, 40, 37, 39, 'A', 'S', 'D', 'Z', 'X', 'C'},
            {'I', 'K', 'J', 'L', 'V', 'B', 'N', 'F', 'G', 'H'}
        };
        for (unsigned side = 0; side < 2; ++side) {
            for (unsigned i = 0; i < 4; ++i)
                tables.keyboard[side][i] = tables.keyboard[side][i + 4] = {false, keyboard[side][i]};
            for (unsigned i = 0; i < 6; ++i) tables.keyboard[side][i + 8] = {false, keyboard[side][i + 4]};
            for (unsigned i = 14; i < 20; ++i) tables.keyboard[side][i] = {false, 223};
            tables.pad[side][10] = {true, 17}; // HP: right trigger.
            tables.pad[side][13] = {true, 16}; // HK: left trigger.
            tables.pad[side][16] = {true, 8};
            tables.pad[side][17] = {true, 9};
            settings["OPT_STR_MACRO1" + std::to_string(side)] = "{lp}{mp}{hp}";
            settings["OPT_STR_MACRO2" + std::to_string(side)] = "{lk}{mk}{hk}";
            settings["OPT_STR_RIGHTSTICKASSIST" + std::to_string(side)] = "Off";
            original_controls_publish_tables(side, settings, tables);
        }
        reload_macros();
    }

    struct Input { unsigned held = 0; bool start = false, select = false; };
    Input input(unsigned side, const OriginalControlsPad& pad,
            const OriginalControlsKeyboard& keyboard, OriginalControlsInputPolicy policy = {},
            bool up_priority = false, bool right_stick_assists = true) const {
        const auto held = [&](unsigned action) {
            return original_controls_action_held(side, action, keyboard_slots, tables, pad, keyboard, policy);
        };
        // 00454630 combines the D-pad and analog direction bindings before
        // resolving simultaneous opposites. DAT_00C5EA4A enables Up priority.
        const bool up = held(0) || held(4), down = held(1) || held(5);
        const bool left = held(2) || held(6), right = held(3) || held(7);
        Input result;
        if (left != right) result.held |= left ? 1u : 2u;
        if (up != down) result.held |= up ? 8u : 4u;
        else if (up && up_priority) result.held |= 8u;
        for (unsigned i = 0; i < 6; ++i) if (held(i + 8)) result.held |= 1u << (i + 4);
        result.start = held(14);
        result.select = held(15);
        // 00456AC0 tests the combined binding but consumes the player's pad
        // macro vector for either device. The separate keyboard vector is
        // retained by the original publisher; it is not substituted here.
        for (unsigned macro = 0; macro < 2; ++macro)
            if (held(macro + 16))
                for (auto button : macros.pad.at(side)[macro])
                    if (button < 6) result.held |= 1u << (button + 4);
        if (right_stick_assists && pad.assigned && value("OPT_STR_RIGHTSTICKASSIST", side) == "On") {
            if (held(18)) result.held |= (1u << 7) | (1u << 5); // LK + MP.
            if (held(19)) result.held |= (1u << 8) | (1u << 6); // MK + HP.
        }
        return result;
    }

    // Read transactionally: a truncated or malformed file leaves this profile
    // untouched. Empty/unmapped original option values are still valid data.
    void load(const std::filesystem::path& file) {
        std::ifstream in(file, std::ios::binary);
        if (!in) throw std::runtime_error("Cannot open controls profile");
        std::string line;
        // The rest of the row reader already accepts both LF and CRLF.
        if (!std::getline(in, line) || (line != "rough-cut-controls 1" && line != "rough-cut-controls 1\r"))
            throw std::runtime_error("Unsupported controls profile");
        auto candidate = *this;
        unsigned rows = 0;
        bool complete = false;
        while (std::getline(in, line)) {
            if (line.size() > 4096 || ++rows > 512) throw std::runtime_error("Invalid controls profile");
            std::istringstream row(line);
            std::string key, value;
            if (!(row >> std::quoted(key) >> std::quoted(value))) throw std::runtime_error("Invalid controls profile row");
            row >> std::ws;
            if (!row.eof() || key.find_first_of("\r\n\0", 0, 3) != std::string::npos ||
                value.find_first_of("\r\n\0", 0, 3) != std::string::npos)
                throw std::runtime_error("Invalid controls profile value");
            if (complete) throw std::runtime_error("Trailing controls profile data");
            if (key == "end" && value == "1") { complete = true; continue; }
            if (key == "keyboard_slot_0" || key == "keyboard_slot_1") {
                if (value != "0" && value != "1") throw std::runtime_error("Invalid controls keyboard slot");
                candidate.keyboard_slots[key.back() - '0'] = value[0] - '0';
            } else if (key.compare(0, 8, "OPT_STR_") == 0) candidate.settings[key] = value;
            else throw std::runtime_error("Unknown controls profile field");
        }
        if (in.bad() || !in.eof() || !complete) throw std::runtime_error("Incomplete controls profile");
        for (unsigned side = 0; side < 2; ++side) original_controls_reload_tables(side, candidate.settings, candidate.tables);
        candidate.reload_macros();
        *this = std::move(candidate);
    }

    void save(const std::filesystem::path& file, bool preserve_existing = false) const {
        auto values = settings;
        for (unsigned side = 0; side < 2; ++side) original_controls_publish_tables(side, values, tables);
        const auto stamp = std::to_string(std::chrono::steady_clock::now().time_since_epoch().count());
        auto staging = file;
        staging += ".tmp-" + stamp;
        if (!std::filesystem::create_directory(staging)) throw std::runtime_error("Cannot stage controls profile");
        struct Cleanup {
            std::filesystem::path directory, file;
            ~Cleanup() {
                std::error_code error;
                std::filesystem::remove(file, error);
                std::filesystem::remove(directory, error);
            }
        } cleanup{staging, staging / "controls.ini"};
        std::ofstream out;
        out.exceptions(std::ios::failbit | std::ios::badbit);
        out.open(cleanup.file, std::ios::binary);
        out << "rough-cut-controls 1\n";
        for (unsigned side = 0; side < 2; ++side)
            out << std::quoted("keyboard_slot_" + std::to_string(side)) << ' '
                << std::quoted(std::to_string(keyboard_slots[side])) << '\n';
        for (const auto& [key, value] : values) {
            if (key.find_first_of("\r\n\0", 0, 3) != std::string::npos ||
                value.find_first_of("\r\n\0", 0, 3) != std::string::npos)
                throw std::runtime_error("Invalid controls profile value");
            out << std::quoted(key) << ' ' << std::quoted(value) << '\n';
        }
        out << "\"end\" \"1\"\n";
        out.close();
        // A partial profile can expand when the binding tables are published.
        // Validate the staged rows against the reader before replacing its source.
        ControlsProfile{}.load(cleanup.file);
        // Accept after a failed load replaces fallback bindings on disk.
        // Keep the unreadable file intact until both writes have succeeded.
        if (preserve_existing && std::filesystem::exists(file)) {
            if (!std::filesystem::is_regular_file(std::filesystem::symlink_status(file)))
                throw std::runtime_error("Cannot back up the Controls profile");
            auto backup = file;
            backup += ".bak-" + stamp;
            std::filesystem::copy_file(file, backup, std::filesystem::copy_options::none);
        }
        std::filesystem::rename(cleanup.file, file);
    }
};

} // namespace skullgirls
