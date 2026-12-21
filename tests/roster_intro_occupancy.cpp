// Optional native comparison input. Read only the tile grid and occupancy
// mask needed by 0049C0D0 when Twins reaches Fukua's fifth sprite.
#include "sprite_asset.hpp"
#include <iostream>
#include <stdexcept>

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    try {
        const auto frames = skullgirls::CharacterAssets(argv[1], "fukua").read_frames();
        const auto& sprite = frames.at(4);
        const auto& primary = sprite.layers.at(0);
        const auto& secondary = sprite.layers.at(1);
        if (!primary || !primary->used_tiles || (secondary && secondary->used_tiles))
            throw std::runtime_error("Expected one primary tile grid for Fukua sprite 5");
        const auto& mask = primary->tile_mask;
        std::cout << unsigned(primary->tile_columns) << ' ' << unsigned(primary->tile_rows) << ' '
                  << primary->used_tiles;
        for (auto byte : mask) std::cout << ' ' << unsigned(byte);
        std::cout << '\n';
        return std::cout ? 0 : 1;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}

