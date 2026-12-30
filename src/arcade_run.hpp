#pragma once

#include "sprite_asset.hpp"
#include "encounter.hpp"
#include "move_categories.hpp"
#include <algorithm>
#include <array>
#include <cstdint>
#include <functional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace skullgirls {

// FUN_005ab1f0 / FUN_005ad500 use DAT_00c5faa8, not the C++ RNG.
struct ArcadeRandom {
    std::uint32_t state=1;
    unsigned next() { state=state*0x41c64e6du+0x3039u;return (state>>16)&0x7fffu; }
    unsigned index(unsigned count) {
        if(!count)throw std::runtime_error("Empty Arcade random pool");
        return unsigned(float(next())*(1.0f/32768.0f)*float(count));
    }
    unsigned weighted_team() { const auto roll=index(99)+1;return roll<31?1:roll>70?3:2; }
};

enum class ResourceRule { normal, regen, drain, hold };
struct ChallengeSide {
    std::vector<std::string> team, assists;
    std::vector<unsigned> colors;
    ResourceRule health=ResourceRule::normal, meter=ResourceRule::normal;
    MoveCategories locked, damage;
    // Preserve authored order (including ComboOver relative to move tags).
    std::vector<std::string> locked_labels,damage_labels;
    unsigned minimum_hits=0;

    bool allows_damage(unsigned hit,const std::vector<std::uint32_t>& tags,bool super=false) const {
        return hit>=minimum_hits && (damage.tags.empty()||damage.matches(tags)||(super&&damage.contains("Super")));
    }
};

struct ArcadeEncounter {
    unsigned position=0, rounds=0, palette=1;
    float health=1;
    unsigned meter=1;
    bool random_team=false;
    std::string file, fighter, world="Random", ai;
    std::string progression_unlock;
    std::string challenge;
    std::array<ChallengeSide,2> sides;
    enum class Goal { health, knockout, survive };
    Goal goal=Goal::health;
    unsigned seconds=0,player_meter=1;
    float player_health=1;
    int difficulty=-1;
};

class ArcadeRun {
public:
    enum class Mode { arcade, endless, challenge };
    using Read=std::function<SpriteBytes(const std::string&)>;
    Mode mode=Mode::arcade;
    std::string route_name;
    std::vector<ArcadeEncounter> route;
    std::size_t encounter=0;
    unsigned wins=0, loops=0;
    bool active=false, complete=false;
    std::array<float,3> health{{1,1,1}};
    ArcadeRandom random;

    static std::vector<std::pair<std::string,std::string>> commands(const SpriteBytes& bytes,bool colon=false) {
        std::vector<std::pair<std::string,std::string>> result;
        const auto trim=[](std::string s){const auto a=s.find_first_not_of(" \r\t");return a==s.npos?std::string():s.substr(a,s.find_last_not_of(" \r\t")-a+1);};
        std::istringstream stream(std::string(bytes.begin(),bytes.end()));
        for(std::string line;std::getline(stream,line);) {
            line=trim(line.substr(0,line.find('#')));if(line.empty())continue;
            const auto at=colon?line.find(':'):line.find_first_of(" \t");
            result.emplace_back(trim(line.substr(0,at)),at==line.npos?"":trim(line.substr(at+1)));
        }
        return result;
    }
    static ArcadeEncounter marie_extra(const SpriteBytes& data) {
        const auto fight=FightDefinition::read(commands(data));
        if(fight.teams[0].size()!=1||fight.teams[1].size()!=1||fight.teams[1][0].name!="BossMarie")
            throw std::runtime_error("Invalid Marie challenge");
        ArcadeEncounter e;e.challenge="Marie300%";
        for(unsigned side=0;side<2;++side) {
            const auto& member=fight.teams[side][0];
            e.sides[side].team={member.name};
            e.sides[side].colors={member.color};
            e.sides[side].assists={member.assist};
        }
        e.fighter=fight.teams[1][0].name;
        e.world=fight.world;e.ai=fight.ai;e.rounds=fight.rounds;e.difficulty=fight.difficulty;
        e.palette=fight.teams[1][0].color;e.health=fight.teams[1][0].health;
        e.seconds=fight.seconds.value_or(99);
        return e;
    }
    static std::vector<ArcadeEncounter> challenges(const SpriteBytes& data) {
        std::vector<ArcadeEncounter> entries;
        const auto rule=[](const std::string& name) {
            if(name=="_NONE_")return ResourceRule::normal;
            if(name=="_REGEN_")return ResourceRule::regen;
            if(name=="_DRAIN_")return ResourceRule::drain;
            if(name=="_HOLD_")return ResourceRule::hold;
            throw std::runtime_error("Unknown challenge resource rule: "+name);
        };
        for(auto [key,value]:commands(data,true)) {
            if(key=="ChalName") {
                auto& e=entries.emplace_back();e.challenge=value;e.rounds=1;
                continue;
            }
            if(entries.empty())continue;
            auto& e=entries.back();
            std::replace(value.begin(),value.end(),',',' ');
            std::istringstream in(value);
            auto& side=e.sides[key.rfind("Enemy",0)==0?1:0];
            if(key=="PlayerTeam"||key=="EnemyTeam") {
                if(value!="Any")for(std::string name;in>>name;)side.team.push_back(name);
            } else if(key=="PlayerAssist"||key=="EnemyAssist") {
                for(std::string name;in>>name;)side.assists.push_back(name);
            } else if(key=="PlayerColor"||key=="EnemyColor") {
                for(unsigned number;in>>number;)side.colors.push_back(number);
            } else if(key=="PlayerLocked"||key=="EnemyLocked") {
                for(std::string name;in>>name;)if(name!="None") {
                    side.locked.add(name);side.locked_labels.push_back(name);
                }
            } else if(key=="PlayerAllowDamage"||key=="EnemyAllowDamage") {
                for(std::string name;in>>name;) {
                    if(name!="All")side.damage_labels.push_back(name);
                    if(name.rfind("ComboOver",0)==0)side.minimum_hits=std::stoul(name.substr(9));
                    else if(name!="All")side.damage.add(name);
                }
            } else if(key=="WinCond") {
                if(value!="_TIME_"&&value!="_KO_")throw std::runtime_error("Unknown challenge win condition");
                e.goal=value=="_TIME_"?ArcadeEncounter::Goal::survive:ArcadeEncounter::Goal::knockout;
            } else if(key=="World")in>>e.world;
            else if(key=="AIFile")e.ai=value;
            else if(key=="AILevel")e.difficulty=std::clamp(std::stoi(value),1,6)-1;
            else if(key=="TimeLimit")in>>e.seconds;
            else if(key=="Health"||key=="Meter") {
                unsigned p1=0,p2=0;std::string a,b;
                if(!(in>>p1>>a>>p2>>b))throw std::runtime_error("Invalid challenge resources");
                if(key=="Health") {
                    e.player_health=p1/100.f;e.health=p2/100.f;
                    e.sides[0].health=rule(a);e.sides[1].health=rule(b);
                } else {
                    e.player_meter=p1;e.meter=p2;
                    e.sides[0].meter=rule(a);e.sides[1].meter=rule(b);
                }
            }
        }
        for(auto& e:entries) {
            for(const auto& side:e.sides) {
                if(side.team.size()>3||side.colors.size()>side.team.size()||side.assists.size()>side.team.size())
                    throw std::runtime_error("Invalid challenge team: "+e.challenge);
            }
            if(e.sides[1].team.empty()||!e.seconds||e.world=="Random"||e.goal==ArcadeEncounter::Goal::health||
               (e.ai!="AI/ArcadeMode/Random.lua"&&e.ai!="AI/ArcadeMode/BossMarie.lua"))
                throw std::runtime_error("Incomplete challenge: "+e.challenge);
            e.fighter=e.sides[1].team.front();
        }
        return entries;
    }
    void load(Read read,Mode selected,std::uint32_t seed) {
        *this={};mode=selected;random.state=seed;
        std::string timeline;
        for(const auto& [key,value]:commands(read(mode==Mode::endless?"core/arcade/random/survival.ini":"core/arcade/random/arcade.ini"),true))
            if(key=="File")timeline=value;
        if(timeline.empty())throw std::runtime_error("Arcade route has no timeline");
        std::string type,file,progression_unlock;unsigned position=0;
        const auto append=[&]{
            if(type!="Fight")return;
            ArcadeEncounter e;e.position=position;e.file="core/"+file;
            e.progression_unlock=progression_unlock;
            for(const auto& [key,value]:commands(read(e.file))) {
                if(key=="RandomTeam") { if(value!="Weighted")throw std::runtime_error("Unsupported Arcade team rule: "+value);e.random_team=true; }
                else if(key=="Fighter")e.fighter=value;
                else if(key=="Color")e.palette=std::stoul(value);
                else if(key=="World")e.world=value;
                else if(key=="LuaFile")e.ai=value;
                else if(key=="NumRounds")e.rounds=std::stoul(value);
                else if(key=="StartingMeter")e.meter=std::stoul(value);
                else if(key=="StartingHealthByPercent")e.health=FightDefinition::health_ratio(value);
            }
            if(!e.random_team&&e.fighter.empty())throw std::runtime_error("Arcade encounter has no opponent");
            route.push_back(std::move(e));
        };
        for(const auto& [key,value]:commands(read("core/arcade/random/"+timeline))) {
            if(key=="CharName")route_name=value;
            else if(key=="ArcadeNode"){append();type.clear();file.clear();progression_unlock.clear();position=0;}
            else if(key=="NodeType")type=value;
            else if(key=="FileName")file=value;
            else if(key=="TimelinePos")position=std::stoul(value);
            else if(key=="ProgessionUnlock")progression_unlock=value;
        }
        append();if(route.empty()||route_name.empty())throw std::runtime_error("Empty Arcade route");active=true;
    }
    const ArcadeEncounter& current() const {return route.at(encounter);}

    // FUN_00596540: increment wins before computing restoration; even a KO'd
    // teammate gets max(life,0.1)/maximum + restoration. It is not permadeath.
    // The native clock has 250 ticks per unit; the host supplies its own scale.
    static float restored_health(float life,float maximum,unsigned remaining_ticks,unsigned ticks_per_unit,unsigned won) {
        if(maximum<=0||!ticks_per_unit)throw std::runtime_error("Invalid Survival health/clock scale");
        const float restore=std::max(0.05f,(float(remaining_ticks/ticks_per_unit)-float(won))/100.0f);
        return std::min(1.0f,std::max(life,0.1f)/maximum+restore);
    }
    void won(const std::array<float,3>& life,const std::array<float,3>& maximum,unsigned remaining_ticks,unsigned ticks_per_unit) {
        if(!active||complete)throw std::logic_error("Arcade run is not fighting");
        ++wins;
        if(mode==Mode::endless)for(unsigned i=0;i<3;++i)health[i]=restored_health(life[i],maximum[i],remaining_ticks,ticks_per_unit,wins);
        if(++encounter==route.size()) {
            if(mode==Mode::endless){encounter=0;++loops;}
            else complete=true;
        }
    }
};
}
