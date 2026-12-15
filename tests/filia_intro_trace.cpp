#include "sprite_asset.hpp"
#include "filia_intro.hpp"

#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>

namespace {
using namespace skullgirls;

struct Trial {
    FoitEffectPlayback body, child;
    int child_id = -1;

    void spawn(const FoitVisualRequest& request) {
        const auto& spawn = *request.spawn;
        if (child_id >= 0 || (spawn.child != 10 && spawn.child != 11))
            throw std::runtime_error("Unexpected Filia intro child");
        child_id = spawn.child;
        child = {};
        child.root = body.root;
        child.initialize(body.root->children.at(spawn.child));
        child.authored_timeline = true;
        child.facing_right = body.facing_right;
        child.side = body.side;
        child.state.variables[0x38] = child.state.variables[0x17] = body.facing_right ? 1.f : -1.f;
        child.state.variables[0x19] = float(body.side + 1);
        child.x = body.x + (body.facing_right ? spawn.x : -spawn.x);
        child.y = body.y - spawn.y;
        child.state.variables[0xa0] = child.x;
        child.state.variables[0xa1] = child.y;
        child.attachment_position = std::array<float, 2>{body.x, body.y};
        child.apply(spawn.script, request.parent);
        child.start(0);
    }

    void run(const FoitMoveTable& table, std::istringstream& in) {
        std::string id;
        unsigned side, right, seed, count;
        if (!(in >> id >> side >> right >> seed >> count) || side > 1 || right > 1 || !count || count > 512)
            throw std::runtime_error("Invalid intro setup");
        body.root = &table;
        body.initialize(table);
        body.facing_right = right != 0;
        body.x = right ? 1500.f : 2250.f;
        body.state.variables[0x19] = float(side + 1);
        body.state.variables[0x1b] = body.state.variables[0x05] = 1.f;
        body.state.variables[0x17] = body.state.variables[0x38] = right ? 1.f : -1.f;
        body.authored_timeline = true;
        body.defaults = body.state;
        body.opponent = body.state;
        std::vector<unsigned> masks(count);
        for (auto& mask : masks)
            if (!(in >> mask) || mask > 1023) throw std::runtime_error("Missing or invalid input");
        if (!filia_intro_held(body, masks.front()) || filia_intro_held(body, 0))
            throw std::runtime_error("Invalid pre-round choice");
        start_filia_choice(body, side, seed);
        for (unsigned tick = 0; tick < 512; ++tick) {
            advance_filia_choice(body, tick, tick < count ? masks[tick] : 0);
            for (const auto& request : body.visual.pending) if (request.spawn) spawn(request);
            body.visual.pending.clear();
            body.visual.pending_sounds.clear();
            if (child_id >= 0) {
                child.advance(body.state, true);
                if (!child.alive) child_id = -1;
            }
            std::cout << id << ' ' << tick << ' ' << body.move << ' ' << int(body.record) - 1
                      << ' ' << body.ticks << ' ' << body.pose << ' ' << body.facing_right
                      << ' ' << body.x << ' ' << body.y << ' ' << body.value(0xa4)
                      << ' ' << body.value(0xa8) << ' ' << body.value(0xa9)
                      << ' ' << body.value(0xb0) << ' ' << body.value(0x87) << ' ' << child_id;
            if (child_id >= 0)
                std::cout << ' ' << int(child.record) - 1 << ' ' << child.ticks << ' ' << child.pose
                          << ' ' << child.value(0xa4) << ' ' << child.x << ' ' << child.y
                          << ' ' << (child.facing_right ? 1.f : -1.f) * child.value(0x9e);
            std::cout << '\n';
            if (body.value(0x87) == 0) return;
        }
        throw std::runtime_error("Missing intro completion signal");
    }
};
}

int main(int argc, char** argv) {
    try {
        if (argc != 2) throw std::runtime_error("Expected a local data directory");
        const auto table = skullgirls::CharacterAssets(argv[1], "filia").read_animations(true);
        std::cout << std::setprecision(9);
        std::string line;
        while (std::getline(std::cin, line)) {
            std::istringstream in(line);
            Trial{}.run(table, in);
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
