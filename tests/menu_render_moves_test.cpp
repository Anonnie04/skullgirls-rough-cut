#include "../src/main_menu.cpp"
#include <iostream>

namespace {
using Clock=Menu::Clock;
using Stage=skullgirls::CombatPresentation::MatchStart::Stage;

double error(Gdiplus::Bitmap& gpu,Gdiplus::Bitmap& cpu) {
    double total=0;
    unsigned samples=0;
    for(int y=3;y<720;y+=9)for(int x=4;x<1280;x+=9) {
        Gdiplus::Color a,b;
        if(gpu.GetPixel(x,y,&a)!=Gdiplus::Ok || cpu.GetPixel(x,y,&b)!=Gdiplus::Ok)
            throw std::runtime_error("Unable to sample menu frame");
        for(unsigned shift:{0u,8u,16u}) {
            total+=std::abs(int((a.GetValue()>>shift)&255)-int((b.GetValue()>>shift)&255));
            ++samples;
        }
    }
    return total/samples;
}

void prepare_select(Menu& m,unsigned scene,int frame,Clock::time_point now) {
    using View=Menu::TrainingView;
    constexpr std::array cursor{9,10,11,14,17,20,19,18,15,12,9,6,3,1,4,5,8,7,13,16};
    m.title_visible=m.submenu=m.entering_menu=false;
    m.training=scene==0?View::team_size:View::fighters;
    m.player=scene>=3 && scene<=5?1:0;
    m.team_size={3,3};
    m.fighters={};
    m.locked_colors={};
    m.local_versus=scene==3;
    m.story_select=scene==6;
    m.choosing_palette=scene==4;
    m.fighter_cursor=scene==2?cursor[frame%cursor.size()]:scene==6?18:scene>=3?13:9;
    m.palette_cursor=m.choosing_palette?frame%m.palettes[m.fighter_cursor].size():0;
    m.nameplate_states={};
    if(m.player==1) {
        m.fighters[0]={7,18,4};m.locked_colors[0]={0,1,2};
        m.fighters[1]={9,11};m.locked_colors[1]={0,1};
    }
    if(scene==5) {
        m.fighters[1].push_back(13);m.locked_colors[1].push_back(2);
        m.enter_stage_select();
        m.stage_selection.horizontal(1,m.stage_groups);
        m.stage_switched=m.stage_entered=now-std::chrono::milliseconds((frame%32)*16);
    }
    m.idle_start=now-std::chrono::milliseconds(scene==2?0:frame*16);
    for(int side=0;side<2;++side)for(std::size_t slot=0;slot<m.fighters[side].size();++slot)
        m.nameplate_states[side][slot]={m.fighters[side][slot],false,now-std::chrono::seconds(1)};
    if(m.training==View::fighters && m.fighter_cursor!=10)
        m.nameplate_states[m.player][m.fighters[m.player].size()]={m.fighter_cursor,false,
            now-std::chrono::milliseconds((frame%32)*16)};
}

// Exercise the input handler separately from the fixed comparison frames.
// Moving down the center column visits Marie's single-cell row too.
template<class Draw>
void visit_roster(Menu& menu,Draw draw) {
    if(menu.audio)throw std::runtime_error("Render tests run without audio");
    menu.story_select=false;
    menu.local_versus=true;
    menu.team_size={1,1};
    menu.start_character_select();
    menu.idle_cache.clear();
    menu.idle_lookups.clear();
    for(int side=0;side<2;++side) {
        const WPARAM right=side?'L':VK_RIGHT, left=side?'J':VK_LEFT, down=side?'K':VK_DOWN;
        const auto press=[&](WPARAM key){menu.training_input(key,key=='A',key==VK_ESCAPE);};
        press(side?'V':'A');
        if(menu.player!=side || menu.training!=Menu::TrainingView::fighters || menu.fighter_cursor!=9)
            throw std::runtime_error("Team size did not advance to Filia");
        std::array<bool,21> visited{};
        press(right);
        for(const int row:{3,4,5,6,0,1,2}) {
            for(int column=0;column<(row?3:1);++column) {
                const int id=row*3+(column+1)%3;
                if(menu.fighter_cursor!=id || visited[id])
                    throw std::runtime_error("Character select missed a cursor input");
                visited[id]=true;
                draw();
                if(id!=10) {
                    if(!menu.fighter_portraits[id].gpu_texture.view)
                        throw std::runtime_error("Missing portrait on cursor change");
                    press(VK_RETURN);
                    press(right);
                    if(!menu.choosing_palette || menu.palette_cursor!=1)
                        throw std::runtime_error("Palette cursor did not advance");
                    draw();
                    if(std::none_of(menu.idle_cache.begin(),menu.idle_cache.end(),[&](const auto& item){
                        return std::get<0>(item.first)==id && std::get<1>(item.first)==menu.palette_cursor &&
                               item.second.gpu.view;
                    }))throw std::runtime_error("Missing color preview on first frame");
                    press(VK_ESCAPE);
                }
                press(right);
            }
            press(down);
        }
        press(left);
        press(side?'V':'A');
    }
    if(menu.training!=Menu::TrainingView::stage_select ||
       menu.fighters[0]!=std::vector<int>{9} || menu.fighters[1]!=std::vector<int>{9} ||
       menu.locked_colors[0][0]==menu.locked_colors[1][0])
        throw std::runtime_error("Two-sided selection did not lock distinct colors and enter stage select");
    draw();
}

void verify_backdrop(Menu& menu) {
    if(!menu.menu_backdrop)throw std::runtime_error("MainMenu_BG did not load");
    const auto& bg=*menu.menu_backdrop;
    if(bg.city.frames!=5000||bg.city.loop_end!=4998||bg.lights.frames!=2160||bg.lights.loop_end!=2159)
        throw std::runtime_error("Unexpected MainMenu_BG animation boundaries");
    const auto& layers=bg.root.children;
    const auto& city=layers.at(0).children;
    const auto& lamps=layers.at(2).children;
    if(city.at(2).name!="City Piece 1"||city.at(3).name!="City Piece 2"||
       layers.at(1).name!="Window"||lamps.size()!=14||layers.at(3).name!="Source Light Top"||
       layers.at(4).name!="Overall Dimming")
        throw std::runtime_error("MainMenu_BG draw order changed");
    if(bg.sample(city.at(4),0).opacity!=1||bg.sample(city.at(4),81).opacity!=0||
       bg.sample(city.at(4),4998).opacity!=1||bg.sample(city.at(2),4998).x>=-832||
       bg.sample(city.at(2),4999).x!=bg.sample(city.at(2),0).x||
       bg.sample(lamps.at(0),1499).rotation!=-60||bg.sample(lamps.at(0),2160).rotation!=39||
       bg.sample(city.at(2),2160).x==bg.sample(city.at(2),0).x)
        throw std::runtime_error("MainMenu_BG motion, fade or independent loop wrap changed");
    Gdiplus::Bitmap a(1280,720,PixelFormat32bppPARGB),b(1280,720,PixelFormat32bppPARGB);
    {Gdiplus::Graphics dc(&a);menu.paint_menu_backdrop(dc,120);}
    {Gdiplus::Graphics dc(&b);menu.paint_menu_backdrop(dc,1200);}
    if(error(a,b)<1)throw std::runtime_error("City and lights did not move");
    menu.title_visible=false;
    {Gdiplus::Graphics dc(&b);menu.paint(dc,menu.animation_start+std::chrono::seconds(2));}
    if(error(a,b)<1)throw std::runtime_error("Menu foreground missing over the animated background");

    // An optional texture can be absent on a partial install. Alter only
    // a private scene copy and leave the loaded assets and archive alone.
    skullgirls::SpriteArchive win(menu.game_data/"ui-win.gfs");
    auto bytes=win.read("ui/Win/Main.gbs");
    const std::string path="Textures/new_meridian_bg03.png";
    auto at=std::search(bytes.begin(),bytes.end(),path.begin(),path.end());
    if(at==bytes.end())throw std::runtime_error("City texture reference missing");
    *at='X';
    auto loaded=std::move(menu.menu_backdrop);
    menu.load_menu_backdrop(win,bytes);
    if(menu.menu_backdrop||!menu.background)throw std::runtime_error("Missing static backdrop fallback");
    {Gdiplus::Graphics dc(&a);menu.paint(dc,menu.animation_start+std::chrono::seconds(2));}
    if(error(a,b)<1)throw std::runtime_error("Animated background was not used by the main menu");
    menu.menu_backdrop=std::move(loaded);
}

void verify_backdrop_returns(Menu& menu) {
    auto& restart=menu.menu_backdrop->reactivated;
    const auto launch=menu.animation_start=Clock::now()-std::chrono::seconds(20);
    menu.title_visible=true;
    menu.leave_title();
    menu.entering_menu=false;
    menu.training=Menu::TrainingView::options;
    menu.training_input(VK_ESCAPE,false,true);
    const auto choice=[&](int mode) {
        menu.controller_choice_purpose=Menu::ControllerChoicePurpose::local;
        menu.controller_remap.mode=mode;
        menu.finish_controller_remap();
    };
    choice(21);
    if(restart||menu.training!=Menu::TrainingView::none)
        throw std::runtime_error("Title, options or canceled Controller Choice restarted the backdrop");
    choice(22);
    if(restart||menu.training!=Menu::TrainingView::team_size)
        throw std::runtime_error("Controller Choice failed to enter local selection");
    menu.training_input(VK_ESCAPE,false,true);
    if(!restart||menu.training!=Menu::TrainingView::none||menu.animation_start!=launch)
        throw std::runtime_error("Leaving local selection did not restart just MainMenu_BG");
    const auto returned=*restart;
    Gdiplus::Bitmap a(1280,720,PixelFormat32bppPARGB),b(1280,720,PixelFormat32bppPARGB);
    {Gdiplus::Graphics dc(&a);menu.paint(dc,returned);}
    restart.reset();
    {Gdiplus::Graphics dc(&b);menu.paint(dc,returned);}
    if(error(a,b)<1)throw std::runtime_error("Returning menu missed the new city fade");

    menu.open_replays();
    menu.replay_return_to_browser();
    if(restart||!menu.replay_menu_open)throw std::runtime_error("Replay browser restarted the main menu early");
    menu.replay_input(VK_ESCAPE,false);
    menu.replay_control_frame(0);
    if(!restart||menu.replay_menu_open)throw std::runtime_error("Leaving Replay Theater missed the city restart");
    restart.reset();
    menu.begin_local_versus(true);
    menu.training=Menu::TrainingView::practice;
    menu.versus_input(VK_ESCAPE,false);
    menu.versus_input(VK_ESCAPE,false);
    if(restart||menu.practice_paused)throw std::runtime_error("Resuming a fight restarted the main menu");
    menu.versus_input(VK_ESCAPE,false);
    menu.pause_cursor=3;
    menu.versus_input(VK_RETURN,false);
    if(!restart||menu.training!=Menu::TrainingView::none)throw std::runtime_error("Pause exit missed the city restart");
    restart.reset();
}

void render(Menu& menu,bool benchmark) {
    auto& gpu=*menu.sprite_renderer;
    auto* context=gpu.native_context();
    D3D11_QUERY_DESC query{D3D11_QUERY_EVENT,0};
    Microsoft::WRL::ComPtr<ID3D11Query> complete;
    if(FAILED(gpu.native_device()->CreateQuery(&query,&complete)))
        throw std::runtime_error("Cannot create frame completion event");
    std::vector<unsigned> pixels(1280*720);
    Gdiplus::Bitmap overlay(1280,720,1280*4,PixelFormat32bppPARGB,reinterpret_cast<BYTE*>(pixels.data()));
    Gdiplus::Graphics dc(&overlay);
    Gdiplus::Bitmap reference(1280,720,PixelFormat32bppPARGB);
    constexpr std::array names{"title","menu","scroll","submenu","intro","round","showtime","action",
                               "team-size","idle","cursor","both-teams","palette","stage","story-select"};
    constexpr std::array lengths{100,100,100,100,130,85,89,89,48,72,60,72,48,48,48};
    for(unsigned scene=0;scene<names.size();++scene) {
        const bool selection=scene>=8;
        menu.title_visible=scene==0;menu.submenu=scene==3;menu.entering_menu=false;
        std::vector<double> timing;
        const auto paint=[&](Gdiplus::Graphics& canvas,Clock::time_point now) {
            if(scene<4 || selection)menu.paint(canvas,now);
            else menu.paint_match_start(canvas);
        };
        for(int i=benchmark?-10:0;i<(benchmark?lengths[scene]:2);++i) {
            const int frame=benchmark?std::max(0,i):scene==10 && i?1:i?52:24;
            const auto now=Clock::now();
            menu.selected=menu.scroll_target=(!benchmark&&i&&scene==1)?5:4;
            menu.scroll_from=3;
            menu.animation_start=now-std::chrono::milliseconds(1100+16*frame);
            if(!benchmark&&scene==1&&i)menu.menu_backdrop->reactivated=now-std::chrono::milliseconds(400);
            else menu.menu_backdrop->reactivated.reset();
            menu.scroll_started=now-std::chrono::milliseconds(scene==2?frame%12*14:1500);
            menu.submenu_started=now-std::chrono::milliseconds(1500);
            if(selection)prepare_select(menu,scene-8,frame,now);
            else if(scene>=4) {
                auto& graphic=menu.combat_presentation.match_start;
                graphic.stage=Stage(scene-3);graphic.frame=frame;graphic.round=2;
            }
            if(!benchmark) {
                Gdiplus::Graphics cpu(&reference);
                cpu.Clear(Gdiplus::Color(255,0,0,0));paint(cpu,now);
            }
            const auto count=gpu.readback_count();
            const auto begin=Clock::now();
            gpu.begin_frame(nullptr,reinterpret_cast<const BYTE*>(pixels.data()),1280*4);
            dc.Clear(Gdiplus::Color::Transparent);paint(dc,now);
            if(selection && !benchmark) {
                dc.Flush(Gdiplus::FlushIntentionSync);
                if(std::any_of(pixels.begin(),pixels.end(),[](unsigned pixel){return (pixel>>24)!=0;}))
                    throw std::runtime_error("Character select drew a CPU overlay");
            }
            gpu.flush_overlay(dc);
            if(gpu.readback_count()!=count)throw std::runtime_error("Presentation read back a GPU frame");
            if(benchmark) {
                context->End(complete.Get());context->Flush();
                HRESULT result;
                while((result=context->GetData(complete.Get(),nullptr,0,0))==S_FALSE) {
                    if(Clock::now()-begin>std::chrono::seconds(5))throw std::runtime_error("GPU frame timed out");
                    SwitchToThread();
                }
                if(FAILED(result))throw std::runtime_error("GPU completion query failed");
                if(i>=0)timing.push_back(std::chrono::duration<double,std::milli>(Clock::now()-begin).count());
            } else {
                const auto difference=error(gpu.capture_frame(),reference);
                std::cout<<names[scene]<<" frame "<<frame<<" mean RGB error "<<difference<<"\n";
                if(difference>4)throw std::runtime_error("Menu or match-start composition changed");
            }
            gpu.abort_frame();
        }
        if(benchmark) {
            std::sort(timing.begin(),timing.end());
            std::cout<<names[scene]<<" frames "<<timing.size()<<" median "<<timing[(timing.size()-1)/2]
                     <<" ms p95 "<<timing[(timing.size()-1)*95/100]<<" ms\n";
        }
    }
    if(!menu.menu_backdrop||menu.menu_backdrop->textures.size()!=7||
       std::any_of(menu.menu_backdrop->textures.begin(),menu.menu_backdrop->textures.end(),
            [](const auto& pair){return !pair.second->gpu_texture.view;}))
        throw std::runtime_error("Main background textures were not retained on the device");
    if(!menu.background_gpu.view || !menu.menu_text.texture.view || !menu.labels[4].gpu_texture.view)
        throw std::runtime_error("Front menu did not retain its D3D11 textures");
    if(!menu.select_film.gpu_texture.view || !menu.select_cursor.gpu_texture.view ||
       !menu.select_cursor_p2.gpu_texture.view || !menu.fighter_portraits[13].gpu_texture.view ||
       !menu.color_frame.gpu_texture.view || !menu.stage_header.gpu_texture.view ||
       menu.select_labels.empty() || menu.idle_cache.empty() ||
       std::any_of(menu.idle_cache.begin(),menu.idle_cache.end(),
            [](const auto& pose){return !pose.second.gpu.view;}))
        throw std::runtime_error("Character select did not retain its textures");
    if(std::none_of(menu.match_start_textures.begin(),menu.match_start_textures.end(),
        [](const auto& pair){return bool(pair.second->gpu_texture.view);}))
        throw std::runtime_error("Match-start art did not reach D3D11");
    if(!benchmark) {
        unsigned frames=0;
        visit_roster(menu,[&] {
            const auto count=gpu.readback_count();
            gpu.begin_frame(nullptr,reinterpret_cast<const BYTE*>(pixels.data()),1280*4);
            dc.Clear(Gdiplus::Color::Transparent);
            menu.paint(dc);
            dc.Flush(Gdiplus::FlushIntentionSync);
            if(gpu.readback_count()!=count ||
               std::any_of(pixels.begin(),pixels.end(),[](unsigned p){return p>>24;}))
                throw std::runtime_error("Direct presentation lost during character selection");
            gpu.abort_frame();
            ++frames;
        });
        std::cout<<"Visited all roster cells and palette previews on both sides, "<<frames<<" GPU frames\n";
    }
}
}

int wmain(int argc,wchar_t** argv) {
    if(argc<2)return 2;
    Gdiplus::GdiplusStartupInput startup;ULONG_PTR graphics{};
    if(Gdiplus::GdiplusStartup(&graphics,&startup,nullptr)!=Gdiplus::Ok)return 2;
    int status=0;
    try {
        auto menu=std::make_unique<Menu>();
        menu->load(argv[1],std::filesystem::absolute("menu-render-test")/"preferences.ini");
        verify_backdrop(*menu);
        verify_backdrop_returns(*menu);
        menu->sprite_renderer=std::make_unique<skullgirls::SpriteGpu>();
        render(*menu,argc>2 && std::wstring_view(argv[2])==L"--benchmark");
    } catch(const skullgirls::SpriteGpu::Unavailable& e) {
        std::cout<<e.what()<<'\n';status=77;
    } catch(const std::exception& e) {
        std::cerr<<e.what()<<'\n';status=1;
    }
    Gdiplus::GdiplusShutdown(graphics);
    return status;
}
