#pragma once

#include "sprite_asset.hpp"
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

struct ArcadeEncounter {
    unsigned position=0, rounds=0, palette=1;
    float health=1;
    unsigned meter=1;
    bool random_team=false;
    std::string file, fighter, world="Random", ai;
    std::string challenge,player;
    std::vector<std::string> enemies,assists;
    unsigned seconds=0,player_meter=1;
    float player_health=1;
    int difficulty=-1;
};

class ArcadeRun {
public:
    enum class Mode { arcade, endless, challenge };
    using Read=std::function<SpriteBytes(const std::string&)>;
    Mode mode=Mode::arcade;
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
        ArcadeEncounter e;e.challenge="Marie300%";unsigned side=0;
        for(const auto& [key,value]:commands(data)) {
            if(key=="Player")side=std::stoul(value);
            else if(key=="Fighter")(side==1?e.player:e.fighter)=value;
            else if(key=="World")e.world=value;
            else if(key=="LuaFile")e.ai=value;
            else if(key=="NumRounds")e.rounds=std::stoul(value);
            else if(key=="Color"&&side==2)e.palette=std::stoul(value);
            else if(key=="MatchLength")e.seconds=unsigned(std::max(0,std::stoi(value)));
            else if(key=="StartingHealthByPercent"&&side==2) {
                const auto slash=value.find('/');
                e.health=std::stof(value)/(slash==value.npos?100.0f:std::stof(value.substr(slash+1)));
            }
        }
        if(e.player.empty()||e.fighter!="BossMarie")throw std::runtime_error("Invalid Marie challenge");
        return e;
    }
    static std::vector<ArcadeEncounter> challenges(const SpriteBytes& data) {
        // Only offer the KO encounters with ordinary combat and static resources.
        std::vector<ArcadeEncounter> entries;
        ArcadeEncounter* entry=nullptr;
        for(auto [key,value]:commands(data,true)) {
            if(key=="ChalName") {
                entry=nullptr;
                if(value=="Challenge2"||value=="Challenge3"||value=="Challenge12"||
                   value=="Challenge14"||value=="Challenge26") {
                    entry=&entries.emplace_back();entry->challenge=value;entry->rounds=1;
                }
                continue;
            }
            if(!entry)continue;
            auto& e=*entry;
            std::replace(value.begin(),value.end(),',',' ');
            std::istringstream in(value);
            if(key=="PlayerTeam"&&value!="Any")e.player=value;
            if(key=="EnemyTeam")for(std::string name;in>>name;)e.enemies.push_back(name);
            if(key=="EnemyAssist")for(std::string name;in>>name;)e.assists.push_back(name);
            if(key=="EnemyColor")in>>e.palette;
            if(key=="World")e.world=value;
            if(key=="AIFile")e.ai=value;
            if(key=="AILevel")in>>e.difficulty;
            if(key=="TimeLimit")in>>e.seconds;
            if(key=="Health"||key=="Meter") {
                unsigned p1=0,p2=0;std::string a,b;
                if(!(in>>p1>>a>>p2>>b)||a!="_NONE_"||b!="_NONE_")
                    throw std::runtime_error("Unsupported challenge modifiers");
                if(key=="Health"){e.player_health=p1/100.f;e.health=p2/100.f;}
                else {e.player_meter=p1;e.meter=p2;}
            }
        }
        for(auto& e:entries) {
            if(e.enemies.empty()||e.enemies.size()>3)throw std::runtime_error("Invalid challenge team");
            e.fighter=e.enemies.front();
        }
        return entries;
    }
    void load(Read read,Mode selected,std::uint32_t seed) {
        *this={};mode=selected;random.state=seed;
        std::string timeline;
        for(const auto& [key,value]:commands(read(mode==Mode::endless?"core/arcade/random/survival.ini":"core/arcade/random/arcade.ini"),true))
            if(key=="File")timeline=value;
        if(timeline.empty())throw std::runtime_error("Arcade route has no timeline");
        std::string type,file;unsigned position=0;
        const auto append=[&]{
            if(type!="Fight")return;
            ArcadeEncounter e;e.position=position;e.file="core/"+file;
            for(const auto& [key,value]:commands(read(e.file))) {
                if(key=="RandomTeam") { if(value!="Weighted")throw std::runtime_error("Unsupported Arcade team rule: "+value);e.random_team=true; }
                else if(key=="Fighter")e.fighter=value;
                else if(key=="Color")e.palette=std::stoul(value);
                else if(key=="World")e.world=value;
                else if(key=="LuaFile")e.ai=value;
                else if(key=="NumRounds")e.rounds=std::stoul(value);
                else if(key=="StartingMeter")e.meter=std::stoul(value);
                else if(key=="StartingHealthByPercent") {
                    const auto slash=value.find('/');
                    e.health=std::stof(value)/(slash==value.npos?100.0f:std::stof(value.substr(slash+1)));
                }
            }
            if(!e.random_team&&e.fighter.empty())throw std::runtime_error("Arcade encounter has no opponent");
            route.push_back(std::move(e));
        };
        for(const auto& [key,value]:commands(read("core/arcade/random/"+timeline))) {
            if(key=="ArcadeNode"){append();type.clear();file.clear();position=0;}
            else if(key=="NodeType")type=value;
            else if(key=="FileName")file=value;
            else if(key=="TimelinePos")position=std::stoul(value);
        }
        append();if(route.empty())throw std::runtime_error("Empty Arcade route");active=true;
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
