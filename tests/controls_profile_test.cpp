#include "controls_menu_state.hpp"
#include "controls_profile.hpp"
#include "controls_device.hpp"
#include <iostream>

namespace {
void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}
unsigned key(const skullgirls::ControlsProfile& profile, unsigned side, unsigned code) {
    skullgirls::OriginalControlsKeyboard keyboard;
    keyboard.current.at(code) = 1;
    return profile.input(side, {}, keyboard).held;
}
unsigned pad(const skullgirls::ControlsProfile& profile, unsigned side, unsigned code) {
    skullgirls::OriginalControlsPad pad;
    pad.assigned = pad.connected = true;
    pad.current.at(code) = 1;
    return profile.input(side, pad, {}).held;
}
}

int main() try {
    using namespace skullgirls;
    ControlsProfile profile;
    require(key(profile, 0, 'A') == 16, "Original LP binding");
    require(key(profile, 0, 'V') == (128 | 32), "Original keyboard macro uses published combination");
    require(pad(profile, 0, 9) == 64 && pad(profile, 0, 17) == 512, "Original pad layout");
    require(pad(profile, 0, 29) == (128 | 32) && pad(profile, 0, 28) == (256 | 64), "Right-stick assists");
    OriginalControlsKeyboard keyboard;
    keyboard.current[38] = keyboard.current[40] = 1;
    require(profile.input(0, {}, keyboard).held == 0, "Opposite directions cancel");
    require(profile.input(0, {}, keyboard, {}, true).held == 8, "Original Up-priority policy");

    profile.migrate_preview_layout();
    require(key(profile, 1, 'V') == 16 && key(profile, 0, 'V') == 0, "Preview migration preserves P2 keys");
    require(pad(profile, 0, 8) == (16 | 32 | 64) && pad(profile, 0, 9) == (128 | 256 | 512), "Preview shoulder macros");
    require(pad(profile, 0, 17) == 64 && pad(profile, 0, 16) == 512, "Preview trigger migration");
    require(pad(profile, 0, 29) == 0, "Preview right stick remains unbound");

    // The real capture/update/publish chain swaps an occupied keyboard key,
    // then the new gameplay consumer sees the changed binding immediately.
    OriginalControlsActiveCapture capture;
    capture.single_bind = true;
    capture.prompt_initialized = false;
    keyboard = {};
    keyboard.current['S'] = 1;
    std::vector<OriginalControlsUsedInput> used;
    const auto edited = original_controls_active_capture(0, capture, profile.keyboard_slots,
        {}, keyboard, used, profile.tables, profile.settings, "OPT_STR_LP");
    require(edited.completed && !capture.single_bind, "Capture completes");
    require(key(profile, 0, 'S') == 16 && key(profile, 0, 'A') == 32, "Captured key and displaced key both apply");

    auto file = std::filesystem::temp_directory_path() /
        ("rough-cut-controls-test-" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()) + ".ini");
    struct Cleanup {
        std::filesystem::path file;
        ~Cleanup() { std::error_code error; std::filesystem::remove(file, error); }
    } cleanup{file};
    profile.save(file);
    ControlsProfile loaded;
    loaded.load(file);
    require(key(loaded, 0, 'S') == 16 && key(loaded, 0, 'A') == 32, "Captured keyboard mapping persists");
    require(key(loaded, 1, 'V') == 16 && pad(loaded, 1, 9) == (128 | 256 | 512), "Other player survives reload");
    loaded.restore(0);
    loaded.save(file); // Replace an existing file, including on Windows.
    profile.load(file);
    require(key(profile, 0, 'A') == 16 && pad(profile, 0, 9) == 64, "Restore Defaults persists");
    require(pad(profile, 1, 9) == (128 | 256 | 512), "Restore keeps the other player's pad layout");

    // A valid sparse profile with many unknown options expands past the
    // reader's row limit when the current keyboard and pad tables are added.
    {
        std::ofstream out(file, std::ios::binary);
        out << "rough-cut-controls 1\n";
        for (int i = 0; i < 490; ++i) out << "\"OPT_STR_FUTURE_" << i << "\" \"kept\"\n";
        out << "\"end\" \"1\"\n";
    }
    ControlsProfile expanded;
    expanded.load(file);
    const auto bytes = [&] {
        std::ifstream in(file, std::ios::binary);
        return std::string(std::istreambuf_iterator<char>(in), {});
    };
    const auto sparse = bytes();
    bool refused = false;
    try { expanded.save(file); } catch (const std::runtime_error&) { refused = true; }
    require(refused && bytes() == sparse, "An oversized migration preserves the accepted Controls profile");
    expanded.load(file);

    const auto before = profile.settings;
    { std::ofstream out(file); out << "rough-cut-controls 1\n\"OPT_STR_LPKEY0\" \"Q Key\"\n"; }
    bool rejected = false;
    try { profile.load(file); } catch (const std::runtime_error&) { rejected = true; }
    require(rejected && profile.settings == before && key(profile, 0, 'A') == 16, "Truncated profile leaves live bindings intact");
    ControllerSample device;
    device.connected = true;
    device.buttons = (1u << 2) | (1u << 9) | (1u << 6);
    device.axes = {-32768, 32767, 32767, -32768, 0, 32767};
    const auto slots = controls_native_slots(device);
    require(slots[14] == 1 && slots[8] == 1 && slots[4] == 1, "SDL button identity reaches native slots");
    require(slots[22] == 1 && slots[24] == 1 && slots[27] == 1 && slots[29] == 1 && slots[17] == 1,
            "Native signed axes, directions and triggers");
    ConfiguredControllerMapper mapper;
    require(mapper.update(device, true, profile, 0).held == 0, "Connection waits for neutral");
    device.buttons = 0; device.axes = {};
    mapper.update(device, true, profile, 0);
    device.buttons = 1u << 2;
    auto frame = mapper.update(device, true, profile, 0);
    require(frame.held == 16 && frame.pressed == 16, "Configured pad attack and edge");
    require(mapper.update(device, true, profile, 0).pressed == 0, "Held attack has no repeated edge");
    mapper.update(device, false, profile, 0);
    require(mapper.update(device, true, profile, 0).held == 0, "Focus return waits for neutral");
    require(!original_controls_pad_capture(mapper.pad), "Focus return cannot capture an already held button");
    device.buttons = 0; mapper.update(device, true, profile, 0);
    profile.tables.pad[0][14] = {true, 15};
    device.buttons = 1u << 3;
    frame = mapper.update(device, true, profile, 0);
    require(frame.start_pressed && frame.held == 32, "Configured Start is independent of raw Start ordinal");
    require(original_controls_pad_code(mapper.pad, true) == 15, "A fresh press reaches native capture after neutral");
    device.connected = false;
    frame = mapper.update(device, true, profile, 0);
    require(frame.disconnected && frame.held == 0, "Disconnect clears configured input");
    ControlsProfile menu_profile;
    ControlsMenuState menu;
    menu.rows.resize(23);
    menu.rows[0].keyword="ACT_CONFIGALL";
    menu.rows[9].keyword="OPT_STR_LP";
    menu.rows[22].keyword="ACT_RESTORE_BUTTONS";
    menu.panes[0].cursor=9;
    menu.activate(0,menu_profile);
    OriginalControlsKeyboard capture_keys;
    OriginalControlsPad no_pad;
    capture_keys.current[13]=1;
    menu.capture_frame(0,no_pad,capture_keys,menu_profile);
    require(menu.panes[0].capture.waiting,"Activation key must release before capture");
    capture_keys.previous=capture_keys.current;capture_keys.current={};
    menu.capture_frame(0,no_pad,capture_keys,menu_profile);
    require(!menu.panes[0].capture.waiting&&menu.capturing(0),"Neutral frame opens capture prompt");
    capture_keys.previous=capture_keys.current;capture_keys.current['Q']=1;
    menu.capture_frame(0,no_pad,capture_keys,menu_profile);
    require(!menu.capturing(0)&&menu.dirty&&key(menu_profile,0,'Q')==16,"Menu capture reaches live reader");
    capture_keys.previous=capture_keys.current;capture_keys.current={};
    menu.capture_frame(0,no_pad,capture_keys,menu_profile);
    menu.panes[0].cursor=22;menu.activate(0,menu_profile);
    require(key(menu_profile,0,'A')==16,"Menu restores original defaults");
    menu.move(1,1);menu.close(0);
    require(!menu.finished()&&!menu.panes[1].closed,"An active second pane remains open");
    menu.close(1);require(menu.finished(),"Last pane closes handler");
    ConfiguredKeyboard events;events.event('Q',true);
    require(events.state.pressed('Q'),"Key event reaches native capture snapshot");
    events.next_frame();require(!events.state.pressed('Q'),"Held key is not a repeated capture");
    events.clear();require(!events.state.current['Q'],"Focus clears native keyboard snapshot");
    events.event('Q',true,true);require(!events.state.current['Q'],"Focus return repeat cannot manufacture an attack");
    events.event('Q',true);events.inhibit_held();events.event('Q',true);
    require(!events.state.current['Q'],"Loading-held key is suppressed until physical release");
    events.event('Q',false);events.event('Q',true);
    require(events.state.current['Q']==1,"Physical release rearms loading-held key");
    // Exercise the coordinator through every Config All action, including
    // duplicate rejection and the optional tail, rather than only its helpers.
    ControlsProfile all_profile;
    ControlsMenuState all;
    all.rows.resize(23);all.rows[0].keyword="ACT_CONFIGALL";
    all.activate(0,all_profile);
    OriginalControlsKeyboard all_keys;
    all.capture_frame(0,no_pad,all_keys,all_profile);
    constexpr unsigned codes[]{'Q','W','E','R','T','Y','U','O','P',186,'1','2','3','4',33,34};
    for(unsigned action=0;action<16;++action) {
        all_keys.previous=all_keys.current;all_keys.current[codes[action]]=1;
        all.capture_frame(0,no_pad,all_keys,all_profile);
        all_keys.previous=all_keys.current;all_keys.current={};
        all.capture_frame(0,no_pad,all_keys,all_profile);
        if(action==0) {
            all_keys.previous=all_keys.current;all_keys.current[codes[0]]=1;
            all.capture_frame(0,no_pad,all_keys,all_profile);
            require(all.panes[0].capture.action==1&&all.panes[0].used.size()==1,"Duplicate Config All input cannot advance or extend history");
            all_keys.previous=all_keys.current;all_keys.current={};
            all.capture_frame(0,no_pad,all_keys,all_profile);
        }
    }
    require(!all.capturing(0)&&all.panes[0].used.size()==16,"Config All completes all sixteen original actions");
    for(unsigned i=0;i<16;++i)require(all_profile.tables.keyboard[0][i<4?i:i+4].code==int(codes[i]),"Config All publishes its complete table");
    ControlsProfile shortcut;
    ControlsMenuState shortcuts;shortcuts.rows.resize(4);shortcuts.rows[2].keyword="OPT_STR_SHORTCUT1";shortcuts.panes[0].cursor=2;
    OriginalControlsKeyboard shortcut_keys;shortcut_keys.current['A']=1;
    shortcuts.macro_frame(0,no_pad,shortcut_keys,shortcut);
    require(shortcut.value("OPT_STR_MACRO1",0)=="{lp}","First shortcut edit replaces the old combination");
    shortcut_keys.previous=shortcut_keys.current;shortcut_keys.current={};
    shortcuts.capture_frame(0,no_pad,shortcut_keys,shortcut);
    shortcut_keys.previous=shortcut_keys.current;shortcut_keys.current={};shortcut_keys.current['S']=1;
    shortcuts.macro_frame(0,no_pad,shortcut_keys,shortcut);
    require(key(shortcut,0,'V')==(16|32),"Additional shortcut edit reaches the live macro reader");
    shortcut_keys.previous=shortcut_keys.current;shortcut_keys.current={};
    shortcuts.capture_frame(0,no_pad,shortcut_keys,shortcut);
    shortcut_keys.previous=shortcut_keys.current;shortcut_keys.current={};shortcut_keys.current['V']=1;
    shortcuts.macro_frame(0,no_pad,shortcut_keys,shortcut);
    require(shortcut.value("OPT_STR_MACRO1",0).empty()&&key(shortcut,0,'V')==0,"Shortcut binding clears the combination");
    ControlsMenuState first_active;first_active.close(1);
    require(!first_active.finished()&&!first_active.panes[0].closed,"Closing unused P2 cannot close the initially active P1 pane");
    std::cout << "Controls capture, live input, migration, defaults and transactional persistence passed\n";
    return 0;
} catch (const std::exception& e) {
    std::cerr << e.what() << '\n';
    return 1;
}
