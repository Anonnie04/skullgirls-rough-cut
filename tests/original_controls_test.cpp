#include "original_controls.hpp"
#include "original_controls_bindings.hpp"
#include "original_controls_defaults.hpp"
#include "original_controls_sync.hpp"
#include "original_controls_skip.hpp"
#include "original_controls_mapping.hpp"
#include "original_controls_capture_update.hpp"
#include "original_controls_sequence.hpp"
#include "original_controls_labels.hpp"
#include "original_controls_glyph.hpp"
#include "original_controls_choices.hpp"
#include "original_controls_option_change.hpp"
#include "original_controls_direct_mapping.hpp"
#include "original_controls_binding_choice.hpp"
#include "original_controls_macros.hpp"
#include <iomanip>
#include <cstring>
#include <iostream>
#include <stdexcept>
#include <string>

using namespace skullgirls;
static void check(bool value, const char* message) {
    if (!value) throw std::runtime_error(message);
}

// Text protocol for independent execution of identical snapshots by the
// pinned original. Float bit patterns preserve threshold-adjacent/NaN inputs.
static int probe() {
    char kind;
    while (std::cin >> kind) {
        int index, second;
        if (kind == 'A') {
            unsigned player, macro;
            int attack;
            bool clear, present;
            std::string previous;
            OriginalControlsMacroEditState state;
            std::cin >> player >> macro >> attack >> clear >> state.started >> state.handler_dirty
                >> state.pane_dirty >> present >> std::quoted(previous);
            state.highlight = -7;
            OriginalControlsSettings settings;
            const auto key = std::string(macro == 0 ? "OPT_STR_MACRO1" : "OPT_STR_MACRO2") + std::to_string(player);
            if (present) settings[key] = previous;
            OriginalControlsMacroBindings bindings;
            bindings.pad[player][macro] = {9, 8};
            bindings.keyboard[player][macro] = {8, 9};
            const auto result = original_controls_edit_macro(player, macro, attack, clear, 177, state, settings, bindings);
            std::cout << state.started << ' ' << state.waiting << ' ' << state.handler_dirty << ' ' << state.pane_dirty
                << ' ' << state.highlight << ' ' << result.edited << ' ' << result.changed
                << ' ' << std::quoted(result.read_key) << ' ' << std::quoted(result.value)
                << ' ' << settings.count(key) << ' ' << std::quoted(settings.count(key) ? settings.at(key) : "");
            for (const auto* values : {&bindings.pad[player][macro], &bindings.keyboard[player][macro]}) {
                std::cout << ' ' << values->size();
                for (const auto value : *values) std::cout << ' ' << value;
            }
            std::cout << '\n';
        } else if (kind == 'a') {
            std::string hex, text;
            unsigned count, value;
            std::cin >> hex >> count;
            if (hex != "-") for (std::size_t i = 0; i < hex.size(); i += 2)
                text.push_back(char(std::stoul(hex.substr(i, 2), nullptr, 16)));
            std::set<unsigned> buttons;
            for (unsigned i = 0; i < count; ++i) { std::cin >> value; buttons.insert(value); }
            const auto parsed = original_controls_parse_macro(text);
            unsigned mask = 0;
            for (const auto button : parsed) mask |= 1u << button;
            std::cout << mask << ' ' << std::quoted(original_controls_format_macro(parsed))
                << ' ' << std::quoted(original_controls_format_macro(buttons)) << '\n';
        } else if (kind == 'B') {
            unsigned player, requested, flags;
            int input_kind, count;
            bool visible;
            OriginalControlsChoiceRow row;
            std::cin >> player >> input_kind >> visible >> flags >> row.selected >> requested
                >> std::quoted(row.keyword) >> count;
            row.choices.resize(count);
            for (auto& value : row.choices) std::cin >> std::quoted(value);
            std::array<int, 2> pads, slots;
            for (auto& value : pads) std::cin >> value;
            for (auto& value : slots) std::cin >> value;
            OriginalControlBindingTables tables;
            for (unsigned side = 0; side < 2; ++side)
                for (auto* table : {&tables.keyboard[side], &tables.pad[side]})
                    for (auto& binding : *table) std::cin >> binding.gamepad >> binding.code;
            row.pad_suffix = (flags & 1) != 0;
            row.alternate_store = (flags & 2) != 0;
            bool restart_dirty = (flags & 8) != 0, handler_dirty = restart_dirty,
                pane_dirty = restart_dirty, remapping = (flags & 16) != 0;
            OriginalControlsSettings settings, alternate_settings;
            std::vector<int> snapshots;
            const auto snapshot = [&] { snapshots.push_back(row.selected); snapshots.push_back(remapping); };
            const auto result = original_controls_change_binding_choice(row, requested, player, input_kind,
                visible, (flags & 4) != 0, restart_dirty, handler_dirty, pane_dirty, remapping,
                pads, slots, tables, settings, alternate_settings, snapshot,
                [&](unsigned side) { check(side == player, "Refresh player"); snapshot(); row.selected = 99; });
            std::cout << row.selected << ' ' << restart_dirty << ' ' << handler_dirty << ' ' << pane_dirty
                << ' ' << remapping << ' ' << result.events.size();
            for (const auto& event : result.events) std::cout << ' ' << std::quoted(event.first) << ' ' << std::quoted(event.second);
            for (const auto* source : {&settings, &alternate_settings}) {
                std::cout << ' ' << source->size();
                for (const auto& entry : *source) std::cout << ' ' << std::quoted(entry.first) << ' ' << std::quoted(entry.second);
            }
            std::cout << ' ' << result.writes.size();
            for (const auto& write : result.writes) std::cout << ' ' << std::quoted(write.first) << ' ' << std::quoted(write.second);
            for (unsigned side = 0; side < 2; ++side)
                for (const auto* table : {&tables.keyboard[side], &tables.pad[side]})
                    for (const auto& binding : *table) std::cout << ' ' << binding.gamepad << ' ' << binding.code;
            std::cout << ' ' << snapshots.size();
            for (const auto value : snapshots) std::cout << ' ' << value;
            std::cout << '\n';
        } else if (kind == 't') {
            unsigned player;
            int pad, assigned, code;
            std::string action;
            std::cin >> pad >> player >> assigned >> code >> std::quoted(action);
            OriginalControlBindingTables tables;
            for (unsigned side = 0; side < 2; ++side)
                for (auto* table : {&tables.keyboard[side], &tables.pad[side]})
                    for (auto& binding : *table) std::cin >> binding.gamepad >> binding.code;
            const int result = pad ? original_controls_map_pad_code(player, assigned, action, code, tables)
                                   : original_controls_map_keyboard_code(player, assigned, action, code, tables);
            std::cout << result;
            for (unsigned side = 0; side < 2; ++side)
                for (const auto* table : {&tables.keyboard[side], &tables.pad[side]})
                    for (const auto& binding : *table) std::cout << ' ' << binding.gamepad << ' ' << binding.code;
            std::cout << '\n';
        } else if (kind == 'o') {
            int option, player, input_kind, count;
            unsigned requested;
            bool visible, restart_required, restart_dirty, handler_dirty, pane_dirty;
            OriginalControlsChoiceRow row;
            std::cin >> option >> player >> input_kind >> visible >> restart_required
                >> restart_dirty >> handler_dirty >> pane_dirty >> row.pad_suffix
                >> row.alternate_store >> row.selected >> requested >> count;
            row.choices.resize(count);
            for (auto& value : row.choices) std::cin >> std::quoted(value);
            OriginalControlsSettings settings, alternate_settings;
            const auto result = original_controls_change_display_option(
                static_cast<OriginalControlsDisplayOption>(option), row, requested, player,
                input_kind, visible, restart_required, restart_dirty, handler_dirty, pane_dirty,
                settings, alternate_settings);
            std::cout << row.selected << ' ' << restart_dirty << ' ' << handler_dirty << ' ' << pane_dirty
                << ' ' << result.events.size();
            for (const auto& event : result.events) std::cout << ' ' << std::quoted(event.first) << ' ' << std::quoted(event.second);
            for (const auto* source : {&settings, &alternate_settings}) {
                std::cout << ' ' << source->size();
                for (const auto& entry : *source) std::cout << ' ' << std::quoted(entry.first) << ' ' << std::quoted(entry.second);
            }
            std::cout << '\n';
        } else if (kind == 'F') {
            int player, count;
            bool disabled;
            std::cin >> player >> disabled >> count;
            std::vector<OriginalControlsChoiceRow> rows(count);
            for (auto& row : rows) {
                std::cin >> row.type >> std::quoted(row.keyword) >> row.pad_suffix
                    >> row.alternate_store >> row.selected >> count;
                row.choices.resize(count);
                for (auto& choice : row.choices) std::cin >> std::quoted(choice);
            }
            OriginalControlsSettings settings, alternate_settings;
            for (auto* source : {&settings, &alternate_settings}) {
                std::cin >> count;
                for (int i = 0; i < count; ++i) {
                    std::string key, value;
                    std::cin >> std::quoted(key) >> std::quoted(value);
                    (*source)[key] = value;
                }
            }
            const auto reads = original_controls_refresh_choices(rows, disabled, player, settings, alternate_settings);
            std::cout << rows.size();
            for (const auto& row : rows) std::cout << ' ' << row.selected;
            std::cout << ' ' << reads.size();
            for (const auto& read : reads) std::cout << ' ' << read.alternate_store << ' ' << std::quoted(read.read_key);
            std::cout << '\n';
        } else if (kind == 'f') {
            std::string keyword;
            bool pad, alternate;
            int player, count;
            std::cin >> std::quoted(keyword) >> pad >> alternate >> player >> count;
            std::vector<std::string> choices(count);
            for (auto& choice : choices) std::cin >> std::quoted(choice);
            OriginalControlsSettings settings, alternate_settings;
            for (auto* source : {&settings, &alternate_settings}) {
                std::cin >> count;
                for (int i = 0; i < count; ++i) {
                    std::string key, value;
                    std::cin >> std::quoted(key) >> std::quoted(value);
                    (*source)[key] = value;
                }
            }
            const auto result = original_controls_selected_choice(keyword, pad, alternate, player,
                choices, settings, alternate_settings);
            std::cout << result.index << ' ' << result.alternate_store << ' '
                << std::quoted(result.read_key) << '\n';
        } else if (kind == 'j' || kind == 'I') {
            unsigned device;
            unsigned player = 0;
            int count;
            std::string localized;
            std::array<int, 5> detected;
            OriginalControlsSettings settings;
            if (kind == 'I') std::cin >> player;
            std::cin >> device;
            for (auto& style : detected) std::cin >> style;
            if (kind == 'I') std::cin >> std::quoted(localized);
            std::cin >> count;
            for (int i = 0; i < count; ++i) {
                std::string key, value;
                std::cin >> std::quoted(key) >> std::quoted(value);
                settings[key] = value;
            }
            if (kind == 'j') {
                const auto selected = original_controls_glyph_style(device, detected, settings);
                std::cout << selected.style << ' ' << std::quoted(selected.read_key) << '\n';
            } else {
                OriginalControlBindingTables tables;
                for (unsigned side = 0; side < 2; ++side)
                    for (auto* table : {&tables.keyboard[side], &tables.pad[side]})
                        for (auto& binding : *table) std::cin >> binding.gamepad >> binding.code;
                const auto result = original_controls_detected_labels(player, device, detected, settings, tables, localized);
                std::cout << result.cached_style << ' ' << result.reads.size();
                for (const auto& key : result.reads) std::cout << ' ' << std::quoted(key);
                for (const auto& label : result.labels) std::cout << ' ' << std::quoted(label);
                std::cout << '\n';
            }
        } else if (kind == 'l') {
            unsigned code;
            int style;
            std::cin >> code >> style;
            std::cout << std::quoted(original_controls_keyboard_caption(code)) << ' '
                << std::quoted(original_controls_pad_glyph(code, style)) << '\n';
        } else if (kind == 'H') {
            unsigned player;
            int style;
            std::string localized;
            std::cin >> player >> style >> std::quoted(localized);
            OriginalControlBindingTables tables;
            for (unsigned side = 0; side < 2; ++side)
                for (auto* table : {&tables.keyboard[side], &tables.pad[side]})
                    for (auto& binding : *table) std::cin >> binding.gamepad >> binding.code;
            for (const auto& label : original_controls_binding_labels(player, style, tables, localized))
                std::cout << std::quoted(label) << ' ';
            std::cout << '\n';
        } else if (kind == 'q') {
            OriginalControlsKeyboard keyboard;
            int first, second, previous, current;
            std::cin >> first >> second >> previous >> current;
            if (first >= 0) {
                keyboard.previous.at(first) = previous;
                keyboard.current.at(first) = current;
            }
            if (second >= 0) keyboard.current.at(second) = 1;
            std::cout << original_controls_sequence_key(keyboard) << '\n';
        } else if (kind == 'w') {
            bool waiting;
            std::array<bool, 4> gates;
            int pad, key, horizontal, vertical;
            std::cin >> waiting;
            for (auto& gate : gates) std::cin >> gate;
            std::cin >> pad >> key >> horizontal >> vertical;
            auto allowed = original_controls_release_gate(waiting, gates, pad, key, horizontal, vertical);
            std::cout << allowed << ' ' << waiting << '\n';
        } else if (kind == 'u' || kind == 'v' || kind == 'e') {
            unsigned player;
            std::array<int, 2> slots;
            bool config_all;
            int pfirst, psecond, kfirst, ksecond, count;
            std::string action;
            unsigned action_index = 0;
            bool waiting = false;
            bool prompt_initialized = true;
            std::string selected_keyword, layout;
            OriginalControlsPad pad;
            OriginalControlsKeyboard keys;
            std::cin >> player >> slots[0] >> slots[1] >> config_all
                >> pad.assigned >> pad.connected >> pfirst >> psecond >> kfirst >> ksecond;
            if (kind == 'v' || kind == 'e') std::cin >> action_index >> waiting;
            if (kind == 'e') std::cin >> prompt_initialized >> std::quoted(selected_keyword) >> std::quoted(layout);
            std::cin >> std::quoted(action);
            for (int key : {pfirst, psecond}) if (key >= 0) pad.current.at(key) = 1;
            for (int key : {kfirst, ksecond}) if (key >= 0) keys.current.at(key) = 1;
            OriginalControlBindingTables tables;
            for (unsigned side = 0; side < 2; ++side)
                for (auto* table : {&tables.keyboard[side], &tables.pad[side]})
                    for (auto& binding : *table) std::cin >> binding.gamepad >> binding.code;
            std::vector<OriginalControlsUsedInput> used;
            std::cin >> count;
            for (int i = 0; i < count; ++i) {
                OriginalControlsUsedInput input;
                std::cin >> input.gamepad >> input.code;
                used.push_back(input);
            }
            OriginalControlsSettings settings;
            std::cin >> count;
            for (int i = 0; i < count; ++i) {
                std::string key, value;
                std::cin >> std::quoted(key) >> std::quoted(value);
                settings[key] = value;
            }
            OriginalControlsCaptureUpdate result;
            if (kind == 'v' || kind == 'e') {
                OriginalControlsActiveCapture state{action_index, prompt_initialized, config_all, !config_all, waiting};
                auto active = original_controls_active_capture(player, state, slots, pad, keys, used, tables, settings,
                    selected_keyword, kind == 'e' ? std::string_view(layout) : "MediumOptions2P");
                result = std::move(active.update);
                result.assignment.writes.insert(result.assignment.writes.end(), active.publication.begin(), active.publication.end());
                std::cout << active.completed << ' ' << active.skipped << ' ' << state.action << ' '
                    << state.prompt_initialized << ' ' << state.config_all << ' ' << state.single_bind << ' ' << state.waiting << ' ';
                if (kind == 'e') std::cout << active.intro << ' ' << std::quoted(active.title) << ' '
                    << active.reposition_menu << ' ' << active.menu_position[0] << ' ' << active.menu_position[1] << ' ';
            } else result = original_controls_capture_update(player, slots, pad, keys,
                config_all, action, used, tables, settings);
            std::cout << result.assignment.accepted << ' ' << result.owned << ' ' << result.mapped_code
                << ' ' << (result.capture.kind == OriginalControlsCaptureKind::Duplicate)
                << ' ' << result.assignment.reads.size();
            for (const auto& key : result.assignment.reads) std::cout << ' ' << std::quoted(key);
            std::cout << ' ' << result.assignment.writes.size();
            for (const auto& item : result.assignment.writes)
                std::cout << ' ' << std::quoted(item.first) << ' ' << std::quoted(item.second);
            for (unsigned side = 0; side < 2; ++side)
                for (const auto* table : {&tables.keyboard[side], &tables.pad[side]})
                    for (const auto& binding : *table)
                        std::cout << ' ' << binding.gamepad << ' ' << binding.code;
            std::cout << ' ' << used.size();
            for (const auto& input : used) std::cout << ' ' << input.gamepad << ' ' << input.code;
            std::cout << '\n';
        } else if (kind == 'm' || kind == 'n') {
            unsigned player;
            int slot, first, second;
            bool owned;
            std::string action;
            std::cin >> player >> slot >> first >> second >> owned >> std::quoted(action);
            OriginalControlBindingTables tables;
            for (unsigned side = 0; side < 2; ++side)
                for (auto* table : {&tables.keyboard[side], &tables.pad[side]})
                    for (auto& binding : *table) std::cin >> binding.gamepad >> binding.code;
            int code;
            if (kind == 'm') {
                OriginalControlsKeyboard keyboard;
                if (first >= 0) keyboard.current.at(first) = 1;
                if (second >= 0) keyboard.current.at(second) = 1;
                code = original_controls_map_keyboard(player, slot, action, keyboard, owned, tables);
            } else {
                OriginalControlsPad pad;
                pad.assigned = slot >= 0;
                pad.connected = owned;
                if (first >= 0) pad.current.at(first) = 1;
                if (second >= 0) pad.current.at(second) = 1;
                code = original_controls_map_pad(player, action, pad, tables);
            }
            std::cout << code << ' ' << owned;
            for (unsigned side = 0; side < 2; ++side)
                for (const auto* table : {&tables.keyboard[side], &tables.pad[side]})
                    for (const auto& binding : *table)
                        std::cout << ' ' << binding.gamepad << ' ' << binding.code;
            std::cout << '\n';
        } else if (kind == 's') {
            unsigned player, slot;
            int pad_code, key_code, pad_start, key_start, seed;
            std::string action;
            std::cin >> player >> slot >> pad_code >> key_code >> pad_start >> key_start >> seed >> std::quoted(action);
            OriginalControlBindingTables tables;
            for (unsigned side = 0; side < 2; ++side)
                for (unsigned i = 0; i < 20; ++i) {
                    tables.keyboard[side][i] = {bool((seed + side + i) & 1), int(100 + side * 20 + i)};
                    tables.pad[side][i] = {bool((seed + side + i + 1) & 1), int(200 + side * 20 + i)};
                }
            tables.pad.at(player)[14].code = pad_start;
            tables.keyboard.at(slot)[14].code = key_start;
            std::cout << original_controls_skip(player, slot, pad_code, key_code, action, tables);
            for (unsigned side = 0; side < 2; ++side)
                for (const auto* table : {&tables.keyboard[side], &tables.pad[side]})
                    for (const auto& binding : *table)
                        std::cout << ' ' << binding.gamepad << ' ' << binding.code;
            std::cout << '\n';
        } else if (kind == 'p') {
            OriginalControlsPad pad;
            bool directions;
            std::uint32_t before, after;
            std::cin >> pad.assigned >> pad.connected >> directions >> index >> before >> after >> second;
            std::memcpy(&pad.previous.at(index), &before, 4);
            std::memcpy(&pad.current.at(index), &after, 4);
            if (second >= 0) pad.current.at(second) = 1;
            std::cout << original_controls_pad_capture(pad) << ' '
                      << original_controls_pad_code(pad, directions) << '\n';
        } else if (kind == 'k') {
            OriginalControlsKeyboard keyboard;
            std::int32_t before, after;
            std::cin >> index >> before >> after >> second;
            keyboard.previous.at(index) = before;
            keyboard.current.at(index) = after;
            if (second >= 0) keyboard.current.at(second) = 1;
            std::cout << original_controls_keyboard_capture(keyboard) << ' '
                      << original_controls_keyboard_code(keyboard) << '\n';
        } else if (kind == 'c') {
            bool config_all;
            int pad_slot, key_slot, count;
            std::cin >> config_all >> pad_slot >> key_slot >> count;
            OriginalControlsPad pad;
            OriginalControlsKeyboard keys;
            pad.assigned = pad.connected = true;
            if (pad_slot >= 0) pad.current.at(pad_slot) = 1;
            if (key_slot >= 0) keys.current.at(key_slot) = 1;
            std::vector<OriginalControlsUsedInput> used;
            for (int i = 0; i < count; ++i) {
                bool gamepad;
                int code;
                std::cin >> gamepad >> code;
                used.push_back({gamepad, code});
            }
            auto result = original_controls_capture(pad, keys, config_all, used);
            std::cout << int(result.kind) << ' ' << result.code << ' ' << used.size();
            for (const auto& input : used) std::cout << ' ' << input.gamepad << ' ' << input.code;
            std::cout << '\n';
        } else if (kind == 'b' || kind == 'g' || kind == 'r') {
            int player, slot, count;
            unsigned code;
            std::string action;
            std::cin >> player >> slot >> code >> std::quoted(action) >> count;
            OriginalControlsSettings settings;
            for (int i = 0; i < count; ++i) {
                std::string key, value;
                std::cin >> std::quoted(key) >> std::quoted(value);
                settings[key] = value;
            }
            OriginalControlsAssignment result;
            if (kind == 'r') {
                result.accepted = true; // Protocol completion marker for the native void function.
                result.writes = original_controls_restore_keyboard(player, settings);
            } else result = kind == 'b' ? original_controls_assign_keyboard(player, slot, code, action, settings)
                                       : original_controls_assign_pad(player, code, action, settings);
            std::cout << result.accepted << ' ' << result.reads.size();
            for (const auto& key : result.reads) std::cout << ' ' << std::quoted(key);
            std::cout << ' ' << result.writes.size();
            for (const auto& [key, value] : result.writes)
                std::cout << ' ' << std::quoted(key) << ' ' << std::quoted(value);
            std::cout << '\n';
        } else if (kind == 'd') {
            unsigned player, slot, index;
            int code;
            bool gamepad, fill;
            std::cin >> player >> slot >> index >> code >> gamepad >> fill;
            OriginalControlBindingTables tables;
            for (unsigned side = 0; side < 2; ++side) for (unsigned i = 0; i < 20; ++i) {
                tables.keyboard[side][i] = {bool(i % 2), int(1000 + side * 1000 + i)};
                tables.pad[side][i] = {bool(i % 2), int(3000 + side * 1000 + i)};
            }
            if (fill) for (auto& binding : tables.keyboard[1]) binding = {gamepad, code};
            else tables.keyboard[1].at(index) = {gamepad, code};
            OriginalControlsSettings settings{{"unrelated", "keep"}};
            std::vector<int> calls;
            auto writes = original_controls_restore_pad(player, slot, settings, tables,
                [&](int side) { calls.push_back(10 + side); },
                [&](int side) { calls.push_back(20 + side); });
            if (settings.at("unrelated") != "keep") throw std::runtime_error("Restore erased unrelated settings");
            std::cout << writes.size();
            for (const auto& [key, value] : writes) std::cout << ' ' << std::quoted(key) << ' ' << std::quoted(value);
            for (const auto* banks : {&tables.keyboard, &tables.pad})
                for (const auto& bank : *banks) for (const auto& binding : bank)
                    std::cout << ' ' << binding.gamepad << ' ' << binding.code;
            for (int call : calls) std::cout << ' ' << call;
            std::cout << '\n';
        } else if (kind == 'P' || kind == 'L' || kind == 'S') {
            unsigned player, slot = 0, seed = 0;
            std::cin >> player;
            OriginalControlsSettings settings{{"unrelated", "keep"}};
            if (kind == 'P') std::cin >> seed;
            else if (kind == 'S') std::cin >> slot >> seed;
            else {
                unsigned count;
                std::cin >> count;
                for (unsigned i = 0; i < count; ++i) {
                    std::string key, value;
                    std::cin >> std::quoted(key) >> std::quoted(value);
                    settings[key] = value;
                }
            }
            OriginalControlBindingTables tables;
            for (unsigned side = 0; side < 2; ++side) for (unsigned i = 0; i < 20; ++i) {
                tables.keyboard[side][i] = {bool((i + side) % 2), int((seed + side * 7 + i) % 225)};
                tables.pad[side][i] = {bool((i + side) % 2), int((seed + side * 7 + i) % 42)};
            }
            OriginalControlsAssignment result;
            std::vector<int> calls;
            if (kind == 'P') {
                result.writes = original_controls_publish_tables(player, settings, tables);
                calls = {10 + int(player)};
            } else if (kind == 'L') {
                result.reads = original_controls_reload_tables(player, settings, tables);
                calls = {20 + int(player)};
            } else {
                result = original_controls_restore_and_sync(player, slot, settings, tables);
                calls = {10, 11, 20, 21};
            }
            check(settings.at("unrelated") == "keep", "Sync erased unrelated settings");
            std::cout << result.reads.size();
            for (const auto& key : result.reads) std::cout << ' ' << std::quoted(key);
            std::cout << ' ' << result.writes.size();
            for (const auto& [key, value] : result.writes) std::cout << ' ' << std::quoted(key) << ' ' << std::quoted(value);
            for (const auto* banks : {&tables.keyboard, &tables.pad})
                for (const auto& bank : *banks) for (const auto& binding : bank)
                    std::cout << ' ' << binding.gamepad << ' ' << binding.code;
            for (int call : calls) std::cout << ' ' << call;
            std::cout << '\n';
        } else throw std::runtime_error("Unknown probe kind");
        if (!std::cin) throw std::runtime_error("Incomplete probe input");
    }
    return 0;
}

int main(int argc, char** argv) { try {
    if (argc == 2 && std::string(argv[1]) == "--probe") return probe();
    OriginalControlsPad pad;
    pad.assigned = pad.connected = true;
    pad.current[0] = pad.current[8] = pad.current[29] = 1;
    check(original_controls_pad_code(pad, true) == 8, "Buttons precede directions");
    pad.current[8] = 0;
    check(original_controls_pad_code(pad, true) == 0, "Directions precede triggers");
    check(original_controls_pad_code(pad, false) == 41, "Directions disabled");
    pad.current[0] = 0; pad.current[28] = 1;
    check(original_controls_pad_code(pad, true) == 29, "Trigger priority");
    pad.previous[29] = .5f;
    check(original_controls_pad_code(pad, true) == 28, "Held threshold is not a press");
    pad.connected = false;
    check(!original_controls_pad_capture(pad), "Disconnected capture");
    pad = {}; pad.assigned = pad.connected = true; pad.current[6] = 1;
    check(original_controls_pad_capture(pad) && original_controls_pad_code(pad, true) == 41,
          "Keep capture eligibility distinct from selection");
    OriginalControlsKeyboard keys;
    keys.current[27] = 1;
    check(!original_controls_keyboard_capture(keys), "Escape alone does not bind");
    keys.current[65] = 1;
    check(original_controls_keyboard_capture(keys) && original_controls_keyboard_code(keys) == 27,
          "Keyboard selection scans all slots after capture eligibility");
    keys.previous[27] = 1;
    check(original_controls_keyboard_code(keys) == 65, "Held keys are skipped");
    keys.current[65] = 2;
    check(!original_controls_keyboard_capture(keys), "Only native state one is pressed");
    pad = {}; pad.assigned = pad.connected = true; pad.current[8] = 1;
    keys = {}; keys.current[65] = 1;
    std::vector<OriginalControlsUsedInput> used{{false, 8}};
    check(original_controls_capture(pad, keys, true, used).kind == OriginalControlsCaptureKind::Duplicate,
          "Config All rejects a matching code across input kinds");
    check(used.size() == 1, "Rejected input does not extend capture history");
    check(original_controls_capture(pad, keys, false, used).kind == OriginalControlsCaptureKind::Gamepad,
          "Single binding hands off to swap; pad precedes keyboard");
    check(used.size() == 1, "Single binding does not extend Config All history");
    used.clear();
    check(original_controls_capture(pad, keys, true, used).code == 8 && used.size() == 1 && used[0].gamepad,
          "Config All records the pad input before assignment");
    pad.current[8] = 0;
    check(original_controls_capture(pad, keys, true, used).kind == OriginalControlsCaptureKind::Keyboard
          && used.size() == 2 && !used[1].gamepad && used[1].code == 65,
          "Keyboard fallback records the native code");
    OriginalControlsSettings bindings{{"OPT_STR_DPAD_UPKEY3", "Up Arrow Key"},
        {"OPT_STR_DPAD_DOWNKEY3", "S Key"}, {"OPT_STR_ANALOG_DOWNKEY3", "S Key"}};
    auto assignment = original_controls_assign_keyboard(1, 3, 83, "D-Pad Up", bindings);
    check(assignment.accepted && assignment.writes.size() == 6
          && bindings["OPT_STR_DOWN1"] == "Up Arrow Key"
          && bindings["OPT_STR_ANALOG_DOWNKEY3"] == "Up Arrow Key"
          && bindings["OPT_STR_UP1"] == "S Key"
          && bindings["OPT_STR_DPAD_UPKEY3"] == "S Key"
          && bindings["OPT_STR_ANALOG_UPKEY3"] == "S Key", "Paired direction swap and mapped keyboard slot");
    bindings = {{"OPT_STR_LPKEY3", "A Key"}, {"OPT_STR_DPAD_UPKEY3", "S Key"},
                {"OPT_STR_ANALOG_UPKEY3", "S Key"}};
    assignment = original_controls_assign_keyboard(1, 3, 83, "Light Punch", bindings);
    check(assignment.accepted && assignment.writes.size() == 4
          && bindings["OPT_STR_DPAD_UPKEY3"] == "A Key"
          && bindings["OPT_STR_ANALOG_UPKEY3"] == "S Key"
          && bindings["OPT_STR_LPKEY1"] == "S Key"
          && bindings["OPT_STR_LPKEY3"] == "A Key", "Attack swap preserves native alias and suffix behavior");
    const auto before_invalid = bindings;
    assignment = original_controls_assign_keyboard(1, 3, 0, "Light Punch", bindings);
    check(!assignment.accepted && assignment.reads.empty() && assignment.writes.empty()
          && bindings == before_invalid, "Invalid keyboard code does not access settings");
    bindings.clear();
    assignment = original_controls_assign_keyboard(1, 3, 83, "Analog Left", bindings);
    check(assignment.accepted && bindings["OPT_STR_DPAD_LEFTKEY1"] == "S Key"
          && bindings["OPT_STR_ANALOG_LEFTKEY1"] == "S Key"
          && !bindings.count("OPT_STR_DPAD_LEFTKEY3"), "Horizontal targets use the player suffix");
    bindings = {{"OPT_STR_DPAD_UPPAD1", "ADown"}, {"OPT_STR_DPAD_DOWNPAD1", "AUp"}};
    assignment = original_controls_assign_pad(1, 25, "D-Pad Up", bindings);
    check(assignment.accepted && assignment.writes.size() == 6
          && bindings["OPT_STR_DOWN1"] == "DDown"
          && bindings["OPT_STR_DPAD_DOWNPAD1"] == "DDown"
          && bindings["OPT_STR_ANALOG_DOWNPAD1"] == "ADown"
          && bindings["OPT_STR_UP1"] == "DUp"
          && bindings["OPT_STR_DPAD_UPPAD1"] == "DUp"
          && bindings["OPT_STR_ANALOG_UPPAD1"] == "AUp", "Pad direction swap converts both value aliases");
    const auto before_pad_invalid = bindings;
    assignment = original_controls_assign_pad(1, 40, "D-Pad Up", bindings);
    check(!assignment.accepted && assignment.reads.empty() && bindings == before_pad_invalid,
          "Invalid pad input does not access settings");
    check(original_controls_pad_label(8) == "Button 5" && original_controls_pad_label(9) == "Button 7"
          && original_controls_pad_label(29) == "RAUp", "Native pad slot names");
    bindings = {{"OPT_STR_LPPAD0", "Button 7"}, {"unrelated", "keep"}};
    auto restored = original_controls_restore_keyboard(0, bindings);
    check(restored.size() == 20 && bindings["OPT_STR_RIGHT_ANALOG_UPKEY0"] == "H Key"
          && bindings["OPT_STR_SHORTCUT2KEY0"] == "G Key" && bindings["OPT_STR_LPPAD0"] == "Button 7"
          && bindings["unrelated"] == "keep", "Keyboard defaults preserve other settings");
    restored = original_controls_restore_keyboard(1, bindings);
    check(bindings["OPT_STR_DPAD_UPKEY1"] == "UNMAPPED Key" && bindings["OPT_STR_LKKEY1"] == "Back Slash Key"
          && bindings["OPT_STR_SELECTKEY1"] == "Right Brace Key", "Original second-player defaults");
    OriginalControlBindingTables tables;
    tables.keyboard[1][8] = {true, 65};
    std::vector<int> calls;
    restored = original_controls_restore_pad(1, 0, bindings, tables,
        [&](int side) { calls.push_back(10 + side); }, [&](int side) { calls.push_back(20 + side); });
    check(restored.size() == 24 && bindings["OPT_STR_MACRO11"] == "{lk}{mp}"
          && bindings["OPT_STR_RIGHTSTICKASSIST1"] == "On"
          && tables.keyboard[1][8].code == 223 && !tables.keyboard[1][8].gamepad
          && tables.pad[1][8].code == 14 && tables.pad[1][8].gamepad
          && calls == std::vector<int>({10, 11, 20, 21}), "Pad defaults reset tables and reapply both players in order");
    bindings = {{"OPT_STR_DPAD_UPKEY0", "A Key"}, {"OPT_STR_SHORTCUT2KEY0", "Button 1"}};
    auto read_keys = original_controls_reload_tables(0, bindings, tables);
    check(read_keys.size() == 40 && tables.keyboard[0][1].code == 65
          && tables.keyboard[0][17].code == 0 && tables.pad[0][0].code == 12,
          "Missing settings retain the previous text across the keyboard/pad boundary");
    check(original_controls_parse_pad("{l2}") == 16 && original_controls_parse_pad("{analog_up}") == 25
          && original_controls_parse_pad("Button 1 ") == 40 && original_controls_parse_keyboard("a Key") == 0,
          "Binding parsers preserve exact original names and aliases");
    auto synchronized = original_controls_restore_and_sync(0, 0, bindings, tables);
    check(synchronized.writes.size() == 104 && synchronized.reads.size() == 80
          && tables.keyboard[0][8].code == 65 && !tables.keyboard[0][8].gamepad
          && tables.pad[0][8].code == 14 && tables.pad[0][8].gamepad,
          "Restore performs complete table/settings synchronization");
    tables.pad[1][14].code = 25;
    tables.keyboard[0][14].code = 13;
    tables.pad[1][19] = {false, 28};
    tables.keyboard[0][19] = {true, 66};
    check(original_controls_skip(1, 0, 0, 13, "Right Analog Down", tables)
          && tables.pad[1][19].code == 10 && !tables.pad[1][19].gamepad
          && tables.keyboard[0][19].code == 66,
          "Optional skip uses pad direction alias before keyboard and preserves flags");
    check(original_controls_skip(1, 0, 41, 13, "Right Analog Down", tables)
          && tables.keyboard[0][19].code == 223 && tables.keyboard[0][19].gamepad,
          "Keyboard skip writes the mapped slot without changing its device flag");
    check(!original_controls_skip(1, 0, 25, 13, "Start Button", tables)
          && !original_controls_skip(1, 0, 41, 224, "Macro 1", tables),
          "Required bindings and unmatched Start inputs cannot skip");
    OriginalControlBindingTables mapping_tables;
    for (unsigned side = 0; side < 2; ++side)
        for (unsigned i = 0; i < 20; ++i)
            mapping_tables.keyboard[side][i] = {false, int(300 + side * 20 + i)};
    mapping_tables.keyboard[0][8] = {true, 65};
    mapping_tables.keyboard[0][16] = {true, 86};
    mapping_tables.keyboard[1][0].code = 65;
    OriginalControlsKeyboard mapping_keys;
    mapping_keys.current[65] = 1;
    bool owned = false;
    check(original_controls_map_keyboard(0, 1, "Macro 1", mapping_keys, owned, mapping_tables) == 65
          && owned && mapping_tables.keyboard[0][8].code == 86
          && mapping_tables.keyboard[0][8].gamepad && mapping_tables.keyboard[0][16].code == 86,
          "Keyboard ownership rejection preserves the earlier native swap");
    mapping_tables.keyboard[0][8].code = 65;
    mapping_tables.keyboard[1][0].code = 320;
    mapping_tables.keyboard[1][19].code = 65;
    owned = false;
    check(original_controls_map_keyboard(0, 1, "Macro 1", mapping_keys, owned, mapping_tables) == 65
          && !owned && mapping_tables.keyboard[0][16].code == 65
          && !mapping_tables.keyboard[0][16].gamepad && mapping_tables.keyboard[1][19].code == 65,
          "Same-player collision ends ownership scanning and maps player rather than keyboard slot");
    original_controls_reset_pad_table(0, mapping_tables);
    OriginalControlsPad mapping_pad;
    mapping_pad.assigned = mapping_pad.connected = true;
    mapping_pad.current[22] = mapping_pad.current[29] = 1;
    check(original_controls_map_pad(0, "Light Punch", mapping_pad, mapping_tables) == 22
          && mapping_tables.pad[0][8].code == 2
          && mapping_tables.pad[0][2].code == 14 && mapping_tables.pad[0][6].code == 14,
          "Native pad mapping prioritizes analog before right stick and swaps direction pairs");
    mapping_pad.assigned = false;
    check(original_controls_map_pad(0, "Light Punch", mapping_pad, mapping_tables) == 40,
          "Native pad mapping has its own unavailable-input sentinel");
    OriginalControlBindingTables update_tables;
    OriginalControlsSettings update_settings;
    OriginalControlsPad update_pad;
    OriginalControlsKeyboard update_keys;
    std::vector<OriginalControlsUsedInput> update_history;
    update_pad.assigned = update_pad.connected = true;
    update_pad.current[6] = 1;
    auto update = original_controls_capture_update(0, {0, 1}, update_pad, update_keys,
        true, "Macro 1", update_history, update_tables, update_settings);
    check(!update.assignment.accepted && update.mapped_code == 40
          && update_history.size() == 1 && update_history[0].code == 41,
          "Failed pad mapping retains the pre-mapping capture history");
    update_pad.current.fill(0);
    update_pad.current[22] = update_pad.current[29] = 1;
    update_history.clear();
    update = original_controls_capture_update(0, {0, 1}, update_pad, update_keys,
        true, "Light Punch", update_history, update_tables, update_settings);
    check(update.assignment.accepted && update.mapped_code == 22
          && update_history[0].code == 29 && update_settings["OPT_STR_LPPAD0"] == "ALeft",
          "Capture history and assignment use their distinct original input priorities");
    update_pad.current.fill(0);
    update_keys.current[0] = update_keys.current[65] = 1;
    update_history.clear();
    update = original_controls_capture_update(0, {1, 0}, update_pad, update_keys,
        true, "Light Punch", update_history, update_tables, update_settings);
    check(update.assignment.accepted && update.mapped_code == 65 && update_history[0].code == 0
          && update_tables.keyboard[1][8].code == 65
          && update_settings["OPT_STR_LPKEY1"] == "A Key",
          "Keyboard capture retains zero candidate while mapping rescans and follows slot indirection");
    OriginalControlsKeyboard sequence_keys;
    sequence_keys.current[27] = sequence_keys.current[112] = sequence_keys.current[113] = 1;
    check(original_controls_sequence_key(sequence_keys) == 224,
          "Sequence selector does not synthesize Escape or function-key shortcuts");
    sequence_keys.current[13] = sequence_keys.current[65] = 1;
    check(original_controls_sequence_key(sequence_keys) == 65,
          "Sequence selector prioritizes letters over Return unlike the full ascending scan");
    bool waiting = true;
    check(!original_controls_release_gate(waiting, {true, true, true, true}, 41, 224, 1, 0) && waiting,
          "Release wait includes accumulated menu directions");
    check(original_controls_release_gate(waiting, {true, true, true, true}, 41, 224, 0, 0) && !waiting,
          "Fully released input clears the wait latch");
    check(original_controls_release_gate(waiting, {false, false, false, false}, 8, 65, -1, 1),
          "An unlatched frame bypasses release checks");
    OriginalControlBindingTables active_tables;
    original_controls_reset_keyboard_table(0, active_tables);
    original_controls_reset_pad_table(0, active_tables);
    OriginalControlsSettings active_settings;
    OriginalControlsPad active_pad;
    active_pad.assigned = active_pad.connected = true;
    active_pad.current[12] = 1;
    OriginalControlsKeyboard active_keys;
    std::vector<OriginalControlsUsedInput> active_history;
    OriginalControlsActiveCapture active_state{4, true, true, false, false};
    auto active_result = original_controls_active_capture(0, active_state, {0, 1}, active_pad,
        active_keys, active_history, active_tables, active_settings);
    check(active_state.action == 5 && active_state.waiting && !active_state.prompt_initialized
          && active_state.config_all && !active_result.completed && active_result.publication.empty(),
          "Config All advances and latches without publishing intermediate bindings");
    active_state = {15, true, true, false, false};
    active_pad.current.fill(0);
    active_pad.current[4] = 1;
    const auto history_size = active_history.size();
    active_result = original_controls_active_capture(0, active_state, {0, 1}, active_pad,
        active_keys, active_history, active_tables, active_settings);
    check(active_result.skipped && active_result.completed && active_result.publication.size() == 40
          && active_state.action == 0 && !active_state.config_all && active_state.waiting
          && active_history.size() == history_size && active_tables.pad[0][19].code == 10,
          "Final optional skip completes Config All and publishes without extending history");
    active_state = {12, true, false, true, false};
    active_pad.current.fill(0);
    active_keys.current[13] = 1;
    active_keys.current[65] = 1;
    active_result = original_controls_active_capture(0, active_state, {0, 1}, active_pad,
        active_keys, active_history, active_tables, active_settings);
    check(active_result.skipped && active_result.completed && !active_state.single_bind
          && active_state.waiting && active_tables.keyboard[0][16].code == 223,
          "Single optional binding publishes and exits capture on Start");
    active_result = original_controls_active_capture(0, active_state, {0, 1}, active_pad,
        active_keys, active_history, active_tables, active_settings);
    check(!active_result.completed && !active_result.skipped && active_result.publication.empty(),
          "Latched completed capture does not process the held input again");
    active_state = {0, false, false, true, false};
    active_pad.current.fill(0);
    active_keys.current.fill(0);
    active_history = {{true, 8}};
    active_result = original_controls_active_capture(0, active_state, {0, 1}, active_pad,
        active_keys, active_history, active_tables, active_settings, "OPT_STR_HK");
    check(active_result.intro && active_state.action == 9 && active_state.prompt_initialized
          && active_result.title == "Press the key or button to use for Hard Kick"
          && !active_result.reposition_menu && active_history.size() == 1,
          "Single-bind entry selects the authored keyword and preserves capture history");
    active_state = {0, false, true, false, false};
    active_pad.current[8] = 1;
    active_result = original_controls_active_capture(0, active_state, {0, 1}, active_pad,
        active_keys, active_history, active_tables, active_settings, "OPT_STR_HK", "MediumOptions");
    check(active_result.intro && active_result.title == "Press the key or button to use for Up"
          && active_result.reposition_menu && active_result.menu_position == std::array<float, 2>{426, 229}
          && active_state.action == 1 && active_history.size() == 1 && active_history[0].code == 8
          && active_result.update.capture.kind != OriginalControlsCaptureKind::Duplicate,
          "Config All entry clears history before same-frame capture and requests the original single-pane layout");
    active_state = {0, false, false, true, true};
    active_result = original_controls_active_capture(0, active_state, {0, 1}, active_pad,
        active_keys, active_history, active_tables, active_settings, "OPT_STR_HK");
    check(!active_result.intro && active_result.title.empty() && !active_state.prompt_initialized,
          "Release latch prevents prompt initialization as well as capture");
    check(original_controls_keyboard_caption(0) == "INVALID"
          && original_controls_keyboard_caption(223) == "UNMAPPED"
          && original_controls_keyboard_caption(224) == "{}"
          && original_controls_keyboard_caption(35) == "{End}",
          "Keyboard captions preserve original sentinel and unknown-token behavior");
    check(original_controls_pad_glyph(8, 0) == "{l1XB}"
          && original_controls_pad_glyph(5, 1) == "{stPS}"
          && original_controls_pad_glyph(4, 1) == "{bkPS}"
          && original_controls_pad_glyph(0, 0).empty(),
          "Controller glyphs retain original button numbering and style suffixes");
    OriginalControlBindingTables label_tables;
    label_tables.keyboard[0][0] = {true, 38};
    label_tables.pad[0][0] = {false, 0};
    label_tables.keyboard[0][8] = {true, 65};
    label_tables.pad[0][8] = {false, 8};
    label_tables.keyboard[0][16] = {false, 223};
    label_tables.pad[0][16] = {true, 10};
    auto labels = original_controls_binding_labels(0, 0, label_tables);
    check(labels[0] == "Up / {KUp}" && labels[4] == "{l1XB} / {A}"
          && labels[12] == "UNMAPPED Button / UNMAPPED",
          "Binding refresh uses both native table codes in authored row order");
    labels = original_controls_binding_labels(0, 6, label_tables, "DButton");
    check(labels[4] == "Button {b5} / {A}",
          "The original leading-direction-character removal follows localization");
    const std::array<int, 5> detected_styles{0, 1, 6, 7, -1};
    OriginalControlsSettings glyph_settings{{"OPT_STR_GLYPH_SET3", "pLaYsTaTiOn"}};
    auto glyph_selection = original_controls_glyph_style(3, detected_styles, glyph_settings);
    check(glyph_selection.style == 1 && glyph_selection.read_key == "OPT_STR_GLYPH_SET3",
          "Glyph overrides use the passed device suffix and ignore ASCII case");
    glyph_settings["OPT_STR_GLYPH_SET3"] = "PlayStation ";
    check(original_controls_glyph_style(3, detected_styles, glyph_settings).style == 7
          && original_controls_glyph_style(4, detected_styles, glyph_settings).style == -1,
          "Unknown overrides fall back without trimming or clamping backend styles");
    glyph_selection = original_controls_glyph_style(~0u, detected_styles, glyph_settings);
    check(glyph_selection.style == 7 && glyph_selection.read_key.empty(),
          "Invalid unsigned device IDs return style 7 without reading settings");
    glyph_settings["OPT_STR_GLYPH_SET3"] = "Xbox";
    const auto detected_labels = original_controls_detected_labels(0, 3, detected_styles,
        glyph_settings, label_tables);
    check(detected_labels.cached_style == 0 && detected_labels.reads.size() == 16
          && detected_labels.reads.front() == "OPT_STR_GLYPH_SET3"
          && detected_labels.labels == original_controls_binding_labels(0, 0, label_tables),
          "Label refresh uses assigned device style for every row while retaining player binding tables");
    OriginalControlsSettings primary_choices{{"OPT_STR_SHORTCUT1PAD-1", "Macro 2"}},
        alternate_choices{{"OPT_STR_SHORTCUT1PAD-1", "Macro 1"}, {"OPT_STR_MACRO1PAD", ""}};
    auto choice = original_controls_selected_choice("OPT_STR_SHORTCUT1", true, false, -1,
        {"Macro 1", "Macro 2", "Macro 2"}, primary_choices, alternate_choices);
    check(choice.index == 1 && choice.read_key == "OPT_STR_SHORTCUT1PAD-1" && !choice.alternate_store,
          "Original choice lookup appends PAD before signed player suffix and finds first duplicate");
    choice = original_controls_selected_choice("OPT_STR_SHORTCUT1", true, true, -1,
        {"Macro 1", "Macro 2"}, primary_choices, alternate_choices);
    check(choice.index == 0 && choice.alternate_store,
          "Row flag selects the alternate settings store");
    choice = original_controls_selected_choice("OPT_STR_MACRO1", true, true, 1,
        {""}, primary_choices, alternate_choices);
    check(choice.index == 0 && choice.read_key == "OPT_STR_MACRO1PAD"
          && !original_controls_player_setting("opt_str_shortcut1"),
          "Macro keywords are outside the exact player-suffix list, and empty values can match");
    choice = original_controls_selected_choice("OPT_STR_SHORTCUT1", true, false, -1,
        {"macro 2", "Macro 2 "}, primary_choices, alternate_choices);
    check(choice.index == -1,
          "Choice values match exactly without case folding or trimming");
    std::vector<OriginalControlsChoiceRow> choice_rows{
        {1, "OPT_STR_SHORTCUT1", true, false, {"Macro 1", "Macro 2"}, 9},
        {5, "OPT_STR_SHORTCUT1", true, true, {"Macro 1", "Macro 2"}, 9},
        {0, "OPT_STR_SHORTCUT1", true, false, {"Macro 1", "Macro 2"}, 9},
        {1, "OPT_STR_SHORTCUT2", false, false, {"Macro 1", "Macro 2"}, 9}
    };
    check(original_controls_refresh_choices(choice_rows, true, -1, primary_choices, alternate_choices).empty()
          && choice_rows[0].selected == 9, "Pane suppression prevents selection changes and reads");
    const auto choice_reads = original_controls_refresh_choices(choice_rows, false, -1,
        primary_choices, alternate_choices);
    check(choice_reads.size() == 3 && choice_rows[0].selected == 1 && choice_rows[1].selected == 0
          && choice_rows[2].selected == 9 && choice_rows[3].selected == 9,
          "Choice refresh updates types 1 and 5, preserving unrelated and unmatched indices");
    OriginalControlsChoiceRow display_row{1, "OPT_STR_GLYPH_SET", false, true,
        {"AutoDetect", "Xbox", "PlayStation", "Generic"}, 0};
    bool restart_dirty = false, handler_dirty = false, pane_dirty = false;
    OriginalControlsSettings display_primary, display_alternate;
    auto option_change = original_controls_change_display_option(OriginalControlsDisplayOption::GlyphSet,
        display_row, 3, 1, 0, true, true, restart_dirty, handler_dirty, pane_dirty,
        display_primary, display_alternate);
    check(option_change.accepted && display_row.selected == 3 && restart_dirty && handler_dirty && pane_dirty
          && display_primary.empty() && display_alternate.at("OPT_STR_GLYPH_SET1") == "Generic"
          && option_change.events == std::vector<std::pair<std::string, std::string>>{
              {"animation", "ChoiceRight"}, {"localized-text", "Generic"}, {"write", "OPT_STR_GLYPH_SET1"},
              {"animation", "HideRArrow"}, {"animation", "ShowLArrow"}, {"audio", "MenuSelectH"}},
          "Display option changes preserve store routing, presentation order and dirty flags");
    option_change = original_controls_change_display_option(OriginalControlsDisplayOption::GlyphSet,
        display_row, 3, 1, 2, true, false, restart_dirty, handler_dirty, pane_dirty,
        display_primary, display_alternate);
    check(!option_change.accepted && option_change.events.empty() && display_row.selected == 3,
          "Unchanged choices are silent for input kind 2");
    option_change = original_controls_change_display_option(OriginalControlsDisplayOption::GlyphSet,
        display_row, ~0u, 1, 0, false, false, restart_dirty, handler_dirty, pane_dirty,
        display_primary, display_alternate);
    check(!option_change.accepted && option_change.events ==
          std::vector<std::pair<std::string, std::string>>{{"audio", "MenuSelectEnd"}},
          "Invalid choices request the original endpoint sound without changing state");
    display_row = {1, "OPT_STR_RIGHTSTICKASSIST", true, false, {"On"}, -1};
    option_change = original_controls_change_display_option(OriginalControlsDisplayOption::RightStickAssist,
        display_row, 0, 0, 0, true, false, restart_dirty, handler_dirty, pane_dirty,
        display_primary, display_alternate);
    check(display_primary.at("OPT_STR_RIGHTSTICKASSISTPAD0") == "On"
          && option_change.events[3].second == "HideRArrow" && option_change.events[4].second == "ShowLArrow",
          "A single choice follows the last-choice arrow branch and PAD precedes the player suffix");
    OriginalControlBindingTables direct_tables;
    for (auto* bank : {&direct_tables.keyboard, &direct_tables.pad})
        for (auto& table : *bank) for (unsigned i = 0; i < 20; ++i) table[i] = {false, int(300 + i)};
    direct_tables.pad[0][16] = {false, 39};
    direct_tables.pad[0][0] = direct_tables.pad[0][8] = direct_tables.pad[0][19] = {true, 8};
    check(original_controls_map_pad_code(0, 0, "Macro 1", 8, direct_tables) == 8
          && direct_tables.pad[0][8].code == 39 && !direct_tables.pad[0][8].gamepad
          && direct_tables.pad[0][19].code == 39 && direct_tables.pad[0][0].code == 8
          && direct_tables.pad[0][16].gamepad && direct_tables.pad[0][16].code == 8,
          "Direct pad remapping swaps every non-direction collision and leaves direction rows alone");
    direct_tables.keyboard[0][16] = {true, 70};
    direct_tables.keyboard[0][8] = {false, 65};
    direct_tables.keyboard[1][0] = {false, 65};
    check(original_controls_map_keyboard_code(0, 0, "Macro 1", 65, direct_tables) == 70
          && direct_tables.keyboard[0][8].code == 70 && direct_tables.keyboard[0][8].gamepad
          && direct_tables.keyboard[0][16].code == 70,
          "Direct keyboard ownership rejection returns the previous code but preserves the earlier swap");
    check(original_controls_map_keyboard_code(0, -1, "Macro 1", 65, direct_tables) == 0
          && original_controls_map_pad_code(0, -1, "Macro 1", 8, direct_tables) == 40,
          "Both explicit-code mappers use pad assignment availability with distinct failure sentinels");
    check(original_controls_choice_is_keyboard("UNMAPPED Button")
          && original_controls_choice_is_keyboard("INVALID Button")
          && original_controls_choice_is_keyboard("button 1")
          && !original_controls_choice_is_keyboard("{l1}")
          && original_controls_choice_action("OPT_STR_SHORTCUT2") == "Macro 2"
          && original_controls_choice_action("OPT_STR_MACRO2").empty(),
          "Choice classification and action conversion preserve original exact-name exceptions");
    OriginalControlBindingTables choice_tables;
    for (auto* bank : {&choice_tables.keyboard, &choice_tables.pad})
        for (auto& table : *bank) for (unsigned i = 0; i < 20; ++i) table[i] = {false, int(300 + i)};
    OriginalControlsChoiceRow binding_row{1, "OPT_STR_SHORTCUT1", false, true, {"Previous", "A Key"}, 0};
    bool binding_restart = false, binding_dirty = false, binding_pane_dirty = false, remapping = false;
    OriginalControlsSettings binding_primary, binding_alternate;
    std::vector<int> callback_order;
    const auto binding_change = original_controls_change_binding_choice(binding_row, 1, 0, 0, true, false,
        binding_restart, binding_dirty, binding_pane_dirty, remapping, {0, 1}, {1, 0}, choice_tables,
        binding_primary, binding_alternate,
        [&] { check(remapping && binding_row.selected == 0, "Apply occurs before selected-index update under guard"); callback_order.push_back(1); },
        [&](unsigned side) { check(side == 0 && remapping && binding_row.selected == 0,
            "Refresh occurs under guard with original selection"); callback_order.push_back(2); binding_row.selected = 99; });
    check(binding_change.accepted && binding_change.writes.size() == 41
          && callback_order == std::vector<int>{1, 2} && binding_row.selected == 1 && !remapping
          && choice_tables.keyboard[1][16].code == 65 && choice_tables.keyboard[0][16].code == 316
          && binding_alternate.at("OPT_STR_SHORTCUT10") == "A Key"
          && binding_primary.empty() && binding_alternate.at("OPT_STR_SHORTCUT1KEY0").empty(),
          "Binding choices map the keyboard slot but publish the original player's tables, then overwrite refresh selection");
    remapping = true;
    const auto guarded_change = original_controls_change_binding_choice(binding_row, 0, 0, 0, false, false,
        binding_restart, binding_dirty, binding_pane_dirty, remapping, {0, 1}, {1, 0}, choice_tables,
        binding_primary, binding_alternate, [] { check(false, "Guarded apply must not run"); },
        [](unsigned) { check(false, "Guarded refresh must not run"); });
    check(guarded_change.accepted && guarded_change.writes.size() == 1 && remapping && binding_row.selected == 0,
          "Existing remapping guard suppresses remapping/publication without suppressing the initial option write");
    check(original_controls_format_macro(original_controls_parse_macro("{hk}{lp}{mp}{lp}")) == "{lp}{mp}{hk}",
          "Shortcut text deduplicates and serializes in original button-ID order");
    check(original_controls_parse_macro("alp}}{mp") == std::set<unsigned>{0, 1}
          && original_controls_parse_macro("{LP}{lp }{{hk}}").empty(),
          "Shortcut parser drops the first token byte without validating braces and matches exact lowercase names");
    const std::string nul_macro("{lp}\0{hk}", 9);
    check(original_controls_parse_macro(nul_macro) == std::set<unsigned>{0}
          && original_controls_format_macro({0, 5, 6, ~0u}) == "{lp}{hk}",
          "Shortcut parsing stops at NUL and serialization omits unknown IDs");
    OriginalControlsMacroEditState edit_state;
    OriginalControlsMacroBindings macro_bindings;
    OriginalControlsSettings macro_settings{{"OPT_STR_MACRO10", "{hk}"}};
    auto edit = original_controls_edit_macro(0, 0, 0, true, 177, edit_state, macro_settings, macro_bindings);
    check(edit.changed && edit.value == "{lp}" && edit_state.waiting,
          "First attack replaces the old combination and takes priority over clear");
    edit_state.waiting = false;
    edit = original_controls_edit_macro(0, 0, 1, false, 178, edit_state, macro_settings, macro_bindings);
    check(edit.value == "{lp}{mp}" && macro_bindings.pad[0][0] == std::vector<unsigned>{0, 1}
          && macro_bindings.keyboard[0][0] == std::vector<unsigned>{0, 0, 1},
          "Continued edits accumulate attacks; original publication replaces pad and appends keyboard");
    edit_state.waiting = false;
    edit = original_controls_edit_macro(0, 0, 1, false, 179, edit_state, macro_settings, macro_bindings);
    check(!edit.changed && !edit_state.waiting && edit_state.highlight == 179,
          "Duplicate attacks animate without toggling, publishing or waiting");
    edit = original_controls_edit_macro(0, 0, -1, true, 180, edit_state, macro_settings, macro_bindings);
    check(edit.changed && edit.value.empty() && macro_bindings.pad[0][0].empty()
          && macro_bindings.keyboard[0][0] == std::vector<unsigned>{0, 0, 1},
          "Shortcut clear publishes an empty pad combination and retains the keyboard entries");
    std::cout << "Original controls capture and assignment checks passed\n";
    return 0;
} catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
} }
