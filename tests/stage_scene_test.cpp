#include "stage_scene.hpp"
#include "foit_effects.hpp"

#include <iostream>
#include <sstream>
#include <stdexcept>

namespace {

void check(bool passed, const char* message)
{
    if (!passed) throw std::runtime_error(message);
}

bool near_position(const skullgirls::StageVertex& v,float x,float y,float z)
{
    return std::abs(v.x-x)<.02f && std::abs(v.y-y)<.02f && std::abs(v.z-z)<.02f;
}

void check_stage_visibility(const std::filesystem::path& archive)
{
    skullgirls::SpriteArchive stages(archive);
    const auto check_scene=[&](const std::string& level,std::initializer_list<const char*> fighters,
                                 std::size_t expected) {
        skullgirls::StageVisibility visibility;
        for (const auto id:fighters) visibility.add_character(id);
        const auto bytes=stages.read("stages/"+level+".lvl");
        std::istringstream input(std::string(bytes.begin(),bytes.end()));
        for (std::string line;std::getline(input,line);) {
            std::istringstream row(line.substr(0,line.find('#')));
            std::string key;
            if (row>>key && key=="ONOFF_CharPresent") visibility.read_rule(row);
        }
        auto scene=skullgirls::read_stage_scene(stages,level,3750,2000,64,visibility);
        if (scene.size()!=expected) throw std::runtime_error("Unexpected visible mesh count on "+level);
        return visibility;
    };
    auto ordinary=check_scene("boardwalk_3d",{"filia","cerebella"},177);
    check(ordinary.visible("_16_NPC_Umbrella") && ordinary.visible("_24_NPC_ShadowMesh_Panzer") &&
          !ordinary.visible("_12_NPC_ShellGirl") && !ordinary.visible("_12_NPC_ShadowMesh_ShellGirl"),
          "Ordinary Boardwalk patrons and shadows");
    auto reserve=check_scene("boardwalk_3d",{"filia","annie","parasoul","peacock","marie","umbrella"},173);
    check(!reserve.visible("_16_NPC_Umbrella") && !reserve.visible("_16_NPC_ShadowMesh_Umbrella") &&
          !reserve.visible("_24_NPC_Panzer") && !reserve.visible("_24_NPC_ShadowMesh_Panzer") &&
          reserve.visible("_12_NPC_ShellGirl") && reserve.visible("_12_NPC_ShadowMesh_ShellGirl") &&
          !reserve.visible("_09_NPC_Parasoul") && !reserve.visible("_03_NPC_Static_AnnieBunny"),
          "Both teams including reserves affect scenery");
    check_scene("medici_office_3d",{"filia","BlackDahlia"},52);
    // These levels use different SGI node and shape names.
    auto night=check_scene("rooftops_night_3d",{"filia","Marie"},62);
    check(!night.visible("NPCmarieShape") && !night.visible("FGbldgchunkShape") &&
          !night.visible("FGbldgchunkHandsShape") && night.visible("coffinsShape"),
          "Marie removes her scenery and leaves the coffins");
    check_scene("atrium",{"Umbrella","Parasoul"},97);
    check_scene("sound_stage_3d",{"Parasoul","beowulf","PeAcOcK","Annie"},34);
    check_scene("hilgardcastle_nightmare_3d",{"Marie"},137);
    check_scene("hilgardcastle_nightmare_3d",{"BossMarie"},138);
    check_scene("speakeasy_3d",{"Marie"},268);
    check_scene("speakeasy_3d",{"blackdahlia","Eliza","Valentine","BigBand","Annie","Beowulf"},257);
}

void check_rooftops(const std::filesystem::path& archive)
{
    skullgirls::SpriteArchive stages(archive);
    for (bool night:{false,true}) {
        const std::string level=night?"rooftops_night_3d":"rooftops_day_3d";
        const auto shape=night?"coffinsShape":"FGairship4Shape";
        const auto bytes=stages.read("stages/"+level+"/"+shape+".sgm.msb");
        bool rejected=false;
        try { (void)skullgirls::read_stage_mesh(bytes,{},{},{},true); }
        catch (const std::runtime_error&) { rejected=true; }
        check(rejected,"An incomplete Rooftops rig must use the flat fallback");
        auto scene=skullgirls::read_stage_scene(stages,level,3750,2000,64);
        check(scene.size()==(night?68:66),"Rooftops base scenery");
        unsigned rigs=0, landmarks=0, floors=0;
        for (auto& mesh:scene) {
            if (!mesh.motion) {
                if (mesh.material!=(night?"rooftopsnight_roof":"rooftopsday_roof")) continue;
                const auto limits=std::minmax_element(mesh.vertices.begin(),mesh.vertices.end(),
                    [](const auto& a,const auto& b){return a.x<b.x;});
                const auto depth=std::minmax_element(mesh.vertices.begin(),mesh.vertices.end(),
                    [](const auto& a,const auto& b){return a.z<b.z;});
                if (depth.first->z>0 || depth.second->z<0 || limits.first->x>0 || limits.second->x<3750)
                    continue;
                ++floors;
                check(!mesh.update_positions(1.25),"Rooftops floor stays fixed across the fighting plane");
                continue;
            }
            ++rigs;
            // Independently sampled SGM inverse binds, SGS parents and SGA
            // keys. Both scenes use positive X from the FightPlane.
            const auto first=mesh.vertices.front();
            const auto& motion=*mesh.motion;
            const auto time=motion.frames==176 ? motion.seconds*44.0/175.0 : motion.seconds*.25;
            check(mesh.update_positions(time) && !mesh.update_positions(time),"Rooftops advance and pause");
            const auto& v=mesh.vertices.front();
            if (night && mesh.vertices.size()==128) {
                ++landmarks;
                check(near_position(first,1064.978f,88.421f,-260.947f) &&
                      near_position(v,1068.934f,129.827f,-232.390f),"Coffins above the roof");
            } else if (night && mesh.vertices.size()==938) {
                ++landmarks;
                check(near_position(first,3486.751f,1454.708f,-2785.835f) &&
                      near_position(v,3486.751f,1468.713f,-2785.835f),"Suspended building");
            } else if (night && mesh.vertices.size()==133) {
                ++landmarks;
                check(near_position(first,1415.094f,1080.019f,-2754.838f) &&
                      near_position(v,1415.094f,1094.024f,-2754.838f),"Hands move with the building");
            } else if (!night && mesh.vertices.size()==95) {
                ++landmarks;
                check(near_position(first,3320.271f,765.125f,-3160.285f) &&
                      near_position(v,3315.706f,773.352f,-3170.941f),"Airship at sample 44");
            } else if (!night && motion.steps==261 && near_position(first,3527.083f,89.913f,-2988.163f)) {
                ++landmarks;
                check(near_position(v,2604.881f,132.917f,-2755.235f) &&
                      !mesh.update_positions(time+.001),"Pigeon flock holds a discrete sample");
            }
            check(mesh.update_positions(motion.seconds) && v.x==first.x && v.y==first.y && v.z==first.z,
                  "Rooftops loops without drift");
        }
        check(rigs==(night?13:18) && landmarks==(night?3:2) && floors==1,"Rooftops rigs and landmarks");
    }
}

void check_medici(const std::filesystem::path& archive)
{
    auto scene=skullgirls::read_stage_scene(archive,"medici_office_3d",3750,2000,64);
    check(scene.size()==54,"Medici scene mesh count");
    const auto& floor=scene.back();
    check(floor.material=="medicioffice-bgfloor" && floor.vertices.size()==46 && !floor.motion,
          "The translucent elevator floor draws after the reflected doors");
    unsigned intros=0, signs=0, light=0, landmarks=0;
    for (auto& mesh:scene) {
        if (!mesh.motion) continue;
        if (!mesh.intro_motion) {
            check(mesh.material=="blank" && mesh.motion->seconds==120,"Medici light locator uses idle");
            ++light;
            continue;
        }
        ++intros;
        const auto& intro=*mesh.intro_motion;
        check(intro.seconds==120 && intro.seconds==mesh.intro_uv.seconds &&
              intro.steps==mesh.intro_uv.discrete_frames && intro.frames==mesh.intro_uv.samples.size(),
              "Medici geometry and UVs share the intro timeline");
        if (intro.steps==1018) ++signs;
        const auto& v=mesh.vertices.front();
        const auto start=v;
        const auto uv=mesh.uv_at(0);
        // Switching clips at local frame zero must still refresh the vertices.
        check(mesh.update_positions(120) && !mesh.update_positions(120),"Seek from intro to idle and pause");
        const auto idle=v;
        check(mesh.uv_at(120)==mesh.idle_uv.sample(0),"Idle UV restarts at tick 7200");
        check(mesh.update_positions(0) && near_position(v,start.x,start.y,start.z) && mesh.uv_at(0)==uv,
              "A rewind restarts the elevator at its first sample");
        check(mesh.update_positions(60) && !mesh.update_positions(60),"Medici intro advances and pauses");
        if (mesh.vertices.size()==320) {
            ++landmarks;
            check(near_position(v,407.203f,57645.100f,-1088.393f) &&
                  std::abs(mesh.uv_at(60)[5]-.112197f)<.00001f,
                  "Elevator shaft shadow transform and UV at tick 3600");
            check(std::abs(mesh.uv_at(7199./60)[5]+.124130f)<.00001f &&
                  std::abs(mesh.uv_at(120)[5]-.112343f)<.00001f,"Shadow UV enters the idle clip");
        } else if (mesh.vertices.size()==12 && start.x<2000) {
            ++landmarks;
            check(near_position(v,1465.398f,1618.883f,-911.543f) && mesh.update_positions(119) &&
                  near_position(v,648.160f,1618.883f,-911.543f) && mesh.update_positions(7199./60) &&
                  near_position(v,-615.537f,1618.883f,-911.543f) &&
                  near_position(idle,-636.835f,1587.986f,-911.543f),"Left door opens before the office");
        } else if (mesh.material=="medici_npc_02") {
            ++landmarks;
            check(near_position(v,238.156f,-1056.684f,-1084.148f) && idle.y<-58000,
                  "The passing elevator occupants leave the view");
        }
        check(mesh.update_positions(120) && near_position(v,idle.x,idle.y,idle.z) &&
              mesh.update_positions(120+mesh.motion->seconds*.5) &&
              mesh.update_positions(120+double(mesh.motion->seconds)) &&
              near_position(v,idle.x,idle.y,idle.z),"Medici loops only the idle pose");
    }
    check(intros==42 && signs==16 && light==1 && landmarks==3,"Medici elevator, signs, light and door");
}

void check_train_events()
{
    using namespace skullgirls;
    FoitVisualState visual;
    FoitScriptState state;
    FoitAnimationFrame frame{};
    // Squigly s.RagingDragon_Grab, record 10 (zero-based).
    frame.script.push_back({1,false,{0,0x41200000u},{0,0},{1,0x3f}});
    visual.enter(frame,state,{},true);
    TrainEvents train;
    train.pending.take(visual.stage_shake);
    check(train.pending.special && !visual.stage_shake.special,"0x3f code 10 reaches the stage once");
    train.pending.add(1.f);
    train.pending.add(3.f);
    train.commit(30);
    check(train.car.cue==TrainCue::hard && train.passing.cue==TrainCue::special,
          "The largest ordinary shake can coexist with the special train");
    auto saved=train;
    train.pending.add(2.f);
    train.pending.add(10.f);
    train.commit(90);
    check(train.car.start==30 && train.passing.start==30,"A playing clip cannot be interrupted");
    check(train.car.active(150) && !train.car.active(151) &&
          train.passing.active(210) && !train.passing.active(211),"Native float-clock event boundaries");
    train.pending.add(4.f);
    train.commit(152);
    check(!train.car.active(152),"Tiny has no mapped car animation");
    train.pending.add(2.f);
    train.commit(153);
    check(train.car.cue==TrainCue::medium && !train.car.active(220),"Medium event expires");
    train.pending.add(1.f);
    train.commit(220);
    check(train.car.cue==TrainCue::light && !train.car.active(275),"Light event expires");
    train=saved;
    check(train.car.active(90) && train.passing.active(90),"Stage event state is restorable");
}

void check_scenery_reactions(const std::filesystem::path& archive)
{
    using namespace skullgirls;
    SpriteArchive assets(archive);
    auto street=read_stage_scene(assets,"new_meridian_3d",3750,2000,64);
    check(street.size()==32 && street.back().material=="meridian-ground" &&
          street.back().vertices.size()==212,"Pavement composites over reflections");
    TrainEvents saved;
    saved.pending.add(1);
    trigger_stage_shake(street,saved,200);
    saved.commit(200);
    for (const auto& item:saved.scenery) check(!item.duration,"Street ignores light shake");
    saved.pending.add(3);
    trigger_stage_shake(street,saved,201);
    saved.commit(201);
    unsigned reacting=0;
    for (auto& mesh:street) {
        if (mesh.event_slot>=saved.scenery.size()) continue;
        const auto& state=saved.scenery[mesh.event_slot];
        check(state.active(201) && state.duration==61,"Street reaction starts on impact");
        StageUv first{},second{};
        mesh.sample_scene(3.75,225,saved,first);
        check(mesh.last_event==TrainCue::hard,"Street plays the hard reaction");
        const auto pose=mesh.vertices;
        mesh.sample_scene(262./60,262,saved,second);
        check(mesh.last_event==TrainCue::idle && mesh.last_frame==0,"Street restarts the idle loop");
        mesh.sample_scene(3.75,225,saved,second);
        check(first==second && pose.size()==mesh.vertices.size(),"Seek restores the atlas");
        for (std::size_t i=0;i<pose.size();++i)
            check(near_position(mesh.vertices[i],pose[i].x,pose[i].y,pose[i].z),"Seek restores joint positions");
        ++reacting;
    }
    check(reacting==5,"Street has five hard shake clips");

    const auto casino=read_stage_scene(assets,"river_king_casino",3750,2000,64);
    TrainEvents events;
    for (auto tick:{100u,110u,180u}) {
        events.pending.add(6);
        trigger_stage_shake(casino,events,tick);
        events.commit(tick);
    }
    check(events.scenery.size()==2,"Two independent casino reactions");
    auto a=events.scenery[0],b=events.scenery[1];
    if (a.duration>b.duration) std::swap(a,b);
    check(a.start==180 && b.start==100 && a.active(185) && b.active(185),
          "Only the shorter clip can restart on a second impact");

    auto arena=read_stage_scene(assets,"arena",3750,2000,64);
    unsigned entrances=0,flat=0;
    TrainEvents hit;
    hit.pending.add(2);
    trigger_stage_shake(arena,hit,360);
    hit.commit(360);
    for (auto& mesh:arena) {
        if (mesh.intro_motion) {
            check(mesh.last_intro,"Arena uses the opening pose");
            mesh.update_positions(5);
            check(!mesh.last_intro,"Arena exits the entrance clip");
            ++entrances;
        }
        if (!mesh.motion && mesh.event_slot<hit.scenery.size() && hit.scenery[mesh.event_slot].active(365)) {
            StageUv uv{};
            mesh.sample_scene(365./60,365,hit,uv);
            const auto clip=std::find_if(mesh.events.begin(),mesh.events.end(),
                [](const auto& entry){return entry.cue==TrainCue::medium;});
            check(clip!=mesh.events.end() && uv==clip->uv.sample(StageMesh::shake_seconds(5)),
                  "Arena can react with an atlas alone");
            ++flat;
        }
    }
    check(entrances==5 && flat==19,"Arena entrance and crowd coverage");
    TrainEvents reactions;
    reactions.pending.add(5);
    trigger_stage_shake(arena,reactions,400);
    reactions.commit(400);
    const auto count=[&](TrainCue cue,std::uint64_t tick){
        return std::count_if(reactions.scenery.begin(),reactions.scenery.end(),
            [=](const auto& item){return item.cue==cue && item.active(tick);});
    };
    check(count(TrainCue::super_hard,400)==12 && count(TrainCue::hard,400)>0,
          "SuperHard takes priority over the Hard fallback");
    trigger_stage_transition(arena,reactions,405,TrainCue::super_freeze);
    check(count(TrainCue::super_freeze,405)==1,"Arena super flash");
    trigger_stage_transition(arena,reactions,420,TrainCue::win);
    check(count(TrainCue::win,420)==33,"Arena result reactions replace crowd shakes");
    for (auto& mesh:arena) {
        StageUv uv{};
        mesh.sample_scene(7.1,426,reactions,uv);
        if (mesh.motion && mesh.event_slot<reactions.scenery.size() &&
            reactions.scenery[mesh.event_slot].cue==TrainCue::win)
            check(mesh.last_event==TrainCue::win,"Win motion is sampled");
    }
}

void check_train(const std::filesystem::path& archive)
{
    auto scene=skullgirls::read_stage_scene(archive,"training_3d",3750,2000,64);
    unsigned rigs=0, panorama=0, foreground=0, hidden=0, landmarks=0;
    for (auto& mesh:scene) {
        if (!mesh.motion) continue;
        ++rigs;
        const auto& motion=*mesh.motion;
        const auto first=mesh.vertices.front();
        if (motion.seconds==189) {
            ++panorama;
            check(motion.frames==756 && motion.steps==0,"Continuous train panorama");
            check(mesh.update_positions(189.*189/755) && !mesh.update_positions(189.*189/755),
                  "Train panorama advances and pauses");
            if (mesh.vertices.size()==18040) {
                ++landmarks;
                check(std::abs(first.x-102813.392f)<.1f &&
                      std::abs(mesh.vertices.front().x+84890.426f)<.1f,
                      "The city crosses behind the car");
            }
        } else if (mesh.material=="train-stagetrain") {
            ++foreground;
            check(motion.steps==51 && mesh.update_positions(motion.seconds*.5),
                  "Train car and passengers share a discrete cycle");
            if (mesh.vertices.size()==1101) {
                ++landmarks;
                const auto& v=mesh.vertices.at(371);
                check(std::abs(v.x-874.389f)<.1f && std::abs(v.y-28.767f)<.1f &&
                      std::abs(v.z+330.056f)<.1f,"Train car at sample 25");
            }
        } else if (mesh.material=="train-nackle") {
            ++hidden;
            check(mesh.update_positions(.5) && std::all_of(mesh.vertices.begin(),mesh.vertices.end(),
                  [](const auto& v){return v.y>130000;}),"Special train remains offscreen in idle");
        } else check(false,"Unexpected train rig");
        const auto& v=mesh.vertices.front();
        check(mesh.update_positions(motion.seconds) && v.x==first.x && v.y==first.y && v.z==first.z,
              "Train idle loops without drift");
    }
    check(scene.size()==28 && rigs==26 && panorama==16 && foreground==4 && hidden==6 && landmarks==2,
          "Train scenery, animated floor, panorama and hidden event meshes");
    skullgirls::TrainEvents events;
    events.pending.add(10);
    events.pending.add(6);
    events.commit(30);
    unsigned animated=0, passes=0, anchors=0;
    for (auto& mesh:scene) {
        if (mesh.events.empty()) continue;
        skullgirls::StageUv uv{};
        check(mesh.sample_scene(90./60,90,events,uv) && !mesh.sample_scene(90./60,90,events,uv),
              "Event UV and position pause together");
        if (mesh.material=="train-nackle") {
            ++passes;
            check(mesh.last_event==skullgirls::TrainCue::special && mesh.events.size()==1,
                  "Only CamShakeOncePerGame reveals the passing train");
            if (mesh.vertices.size()==168) {
                ++anchors;
                check(std::abs(mesh.vertices.at(13).y+21.661f)<.05f,"The portal enters at the track");
            }
            check(mesh.sample_scene(211./60,211,events,uv) && mesh.vertices.front().y>130000,
                  "The portal and passengers leave at the end of the clip");
        } else {
            ++animated;
            check(mesh.last_event==skullgirls::TrainCue::hard && mesh.events.size()==3,
                  "UltraHard also dispatches the mapped hard clip");
            if (mesh.vertices.size()==1101) {
                ++anchors;
                const auto& v=mesh.vertices.at(371);
                check(std::abs(v.x-868.806f)<.1f && std::abs(v.y-27.664f)<.1f,"Hard car sample 20");
            }
            check(mesh.sample_scene(151./60,151,events,uv) &&
                  mesh.last_event==skullgirls::TrainCue::idle && mesh.last_frame==0,
                  "The car resumes at idle zero");
        }
    }
    check(animated==4 && passes==6 && anchors==2,"Both train event groups");
}

void check_boardwalk(const std::filesystem::path& archive)
{
    using skullgirls::StageTime;
    auto scene=skullgirls::read_stage_scene(archive,"boardwalk_3d",3750,2000,64);
    unsigned animated=0, shared=0, stands=0, cabins=0, hubs=0;
    unsigned minutes=0,hours=0;
    const skullgirls::StageMotion* shared_motion=nullptr;
    for (auto& mesh : scene) {
        if (!mesh.motion) continue;
        if (mesh.time_source!=StageTime::elapsed) {
            const bool minute=mesh.time_source==StageTime::minute;
            if (minute) ++minutes; else ++hours;
            const auto midnight=mesh.vertices.front();
            check(midnight.x>890 && midnight.x<1080 && midnight.y>1600 && midnight.z<-1440,
                  "Clock hands are on the tower, not the fighting plane");
            const auto local=mesh.animation_seconds(0,{3,15,0});
            check(std::abs(local-(minute?3.25:3.25/12))<.00001 &&
                  mesh.update_positions(local) && !mesh.update_positions(mesh.animation_seconds(300,{3,15,0})),
                  "One local time drives both faces independent of match ticks");
            const bool light=mesh.motion->tracks.front().name=="LS_ClockHands_root";
            if (light && minute) check(near_position(mesh.vertices.at(1),1075.183f,1585.687f,-1503.696f),"Light minute hand");
            if (light && !minute) check(near_position(mesh.vertices.at(1),1065.534f,1593.614f,-1491.331f),"Light hour hand");
            if (!light && minute) check(near_position(mesh.vertices.at(5),953.812f,1656.433f,-1443.198f),"Dark minute hand");
            if (!light && !minute) check(near_position(mesh.vertices.at(1),935.463f,1648.817f,-1453.234f),"Dark hour hand");
            check(mesh.update_positions(mesh.animation_seconds(0,{3,15,1})) &&
                  mesh.update_positions(mesh.animation_seconds(0,{12,0,0})) &&
                  near_position(mesh.vertices.front(),midnight.x,midnight.y,midnight.z),
                  "The clock advances with seconds and wraps at noon");
            continue;
        }
        check(mesh.animation_seconds(1.5,{3,15,1})==1.5,"Ordinary scenery uses elapsed time");
        ++animated;
        const auto& motion=*mesh.motion;
        const auto first=mesh.vertices.front();
        const auto second=mesh.vertices.at(1);
        check(!mesh.update_positions(0),"Initial stage pose is already sampled");
        const auto quarter=motion.seconds*.25;
        check(mesh.update_positions(quarter) && !mesh.update_positions(quarter),"Advance and pause Boardwalk motion");
        const auto& v=mesh.vertices.front();
        check(std::isfinite(v.x) && std::isfinite(v.y) && std::isfinite(v.z),"Boardwalk motion is finite");
        if (motion.frames==4000) {
            check(motion.steps==4000 && std::abs(motion.seconds-66.66667)<.0001,"Wheel sample timing");
            if (motion.tracks.size()==17) {
                if (!shared_motion) shared_motion=&motion;
                check(shared_motion==&motion,"Ferris wheel meshes share a clip");
                ++shared;
            }
            // Independent SGM inverse bind, SGS parent chain and SGA samples
            // 0 and 1000, followed by Boardwalk's mirrored FightPlane mapping.
            if (mesh.vertices.size()==2086) {
                ++cabins;
                check(near_position(first,2889.914f,1585.424f,-1343.047f) &&
                      near_position(v,2949.088f,850.139f,-1274.507f),"Middle cabins follow the wheel");
                check(!mesh.update_positions(quarter+motion.seconds/8000.0),"Hold a discrete wheel sample");
                check(near_position(mesh.vertices[1],v.x+second.x-first.x,v.y+second.y-first.y,v.z+second.z-first.z),
                      "Cabin joints counterrotate to keep the car upright");
            } else if (mesh.vertices.size()==16) {
                ++hubs;
                check(motion.tracks.size()==14 && near_position(first,2718.640f,1131.143f,-1407.728f) &&
                      near_position(v,2728.166f,1095.065f,-1397.850f),"Hub uses its separate clip and inverse bind");
            } else if (mesh.vertices.size()==25) {
                ++stands;
                check(near_position(v,first.x,first.y,first.z),"Wheel stands stay fixed");
            }
        }
        check(mesh.update_positions(motion.seconds) && v.x==first.x && v.y==first.y && v.z==first.z,
              "Boardwalk motion loops without drift");
        check(v.u==first.u && v.v==first.v && v.rgba==first.rgba,"Skinning preserves texture coordinates and color");
    }
    check(animated==37 && shared==7 && stands==2 && cabins==1 && hubs==1,
          "Boardwalk idle rigs, shared wheel, stand pair and separate hub");
    check(minutes==2 && hours==2,"Both clock faces have a minute hand and a 12-hour hand");
}

}

int main(int argc,char** argv)
{
    using skullgirls::StageUvClip;
    using skullgirls::StageVertex;
    try {
        const std::vector<StageVertex> vertices{
            {0, 0, 0, 0.1f, 0.855f, 0xffffffff},
            {1, 0, 0, 0.2f, 0.855f, 0xffffffff},
            {0, 1, 0, 0.1f, 1.0f, 0xffffffff},
        };
        const StageUvClip neighboring_row{1, 2, {{1, 1, 0, 0, 0}, {1, 1, 0, 0, 0.855f}}};
        check(neighboring_row.repeats_atlas(vertices, 1), "Frames above the atlas must wrap vertically");
        check(!neighboring_row.repeats_atlas(vertices, 0), "Vertical atlas animation leaves U clamped");
        check(!neighboring_row.scrolls(1), "Frame changes are distinct from continuous scrolling");

        const StageUvClip neighboring_column{1, 2, {{1, 1, 0, 0, 0}, {1, 1, 0, -0.5f, 0}}};
        check(neighboring_column.repeats_atlas(vertices, 0), "Frames left of the atlas must wrap horizontally");
        check(!neighboring_column.repeats_atlas(vertices, 1), "A vertex on the atlas edge keeps V clamped");

        const StageUvClip same_atlas{1, 2, {{1, 1, 0, 0, 0}, {1, 1, 0, 0.4f, -0.855f}}};
        check(!same_atlas.repeats_atlas(vertices, 0) && !same_atlas.repeats_atlas(vertices, 1),
              "Animation within one atlas keeps both axes clamped");

        const StageUvClip scroll{1, 0, {{1, 1, 0, 0, 0}, {1, 1, 0, 1, 0}}};
        check(scroll.scrolls(0) && !scroll.scrolls(1), "Continuous one-tile motion still scrolls");
        check_train_events();
        if (argc>1) {
            auto scene=skullgirls::read_stage_scene(std::filesystem::path(argv[1]),"innsmouth_night_3d",3750,2000,64);
            unsigned animated=0;
            for (auto& mesh : scene) {
                if (!mesh.motion) continue;
                ++animated;
                const auto first=mesh.vertices.front();
                check(mesh.update_positions(1.25),"Idle clip advances");
                check(!mesh.update_positions(1.25),"Pause keeps sampled stage coordinates");
                if (mesh.material=="innsmouth_night") {
                    const auto edges=std::minmax_element(mesh.vertices.begin(),mesh.vertices.end(),
                        [](auto& a,auto& b){return a.x<b.x;});
                    check(edges.second->x-edges.first->x>3750,"Center buildings span the fighting plane");
                    check(mesh.motion->frames==23,"Reflection skeleton samples");
                }
                check(mesh.update_positions(mesh.motion->seconds) && mesh.vertices[0].x==first.x &&
                      mesh.vertices[0].y==first.y && mesh.vertices[0].z==first.z,"Idle motion loops without drift");
            }
            check(animated==6,"All Innsmouth Night skinned meshes have local animation");
            check_boardwalk(argv[1]);
            check_rooftops(argv[1]);
            check_medici(argv[1]);
            check_train(argv[1]);
            check_scenery_reactions(argv[1]);
            check_stage_visibility(argv[1]);
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
