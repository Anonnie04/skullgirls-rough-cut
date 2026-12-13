#include "original_ai.hpp"
#include "lesson.hpp"
#include "sprite_asset.hpp"
#include <iostream>
#include <stdexcept>

using namespace skullgirls;
void check(bool ok,const std::string& message){if(!ok)throw std::runtime_error(message);}
AiFrame frame_for(const std::string& character="Filia") {
    AiFrame f;f.difficulty=4;
    for(int i:{0,3}) {
        AiSprite s;s.name=i?character:"Filia";s.id=i+1;s.x=i?1300:1000;
        s.defaults[0x40]=s.defaults[0x41]=15500;
        s.state.variables[5]=1;s.state.variables[0x38]=i?1:-1;
        s.state.variables[0x40]=s.state.variables[0x41]=15500;
        s.state.variables[0x42]=300;s.state.variables[0x1c]=s.state.variables[0x22]=1;
        s.tags={OriginalAi::hash("Idle")};f.characters[i]=s;
    }
    return f;
}
int main(int argc,char** argv) {try {
    auto empty=[](const std::string&)->SpriteBytes{return {};};
    auto f=frame_for();
    {
        const std::string code="local first,second,n=nil,nil,0; setUpdate(function() n=n+1; "
            "if n==1 then first=saveState() elseif n==2 then second=saveState() "
            "elseif n==3 then first() else second() end end)";
        OriginalAi tutor([&](const std::string&){return SpriteBytes(code.begin(),code.end());});
        tutor.load_lesson("checkpoint test");
        tutor.tick(f);tutor.tick(f);tutor.tick(f);
        check(tutor.lesson().restore==1&&tutor.lesson_checkpoint_live(2),"First restore closure");
        tutor.tick(f);check(tutor.lesson().restore==2,"Second restore closure");
    }
    OriginalAi probe(empty,17);
    probe.load("setUpdate(function() assert(getChar(3):hasTag('Idle')); assert(not getChar(3):hasTag('Idle','Attack')); assert(getChar(3)==getChar(3)); assert(getChar(3).defaultlifebar==15500); assert(getChar(6)==nil); doMotion('D,DF,F+Jab,N+~Jab,N+^Jab') end)");
    auto input=probe.tick(f);check(probe.error().empty(),probe.error());check(input.held==4,"Motion starts down");
    probe.load("setUpdate(function() end)");
    check(probe.tick(f).held==5,"Relative down-forward mirrors left");
    input=probe.tick(f);check(input.held==17&&input.pressed==16,"Motion emits facing-relative forward and fresh LP");
    input=probe.tick(f);check(input.held==16&&input.pressed==0,"Tilde holds instead of pressing again");
    check(probe.tick(f).held==0,"Caret releases a button");
    probe.load("setUpdate(function() addInput(0); addInput(4,0); setUpdate(function() end) end)");
    check(probe.tick(f).held==1,"First appended sample runs this frame");
    check(probe.tick(f).held==18,"Second appended sample stays queued for next frame");
    f.difficulty=0;probe.load("assert(package.loaded.io==nil and package.loaded.os==nil); setUpdate(function() assert(getDifficulty()==0); assert(random(0)==1) end)");
    probe.tick(f);check(probe.error().empty(),probe.error());
    OriginalAi writable(empty,17);
    writable.load("setUpdate(function() local p=getChar(3); p.AssistDmgMod=4; p.Flag23=true; assert(p.AssistDmgMod==4 and p.Flag23); stprint('boss state'); end)");
    writable.tick(f);check(writable.error().empty(),writable.error());
    check(writable.writes().size()==2&&writable.writes()[0].id==4&&writable.writes()[0].slot==0x45&&writable.writes()[0].value==4&&writable.writes()[1].bit,"Native writable character fields and flags publish to the host");
    auto writable_saved=writable.save();writable.restore(writable_saved);
    check(writable.writes().size()==2,"AI snapshot preserves pending sprite writes");
    OriginalAi snapshots(empty,777);
    snapshots.load("local n=0; local co=coroutine.create(function() while true do n=n+1; local garbage={}; for i=1,80 do garbage[i]=tostring(n*i) end; addInput(random(0,8),random(0,5)); coroutine.yield() end end); setUpdate(function() assert(coroutine.resume(co)); if n%17==0 then collectgarbage('collect') end end)");
    for(int i=0;i<70;++i)snapshots.tick(f);
    auto saved=snapshots.save();std::vector<AiInput> expected;
    for(int i=0;i<250;++i)expected.push_back(snapshots.tick(f));
    snapshots.restore(saved);
    for(const auto& wanted:expected){auto actual=snapshots.tick(f);check(actual.held==wanted.held&&actual.pressed==wanted.pressed,"Restored coroutine, garbage collector, pending inputs and random state reproduce outputs");}
    check(snapshots.error().empty(),snapshots.error());
    OriginalAi blocked(empty);blocked.load("setUpdate(function() while true do end end)");
    blocked.tick(f);check(blocked.error().find("instruction limit")!=std::string::npos,"Runaway script is bounded");
    OriginalAi missing(empty);missing.tick(f);check(!missing.error().empty(),"Missing game scripts report a failure");
    if(argc>1) {
        SpriteArchive core(std::filesystem::path(argv[1])/"core.gfs");
        for(bool trials:{false,true}) {
            auto entries=Lesson::catalog(core,trials);
            check(entries.size()==(trials?72u:44u),"Installed lesson catalog count");
            for(const auto& entry:entries) {
                if(entry.script=="core/training/combosystem/doublesnaps.lua")
                    check(entry.corner&&entry.assists[1].at(1)=="Robo_Taunt_Info","Corner setup and assist binding");
                if(entry.script=="core/training/trials/annie/annie_03.lua")
                    check(entry.colors[1].at(0)==25,"Trial palette");
                OriginalAi tutor([&](const std::string& file){return core.read(file);});
                tutor.load_lesson(entry.script);
                auto frame=frame_for(entry.teams[1][0]);frame.characters[0]->name=entry.teams[0][0];
                auto& status=tutor.lesson();
                for(int i=0;i<120;++i) {
                    tutor.tick(frame);status.explaining=false;
                    if(!tutor.error().empty())break;
                }
                check(!status.rows.empty()&&!status.finished&&tutor.error().empty()&&tutor.diagnostic().empty(),
                    entry.script+": "+tutor.error()+tutor.diagnostic());
                auto& p1=*frame.characters[0];auto& p2=*frame.characters[3];
                auto advance=[&](int frames) {
                    for(int i=0;i<frames&&!status.finished;++i) {
                        status.explaining=false;
                        tutor.tick(frame);
                        check(tutor.error().empty()&&tutor.diagnostic().empty(),entry.script+": "+tutor.error()+tutor.diagnostic());
                    }
                };
                if(entry.script=="core/training/beginner/basicattacks.lua") {
                    for(auto stance:{"Standing","Jumping","Crouching"}) {
                        p1.tags={OriginalAi::hash("Normal"),OriginalAi::hash(stance)};
                        p1.state.variables[1]=0;advance(3);
                        check(!status.finished,"Whiff cannot finish Basic Attacks");
                        p1.state.variables[1]=1;advance(3);
                        p1.tags={OriginalAi::hash("Idle")};advance(120);
                    }
                    check(status.finished,"Three distinct normal hits finish Basic Attacks");
                }
                if(entry.script=="core/training/trials/filia/filia_01.lua") {
                    p2.tags={OriginalAi::hash("Hitstun")};
                    p1.state.variables[1]=1;
                    for(auto move:{"s.WP","s.WK","s.MP","c.MK","c.HP","Hairball","FenrirDrive"}) {
                        p1.tags={OriginalAi::hash(move)};
                        p1.state.variables[0xae]=2;
                        advance(2);
                    }
                    p1.tags=p2.tags={OriginalAi::hash("Idle")};advance(150);
                    check(status.finished,"Filia trial 1 requires the full ordered chain");
                }
            }
        }
        for(const char* name:{"Annie","Beowulf","BigBand","BlackDahlia","Cerebella","Double","Eliza","Filia","Fukua","Marie","MsFortune","Painwheel","Parasoul","Peacock","RoboFortune","Squigly","Umbrella","Valentine"}) {
            OriginalAi ai([&](const std::string& path){return core.read(path);},12345);
            auto frame=frame_for(name);unsigned active=0;
            if(std::string(name)=="BlackDahlia")frame.characters[3]->state.variables[0x63]=6111111.0f;
            for(unsigned tick=0;tick<1800;++tick) {
                frame.characters[0]->x=frame.characters[3]->x+(tick%400<200?-150:650);
                frame.characters[3]->state.variables[0x38]=tick%400<200?1:-1;
                if(ai.tick(frame).held)++active;
                check(ai.error().empty(),std::string(name)+": "+ai.error());
            }
            check(active>0,std::string(name)+" original script produces inputs: "+ai.diagnostic());
            check(ai.modules().size()>=4,std::string(name)+" loads shared and character modules");
            std::cout<<name<<": "<<active<<" active frames\n";
        }
    }
    std::cout<<"Original AI runtime checks passed\n";return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
