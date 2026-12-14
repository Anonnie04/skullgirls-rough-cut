#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>

namespace {
void require(bool condition,const std::string& message) {
    if(!condition)throw std::runtime_error(message);
}

void challenge(Menu& m,unsigned number) {
    const auto& config=m.challenge_list.at(number-1);
    const auto id="Challenge"+std::to_string(number);
    require(config.challenge==id,"Installed challenge order");
    std::cout<<id<<std::endl;
    m.begin_challenge(config);
    if(config.sides[0].team.empty()) {
        require(m.training==Menu::TrainingView::team_size,"Challenge should allow selection");
        m.team_size[0]=1;m.training_input('A',true,false);
        m.fighter_cursor=int(std::find(roster.begin(),roster.end(),std::string_view("filia"))-roster.begin());
        m.training_input('A',true,false);
    }
    require(m.practice_load.valid(),"Fight setup");
    m.finish_practice(nullptr);
    m.finish_practice_intro();
    require(m.original_time_limit()==config.seconds&&m.current_stage().id==config.world&&m.rounds_to_win()==1,
            "Challenge stage, timer and single round");
    std::ostringstream row;
    row<<"START challenge "<<number<<' '<<id<<' '<<m.versus_match.remaining_ticks;
    for(unsigned side=0;side<2;++side) {
        const auto& rules=config.sides[side];
        const auto& selected=m.fighters[side];
        row<<' '<<m.practice_players[side].exact_meter()<<' '<<selected.size();
        for(unsigned slot=0;slot<selected.size();++slot) {
            const auto& life=m.practice_teams[side].health[slot];
            const unsigned base=m.practice_slot_is_bossmarie(side,slot)?25000:14300;
            const auto expected=unsigned(std::lround(base*(side?config.health:config.player_health)));
            require(life.life==expected&&life.recoverable_life==expected&&
                    m.match_maximum_life(side,slot)==std::max(base,expected),"Challenge starting life");
            if(slot==0)require(life.life==m.hud_stats[side].life,"Challenge point health");
            row<<' '<<base<<' '<<life.life<<' '<<life.recoverable_life<<' '<<m.match_maximum_life(side,slot);
        }
        require(m.practice_players[side].exact_meter()==100*(side?config.meter:config.player_meter),
                "Challenge starting meter");
        if(!rules.team.empty())require(selected.size()==rules.team.size(),"Fixed team size");
        for(std::size_t slot=0;slot<rules.team.size();++slot) {
            require(skullgirls::story_fold(rules.team[slot])==roster[selected[slot]],"Fixed challenge character");
            if(slot<rules.colors.size())
                require(m.palettes[selected[slot]][m.locked_colors[side][slot]].number==rules.colors[slot],"Per-slot palette");
            if(slot<rules.assists.size()) {
                const auto* assist=m.configured_assist(side,slot);
                require(assist&&assist->name==rules.assists[slot],"Assist command "+rules.assists[slot]);
            }
        }
    }
    std::cout<<row.str()<<std::endl;
    if(number==1) {
        m.hud_stats[1].reset_life(1000);
        m.practice_teams[1].health[1].reset_life(1000);
        m.practice_teams[1].health[2].reset_life(0);
        m.practice_players[1].hurt_hold=10;
        m.advance_challenge_resources();
        require(m.hud_stats[1].life==1000&&m.practice_teams[1].health[1].life==1004&&
                m.practice_teams[1].health[2].life==0,"Regeneration respects stun and KO, and heals reserves");
        m.reset_practice();
    } else if(number==4) {
        require(m.fighters[1][0]==m.fighters[1][2]&&m.locked_colors[1][0]!=m.locked_colors[1][2],
                "Triple Double keeps distinct colors");
    } else if(number==5||number==6||number==7) {
        m.practice_input(VK_UP,false);m.practice_input('A',false);m.practice_tick();
        m.practice_key(VK_UP,false);m.practice_key('A',false);
        const auto& p=m.practice_players[0];
        if(number==5)require(!p.practice_up&&p.script_state.locked.contains("Super"),"Jump and super lock");
        if(number==6) {
            require(p.active_normal<0,"Normal attacks are locked");
            m.practice_players[0].set_meter(0);m.advance_challenge_resources();
            require(m.practice_players[0].exact_meter()==500,"Held meter");
        }
        if(number==7)require(!(m.practice_keys_previous[0]&0x3f0)&&m.hud_stats[0].life<10010,
                             "Survival challenge disables attacks and drains health");
    } else if(number==10) {
        skullgirls::FoitScriptState attack;
        const auto before=m.hud_stats[1].life;
        const auto hit=[&](const char* tag) {
            attack.move_categories=std::vector<std::uint32_t>{skullgirls::category_hash(tag)};
            m.record_practice_damage_result(0,100,-1,0,nullptr,true,&attack);
        };
        hit("Normal");hit("Normal");hit("Special");
        require(m.hud_stats[0].hits==3&&m.hud_stats[1].life==before,"Hit threshold and move category both gate damage");
        hit("Super");require(m.hud_stats[1].life==before-100,"Allowed category deals damage after threshold");
    } else if(number==16) {
        const auto before=m.hud_stats[1].life;
        for(unsigned hit=1;hit<=20;++hit) {
            m.record_practice_damage_result(0,100);
            require(m.hud_stats[1].life==before-(hit==20?100:0),"ComboOver20 boundary");
        }
    } else if(number==18) {
        require(m.fighters[0].size()==3&&m.configured_assist(0,2),"Fixed player team and assists");
    } else if(number==19) {
        m.practice_players[0].set_meter(250);m.advance_challenge_resources();
        require(std::abs(m.practice_players[0].exact_meter()-250.1f)<0.001f,"Meter regeneration");
    } else if(number==25) {
        require(m.practice_players[0].bossmarie&&m.hud_stats[1].life==42900,"Player-controlled boss fights triple-health opponents");
    }
    for(unsigned tick=0;tick<60;++tick)m.practice_tick();
    require(m.original_cpu&&m.original_cpu->error().empty(),"Challenge opponent AI");
    m.versus_match.remaining_ticks=1;
    for(unsigned tick=0;tick<300&&!m.versus_match.timeout;++tick)m.practice_tick();
    require(m.versus_match.timeout&&m.practice_presentation.defeated[0]==(number!=7)&&
            m.practice_presentation.defeated[1]==(number==7),"Timeout must follow the challenge win condition");
    for(unsigned tick=0;tick<240;++tick)m.practice_tick();
    require(m.versus_match.match_over&&m.cleared_challenges.count(id)==unsigned(number==7),
            "Only winning results are saved");
    if(number==7) {
        m.save_challenge_win();
        m.practice_input('S',false);
        require(!m.arcade&&m.training==Menu::TrainingView::challenges,"Return to challenge selection");
    } else m.leave_arcade();
}
}

#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc<2)return 2;
    Gdiplus::GdiplusStartupInput gi;ULONG_PTR token;
    Gdiplus::GdiplusStartup(&token,&gi,nullptr);
    int result=0;
    try {
        const auto dir=std::filesystem::path("build/challenge-test")/
            std::to_string(std::chrono::steady_clock::now().time_since_epoch().count());
        std::filesystem::create_directories(dir);
        auto m=std::make_unique<Menu>();m->load(argv[1],dir/"preferences.ini");m->open_challenges();
        require(m->challenge_list.size()==26,"All installed challenges");
        m->training_input(VK_UP,false,false);require(m->challenge_cursor==25,"Wrap to last challenge");
        m->training_input(VK_DOWN,false,false);require(m->challenge_cursor==0,"Wrap to first challenge");
        for(unsigned i=1;i<=26;++i)challenge(*m,i);
        m->cleared_challenges.clear();m->open_challenges();
        require(m->cleared_challenges==std::set<std::string>{"Challenge7"},"Progress reload");
        std::ifstream file(m->challenge_file());std::string line;
        require(std::getline(file,line)&&line=="Challenge7"&&!std::getline(file,line),"One entry per cleared challenge");
#ifdef _WIN32
        if(argc>2&&std::filesystem::path(argv[2])=="--preview") {
            CLSID png;CLSIDFromString(L"{557CF406-1A04-11D3-9A73-0000F81EF32E}",&png);
            const auto preview=std::filesystem::path("build/challenge-test/preview");
            std::filesystem::create_directories(preview);
            for(unsigned number:{7,16,26}) {
                m->challenge_cursor=number-1;
                Gdiplus::Bitmap bitmap(1280,720,PixelFormat32bppPARGB);
                {Gdiplus::Graphics dc(&bitmap);m->paint_challenges(dc);}
                const auto path=preview/("challenge-"+std::to_string(number)+".png");
                require(bitmap.Save(path.c_str(),&png)==Gdiplus::Ok,"Save challenge list preview");
            }
        }
#endif
        std::cout<<"All 26 challenge starts, opponent scripts, resource checks and timeouts passed\n";
    } catch(const std::exception& e) {std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);
    return result;
}
