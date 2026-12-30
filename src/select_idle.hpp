#pragma once
#include "sprite_layer.hpp"
#include <memory>
#include <utility>

namespace skullgirls {
struct SelectFrame {
    unsigned width = 0, height = 0, ticks = 0;
    float origin_x = 0, origin_y = 0;
    SpriteBytes pixels;
#if defined(_WIN32) && !defined(_WIN64)
    // A team can have thousands of poses. Keep the original layer bytes
    // until the palette cache actually needs a bitmap for this pose.
    struct PackedLayer {
        SpriteLayer layer;
        SpriteBytes art;
    };
    std::shared_ptr<const PackedLayer> packed;
    void store_layer(SpriteLayer layer, SpriteBytes art) {
        // Even an unseen corrupt pose should reject the load before publication.
        decode_sprite_layer(layer, art);
        packed = std::make_shared<PackedLayer>(PackedLayer{std::move(layer), std::move(art)});
    }
#endif
    const SpriteBytes& pixel_data([[maybe_unused]] SpriteBytes& scratch) const {
#if defined(_WIN32) && !defined(_WIN64)
        if (packed) {
            scratch = decode_sprite_layer(packed->layer, packed->art);
            return scratch;
        }
#endif
        return pixels;
    }
};
std::vector<SelectFrame> read_select_idle(const SpriteBytes& sprite, const SpriteBytes& dds);
}
