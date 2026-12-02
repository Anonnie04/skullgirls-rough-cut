#include "cerebella.hpp"
#include "peacock.hpp"
#include "parasoul.hpp"
#include "msfortune.hpp"
#include "painwheel.hpp"
#include "robofortune.hpp"
#include "valentine.hpp"
#include "squigly.hpp"
#include "fukua.hpp"
#include "double.hpp"
#include "bigband.hpp"
#include "eliza.hpp"
#include "beowulf.hpp"
#include "annie.hpp"
#include "umbrella.hpp"
#include "marie.hpp"
#include "blackdahlia.hpp"
#include "sprite_asset.hpp"
#include <iostream>
#include <stdexcept>

using namespace skullgirls;
void check(bool ok, const std::string& message) {
    if (!ok) throw std::runtime_error(message);
}

template<class Playback>
void verify(const std::filesystem::path& data, const char* name) {
    auto table = CharacterAssets(data, name).read_animations_for_preview(false);
    check(table.initial_variables[0x40] == 14300.0f &&
          table.initial_variables[0x37] == 1.5f &&
          table.initial_variables[0xa4] == 1.0f && !table.entity_name.empty(),
          std::string(name) + " root defaults decode at the correct offset");
    Playback actor;
    actor.animate(table);
    unsigned resets = 0;
    const auto inspect = [&](const std::vector<FoitExpression>& script) {
        for (const auto& expression : script) {
            if (expression.comparison || expression.opcode != 8 ||
                expression.left.flags != 1 || expression.destination.flags != 1 ||
                expression.left.value >= table.initial_variables.size() ||
                expression.destination.value >= actor.state.variables.size()) continue;
            const auto destination = expression.destination.value;
            // Enable this destination explicitly; unrelated unsupported host
            // variables must remain opt-in in the production evaluator.
            actor.state.variables[destination] = -12345.0f;
            actor.apply({expression});
            check(actor.state.variables[destination] == table.initial_variables[expression.left.value],
                std::string(name) + " authored default reset: source=" +
                std::to_string(expression.left.value) + " destination=" + std::to_string(destination));
            ++resets;
        }
    };
    for (const auto& script : table.scripts) inspect(script);
    for (const auto& clip : table.animations) for (const auto& frame : clip) {
        inspect(frame.script);
        for (const auto& variant : frame.variants) inspect(variant.script);
    }
    for (const auto& tick : table.tick_overrides) if (tick) {
        inspect(tick->frame.script);
        for (const auto& variant : tick->frame.variants) inspect(variant.script);
    }
    // Use base dispatch as shared collision/team code does. This must still
    // restore this character's physics after a move transition.
    auto saved = actor;
    saved.state.variables[0x36] = 77.0f;
    saved.bind_defaults(table);
    check(saved.value(0x36) == 77.0f, std::string(name) + " rebinding does not erase live state");
    saved.state.variables[0x36] = 99.0f;
    saved.state.variables[0x37] = 88.0f;
    static_cast<CerebellaPlayback&>(saved).start(saved.move);
    check(saved.value(0x36) == table.initial_variables[0x36] &&
          saved.value(0x37) == table.initial_variables[0x37],
          std::string(name) + " copied playback restores its own gravity/friction");
    std::cout << name << ": " << resets << " authored reset expressions checked\n";
}

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    try {
        verify<CerebellaPlayback>(argv[1], "cerebella");
        verify<PeacockPlayback>(argv[1], "peacock");
        verify<ParasoulPlayback>(argv[1], "parasoul");
        verify<MsFortunePlayback>(argv[1], "msfortune");
        verify<PainwheelPlayback>(argv[1], "painwheel");
        verify<RoboFortunePlayback>(argv[1], "robofortune");
        verify<ValentinePlayback>(argv[1], "valentine");
        verify<SquiglyPlayback>(argv[1], "squigly");
        verify<FukuaPlayback>(argv[1], "fukua");
        verify<DoublePlayback>(argv[1], "double");
        verify<BigBandPlayback>(argv[1], "bigband");
        verify<ElizaPlayback>(argv[1], "eliza");
        verify<BeowulfPlayback>(argv[1], "beowulf");
        verify<AnniePlayback>(argv[1], "annie");
        verify<UmbrellaPlayback>(argv[1], "umbrella");
        verify<MariePlayback>(argv[1], "marie");
        verify<BlackDahliaPlayback>(argv[1], "blackdahlia");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
