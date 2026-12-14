#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <optional>
#include <stdexcept>
#include <string>
#include <vector>

namespace skullgirls {

// FUN_005ab1f0 stores health by fighter slot, meter by side, and one
// difficulty, clock and round count for the entire encounter.
struct FightDefinition {
    struct Member {
        std::string name;
        unsigned color=1;
        float health=1;
        std::string assist;
    };
    std::array<std::vector<Member>,2> teams;
    std::array<float,2> meter{{100,100}};
    std::string world, ai;
    std::optional<unsigned> seconds;
    unsigned rounds=1;
    int difficulty=-1;

    // INIs use decimal multipliers (.5, 1.5, 2) and fractions (150/100).
    static float health_ratio(const std::string& value) {
        const auto number=[](const std::string& s) {
            std::size_t end=0;
            const auto v=std::stof(s,&end);
            if(end!=s.size()||!std::isfinite(v)||v<=0)throw std::runtime_error("Invalid health multiplier: "+s);
            return v;
        };
        const auto slash=value.find('/');
        const auto ratio=number(value.substr(0,slash))/(slash==value.npos?1.f:number(value.substr(slash+1)));
        if(!std::isfinite(ratio)||ratio<=0||ratio>10000)throw std::runtime_error("Health multiplier out of range");
        return ratio;
    }

    // Both the story and arcade readers supply ordered key/value pairs.
    template<class Commands>
    static FightDefinition read(const Commands& commands,const std::string& protagonist={}) {
        FightDefinition result;
        unsigned side=0;
        for(const auto& [key,value]:commands) {
            auto& team=result.teams[side];
            if(key=="Player") {
                if(value!="1"&&value!="2")throw std::runtime_error("Invalid fight side: "+value);
                side=value=="2"?1:0;
            } else if(key=="Fighter") {
                if(team.size()==3||value.empty())throw std::runtime_error("Invalid fight team");
                team.push_back({value});
            } else if(key=="Color"||key=="Assist"||key=="StartingHealthByPercent") {
                if(team.empty())throw std::runtime_error("Fight option without a fighter: "+key);
                if(key=="Color")team.back().color=std::stoul(value);
                else if(key=="Assist")team.back().assist=value;
                else team.back().health=health_ratio(value);
            } else if(key=="StartingSuper") {
                const auto meter=std::stof(value);
                if(!std::isfinite(meter)||meter<0||meter>500)throw std::runtime_error("Invalid starting meter");
                result.meter[side]=meter;
            } else if(key=="World")result.world=value;
            else if(key=="LuaFile")result.ai=value;
            else if(key=="NumRounds")result.rounds=std::stoul(value);
            else if(key=="AIDifficulty")result.difficulty=std::clamp(std::stoi(value),0,5);
            else if(key=="MatchLength") {
                // FUN_0058a190 distinguishes the configured clock (-1),
                // the standard 99 count (-2), and an unlimited fight (0).
                const int time=std::stoi(value);
                if(time<-2||time>999)throw std::runtime_error("Invalid fight clock");
                if(time==-1)result.seconds.reset();
                else result.seconds=time==-2?99u:unsigned(time);
            }
        }
        if(result.teams[0].empty()&&!protagonist.empty())result.teams[0].push_back({protagonist});
        if(result.teams[0].empty()||result.teams[1].empty()||result.world.empty()||!result.rounds)
            throw std::runtime_error("Missing team, stage or rounds in fight definition");
        return result;
    }
};
}
