#pragma once

#include "original_controls_labels.hpp"

namespace skullgirls {

struct OriginalControlsGlyphSelection {
    int style = 7;
    std::string read_key;
};

// FUN_0051e9f0. The argument is used directly as the option suffix and backend
// style index; callers must preserve whether they pass a player or device ID.
// Out-of-range unsigned IDs return 7 before reading an option. Known override
// values use FUN_00451890's case-insensitive comparison, without trimming.
// English option-token folding here matches the original default C locale.
inline OriginalControlsGlyphSelection original_controls_glyph_style(unsigned device,
        const std::array<int, 5>& detected, const OriginalControlsSettings& settings) {
    OriginalControlsGlyphSelection result;
    if (device > 4) return result;
    result.read_key = "OPT_STR_GLYPH_SET" + std::to_string(device);
    const auto found = settings.find(result.read_key);
    const auto equals = [](std::string_view a, std::string_view b) {
        if (a.size() != b.size()) return false;
        for (unsigned i = 0; i < a.size(); ++i) {
            const auto upper = [](unsigned char c) { return c >= 'a' && c <= 'z' ? c - ('a' - 'A') : int(c); };
            if (upper(a[i]) != upper(b[i])) return false;
        }
        return true;
    };
    if (found != settings.end()) {
        if (equals(found->second, "Xbox")) { result.style = 0; return result; }
        if (equals(found->second, "PlayStation")) { result.style = 1; return result; }
        if (equals(found->second, "Generic")) { result.style = 6; return result; }
    }
    result.style = detected[device];
    return result;
}

struct OriginalControlsDetectedLabels {
    int cached_style = 7;
    std::vector<std::string> reads;
    std::array<std::string, 16> labels;
};

// FUN_006874e0 calls style selection for each binding row, passing the assigned
// device ID. Keep those 16 reads and return the final style-cache value.
inline OriginalControlsDetectedLabels original_controls_detected_labels(unsigned player,
        unsigned assigned_device, const std::array<int, 5>& detected,
        const OriginalControlsSettings& settings, const OriginalControlBindingTables& tables,
        std::string_view localized_button = "Button") {
    OriginalControlsDetectedLabels result;
    for (unsigned row = 0; row < 16; ++row) {
        const auto selected = original_controls_glyph_style(assigned_device, detected, settings);
        result.cached_style = selected.style;
        if (!selected.read_key.empty()) result.reads.push_back(selected.read_key);
        result.labels[row] = original_controls_binding_label(player, row < 4 ? row : row + 4,
            selected.style, tables, localized_button);
    }
    return result;
}

} // namespace skullgirls
