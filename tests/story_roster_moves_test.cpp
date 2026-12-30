#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>
void check(bool v,const std::string& s){if(!v)throw std::runtime_error(s);}
#include "story_playthrough.inc"
void check_encounter(Menu& m,bool live,const std::function<void()>& check_start={}) {
 const auto& fight=m.story->encounter;
 const auto& file=m.story->route.at(m.story->route_index).file;
 m.configure_story_fight();
 check(m.rounds_to_win()==1&&m.current_stage().id==fight.world,"Story stage and round count: "+file);
 for(unsigned side=0;side<2;++side){
  check(m.fighters[side].size()==fight.teams[side].size()&&!m.fighters[side].empty(),"Story team sizes: "+file);
  for(unsigned slot=0;slot<m.fighters[side].size();++slot){
   const auto id=m.fighters[side][slot];
   const auto& member=fight.teams[side][slot];
   check(roster[id]==skullgirls::story_fold(member.name)&&m.palettes[id][m.locked_colors[side][slot]].number==member.color,
         "Story fighter and palette: "+file);
  }
 }
 if(!live)return;
 std::cout<<"Loading "<<file<<std::endl;
 m.story_tick();
 check(m.story_error.empty()&&m.practice_load.valid(),"Loading "+file+" "+m.story_error);
 m.finish_practice(nullptr);
 m.finish_practice_intro();
 // The native comparison tool reads only these numeric startup rows.
 std::ostringstream row;
 row<<"START "<<m.story->character_id<<' '<<m.story->route_index<<' '<<file<<' '<<m.versus_match.remaining_ticks;
 for(unsigned side=0;side<2;++side){
  check(m.practice_players[side].exact_meter()==fight.meter[side],"Starting super: "+file);
  row<<' '<<m.practice_players[side].exact_meter()<<' '<<m.fighters[side].size();
  for(unsigned slot=0;slot<m.fighters[side].size();++slot){
   const auto& member=fight.teams[side][slot];
   if(!member.assist.empty())check(m.configured_assist(side,slot)!=nullptr,"Unresolved assist: "+member.assist);
   const auto base=skullgirls::story_fold(member.name)=="bossmarie"?25000u:14300u;
   const auto expected=unsigned(std::lround(base*member.health));
   check(m.practice_teams[side].health[slot].life==expected&&m.match_maximum_life(side,slot)==std::max(expected,base),
         "Starting and maximum health: "+file);
   if(!slot)check(m.hud_stats[side].life==expected,"Point health: "+file);
   const auto& life=m.practice_teams[side].health[slot];
   row<<' '<<base<<' '<<life.life<<' '<<life.recoverable_life<<' '<<m.match_maximum_life(side,slot);
  }
 }
 std::cout<<row.str()<<std::endl;
 // FUN_0058A190 establishes the initial resources. Assert setup before the
 // original CPU has a chance to spend meter or inflict damage during combat.
 if(check_start)check_start();
 for(int frame=0;frame<60;++frame)m.practice_tick();
 check(m.original_cpu&&m.original_cpu->error().empty(),"Story AI: "+file+" "+(m.original_cpu?m.original_cpu->error():"not running"));
}
void audit_fights(Menu& m) {
 unsigned count=0;
 for(const auto& c:skullgirls::story_characters) {
  m.begin_story(c.id);
  for(std::size_t i=0;i<m.story->route.size();++i) {
   if(m.story->route[i].type!="Fight")continue;
   m.story->route_index=i;m.story->enter();
   check_encounter(m,true);++count;
   m.story_continue();
  }
  m.leave_story();
 }
 check(count==129,"Number of installed Story fights");
 std::cout<<count<<" fights loaded and ran for 60 ticks each"<<std::endl;
}
#ifdef _WIN32
void snapshot(Menu& m,const std::string& name){
 const auto dir=std::filesystem::path("build/story-all/preview");std::filesystem::create_directories(dir);
 CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
 Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);{Gdiplus::Graphics dc(&image);m.paint(dc);}
 check(image.Save((dir/(name+".png")).c_str(),&png)==Gdiplus::Ok,"Save story screenshot");
}
#endif
#include "story_dialogue.inc"
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{if(argc<2)return 2;Gdiplus::GdiplusStartupInput gi;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&gi,nullptr);int result=0;
 try{const auto saves=std::filesystem::absolute("build/story-roster-check")/std::to_string(Menu::Clock::now().time_since_epoch().count());
 std::filesystem::create_directories(saves);
 auto m=std::make_unique<Menu>();m->load(argv[1],saves/"audio.ini");m->title_visible=m->entering_menu=false;
 if(argc>2&&std::filesystem::path(argv[2])=="--all-fights")audit_fights(*m);
 else if(argc>2&&std::filesystem::path(argv[2])=="--dialogue")audit_dialogue(*m);
 else if(argc>2&&std::filesystem::path(argv[2])=="--playthrough") {
  check(argc==4 || (argc==5&&std::filesystem::path(argv[4])=="--retry"),
        "Expected --playthrough FIGHTER [--retry]");
  story_run::play(*m,std::filesystem::path(argv[3]).string(),"trace.csv",argc==5);
 } else {
 {
  skullgirls::SpriteArchive art(m->game_data/"story_art.gfs");auto wide=art.read("story_art/Cinematics/Annie/04_bg.dds");
  bool rejected=false;try{Texture::dds_layout(wide);}catch(const std::exception&){rejected=true;}
  check(rejected,"Normal texture source limit remains intact");
  Texture t;t.load(wide,Texture::Encoding::rgba,2048,8192);
  check(t.width<=2048&&t.height<=2048,"Large native story artwork decodes to bounded presentation size");
 }
 bool hungern=false,multiple=false,postcredit=false;
 for(const auto& c:skullgirls::story_characters){
  m->begin_story_select();m->fighter_cursor=int(std::find(roster.begin(),roster.end(),std::string_view(c.id))-roster.begin());m->story_input('Z',false);
  check(m->story&&m->story->character_id==c.id,"Selection opens correct route");bool captured=false,sawcredits=false;unsigned tick=0;
  for(;m->story->phase!=skullgirls::StoryPlayback::Phase::complete&&tick<1000000;++tick){
   auto& s=*m->story;
   if(s.phase==skullgirls::StoryPlayback::Phase::fight){
    check_encounter(*m,false);
    const auto& node=s.route.at(s.route_index);
    if(!node.progression_unlock.empty()) {
     check(node.progression_unlock=="Story"+s.route_name,"Installed completion marker: "+std::string(c.id));
     // This is a settled-win integration fixture, separate from the live boss
     // KO in story-moves and the all-fight startup/AI audit above.
     m->versus_match.match_over=true;m->versus_match.wins={1,0};
     m->record_single_player_win();
     check(!m->progression_save_failed&&skullgirls::original_record_complete(skullgirls::read_progress_records(m->progression_file()),node.progression_unlock),
           "Marked Story victory persists the actual protagonist record: "+std::string(c.id));
    }
    m->story_continue();continue;
   }
   s.tick();m->story_update_assets();
   // A scene tick can enter Credits. Observe that transition before the
   // handler is dismissed below and advances directly to the next route node.
   if(s.phase==skullgirls::StoryPlayback::Phase::credits)sawcredits=true;
#ifdef _WIN32
   // Capture the fully visible caption, not the transparent first key.
   if(!s.text.empty() && (!captured||(!hungern&&s.text.rfind("{hn",0)==0)||(!postcredit&&sawcredits))) {
    while(s.line_ticks<9)s.tick();
    m->story_update_assets();
   }
   if(!captured&&s.phase==skullgirls::StoryPlayback::Phase::scene&&(!s.text.empty()||s.frame>=60)){snapshot(*m,c.id);captured=true;}
   if(!hungern&&s.text.rfind("{hn",0)==0){snapshot(*m,"hungern-symbols");hungern=true;}
   if(!multiple&&s.layers.size()>=3){snapshot(*m,"multiple-layers");multiple=true;}
   if(!postcredit&&sawcredits&&s.phase==skullgirls::StoryPlayback::Phase::scene&&!s.text.empty()){snapshot(*m,"post-credits");postcredit=true;}
#endif
   if(!s.text.empty()||s.phase==skullgirls::StoryPlayback::Phase::credits)m->story_continue();
  }
  check(tick<1000000,"Rendered traversal finishes: "+std::string(c.id));m->tick_frontend();
  check(!m->story&&!m->credits_open()&&m->story_art.empty(),"Route returns without another key and releases scene art");
  std::cout<<c.id<<" rendered through completion\n";
 }
 check(skullgirls::read_progress_records(m->progression_file()).size()==18,"All eighteen routes have distinct persisted completion records");
#ifdef _WIN32
 check(hungern,"Hungern symbols rendered");
 check(multiple,"Parallel story layers rendered");
 check(postcredit,"Post-credits story scene rendered");
#endif
 // Check a protagonist replacement, a scripted solo and a mixed-health team.
 const auto load_fight=[&](const char* id,const std::string& file,const std::function<void()>& check_start){
  m->begin_story(id);
  const auto& route=m->story->route;
  const auto node=std::find_if(route.begin(),route.end(),[&](const auto& n){return n.type=="Fight"&&n.file.find(file)!=std::string::npos;});
  check(node!=route.end(),"Missing Story fight "+file);
  m->story->route_index=std::size_t(node-route.begin());m->story->enter();check_encounter(*m,true,check_start);
 };
 load_fight("parasoul","ParasoulVsMsFortune",[&]{
 check(std::string_view(roster[m->fighters[0][0]])=="parasoul","Selected protagonist reaches combat");
 });
 m->leave_story();
 load_fight("marie","MarieFight1.ini",[&]{
 check(m->practice_players[0].bossmarie&&m->fighters[1].size()==3,"Marie opens as BossMarie against three opponents");
 });
 m->practice_input('A',false);m->practice_tick();m->practice_key('A',false);
 check(m->practice_keys_previous[0]&16,"P1 controls the original boss");
 m->leave_story();
 load_fight("fukua","FinalFilia",[&]{
 check(m->hud_stats[1].life==42900&&m->practice_players[1].tension==5&&m->story_cpu_difficulty()==5,
       "Final Filia has triple health, five stocks and Nightmare AI");
 check(!m->original_time_limit()&&!m->versus_match.remaining_ticks&&!m->versus_match.timeout,"Final Filia has unlimited time");
 });
 m->leave_story();
 load_fight("annie","AnnieFight5.ini",[&]{
 check(m->practice_teams[0].health[1].life==7150&&m->practice_teams[0].health[2].life==7150&&
       m->hud_stats[0].life==21450&&m->hud_stats[1].life==21450,"Annie's team uses per-slot overrides");
 check(m->practice_assist_move(0,1).move==179&&m->configured_assist(0,1)->offset==-180,"Heavy Brass Knuckles command and signed placement");
 const auto hud=m->practice_hud_state();
 check(hud.second[0].life_bars[1][0]==143&&hud.second[0].life_bars[0][0]==375,"Half-health reserve and boosted point bars");
 });
 m->leave_story();
 load_fight("annie","AnnieFight9.ini",[&]{
 check(m->story->encounter.meter[0]==500&&m->story->encounter.meter[1]==0&&m->hud_stats[1].life==28600,
       "Annie's final fight sets opposite starting meters and doubles the opponent's life");
 });
 m->leave_story();
 std::cout<<"All 18 selectable stories and native encounter handoffs passed\n";
 }
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}Gdiplus::GdiplusShutdown(token);return result;}
