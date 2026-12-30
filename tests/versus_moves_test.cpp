#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
namespace {
void check(bool b,const char* message){if(!b)throw std::runtime_error(message);}
int character(std::string_view name){return int(std::find(roster.begin(),roster.end(),name)-roster.begin());}
void prepare(Menu& m){
 m.controls_profile.migrate_preview_layout(); // Simultaneous input fixtures use the preview P2 bindings.
 m.load_movement_frames();m.load_robofortune();m.load_practice_effects();
 m.begin_local_versus();m.training=Menu::TrainingView::practice;
 m.fighters[0]={character("filia")};m.fighters[1]={character("robofortune")};
 m.locked_colors[0]=m.locked_colors[1]={0};m.practice_width=1700;m.practice_height=2000;m.practice_floor=64;m.practice_starts={400,1250};
 m.reset_practice();m.practice_presentation={};
}
void collision_audit(Menu& m){
 const auto step=[&](std::initializer_list<WPARAM> keys){
  for(auto key:keys)m.practice_key(key,true);
  m.practice_tick();
  for(auto key:keys)m.practice_key(key,false);
 };
 for(bool reversed:{false,true})for(bool lethal:{false,true}){
  m.fighters[0]=m.fighters[1]={character("filia")};
  m.practice_starts=reversed?std::array<float,2>{850,750}:std::array<float,2>{750,850};
  m.reset_practice();m.practice_presentation={};
  if(lethal)for(auto& stats:m.hud_stats)stats.reset_life(200);
  step({});step({'A','V'});
  bool simultaneous=false;
  for(unsigned i=0;i<60;++i){
   const auto a=m.hud_stats[0].life,b=m.hud_stats[1].life;
   step({});
   simultaneous|=m.hud_stats[0].life<a&&m.hud_stats[1].life<b;
  }
  std::cout<<"Trade reversed="<<reversed<<" same tick="<<simultaneous
           <<" lethal="<<lethal<<" life="<<m.hud_stats[0].life<<","<<m.hud_stats[1].life<<std::endl;
  check(simultaneous&&m.hud_stats[0].life==m.hud_stats[1].life,"Mirrored jabs trade on the same tick");
  if(lethal)check(m.practice_presentation.defeated[0]&&m.practice_presentation.defeated[1],
                  "Lethal trade eliminates both fighters");
 }
 m.fighters[0]={character("filia"),character("robofortune")};
 m.fighters[1]={character("filia")};m.locked_colors[0]={0,0};
 m.practice_starts={650,1000};m.reset_practice();m.practice_presentation={};
 m.practice_players[0].set_meter(300);
  // Finish the reserve's authored startup before Gregor freezes the team.
  for(unsigned i=0;i<20;++i)step({});
 step({VK_DOWN});step({VK_DOWN,VK_LEFT});step({VK_LEFT,'Z','X'});
 check(m.practice_players[0].active_normal==skullgirls::gregor_start,"DHC fixture starts Gregor Samson");
 bool tried=false,switched=false;
 for(unsigned i=0;i<500;++i){
  if(i%8==0&&!switched&&m.practice_players[0].blockbuster_playback&&
      m.fighter_visuals(m.practice_players[0]).super_mode==1&&!m.practice_super_frozen()){
   tried=true;
   step({VK_DOWN});step({VK_DOWN,VK_RIGHT});step({VK_RIGHT,'A','S'});
  }
  step({});
  switched|=m.practice_teams[0].active_slot==1;
 }
 check(tried,"DHC fixture attempted the reserve super during the point super");
  if(!switched || !m.practice_players[0].robofortune || m.practice_players[0].tension!=1)
   std::cerr<<"DHC switched="<<switched<<" robo="<<bool(m.practice_players[0].robofortune)
            <<" meter="<<m.practice_players[0].exact_meter()<<'\n';
 check(switched && m.practice_players[0].robofortune && m.practice_players[0].tension==1,
       "Gregor cancels into the reserve beam and spends one additional bar");
 std::cout<<"Gregor to Robo-Fortune DHC switched="<<switched
          <<" meter="<<m.practice_players[0].tension<<std::endl;
 m.locked_colors[0]={0};prepare(m);
}
void combat(Menu& m){
 Menu::VersusMatch clock_units;
 check(clock_units.displayed_time()==99,"Native clock starts at 99");
 clock_units.remaining_ticks-=125;check(clock_units.displayed_time()==98,"125 native ticks advance one displayed count");
 check(m.local_versus&&!m.network_mode,"Versus is independent from netplay");
 m.training_options.push_back({L"Dummy jump",{},4,"OPT_STR_DUMMYACTION"});
 m.training_options.push_back({L"Infinite life",{},2,"OPT_STR_LIFEBAR_SETTING"});
 check(m.practice_speed()==100&&m.training_life()==15500&&m.training_value("OPT_STR_ATTACK_DATA",1)==0,"Match rules ignore Training cheats and overlays");
 check(m.practice_players[0].tension==1&&m.practice_players[1].tension==1,"Match starts with the native one-bar team meter");
 m.practice_input(VK_RIGHT,false);m.practice_input('J',false);
 for(unsigned n=0;n<12;++n)m.practice_tick();
 check(m.practice_players[0].practice_x>400&&m.practice_players[1].practice_x<1250,"Both human keyboard layouts move independently");
 m.practice_key(VK_RIGHT,false);m.practice_key('J',false);
 m.record_practice_damage(0,900);m.practice_players[1].hurt_group=-1;
 for(unsigned n=0;n<30;++n)m.practice_tick();
 check(m.hud_stats[1].life==14600,"Damage persists after a combo without Training regeneration");
 const auto clock=m.versus_match.remaining_ticks;
 m.practice_input('R',false);m.practice_input(VK_F6,false);m.practice_input(VK_F8,false);
 check(m.hud_stats[1].life==14600&&!m.practice_snapshot&&!m.dummy_recording,"Training shortcuts cannot reset or record a Versus match");
 m.practice_input(VK_RETURN,false);m.practice_tick();
 check(m.practice_paused&&m.versus_match.remaining_ticks==clock,"Pause stops the clock");
 check(m.practice_keys_held==std::array<unsigned,2>{},"Pause releases both human inputs");
 m.practice_input(VK_RETURN,false);m.practice_tick();
 check(!m.practice_paused&&m.versus_match.remaining_ticks==clock-1,"Resume advances the match clock");
 auto saved=m.capture_practice_state();m.versus_match.remaining_ticks=1;m.load_practice_state(saved);
 check(m.versus_match.remaining_ticks==clock-1,"Snapshots include match clock state");
 m.practice_players[0].visual.freeze=5;const auto frozen=m.versus_match.remaining_ticks;m.practice_tick();
 check(m.versus_match.remaining_ticks==frozen,"Super freeze stops the match clock");
 m.practice_key('J',true);m.release_practice_inputs();
 check(m.practice_paused&&m.practice_keys_held==std::array<unsigned,2>{}&&m.practice_attack_edges==std::array<unsigned,2>{},"Focus loss pauses and releases both sides");
 m.practice_paused=false;
}
void outcomes(Menu& m){
 using Phase=Menu::PracticePresentation::Phase;
 for(unsigned scenario=0;scenario<4;++scenario){
  m.practice_keys_held={};m.versus_match={};m.reset_practice();
  if(scenario==0)m.hud_stats[1].life=0;
  if(scenario==1)m.hud_stats[0].life=m.hud_stats[1].life=0;
  if(scenario>=2){m.versus_match.remaining_ticks=1;if(scenario==2)m.hud_stats[1].life=1000;}
  m.practice_tick();
  check(m.practice_presentation.phase==Phase::knockout,"Team defeat or timeout finishes the match");
  check(m.practice_presentation.defeated[1]&&m.practice_presentation.defeated[0]==(scenario==1||scenario==3),"KO and timeout winners/draws are correct");
  check(m.versus_match.timeout==(scenario>=2),"Timeout is distinct from KO");
  for(unsigned n=0;n<240&&m.practice_presentation.phase!=Phase::results;++n)m.practice_tick();
  check(m.practice_presentation.phase==Phase::results,"Match reaches victory/result presentation");
  if (scenario == 0) {
   check(m.practice_presentation.tick == 0, "Test starts during the result screen's input delay");
   m.release_practice_inputs();
   check(!m.practice_paused, "Focus loss or controller disconnect cannot freeze the result screen's input delay");
  }
  for (unsigned n=0;n<30;++n)m.practice_tick();
  m.practice_input(VK_RETURN,false);
  check(m.practice_presentation.phase==Phase::intro&&m.hud_stats[1].life==15500&&m.versus_match.remaining_ticks==Menu::VersusMatch::initial_ticks,"Rematch resets life and clock and replays native intros");
 }
}
void rounds(Menu& m){
 using Phase=Menu::PracticePresentation::Phase;
 m.versus_match={};m.reset_practice();
 for(unsigned round=0;round<2;++round){
  m.hud_stats[1].life=0;m.practice_tick();for(unsigned n=0;n<240;++n)m.practice_tick();
  check(m.versus_match.wins[0]==round+1&&m.versus_match.match_over==(round==1),"Original solo default requires two round wins");
  m.practice_input(VK_RETURN,false);
  if(round==0){check(m.versus_match.wins[0]==1,"Next round retains score");m.finish_practice_intro();check(m.versus_match.wins[0]==1,"Intro completion retains score");}
 }
 check(m.versus_match.wins[0]==0&&!m.versus_match.match_over,"Completed match rematch clears score");
 m.finish_practice_intro();
}
void reserves(Menu& m){
 m.fighters[1]={character("robofortune"),character("filia")};m.locked_colors[1]={0,0};m.reset_practice();m.hud_stats[1].life=0;
 m.practice_tick();check(m.practice_presentation.phase==Menu::PracticePresentation::Phase::none&&m.practice_teams[1].tag,"Point KO brings the reserve instead of ending the match");
 for(unsigned n=0;n<500;++n)m.practice_tick();
 check(m.practice_teams[1].active_slot==1&&m.hud_stats[1].life>0,"Living reserve becomes playable");
 m.hud_stats[1].life=0;m.practice_tick();check(m.practice_presentation.phase==Menu::PracticePresentation::Phase::knockout,"Final reserve KO ends match");
 // Native timeout comparison sums remaining team health, including reserves.
 m.reset_practice();m.versus_match.remaining_ticks=1;m.practice_tick();
 check(m.practice_presentation.defeated[0]&&!m.practice_presentation.defeated[1],"Timeout includes living reserves in the original total-health comparison");
}
void result_actions(Menu& m){
 using Phase=Menu::PracticePresentation::Phase;
 using View=Menu::TrainingView;
 const auto result=[&]{
  m.practice_presentation={};m.practice_presentation.phase=Phase::results;
  m.practice_presentation.tick=30;m.versus_match.match_over=true;m.versus_match.wins={2,0};
 };
 prepare(m);m.team_size={1,1};
 m.stage_selection.reset();
 const auto group=std::find_if(m.stage_groups.begin(),m.stage_groups.end(),[](const auto& g){return g.size()>1;});
 check(group!=m.stage_groups.end(),"A stage with alternatives is installed");
 m.stage_selection.resolved=group->back();
 const auto original=m.current_stage().id;
 const auto teams=m.fighters;
 m.locked_colors[0][0]=1;
 const auto colors=m.locked_colors;
 result();
 const std::array<const char*,4> keys{"Again","ChangeCharacter","ChangeStage","BackToMain"};
 for(unsigned i=0;i<keys.size();++i){
  check(m.ui_localization.by_key.count(keys[i])&&m.result_label(i)==Menu::story_wide(m.ui_localization.by_key.at(keys[i])),
        "Results use installed localization keys in retail order");
 }
 m.practice_presentation.tick=29;m.practice_input(VK_DOWN,false);m.practice_input(VK_RETURN,false);
 check(!m.result_cursor&&m.practice_presentation.phase==Phase::results,"Result delay blocks navigation and confirmation");
 m.practice_presentation.tick=30;
 m.practice_input(VK_UP,false);check(m.result_cursor==3,"Results wrap backwards");
 m.practice_input(VK_DOWN,false);m.practice_input(VK_DOWN,true);check(m.result_cursor==0,"Wrap forward and ignore repeated keydown");
 m.practice_input('K',false);m.practice_input('K',false);m.practice_input('F',false);
 check(m.training==View::stage_select&&m.current_stage().id==original&&m.stage_selection.variant>0,
       "P2 can choose Change Stage and recover the actual alternate after Random");
 m.training_input(VK_RIGHT,false,false);m.training_input(VK_ESCAPE,false,true);
 check(m.training==View::practice&&m.stage_selection.random()&&m.current_stage().id==original&&m.result_cursor==2&&
       m.versus_match.match_over&&m.fighters==teams&&m.locked_colors==colors,"Cancel restores the result and both teams");
 const auto before=m.controls_profile;
 m.controls_profile.tables.keyboard[0][8]={false,'Q'};
 m.controls_profile.tables.keyboard[1][8]={false,'W'};
 m.controls_profile.tables.keyboard[1][1]=m.controls_profile.tables.keyboard[1][5]={false,'M'};
 m.practice_input('K',false);m.practice_input('V',false);m.practice_input('A',false);
 check(m.training==View::practice&&m.result_cursor==2,"Old result bindings cannot navigate or accept");
 m.practice_input('M',false);check(m.result_cursor==3,"Rebound P2 direction navigates results");
 m.practice_input(VK_UP,false);m.practice_input('W',false);
 check(m.training==View::stage_select&&m.selection_owner()==0,"P2 can request a stage change with rebound LP");
 m.training_input(VK_UP,false,false);
 const auto confirm=m.selection_key('Q');m.training_input(confirm,confirm=='A',false);
 check(m.practice_load.valid()&&m.current_stage().id!=original,"Confirming another stage starts the same matchup");
 m.finish_practice(nullptr);m.controls_profile=before;
 check(m.training==View::practice&&m.practice_presentation.phase==Phase::intro&&m.fighters==teams&&m.locked_colors==colors&&
       !m.versus_match.match_over&&m.versus_match.wins[0]==0&&!m.result_cursor,"New stage preserves palettes and starts a fresh match");
 result();
 std::array<skullgirls::ControllerSample,2> pads{};pads[1].connected=true;
 const auto emit=[&](WPARAM key){m.practice_input(key,false);};
 m.controller_frame(pads,true,emit);pads[1].buttons=1u<<12;m.controller_frame(pads,true,emit);
 check(m.result_cursor==1,"Second controller can highlight Change Characters");
 pads[1].buttons=1;m.controller_frame(pads,true,emit);
 check(m.training==View::team_size&&m.local_versus&&m.fighters[0].empty()&&m.fighters[1].empty(),"Controller confirmation reopens character selection");
 prepare(m);result();m.practice_input(VK_UP,false);m.practice_input(VK_RETURN,false);
 check(!m.local_versus&&m.training==View::none,"Last results action returns to the menu");
}
void configured_selection(Menu& m){
 using View=Menu::TrainingView;
 const auto saved=m.controls_profile;
 m.controls_profile=skullgirls::ControlsProfile{};
 const auto mode=m.controller_remap.mode;
 m.controller_remap.mode=18;
 const auto setup_hint=[&]{return std::wstring_view(m.controller_remap_hint()).find(L"Controls")!=std::wstring_view::npos;};
 check(setup_hint(),"Two-player controller choice explains missing keyboard movement");
 m.physical_controllers[0].connected=true;
 check(!setup_hint(),"A controller can occupy the second side");
 m.physical_controllers[0].connected=false;
 m.begin_local_versus();m.player=1;
 check(m.selection_legend().find(L"Set movement in Controls")!=std::wstring::npos&&
       m.selection_legend().find(L"Back Slash")!=std::wstring::npos,"Fresh P2 never advertises preview keys");
 m.controls_profile.migrate_preview_layout();
 check(!setup_hint(),"Two configured keyboards can claim both sides");
 m.controller_remap.mode=mode;
 m.controls_profile.keyboard_slots={1,0};
 auto& first=m.controls_profile.tables.keyboard[1];auto& second=m.controls_profile.tables.keyboard[0];
 first[8]={false,'Q'};first[3]=first[7]={false,'T'};
 second[8]={false,'W'};second[3]=second[7]={false,'P'};second[14]={false,'Y'};
 first[9]={false,'E'};second[9]={false,'U'};
 check(m.versus_round_legend().find(L"E / U")!=std::wstring::npos,"Round shortcut shows both assigned MP keys");
 m.cpu_quick_match=true;
 check(m.versus_round_legend().find(L"E / U")==std::wstring::npos,"CPU opponent has no results shortcut");
 m.cpu_quick_match=false;
 const auto press=[&](WPARAM physical) {
  const auto key=m.selection_key(physical);
  m.training_input(key,key=='A'||key=='Z',key==VK_ESCAPE||key=='S'||key=='X');
 };
 m.player=0;m.team_size={1,1};
 check(m.selection_legend().find(L"Q")!=std::wstring::npos,"Team size uses reassigned P1 bank");
 check(m.selection_direction(m.selection_key('T'))&&!m.selection_direction(m.selection_key('Q')),
       "Only directions repeat for P1");
 press('V');check(m.training==View::team_size,"Old P1 accept stays unbound");
 press('Q');press('Q');
 check(m.player==1&&m.training==View::team_size&&m.selection_owner()==1,"P2 owns second team");
 check(m.selection_direction(m.selection_key('P'))&&!m.selection_direction(m.selection_key('W'))&&
       !m.selection_direction(m.selection_key('T')),"Only the owning P2 directions repeat");
 press('Q');press('A');check(m.training==View::team_size,"P1 and unbound P2 keys cannot accept");
 press('W');check(m.training==View::fighters&&m.selection_legend().find(L"Y / Enter")!=std::wstring::npos,
                  "P2 sees configured Start palette shortcut");
 press('Y');press('P');
 check(m.choosing_palette&&m.palette_cursor==1&&m.selection_legend().find(L"Palette")==std::wstring::npos,
       "Configured P2 palette movement and panel hint");
 press('W');check(m.training==View::stage_select&&m.locked_colors[1].front()==1,"Configured P2 locks color");
 check(m.selection_legend().find(L"P2")==0&&m.selection_legend().find(L"W")!=std::wstring::npos,"Stage legend uses P2 assignments");
 press('T');check(m.stage_selection.random(),"Other player's movement cannot change stage");
 press('P');check(!m.stage_selection.random(),"P2 can navigate the stage picker");
 press(VK_ESCAPE);check(m.player==1&&m.training==View::fighters&&m.fighters[1].empty(),"Stage cancel restores P2 selection");
 m.leave_local_versus(false);
 m.training=View::options;
 const auto assist=std::find_if(m.training_options.begin(),m.training_options.end(),[](const auto& row){return row.keyword=="PRACTICE_ASSIST_2_1";});
 check(assist!=m.training_options.end(),"Training exposes the second team's first assist");
 const auto previous=m.training_cursor,choice=assist->choice;
 m.training_cursor=std::size_t(assist-m.training_options.begin());press('T');
 check(assist->choice==choice+1,"P1 configured direction edits the selected Training assist");
 assist->choice=choice;m.training_cursor=previous;m.training=View::none;
 m.controls_profile=saved;m.player=0;
}
void navigation(Menu& m){
 const auto& entries=m.options[5];const auto local=std::find_if(entries.begin(),entries.end(),[](const auto& o){return o.keyword=="Local_Versus";});
 check(local!=entries.end(),"Original Versus menu exposes Local_Versus");
 m.selected=5;m.cursor=local-entries.begin();m.activate_menu_option();
 check(m.controller_remap_open&&m.controller_remap.mode==18&&!m.local_versus,"Local Versus enters the original two-player Controller Choice");
 std::array<skullgirls::ControllerSample,2> pads{};
 const auto emit=[](WPARAM){};m.controller_frame(pads,true,emit);
 const auto tap=[&](WPARAM key){m.controls_key_event(key,true);m.controller_frame(pads,true,emit);m.controls_key_event(key,false);m.controller_frame(pads,true,emit);};
 tap(VK_LEFT);tap('L');tap('A');
 for(unsigned tick=0;tick<11;++tick)m.controller_frame(pads,true,emit);
 check(m.local_versus&&!m.local_tournament&&!m.controls_open&&m.training==Menu::TrainingView::team_size,"Accepted local Controller Choice opens team selection without forcing button check");
 m.leave_local_versus(true);check(m.local_versus&&m.training==Menu::TrainingView::team_size&&m.fighters[0].empty(),"Reselect retains Versus mode and clears teams");
 m.training_input(VK_ESCAPE,false,true);check(!m.local_versus&&m.training==Menu::TrainingView::none,"Cancel first team selection returns to menu");
 m.begin_local_versus();m.team_size[1]=1;m.player=1;m.training=Menu::TrainingView::team_size;
 m.training_input(VK_RIGHT,false,false);check(m.team_size[1]==1,"P1 navigation cannot change P2 team");
 m.training_input('L',false,false);check(m.team_size[1]==2,"P2 own layout chooses team size");
 m.begin_local_versus();m.team_size={1,1};
 m.training_input('A',true,false);m.training_input('A',true,false);
 check(m.player==1&&m.training==Menu::TrainingView::team_size&&m.fighters[0].size()==1,"P1 chooses a playable team with own keys");
 m.training_input('F',false,false);m.training_input('V',false,false);
 check(m.training==Menu::TrainingView::stage_select&&m.fighters[1].size()==1,"P2 own keys finish selection and open stage selection");
 m.leave_local_versus(false);check(!m.local_versus&&m.training==Menu::TrainingView::none,"Exit clears Versus mode");
}
void tournament(Menu& m){
 using View=Menu::TrainingView;using Phase=Menu::PracticePresentation::Phase;
 const auto profile=m.controls_profile;const auto preferences=m.audio_preferences;
 const auto slots=m.controller_slots;
 m.controls_profile.migrate_preview_layout();m.controls_keyboard.clear();m.controller_mappers={};
 m.selected=5;const auto& entries=m.options[5];
 const auto found=std::find_if(entries.begin(),entries.end(),[](const auto& o){return o.keyword=="TournamentMode";});
 check(found!=entries.end(),"Authored Versus contains Tournament Mode");
 m.cursor=unsigned(found-entries.begin());const auto cursor=m.cursor;m.activate_menu_option();
 check(!m.unavailable&&m.controller_remap_open&&m.controller_remap.mode==18,"Tournament menu enters two-sided Controller Choice");
 std::array<skullgirls::ControllerSample,5> pads{};
 pads[4].connected=true;pads[4].instance_id=105;pads[4].name="Tournament Pad Five";
 const auto emit=[&](WPARAM key){if(m.training==View::practice)m.practice_input(key,false);};
 const auto frame=[&]{m.controller_frame(pads,true,emit);};frame();
 const auto tap=[&](WPARAM key){m.controls_key_event(key,true);frame();m.controls_key_event(key,false);frame();};
 const auto close_choice=[&]{for(unsigned tick=0;tick<11;++tick)frame();};
 tap(VK_LEFT);tap('A');
 check(m.controller_remap_open&&!m.controller_remap_closing&&!m.local_versus,"P1 alone cannot accept a tournament");
 pads[4].buttons=1u<<14;frame();pads[4].buttons=0;frame();
 check(m.controller_remap.staged.pads[1]==4,"Fifth physical pad claims tournament P2");
 const auto capture=[&](const char* name){
#ifdef _WIN32
  if(const auto* out=std::getenv("SKULLGIRLS_TOURNAMENT_CAPTURE")) {
   Gdiplus::Bitmap image(1280,720,PixelFormat32bppARGB);Gdiplus::Graphics dc(&image);m.paint(dc);
   const CLSID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
   check(image.Save((std::filesystem::path(out)/name).c_str(),&png,nullptr)==Gdiplus::Ok,"Tournament fixture render saved");
  }
#endif
 };
 m.title_visible=false;m.entering_menu=false;m.controller_remap_tick=30;capture("choice.png");
 pads[4].buttons=1;frame();pads[4].buttons=0;close_choice();
 check(m.tournament_match()&&m.training==View::team_size&&m.controller_slots[1]==4,"Both assignments reach tournament selection");
 check(m.controls_open&&m.controls_from_selection&&m.controls_context.asset=="Options.gbs"&&
       m.controls_context.activated==std::array<bool,2>{true,true},"Tournament opens the original both-player button check");
 m.controls_tick=30;capture("button-check.png");
 m.controls_close(0,false);for(unsigned tick=0;tick<6;++tick)frame();
 check(m.controls_open&&!m.controls_menu.panes[1].closed,"P1 cannot close the mandatory P2 pane");
 m.controls_close(1,false);for(unsigned tick=0;tick<6;++tick)frame();
 check(!m.controls_open&&m.training==View::team_size,"Both button-check outros return to character select");
 m.training_input(VK_ESCAPE,false,true);
 check(!m.local_versus&&m.controller_remap_open&&m.cursor==cursor,"Cancelling tournament selection repeats Controller Choice");
 frame();tap(VK_ESCAPE);close_choice();
 check(!m.controller_remap_open&&!m.local_tournament&&m.selected==5&&m.cursor==cursor,"Cancelling Controller Choice returns to the Tournament menu row");
 // Simultaneous accept/cancel retains native publication, but must not launch.
 m.activate_menu_option();frame();tap(VK_LEFT);pads[4].buttons=1u<<14;frame();pads[4].buttons=0;frame();
 m.controls_key_event('A',true);m.controls_key_event(VK_ESCAPE,true);frame();
 m.controls_key_event('A',false);m.controls_key_event(VK_ESCAPE,false);close_choice();
 check(!m.local_versus&&!m.controls_open&&!m.controller_remap_open,"Native cancellation wins over simultaneous tournament acceptance");
 prepare(m);m.local_tournament=true;
 m.audio_preferences.original_settings["OPT_INT_NUM_ROUNDS"]="7";
 m.audio_preferences.original_settings["OPT_INT_NUM_ROUNDS_TEAMS"]="7";
 m.audio_preferences.original_settings["OPT_STR_TIME_LIMIT"]="Infinity";
 m.audio_preferences.original_settings["OPT_STR_TIME_LIMIT_TEAMS"]="30";
 const auto saved_rules=m.audio_preferences.original_settings;
 for(unsigned left=1;left<=3;++left)for(unsigned right=1;right<=3;++right) {
  m.fighters[0].resize(left,character("filia"));m.fighters[1].resize(right,character("robofortune"));
  check(m.rounds_to_win()==(left==1&&right==1?2u:1u)&&m.original_time_limit()==99,"All nine team-size combinations use original tournament rules");
 }
 m.fighters[0]={character("filia")};m.fighters[1]={character("robofortune")};
 m.reset_practice();m.practice_presentation={};m.controller_mappers={};m.controls_keyboard.clear();
 // The legacy preview layout deliberately has no keyboard Start binding.
 // Configure one explicitly, as a player can in the initial button check.
 m.controls_profile.tables.keyboard[0][14]={false,'T'};frame();
 check(m.versus_match.remaining_ticks==12374,"Tournament initializes the 99-unit native clock despite saved Infinity");
 tap('T');check(!m.practice_paused,"A short configured Start tap does not pause a tournament");
 m.controls_key_event('T',true);m.practice_input('T',false);
 for(unsigned tick=0;tick<19;++tick)frame();
 check(!m.practice_paused,"Nineteen held frames do not pause");frame();
 check(m.practice_paused&&m.pause_owner==0,"Twentieth held frame pauses for keyboard P1");
 const auto time=m.versus_match.remaining_ticks;m.practice_tick();check(m.versus_match.remaining_ticks==time,"Held-Start pause freezes the match clock");
 m.controls_key_event('T',false);m.practice_input(VK_RETURN,false);frame();
 check(!m.practice_paused,"Tournament can resume after releasing Start");
 pads[4].buttons=1u<<6;
 for(unsigned tick=0;tick<19;++tick)frame();check(!m.practice_paused,"P2 pad Start uses the same hold gate");frame();
 check(m.practice_paused&&m.pause_owner==1,"Remapped fifth pad owns the tournament pause");
 pads[4].buttons=0;frame();m.practice_input(VK_ESCAPE,false);frame();
 m.hud_stats[1].life=0;m.practice_tick();for(unsigned tick=0;tick<240;++tick)m.practice_tick();
 check(m.versus_match.wins[0]==1&&!m.versus_match.match_over,"Tournament solo needs a second round despite saved seven-round setting");
 m.practice_input(VK_RETURN,false);m.finish_practice_intro();m.hud_stats[1].life=0;
 m.practice_tick();for(unsigned tick=0;tick<240;++tick)m.practice_tick();
 check(m.versus_match.wins[0]==2&&m.versus_match.match_over&&m.practice_presentation.phase==Phase::results,"Tournament match ends on the second solo win");
 check(m.audio_preferences.original_settings==saved_rules,"Tournament rules do not overwrite saved preferences");
 m.leave_local_versus(true);
 check(m.tournament_match()&&m.controls_open&&m.training==View::team_size,"Reselect characters retains tournament and repeats both-player button check");
 m.controls_close(0,false);m.controls_close(1,false);for(unsigned tick=0;tick<6;++tick)frame();
 m.leave_local_versus(false);
 check(!m.local_versus&&m.controller_remap_open,"Leaving a tournament match also returns to Controller Choice");
 frame();tap(VK_ESCAPE);close_choice();
 check(!m.local_tournament&&!m.controller_remap_open,"Cancelling Controller Choice exits the tournament loop");
 m.controls_profile=profile;m.controller_slots=slots;m.audio_preferences=preferences;
 m.controls_keyboard.clear();m.controller_mappers={};m.physical_controllers={};
}
#ifdef _WIN32
void preview(Menu& m){
 const auto out=std::filesystem::path("build/versus-check/preview");std::filesystem::create_directories(out);
 CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
 const auto save=[&](const wchar_t* name){Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&image);dc.Clear(Gdiplus::Color(255,0,0,0));m.paint(dc);}check(image.Save((out/name).c_str(),&png)==Gdiplus::Ok,"Render Versus fixture");};
 m.title_visible=false;m.entering_menu=false;m.begin_local_versus();save(L"team-select.png");
 prepare(m);m.prepare_practice_bitmaps();m.prepare_hud_portraits();m.prepare_combat_art();
 skullgirls::SpriteArchive ui(m.game_data/"ui-win.gfs");m.combat_scene=skullgirls::read_combat_scene(ui.read("ui/Win/InGame.gbs"));
 for(unsigned i=0;i<2;++i)m.hud_atlas[i].load(ui.read("ui/Win/Textures/TA_1001_"+std::to_string(i+1)+".dds"));
 m.practice_background=std::make_unique<Texture>();m.practice_background->load(skullgirls::read_sprite_asset(m.game_data/"stages-textures2d.gfs","stages/textures/2D/stage_class_notes-alt.dds"),Texture::Encoding::stage_rgb);
 for(unsigned n=0;n<3;++n)m.practice_tick();m.versus_match.remaining_ticks=42*125-1;save(L"match.png");
 m.practice_input(VK_RETURN,false);save(L"pause.png");m.practice_input(VK_RETURN,false);
 m.hud_stats[1].life=0;for(unsigned n=0;n<240;++n)m.practice_tick();save(L"round-result.png");
 m.versus_match.match_over=true;m.practice_presentation.tick=50;m.practice_input(VK_DOWN,false);m.practice_input(VK_DOWN,false);
 save(L"match-result.png");
 check(m.combat_scene.texture_names.count("Textures/HUD/Timer_Number_Glow_4.png")!=0,"Native timer artwork is available");
}
#endif
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2)return 2;Gdiplus::GdiplusStartupInput gi;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&gi,nullptr);int result=0;
 try{
 const auto dir=std::filesystem::path("build/versus-check")/std::to_string(Menu::Clock::now().time_since_epoch().count());
 std::filesystem::create_directories(dir);
 auto m=std::make_unique<Menu>();m->load(argv[1],dir/"preferences.ini");
#ifdef _WIN32
 if(argc>2){preview(*m);}else
#endif
 {configured_selection(*m);prepare(*m);combat(*m);collision_audit(*m);outcomes(*m);rounds(*m);reserves(*m);result_actions(*m);navigation(*m);tournament(*m);std::cout<<"Local Versus and tournament tests passed\n";}}
 catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}Gdiplus::GdiplusShutdown(token);return result;}
