#pragma once
#include <algorithm>
#include <string>
#include <vector>

namespace skullgirls {
// User-authorized fixes to bugs in the installed Lua scripts. Apply only
// exact snippets at load time; retain the original archives and algorithms.
inline std::string patch_original_ai_module(const std::string& name,std::string text,
                                            std::vector<std::string>& applied,bool lesson=false) {
    text.erase(std::remove(text.begin(),text.end(),'\r'),text.end());
    const auto replace=[&](const std::string& from,const std::string& to,const char* id) {
        std::size_t at=0;bool changed=false;
        while((at=text.find(from,at))!=std::string::npos){text.replace(at,from.size(),to);at+=to.size();changed=true;}
        if(changed&&std::find(applied.begin(),applied.end(),id)==applied.end())applied.push_back(id);
    };
    if(name=="LuaLib") {
        // Lua's pairs() on table handles follows address-dependent hash order.
        // A timer can start the AI on the same frame as a state update
        // (Boss Marie), or advance a lesson objective. Run live handles in
        // registration order, cancel immediately and defer new registrations.
        const auto* order_id=lesson?"lesson-update-order":"ai-update-order";
        const std::string dispatch="  local curIndex = 0\n  setUpdate(function()\n    for k, v in pairs(updateFunctions) do";
        const std::string registration="    updateFunctions[uniqueTable] = { fn = fn, debugtext = debugtext }";
        if(text.find(dispatch)!=std::string::npos&&text.find(registration)!=std::string::npos) {
            replace(dispatch,R"lua(  local order = {}
  local function orderedUpdates()
    local count = 0
    for i = 1, #order do
      if updateFunctions[order[i]] then
        count = count + 1
        order[count] = order[i]
      end
    end
    for i = #order, count + 1, -1 do order[i] = nil end
    local index = 0
    return function()
      while index < count do
        index = index + 1
        local handle = order[index]
        if updateFunctions[handle] then return handle, updateFunctions[handle] end
      end
    end
  end
  setUpdate(function()
    for k, v in orderedUpdates() do)lua",order_id);
            replace(registration,"    order[#order + 1] = uniqueTable\n"+registration,order_id);
        }
        // The authored 4000-unit search limit can leave every result nil.
        // Preserve that limit and only compute velocity for a selected child.
        replace(R"lua(      if cXdiff < 0 then
        cXvel = cProjectile.xvel
      else
        cXvel = cProjectile.xvel * cProjectile.facingdir * pt.facingdir * -1
      end)lua", R"lua(      if cProjectile then
        if cXdiff < 0 then
          cXvel = cProjectile.xvel
        else
          cXvel = cProjectile.xvel * cProjectile.facingdir * pt.facingdir * -1
        end
      end)lua", "closest-projectile-distance-guard");
        // The loop declares enemy but mistakenly scans the point repeatedly.
        replace(R"lua(  for _, enemy in ipairs({ getE(), getEA1(), getEA2() }) do
    for _, child in ipairs( getE():getChildren() ) do)lua", R"lua(  for _, enemy in ipairs({ getE(), getEA1(), getEA2() }) do
    for _, child in ipairs( enemy:getChildren() ) do)lua", "closest-projectile-team-owner");
        // Optional attacks are nil in several authored option pools. Do not
        // give absent actions weight. Boolean/string/table pools stay valid.
        replace("print(\"Warning: nil option added to options\")\n      print(debug.traceback())",
                "print(\"Warning: nil option omitted from options\")\n      return", "options-omit-absent-actions");
        // Only callable pools get an empty-pool recovery. Value selectors
        // remain strict. Preserve explicit caller arguments (e.g. OTG flags)
        // and otherwise pass the arguments supplied to add().
        replace("  public.selectAndRun = function()\n    return public.select()()\n  end",R"lua(  public.selectAction = function()
    if totalshares <= 0 then return function() wait() end end
    local action, extra = public.select()
    return function(...)
      if select('#', ...) > 0 then return action(...) end
      return action(unpack(extra))
    end
  end
  public.selectAndRun = function()
    return public.selectAction()()
  end)lua", "options-callable-recovery-and-arguments");
    }
    if(name=="Standard"||name.rfind("ArcadeMode/",0)==0) {
        replace("options.select()()","options.selectAndRun()","callable-pool-selection");
        replace("local action = options.select()","local action = options.selectAction()","callable-pool-selection");
    }
    if(name=="Standard") {
        replace("local attackbailprobability = { [1]", "local attackbailprobability = { [0] = 0, [1]", "sleepwalk-walk-probability");
        // Outside an incoming attack there is no chosen block direction.
        replace("if e.numblocks > lastnumhits and random(100)","if motion and e.numblocks > lastnumhits and random(100)","pushblock-requires-direction");
    }
    if(name=="ArcadeMode/Peacock") {
        replace("waitNoHitPause(","waitNoHitpause(","peacock-wait-function-case");
        // The installed script calls an unwritten aircombo TODO. Reuse its
        // authored forward-jump HK follow-up; this is a local policy repair,
        // not a recovered retail air-combo implementation.
        replace("s.aircombo() -- TODO: Oh, yeah, air combo", "s.jumpoverhk()", "peacock-missing-air-followup");
        replace("options.add(300, s.groundchain)",
                "options.add(300, function() if heldButton == 'jab' then return s.slk() else return s.slp() end end)",
                "peacock-missing-ground-followup");
    }
    if(name=="ArcadeMode/Filia")
        replace("function a.ProDrill()\n", "function a.ProDrill()\n  local projectile, cAxdiff = getClosestProjectile('Attack')\n  if not projectile then return waitForIdle() end\n", "filia-projectile-range-context");
    if(name=="ArcadeMode/BigBand")
        replace(", a.lp)", ", a.slp)", "bigband-light-followup-name");
    if(name=="ArcadeMode/MsFortune") {
        // airthrowfollowup is defined before the local ground-chain helper;
        // without a forward declaration it binds a nonexistent global.
        replace("function airthrowfollowup()", "local groundchainfollowups\nfunction airthrowfollowup()", "msfortune-forward-followup-binding");
        replace("local function groundchainfollowups()", "groundchainfollowups = function()", "msfortune-forward-followup-binding");
    }
    if(name=="ArcadeMode/Beowulf") {
        replace("function a.hop(moveoptions)\n", "function a.hop(moveoptions)\n  moveoptions = moveoptions or {}\n", "beowulf-optional-hop-settings");
        replace("holdDirFor(\"B\", 10)","holdDirFor(d.b, 10)","beowulf-back-direction-enum");
    }
    if(name=="ArcadeMode/Eliza")
        replace("function a.cmk()\n", "function a.cmk()\n  local xdiff = projectEnemy(0)\n", "eliza-cmk-distance");
    if(name=="ArcadeMode/Cerebella") {
        replace("options.add(superbar / 10, s.skipping)","options.add(getPt().superbar / 10, s.skipping)","cerebella-meter-owner");
        replace(", s.playdefense)", ", standard.playdefense)", "cerebella-defense-owner");
    }
    if(name=="ArcadeMode/Squigly")
        replace("options.add((6 - difficulty) * 25, standard.movement.walkb)",
                "options.add((6 - difficulty) * 25, function() return standard.movement.walkb() end)","squigly-otg-movement-arguments");
    if(name=="ArcadeMode/Valentine") {
        // newOptions.select returns the action AND its extra-argument table.
        // Parentheses prevent that table from becoming attackWith's sprite.
        replace("attack.with(options.select())","attack.with((options.select()))","valentine-single-selection-result");
        replace("local lvlx, lvly, floorheight, difficulty",
                "local lvlx, lvly = levelDimensions()\nlocal floorheight, difficulty = floorHeight(), getDifficulty()", "valentine-module-context");
        replace("function a.ScalpelSuper()\n", "function a.ScalpelSuper()\n  local pt = getPt()\n  local xdiff = projectEnemy(0)\n", "valentine-scalpel-context");
        replace("waitforidle()", "waitForIdle()", "valentine-wait-function-case");
        replace(", a.WaitForGround)", ", waitForGround)", "valentine-ground-wait-owner");
        // Both Nightmare air-dash enders append to an undeclared pool and
        // never select it. Keep their authored moves, weights and meter guard.
        replace(R"lua(  if difficulty == 5 then
    options.add(30, a.AlphaBlade)
    if getPt().superbar >= 100 and SaveSuper == false then
      options.add(30, a.FlatlineSuper)
    end
  end
  waitForGround())lua", R"lua(  if difficulty == 5 then
    local options = newOptions()
    options.add(30, a.AlphaBlade)
    if getPt().superbar >= 100 and SaveSuper == false then
      options.add(30, a.FlatlineSuper)
    end
    options.selectAndRun()
  end
  waitForGround())lua", "valentine-airdash-followup-pool");
    }
    if(name=="ArcadeMode/Parasoul") {
        replace("local _2lowht2 = { par.clk, hDown = false, hBack = false }",
                "local _1lowht2 = { par.clk, hDown = false, hBack = false }", "parasoul-easy-crouching-name");
        for(const auto* move:{"jhp","jhk","jdmk"}) {
            const std::string call="attack.with(par."+std::string(move)+")";
            replace("options.add(40, "+call+")","options.add(40, function() return "+call+" end)","parasoul-lazy-air-opener");
        }
    }
    if(name=="ArcadeMode/Annie") {
        // Every follow-up in this pool requires Hard or above. Low levels
        // must take the existing recovery branch rather than select from 0.
        replace("local touch, hit = attack.with({ motion=\"F+Fierce\", tag=\"s.F+HP\" })\n\n  if hit then",
                "local touch, hit = attack.with({ motion=\"F+Fierce\", tag=\"s.F+HP\" })\n\n  if hit and getDifficulty() >= 3 then",
                "annie-low-level-empty-followups");
    }
    if(name=="ArcadeMode/BlackDahlia") {
        // An unmapped next-bullet code makes the debug argument table lose
        // its second element. Keep formatting total without changing choices.
        replace("\"Next Shot Type?:\", magazineShotTypeToString[NextBullet()]",
                "\"Next Shot Type?:\", tostring(magazineShotTypeToString[NextBullet()])", "dahlia-shot-label-format");
        // These nine routines use r without a local declaration. Match the
        // neighbouring authored decision routines' random(1000) distribution.
        for(const auto* action:{"clp","jlp","slk","clk","jlk","smp","cmp","jmp","jmk"})
            replace("function a."+std::string(action)+"()\n",
                    "function a."+std::string(action)+"()\n  local r = random(1000)\n","dahlia-local-decision-roll");
    }
    return text;
}
}
