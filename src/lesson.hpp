#pragma once
#include "sprite_asset.hpp"
#include <sstream>
#include <array>
#include <set>

namespace skullgirls {
struct Lesson {
    std::string title,script,world,trial_character;
    std::array<std::vector<std::string>,2> teams,assists;
    std::array<std::vector<unsigned>,2> colors;
    bool corner=false;
    static std::vector<Lesson> catalog(SpriteArchive& core,bool trials) {
        std::vector<Lesson> result;
        auto fields=[&](const std::string& path,const std::string& key) {
            const auto bytes=core.read("core/"+path);
            std::istringstream lines(std::string(bytes.begin(),bytes.end()));
            std::vector<std::string> values;
            for(std::string line;std::getline(lines,line);) {
                std::istringstream input(line);std::string name,value;
                if(input>>name && name==key && std::getline(input>>std::ws,value)) {
                    if(const auto end=value.find_first_of("#\r");end!=value.npos)value.resize(end);
                    value.erase(value.find_last_not_of(" \t")+1);
                    values.push_back(value);
                }
            }
            return values;
        };
        for(const auto& chapter:fields(trials?"training/trialsTOC.ini":"training/trainingTOC.ini","File:")) {
            const auto files=fields("training/"+chapter,"FileName");
            const auto titles=fields("training/"+chapter,"DisplayName");
            const auto character=trials?fields("training/"+chapter,"CharName").at(0):std::string{};
            for(std::size_t i=0;i<files.size();++i) {
                const auto bytes=core.read("core/"+files[i]);
                std::istringstream lines(std::string(bytes.begin(),bytes.end()));
                Lesson entry;
                int player=0;
                for(std::string line;std::getline(lines,line);) {
                    std::istringstream in(line);std::string key,value;
                    if(!(in>>key>>value))continue;
                    if(key=="Player")player=value=="2"?1:0;
                    if(key=="Fighter") {
                        entry.teams[player].push_back(value);
                        entry.assists[player].emplace_back();
                        entry.colors[player].push_back(1);
                    }
                    if(key=="Color"&&!entry.colors[player].empty())entry.colors[player].back()=std::stoul(value);
                    if(key=="Assist"&&!entry.assists[player].empty())entry.assists[player].back()=value;
                    if(key=="StartInCorner")entry.corner=value=="1";
                    if(key=="World")entry.world=value;
                    if(key=="LuaFile")entry.script="core/"+value;
                }
                if(entry.teams[0].empty()||entry.teams[1].empty()||entry.script.empty()||entry.world.empty())continue;
                entry.title=titles.at(i);entry.trial_character=character;
                result.push_back(std::move(entry));
            }
        }
        return result;
    }
};
}
