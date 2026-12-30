#include "original_ai.hpp"
#include "lesson.hpp"
#include "sprite_asset.hpp"
#include <iostream>
#include <stdexcept>
#include <set>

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
        const std::string code=R"lua(
            setUpdate(function()
                setCharHitpause(-1,30)
                setCharHitpause(6,30)
                setCharHitpause(1,30)
                setCharHitpause(0,14)
                setCharHitpause(3,6)
                assert(getChar(0).hitpause==14 and getChar(3).hitpause==6)
            end)
        )lua";
        OriginalAi tutor([&](const std::string&){return SpriteBytes(code.begin(),code.end());});
        tutor.load_lesson("hitpause");
        auto actors=f;
        actors.characters[0]->id=3;
        tutor.tick(actors);
        const auto& writes=tutor.writes();
        check(tutor.error().empty() && tutor.diagnostic().empty() && writes.size()==2 &&
              writes[0].id==3 && writes[0].slot==0x34 && writes[0].value==14 &&
              writes[1].id==4 && writes[1].slot==0x34 && writes[1].value==6,
              "Hitpause follows the current team order and skips absent actors");
    }
    {
        const std::string code=R"lua(
            local n=0
            setUpdate(function()
                n=n+1
                if n==1 then
                    addInput(8,0)
                    addInput(8,1)
                elseif n==2 then
                    assert(not sequenceComplete())
                    doMotion("N+Short")
                elseif n==3 then
                    assert(sequenceComplete())
                end
            end)
        )lua";
        OriginalAi tutor([&](const std::string&){return SpriteBytes(code.begin(),code.end());});
        tutor.load_lesson("queued lesson inputs");
        check(tutor.tick(f).held==0,"The first lesson command waits for the next controller scan");
        check(tutor.tick(f).pressed==16,"Replacing a motion preserves the already sampled button");
        check(tutor.tick(f).pressed==128,"The new motion replaces only unsampled input");
        check(tutor.tick(f).held==0&&tutor.error().empty(),"No stale lesson commands after replacement");
    }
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
    {
        const std::string code=R"lua(
            local n=0
            setUpdate(function()
                n=n+1
                if n==1 then
                    ui.setmax(2)
                    ui.add("one") ui.add("two",0,3) ui.add("[1] ({2} Hit)","Filia_jMK_Button",2)
                    ui.scrollto(90) ui.complete(2,true) ui.update(2,"two",3,3)
                    ui.displayplayerinputs(true,false) ui.screenfade(0.5,1,0.7)
                elseif n==2 then
                    ui.scrollto(-2) ui.displayplayerinputs(false,true) ui.screenfade(0.5,0)
                else
                    ui.setmax(12) ui.clearall() ui.displayplayerinputs(false,false) ui.screenfade(-1,0,4)
                end
            end)
        )lua";
        OriginalAi tutor([&](const std::string&){return SpriteBytes(code.begin(),code.end());});
        tutor.load_lesson("lesson presentation");
        tutor.tick(f);
        const auto& ui=tutor.lesson();
        check(tutor.error().empty()&&ui.rows.size()==3&&ui.max_rows==2&&ui.first==1,"Clamp end of objective list");
        check(ui.rows[1].done&&ui.rows[1].count==3&&ui.rows[2].argument=="Filia_jMK_Button"&&
              ui.rows[2].goal==2,"Objective updates and nested localized labels");
        check(ui.input_display==1&&ui.fade.alpha==178&&ui.fade.scale(20)==1&&ui.fade.scale(0)==0,
              "Only P1 inputs and bottom-up fade");
        const auto saved=tutor.save();
        tutor.tick(f);
        check(ui.first==0&&ui.input_display==2&&ui.fade.alpha==255&&ui.fade.scale(0)==1&&ui.fade.scale(20)==0,
              "Negative scroll and numeric zero fade direction");
        tutor.tick(f);
        check(ui.max_rows==10&&ui.rows.empty()&&!ui.input_display&&!ui.fade.progress&&ui.fade.alpha==255,
              "Lesson display clears and clamps");
        tutor.restore(saved);
        const auto& restored=tutor.lesson();
        check(restored.first==1&&restored.input_display==1&&restored.fade.reverse&&restored.rows.size()==3,
              "Restored tutor retains its own display state");
    }
    {
        auto team=f;
        team.characters[1]=team.characters[0];team.characters[1]->id=2;
        const std::string code=R"(
            setUpdate(function()
                getChar(0):addForbiddenTag("Movement","Attack","Attack")
                getChar(1):clearForbiddenTags()
                getChar(3):addForbiddenTag("Super")
            end)
        )";
        OriginalAi tutor([&](const std::string&){return SpriteBytes(code.begin(),code.end());});
        tutor.load_lesson("per-character action locks");
        tutor.tick(team);tutor.tick(team);
        check(tutor.lesson().locks(1).tags.size()==2&&tutor.lesson().locks(1).contains("Attack")&&
              tutor.lesson().locks(2).tags.empty()&&tutor.lesson().locks(4).contains("Super"),
              "Repeated restrictions stay with their owner when a reserve clears its actions");
        std::swap(team.characters[0],team.characters[1]);tutor.tick(team);
        check(tutor.lesson().locks(1).tags.empty()&&tutor.lesson().locks(2).contains("Movement"),
              "Rotating getChar order targets the correct teammate");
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
    OriginalAi queued(empty);
    // IPS requests X+WP, and many trial scripts use X+HP. Direction
    // 9 must survive inspection while contributing no directional bits.
    OriginalAi wildcard(empty,17);
    wildcard.load("local n=0; setUpdate(function() n=n+1; if n==1 then doMotion('X+WP,x+HP') end; "
                  "local i=getNextInput(); assert(i:direction()=='x'); "
                  "assert(i:button(n==1 and 'WP' or 'HP')=='pressed') end)");
    input=wildcard.tick(f);
    check(wildcard.error().empty()&&input.held==16&&input.pressed==16,"X+WP emits only light punch");
    auto mirrored=f;mirrored.characters[3]->state.variables[0x38]=-1;
    input=wildcard.tick(mirrored);
    check(wildcard.error().empty()&&input.held==64&&input.pressed==64,"X+HP emits only heavy punch on the other side");
    auto queue_frame=f;queue_frame.characters[3]->state.variables[0x38]=-1;
    queued.load("local n=0; setUpdate(function() n=n+1; if n==1 then assert(getNextInput()==nil); doMotion('D,DF,F+Jab,N'); local i=getNextInput(); assert(i:direction()=='d'); i:direction('UB'); elseif n==2 then local i=getNextInput(); assert(i:button('HP')=='up'); i:button('HP','pressed'); assert(i:button('Fierce')=='pressed'); elseif n==3 then local i=getNextInput(); assert(i:button('LP')=='pressed'); i:button('LP','down'); assert(i:button('Jab')=='down'); elseif n==4 then local i=getNextInput(); i:button('Jab','released'); assert(i:button('WP')=='released'); else assert(sequenceComplete() and getNextInput()==nil) end end)");
    check(queued.tick(queue_frame).held==9,"Mutable next-input direction uses original relative codes");
    const auto queue_saved=queued.save();
    const auto next=queued.tick(queue_frame);
    check(next.held==70&&next.pressed==64,"Peacock can edit the next queued button before it is consumed");
    queued.restore(queue_saved);check(queued.tick(queue_frame).held==next.held,"Queued input identities survive restoration");
    check(queued.tick(queue_frame).held==18,"Queued held button persists");
    check(queued.tick(queue_frame).held==0,"Queued release clears the button");
    queued.tick(queue_frame);check(queued.error().empty(),queued.error());
    OriginalAi permissive(empty);permissive.load("setUpdate(function() addInput('B'); setUpdate(function() end) end)");
    check(permissive.tick(queue_frame).held==2&&permissive.error().empty(),"00532AD0 converts the authored nonnumeric direction to zero");
    f.difficulty=0;probe.load("assert(package.loaded.io==nil and package.loaded.os==nil); setUpdate(function() assert(getDifficulty()==0); assert(random(0)==1) end)");
    probe.tick(f);check(probe.error().empty(),probe.error());
    OriginalAi writable(empty,17);
    writable.load("setUpdate(function() local p=getChar(3); p.AssistDmgMod=4; p.Flag23=true; assert(p.AssistDmgMod==4 and p.Flag23); stprint('boss state'); end)");
    writable.tick(f);check(writable.error().empty(),writable.error());
    check(writable.writes().size()==2&&writable.writes()[0].id==4&&writable.writes()[0].slot==0x45&&writable.writes()[0].value==4&&writable.writes()[1].bit,"Native writable character fields and flags publish to the host");
    auto writable_saved=writable.save();writable.restore(writable_saved);
    check(writable.writes().size()==2,"AI snapshot preserves pending sprite writes");
    OriginalAi descriptor(empty);
    f.characters[3]->hit_id=0x123456;f.characters[3]->hit_stun=27;f.characters[3]->hit_type=2;
    descriptor.load("local last; setUpdate(function() local h=getChar(3):getHitInfo(); assert(h and h.ref==1193046 and h.hitstun==27 and h.hittype=='low'); if last then assert(h.ref==last) end; last=h.ref end)");
    descriptor.tick(f);f.characters[3]->state.variables[3]=2;descriptor.tick(f);
    check(descriptor.error().empty(),"Native descriptor metadata and identity survive contacts: "+descriptor.error());
    f.characters[3]->hit_id=0;descriptor.load("setUpdate(function() assert(getChar(3):getHitInfo()==nil) end)");
    descriptor.tick(f);check(descriptor.error().empty(),descriptor.error());
    OriginalAi shared(empty);
    shared.load("setUpdate(function() getChar(3).Slot0=random() end)");
    std::uint32_t match_rng=17;
    const auto draw=[&](){match_rng=match_rng*0x41c64e6du+0x3039u;return float((match_rng>>16)&0x7fffu)/32768.f;};
    const auto expected_first=draw();match_rng=17;shared.tick(f,match_rng);
    check(shared.writes().at(0).value==expected_first,"AI consumes the native match RNG");
    draw(); // A gameplay script consumes the same stream between AI ticks.
    const auto before=match_rng,expected_state=before*0x41c64e6du+0x3039u;
    shared.tick(f,match_rng);
    check(match_rng==expected_state&&shared.writes().at(0).value==float((expected_state>>16)&0x7fffu)/32768.f,
          "Gameplay and AI random draws remain interleaved");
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
        OriginalAi selectors([&](const std::string& file){return core.read(file);});
        selectors.load(R"lua(
require('LuaLib')
local done = false
local co = coroutine.create(function()
  local pool = newOptions()
  pool.add(10, nil)
  pool.add(0, function() error('zero weight selected') end)
  pool.selectAndRun() -- Empty callable pools yield, then return normally.
  pool.add(10, function(a,b) assert(a==11 and b==23); return 34 end, 11, 23)
  assert(pool.selectAndRun()==34)
  local delayed = pool.selectAction()
  assert(delayed()==34)
  local explicit = newOptions()
  explicit.add(10, function(v) assert(v.otg); return true end)
  assert(explicit.selectAction()({otg=true}))
  local values = newOptions()
  values.add(10, false)
  assert(values.select()==false)
  done = true
end)
setUpdate(function()
  if not done then local ok, message = coroutine.resume(co); assert(ok,message) end
  if done then getChar(3).Slot0=123 end
end)
)lua");
        selectors.tick(f);selectors.tick(f);
        check(selectors.error().empty(),"Original selector patch behavior: "+selectors.error());
        check(selectors.writes().size()==1&&selectors.writes()[0].value==123,"Empty action pool resumes, arguments survive, false remains a valid weighted value");
        OriginalAi projectile_search([&](const std::string& file){return core.read(file);});
        auto search_frame=frame_for();
        projectile_search.load("require('LuaLib'); setUpdate(function() local p,x,y,v=getClosestProjectile('Attack'); assert(p==nil and x==nil and y==nil and v==nil) end)");
        projectile_search.tick(search_frame);
        AiSprite far;far.id=200;far.x=6000;far.tags={OriginalAi::hash("Attack")};
        far.state.variables[0x38]=-1.f;far.state.variables[0x9e]=6.f;
        search_frame.characters[0]->children={far};projectile_search.tick(search_frame);
        check(projectile_search.error().empty(),"Empty and beyond-4000 projectile searches return nil: "+projectile_search.error());
        search_frame.characters[0]->children[0].x=1500;
        auto reserve=*search_frame.characters[0];reserve.id=2;
        reserve.children[0].id=201;reserve.children[0].x=1400;
        reserve.children[0].state.variables[0x38]=1.f;reserve.children[0].state.variables[0x9e]=2.f;
        search_frame.characters[1]=reserve;
        projectile_search.load("require('LuaLib'); setUpdate(function() local p,x,y,v=getClosestProjectile('Attack'); assert(p==getChar(1):getChildren()[1] and x==100 and y==0 and v==-2) end)");
        projectile_search.tick(search_frame);
        check(projectile_search.error().empty(),"Nearest projectile includes the reserve owner's children: "+projectile_search.error());
        search_frame.characters[3]->state.variables[0x38]=-1.f;
        projectile_search.load("setUpdate(function() local p,x,y,v=getClosestProjectile('Attack'); assert(p==getChar(1):getChildren()[1] and x==-100 and v==2) end)");
        projectile_search.tick(search_frame);
        check(projectile_search.error().empty(),"Projectile search keeps the authored facing/velocity convention: "+projectile_search.error());
        // As in Boss Marie, a frame-one timer must run before the state update.
        OriginalAi boss_order([&](const std::string& file){return core.read(file);});
        boss_order.load(R"lua(
require('LuaLib')
local value = 0
setTimer(function() value = 1 end, 1)
setUpdate(function() value = value*10+2 end)
setUpdate(function() getChar(3).Slot0 = value end)
)lua");
        for(int expected:{12,122}) {
            boss_order.tick(f);
            check(boss_order.error().empty()&&boss_order.diagnostic().empty()&&boss_order.writes().size()==1&&
                  boss_order.writes()[0].value==expected,"Arcade AI runs a first-frame timer before state updates");
        }
        // Cancellation must skip a later callback even on the current tick.
        // Registration from an active callback must take effect on the next.
        OriginalAi ordered([&](const std::string& file)->SpriteBytes {
            if(file!="order.lua")return core.read(file);
            const std::string source=R"lua(
require('LuaLib')
local first, skip
local value = 0
first = setUpdate(function()
  value = 1
  first.cancel()
  skip.cancel()
  setUpdate(function() value = value*10+4 end)
end)
skip = setUpdate(function() value = value*10+2 end)
setUpdate(function()
  value = value*10+3
  getChar(3).Slot0 = value
end)
)lua";
            return SpriteBytes(source.begin(),source.end());
        });
        ordered.load_lesson("order.lua");
        for(int expected:{13,133,13343}) {
            ordered.tick(f);
            check(ordered.error().empty()&&ordered.diagnostic().empty()&&ordered.writes().size()==1&&
                  ordered.writes()[0].value==expected,"Ordered lesson registration and cancellation");
        }
        std::set<std::string> applied;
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
            applied.insert(ai.patches().begin(),ai.patches().end());
            std::cout<<name<<": "<<active<<" active frames\n";
        }
        {
            OriginalAi no_ammunition([&](const std::string& path){return core.read(path);},12345);
            auto frame=frame_for("BlackDahlia");frame.characters[3]->state.variables[0x63]=0.f;
            for(unsigned tick=0;tick<180;++tick) {
                no_ammunition.tick(frame);
                check(no_ammunition.error().empty()&&no_ammunition.diagnostic().empty(),
                      "Unmapped next-bullet debug label must not abort Dahlia's decisions: "+no_ammunition.error()+no_ammunition.diagnostic());
            }
        }
        for(const auto* patch:{"ai-update-order","options-omit-absent-actions","options-callable-recovery-and-arguments","callable-pool-selection",
            "sleepwalk-walk-probability","pushblock-requires-direction","peacock-wait-function-case",
            "beowulf-optional-hop-settings","beowulf-back-direction-enum","eliza-cmk-distance","cerebella-meter-owner",
            "squigly-otg-movement-arguments","valentine-single-selection-result","valentine-module-context",
            "valentine-scalpel-context","parasoul-easy-crouching-name","parasoul-lazy-air-opener",
            "annie-low-level-empty-followups","dahlia-local-decision-roll","peacock-missing-air-followup",
            "peacock-missing-ground-followup","filia-projectile-range-context","bigband-light-followup-name",
            "cerebella-defense-owner","valentine-wait-function-case","valentine-ground-wait-owner",
            "closest-projectile-distance-guard","closest-projectile-team-owner","dahlia-shot-label-format",
            "msfortune-forward-followup-binding","valentine-airdash-followup-pool"})
            check(applied.count(patch)!=0,std::string("Installed original snippet missing for patch ")+patch);
        std::cout<<"Original script patch families: "<<applied.size()<<'\n';
    }
    std::cout<<"Original AI runtime checks passed\n";return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
