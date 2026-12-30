#pragma once
#include "controls_profile.hpp"
#include "original_controls_option_change.hpp"
#include "original_settings.hpp"

namespace skullgirls {

// Host composition of the recovered kind-15 callbacks. This is not a claim
// that the entire original menu handler has been ported instruction for instruction.
struct ControlsMenuState {
    struct Pane {
        unsigned cursor = 0;
        bool touched = false, closed = false, dirty = false;
        OriginalControlsActiveCapture capture;
        OriginalControlsMacroEditState macro;
        std::vector<OriginalControlsUsedInput> used;
        std::string prompt;
    };
    std::array<Pane, 2> panes;
    std::vector<OriginalSetting> rows;
    bool dirty = false;
    ControlsMenuState() { panes[0].touched = true; } // 006832A0 activates the first pane.

    bool capturing(unsigned side) const {
        const auto& c = panes.at(side).capture;
        return c.config_all || c.single_bind;
    }
    bool finished() const { return panes[0].closed && panes[1].closed; }
    void move(unsigned side, int direction) {
        auto& p = panes.at(side);
        if (p.closed || capturing(side) || p.capture.waiting || rows.empty()) return;
        p.cursor = unsigned((int(p.cursor) + direction + int(rows.size())) % int(rows.size()));
        p.touched = true;
        p.macro = {};
    }
    // 0067D380 closes the other pane too only when it has not been activated.
    void close(unsigned side) {
        panes.at(side).closed = true;
        if (!panes[1-side].touched) panes[1-side].closed = true;
    }
    void activate(unsigned side, ControlsProfile& profile) {
        auto& p = panes.at(side);
        if (p.closed || capturing(side) || p.capture.waiting || rows.empty()) return;
        const auto& key = rows.at(p.cursor).keyword;
        p.touched = true;
        if (key == "ACT_CONFIGALL" || (p.cursor >= 5 && p.cursor <= 20)) {
            // 0066FBB0 / 00684A50 initialize the prompt after the release gate.
            p.capture = {};
            p.capture.config_all = key == "ACT_CONFIGALL";
            p.capture.single_bind = !p.capture.config_all;
            p.capture.prompt_initialized = false;
            p.capture.waiting = true;
            p.prompt.clear();
        } else if (key == "ACT_RESTORE_BUTTONS") {
            // 006865A0 -> 0052D480 -> publication/reload -> label refresh.
            profile.restore(side);
            dirty = p.dirty = true;
        }
    }
    void change(unsigned side, int direction, ControlsProfile& profile) {
        auto& p = panes.at(side);
        if (p.closed || capturing(side) || p.capture.waiting || rows.empty()) return;
        const auto& row = rows.at(p.cursor);
        const bool glyph = row.keyword == "OPT_STR_GLYPH_SET";
        if (!glyph && row.keyword != "OPT_STR_RIGHTSTICKASSIST") return;
        OriginalControlsChoiceRow choice;
        choice.keyword = row.keyword;
        choice.choices = row.choices;
        const auto value = profile.value(row.keyword, side);
        const auto found = std::find(choice.choices.begin(), choice.choices.end(), value);
        choice.selected = found == choice.choices.end() ? int(row.default_choice) : int(found-choice.choices.begin());
        bool restart = false;
        OriginalControlsSettings alternate;
        original_controls_change_display_option(glyph ? OriginalControlsDisplayOption::GlyphSet :
            OriginalControlsDisplayOption::RightStickAssist, choice, unsigned(choice.selected+direction),
            int(side), 0, true, false, restart, dirty, p.dirty, profile.settings, alternate);
        p.touched = true;
    }
    bool update_release_gate(unsigned side, const OriginalControlsPad& pad,
            const OriginalControlsKeyboard& keyboard, const ControlsProfile& profile) {
        auto& p = panes.at(side);
        const auto input = profile.input(side, pad, keyboard);
        const auto key = original_controls_sequence_key(keyboard);
        const auto code = original_controls_pad_code(pad, true);
        const std::array<bool,4> released{!input.start, !input.select,
            !(input.held & (16u|128u)), !(input.held & (32u|256u))};
        const int horizontal = int(bool(input.held&2))-int(bool(input.held&1));
        const int vertical = int(bool(input.held&4))-int(bool(input.held&8));
        return original_controls_release_gate(p.capture.waiting, released, code, key, horizontal, vertical);
    }
    void capture_frame(unsigned side, const OriginalControlsPad& pad,
            const OriginalControlsKeyboard& keyboard, ControlsProfile& profile) {
        auto& p = panes.at(side);
        if (p.closed || rows.empty()) return;
        if (!update_release_gate(side, pad, keyboard, profile) || !capturing(side)) return;
        const auto result = original_controls_active_capture(side, p.capture, profile.keyboard_slots,
            pad, keyboard, p.used, profile.tables, profile.settings, rows[p.cursor].keyword);
        if (!result.title.empty()) p.prompt = result.title;
        if (result.update.capture.kind == OriginalControlsCaptureKind::Duplicate)
            p.prompt = "That input is already assigned. Choose another.";
        if (result.update.assignment.accepted || result.completed) dirty = p.dirty = true;
        if (result.completed) p.prompt.clear();
    }
    void macro_frame(unsigned side, const OriginalControlsPad& pad,
            const OriginalControlsKeyboard& keyboard, ControlsProfile& profile) {
        auto& p = panes.at(side);
        if (p.closed || capturing(side) || p.capture.waiting || rows.empty()) return;
        const auto& keyword = rows[p.cursor].keyword;
        if (keyword != "OPT_STR_SHORTCUT1" && keyword != "OPT_STR_SHORTCUT2") return;
        const unsigned macro = keyword == "OPT_STR_SHORTCUT2";
        // 00684C63..00684CE5 checks physical input against actions 8..19.
        const int pad_code = original_controls_pad_code(pad, true);
        const int key_code = original_controls_sequence_key(keyboard);
        int action = -1;
        for (unsigned i=8; i<20; ++i) {
            const auto binding = pad_code != 41 ? profile.tables.pad[side][i] :
                profile.tables.keyboard[profile.keyboard_slots[side]][i];
            if ((pad_code != 41 || key_code != 224) && binding.code == (pad_code != 41 ? pad_code : key_code)) {
                action = int(i); break;
            }
        }
        const auto result = original_controls_edit_macro(side, macro, action-8,
            action == int(16+macro), 10, p.macro, profile.settings, profile.macros);
        if (result.edited) p.touched = true;
        if (result.changed) { dirty = p.dirty = true; p.capture.waiting = p.macro.waiting; }
    }
};
} // namespace skullgirls
