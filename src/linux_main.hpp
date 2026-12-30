// Native Linux entry point, sharing the Windows preview's menu and simulation.
#ifndef SKULLGIRLS_NO_MAIN
int main(int argc,char** argv) {
    try {
        bool smoke=false, audio_smoke=false, no_audio=false, validate_data=false;
        std::filesystem::path requested, preferences;
        for(int i=1;i<argc;++i) {
            if(std::string_view(argv[i])=="--smoke-test") smoke=true;
            else if(std::string_view(argv[i])=="--audio-smoke-test") audio_smoke=true;
            else if(std::string_view(argv[i])=="--no-audio") no_audio=true;
            else if(std::string_view(argv[i])=="--validate-data") validate_data=true;
            else if(std::string_view(argv[i])=="--preferences-file") {
                if(++i>=argc) throw std::runtime_error("--preferences-file requires an absolute file path");
                preferences=argv[i];
                if(!preferences.is_absolute()) throw std::runtime_error("--preferences-file requires an absolute file path");
            }
            else if(std::string_view(argv[i]).substr(0,2)=="--") throw std::runtime_error("Unknown option: "+std::string(argv[i]));
            else if(requested.empty()) requested=argv[i];
            else throw std::runtime_error("Usage: skullgirls-main-menu [game data folder] [--validate-data] [--preferences-file path] [--smoke-test] [--audio-smoke-test] [--no-audio]");
        }
        const auto data=skullgirls::resolve_runtime_data(std::filesystem::read_symlink("/proc/self/exe"),requested);
        if(validate_data) { std::printf("Game data validated: %s\n",data.c_str()); return 0; }
        if (audio_smoke) { skullgirls::run_audio_smoke_test(data); return 0; }
        if(SDL_Init(SDL_INIT_VIDEO|SDL_INIT_EVENTS|SDL_INIT_TIMER|SDL_INIT_GAMECONTROLLER)!=0) throw std::runtime_error(SDL_GetError());
        struct SdlRuntime { ~SdlRuntime(){ SDL_Quit(); } } sdl;
        SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION,2);
        SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION,1);
        SDL_GL_SetAttribute(SDL_GL_DOUBLEBUFFER,1);
        SDL_GL_SetAttribute(SDL_GL_DEPTH_SIZE,24);
        using Window=std::unique_ptr<SDL_Window,decltype(&SDL_DestroyWindow)>;
        Window window(SDL_CreateWindow("Skullgirls: Rough Cut",SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED,
            1280,720,SDL_WINDOW_OPENGL|SDL_WINDOW_RESIZABLE|(smoke?SDL_WINDOW_HIDDEN:SDL_WINDOW_SHOWN)),SDL_DestroyWindow);
        if(!window) throw std::runtime_error(SDL_GetError());
        auto context=SDL_GL_CreateContext(window.get());
        if(!context) throw std::runtime_error(SDL_GetError());
        struct Context { SDL_GLContext value; ~Context(){SDL_GL_DeleteContext(value);} } context_owner{context};
        SDL_GL_SetSwapInterval(0);
        std::fprintf(stderr,"Linux backend: SDL %d.%d.%d, OpenGL %s (%s)\n",
            SDL_MAJOR_VERSION,SDL_MINOR_VERSION,SDL_PATCHLEVEL,glGetString(GL_VERSION),glGetString(GL_RENDERER));
        auto menu=std::make_unique<Menu>();
        menu_instance=menu.get();
        menu->load(data,preferences);
        menu->enable_replay_recording();
        std::vector<std::array<unsigned,2>> modes;
        const auto display=SDL_GetWindowDisplayIndex(window.get());
        for(int i=0;i<SDL_GetNumDisplayModes(display);++i){SDL_DisplayMode mode{};if(SDL_GetDisplayMode(display,i,&mode)==0)modes.push_back({unsigned(mode.w),unsigned(mode.h)});}
        SDL_DisplayMode desktop{};SDL_GetCurrentDisplayMode(display,&desktop);
        menu->configure_video_resolutions(std::move(modes),desktop.w>0?unsigned(desktop.w):16384);
        menu->apply_video_backend=[native=window.get()](const skullgirls::OriginalVideoSettings& settings){
            if(SDL_SetWindowFullscreen(native,0)!=0)throw std::runtime_error(SDL_GetError());
            if(settings.mode==1){SDL_DisplayMode mode{};mode.w=settings.fullscreen_width;mode.h=settings.fullscreen_height;
                if(SDL_SetWindowDisplayMode(native,&mode)!=0||SDL_SetWindowFullscreen(native,SDL_WINDOW_FULLSCREEN)!=0)throw std::runtime_error(SDL_GetError());}
            else if(settings.mode==2){if(SDL_SetWindowFullscreen(native,SDL_WINDOW_FULLSCREEN_DESKTOP)!=0)throw std::runtime_error(SDL_GetError());}
            else {SDL_SetWindowSize(native,settings.window_width,settings.window_height);SDL_SetWindowPosition(native,SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED);}
        };
        if(menu->audio_preferences.original_settings.count("OPT_INT_VIDEO_SCREEN_MODE")){
            try{menu->apply_video_backend(menu->applied_video_settings());}catch(const std::exception& error){menu->video_error=error.what();menu->apply_video_backend({});}
        }
        if (!no_audio) menu->initialize_audio();
        std::fprintf(stderr,"Loaded game archives from %s\n",data.c_str());
        LinuxDib canvas{1280,720,std::vector<unsigned>(1280*720)};
        LinuxDc dc{&canvas};
        GLuint screen=0; glGenTextures(1,&screen);
        struct Screen { GLuint value; ~Screen(){glDeleteTextures(1,&value);} } screen_owner{screen};
        glBindTexture(GL_TEXTURE_2D,screen);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,1280,720,0,GL_BGRA,GL_UNSIGNED_BYTE,nullptr);
        menu->prepare_sprite_renderer();
        if(!menu->sprite_renderer && smoke)
            throw std::runtime_error("OpenGL sprite renderer unavailable for smoke test");
        const auto present=[&] {
            if(menu->sprite_renderer) {
                try {
                    auto& renderer=*menu->sprite_renderer;
                    renderer.begin_frame(canvas.pixels.data());
                    {
                        Gdiplus::Graphics raster(&dc);
                        menu->paint(raster);
                        renderer.flush_overlay(raster);
                    }
                    renderer.end_frame(smoke);
                } catch(const std::exception& error) {
                    if(smoke) throw;
                    std::fprintf(stderr,"OpenGL frame failed: %s. Using Cairo composition.\n",error.what());
                    menu->sprite_renderer_active=false;
                    menu->sprite_renderer_failed=true;
                    menu->sprite_renderer.reset();
                }
            }
            if(menu->sprite_renderer) {
                glBindFramebuffer(GL_FRAMEBUFFER,0);
            } else {
                std::fill(canvas.pixels.begin(),canvas.pixels.end(),0xff000000);
                menu->paint(&dc);
            }
            int w,h; SDL_GL_GetDrawableSize(window.get(),&w,&h);
            glViewport(0,0,w,h); glClearColor(0,0,0,1); glClear(GL_COLOR_BUFFER_BIT);
            const int width=int(std::min(w,h*16/9)*menu->screen_size_percent()/100),height=width*9/16;
            glViewport((w-width)/2,(h-height)/2,width,height);
            skullgirls::SpriteGpu::prepare_quads();
            glDisable(GL_BLEND);
            if(menu->sprite_renderer) {
                menu->sprite_renderer->present();
            } else {
                glBindTexture(GL_TEXTURE_2D,screen);
                glTexSubImage2D(GL_TEXTURE_2D,0,0,0,1280,720,GL_BGRA,GL_UNSIGNED_BYTE,canvas.pixels.data());
                glColor4f(1,1,1,1); glBegin(GL_QUADS);
                glTexCoord2f(0,1);glVertex2f(-1,-1);glTexCoord2f(1,1);glVertex2f(1,-1);
                glTexCoord2f(1,0);glVertex2f(1,1);glTexCoord2f(0,0);glVertex2f(-1,1);glEnd();
            }
            SDL_GL_SwapWindow(window.get());
        };
        const auto key=[](SDL_Keycode code)->unsigned {
            if(code>=SDLK_a && code<=SDLK_z) return 'A'+code-SDLK_a;
            switch(code) {
            case SDLK_LEFT:return VK_LEFT;case SDLK_RIGHT:return VK_RIGHT;case SDLK_UP:return VK_UP;case SDLK_DOWN:return VK_DOWN;
            case SDLK_RETURN:return VK_RETURN;case SDLK_ESCAPE:return VK_ESCAPE;case SDLK_BACKSPACE:return VK_BACK;
            case SDLK_F1:return 0x70;case SDLK_F2:return 0x71;case SDLK_F3:return 0x72;
            case SDLK_PERIOD:return 0xbe;case SDLK_MINUS:return 0xbd;
            // A raw grave accent aliases NumPad 0. Raw '=' passes the
            // original keyboard capture scan with an unlabelled code.
            case SDLK_BACKQUOTE:return 0xc0;case SDLK_EQUALS:return 0xbb;
            case SDLK_LSHIFT:return 160;case SDLK_RSHIFT:return 161;case SDLK_LCTRL:return 162;case SDLK_RCTRL:return 163;
            case SDLK_CAPSLOCK:return 20;case SDLK_PAGEUP:return 33;case SDLK_PAGEDOWN:return 34;
            case SDLK_END:return 35;case SDLK_HOME:return 36;case SDLK_INSERT:return 45;case SDLK_DELETE:return 46;
            case SDLK_SEMICOLON:return 186;case SDLK_COMMA:return 188;case SDLK_SLASH:return 191;
            case SDLK_LEFTBRACKET:return 219;case SDLK_BACKSLASH:return 220;case SDLK_RIGHTBRACKET:return 221;case SDLK_QUOTE:return 222;
            case SDLK_KP_0:return 96;case SDLK_KP_1:return 97;case SDLK_KP_2:return 98;case SDLK_KP_3:return 99;
            case SDLK_KP_4:return 100;case SDLK_KP_5:return 101;case SDLK_KP_6:return 102;case SDLK_KP_7:return 103;
            case SDLK_KP_8:return 104;case SDLK_KP_9:return 105;case SDLK_KP_MULTIPLY:return 106;
            case SDLK_KP_PLUS:return 107;case SDLK_KP_MINUS:return 109;case SDLK_KP_DIVIDE:return 111;case SDLK_KP_ENTER:return VK_RETURN;
            case SDLK_F6:return VK_F6;case SDLK_F7:return VK_F7;case SDLK_F8:return VK_F8;case SDLK_F9:return VK_F9;
            // SDL symbols are not virtual keys. '&' would move Up, and
            // ':' would be accepted by Controls as an unnamed binding.
            case SDLK_TAB:case SDLK_SPACE:case SDLK_UNDERSCORE:return unsigned(code);
            default:return code>=SDLK_0 && code<=SDLK_9 ? unsigned(code) : 0;
            }
        };
        using Clock=std::chrono::steady_clock;
        constexpr auto period=std::chrono::nanoseconds(16666667);
        menu->animation_start=Clock::now(); auto deadline=Clock::now();
        PracticeCadence cadence; unsigned skipped=0;
        const auto advance_host=[&] {
            const bool completed_load=menu->tick_host_frontend(window.get());
            if(completed_load)deadline=Clock::now()+period;
            menu->update_window_caption(window.get());
            // As on Windows, paint the newly installed stage at tick zero.
            const bool practicing=!completed_load && menu->training==Menu::TrainingView::practice &&
                (!menu->practice_paused || menu->network_mode);
            if(practicing && !menu->network_mode && cadence.update_due(menu->practice_speed())) menu->replay_presentation_tick();
            if(!practicing) { cadence={}; skipped=0; }
            return practicing;
        };
        skullgirls::LinuxControllers controllers;
        if(smoke) {
            present();
            Gdiplus::Bitmap screenshot(1280,720,1280*4,PixelFormat32bppPARGB,reinterpret_cast<BYTE*>(canvas.pixels.data()));
            const auto capture=[&](const char* name) {
                cairo_surface_mark_dirty(screenshot.surface);
                if(cairo_surface_write_to_png(screenshot.surface,name)!=CAIRO_STATUS_SUCCESS)
                    throw std::runtime_error("Cannot write smoke-test screenshot");
            };
            capture("linux-title.png");
            for(auto symbol:{SDLK_EXCLAIM,SDLK_QUOTEDBL,SDLK_HASH,SDLK_DOLLAR,SDLK_PERCENT,SDLK_AMPERSAND,
                             SDLK_LEFTPAREN,SDLK_COLON,SDLK_LESS,SDLK_GREATER,SDLK_QUESTION,SDLK_AT})
                if(key(symbol))throw std::runtime_error("Punctuation became a navigation key or an unnamed binding");
            if(key(SDLK_UP)!=VK_UP || key(SDLK_SPACE)!=' ' || key(SDLK_TAB)!=9 || key(SDLK_UNDERSCORE)!='_' ||
               key(SDLK_0)!='0' || key(SDLK_9)!='9')
                throw std::runtime_error("Expected menu and lobby key mappings");
            skullgirls::OriginalControlsKeyboard punctuation;
            punctuation.current.at(key(SDLK_BACKQUOTE))=1;
            punctuation.current.at(key(SDLK_EQUALS))=1;
            if(skullgirls::original_controls_keyboard_capture(punctuation))
                throw std::runtime_error("Unexpected keyboard binding for punctuation");
            punctuation.current.at(key(SDLK_KP_0))=1;
            if(skullgirls::original_controls_keyboard_code(punctuation)!=96)
                throw std::runtime_error("Unexpected NumPad 0 binding");
            window_proc(window.get(),WM_KEYDOWN,key(SDLK_SPACE),0);
            if(menu->title_visible) throw std::runtime_error("Title screen keyboard input failed");
            menu->menu_started=Clock::now()-std::chrono::seconds(3); present();
            capture("linux-menu.png");
            const auto fighter=std::find(roster.begin(),roster.end(),std::string_view("filia"))-roster.begin();
            menu->fighters[0]=menu->fighters[1]={int(fighter)};
            menu->locked_colors[0]=menu->locked_colors[1]={0};
            menu->training=Menu::TrainingView::fighters; present(); capture("linux-select.png");
            // Complete P2's final fighter pick through the real menu input path.
            menu->player=1; menu->team_size[1]=1;
            menu->fighters[1].clear(); menu->locked_colors[1].clear();
            menu->fighter_cursor=int(fighter);
            menu->training_input('A',true,false);
            menu->stage_entered-=std::chrono::seconds(1);
            if(menu->training!=Menu::TrainingView::stage_select || !menu->stage_selection.random() || menu->stage_selection_name()!=L"Random")
                throw std::runtime_error("Stage select must start on Random");
            present(); capture("linux-stage-random.png");
            menu->training_input(VK_LEFT,false,false);
            menu->training_input(VK_RIGHT,false,false);
            if(!menu->stage_selection.random()) throw std::runtime_error("Stage selection failed to wrap to Random");
            menu->training_input(VK_RIGHT,false,false);
            menu->stage_switched-=std::chrono::seconds(1);
            present(); capture("linux-stage-selected.png");
            for(unsigned i=0;i<menu->stage_groups.size() && menu->current_stage().id!="Arena";++i)
                menu->training_input(VK_RIGHT,false,false);
            if(menu->current_stage().id!="Arena") throw std::runtime_error("Arena stage group is missing");
            menu->training_input(VK_DOWN,false,false);
            if(menu->stage_selection.variant!=1) throw std::runtime_error("Stage alternate input failed");
            menu->stage_switched-=std::chrono::seconds(1);
            present(); capture("linux-stage-alternate.png");
            for(const auto index:menu->random_stages)
                if(menu->stages[index].id=="Gehenna" || menu->stages[index].id=="Arena_Evo" || menu->stages[index].id=="Arena_SGCS")
                    throw std::runtime_error("Random includes an excluded stage");
            menu->enter_stage_select();
            menu->confirm_stage_selection();
            const auto random_stage=menu->stage_selection.resolved;
            menu->confirm_stage_selection();
            if(menu->stage_selection.resolved!=random_stage) throw std::runtime_error("Random stage rerolled on confirmation");
            menu->training_input(VK_ESCAPE,false,true);
            if(menu->training!=Menu::TrainingView::fighters) throw std::runtime_error("Stage cancel did not return to fighter select");
            menu->training_input('A',true,false);
            if(!menu->stage_selection.random() || menu->stage_selection.resolved)
                throw std::runtime_error("Reentering stage select did not reset to Random");
            // Resolve Random to New Meridian for a reproducible render regression.
            const auto eligible=menu->random_stages;
            menu->random_stages={menu->stage_groups.front().front()};
            menu->training_input(VK_RETURN,false,false);
            menu->random_stages=eligible;
            if(!menu->practice_load.valid()) throw std::runtime_error("Confirming Random did not start the match");
            menu->practice_load.wait();
            if(advance_host() || menu->training!=Menu::TrainingView::practice || menu->practice_stage_tick!=0)
                throw std::runtime_error("Loading advanced the first stage frame before presentation");
            present();
            if(!advance_host() || menu->practice_stage_tick!=1)
                throw std::runtime_error("The first scheduled fight update did not advance the stage once");
            for(int i=1;i<120;++i) menu->practice_tick();
            present(); capture("linux-training.png");
            unsigned portrait_pixels=0;
            for(unsigned y=30;y<100;++y) for(unsigned x=80;x<125;++x) {
                const auto pixel=canvas.pixels[y*1280+x];
                const auto r=(pixel>>16)&255,g=(pixel>>8)&255,b=pixel&255;
                if(std::max({r,g,b})-std::min({r,g,b})>10) ++portrait_pixels;
            }
            if(portrait_pixels<100) throw std::runtime_error("Training portrait was obscured by its background");
            if(menu->practice_scene && !menu->practice_scene->gpu)
                throw std::runtime_error("Smoke test expected OpenGL stage rendering");
            SDL_SetWindowSize(window.get(),960,540);
            for(int i=0;i<30;++i) menu->practice_tick();
            present(); capture("linux-training-resized.png");
            menu->practice_input(VK_RETURN,false,false); present(); capture("linux-pause.png");
            if(!menu->practice_paused) throw std::runtime_error("Pause input failed");
            menu->practice_paused=false;
            for(unsigned count : {1u,2u,3u}) {
                for(unsigned side=0;side<2;++side) {
                    menu->fighters[side].assign(count,int(fighter));
                    menu->locked_colors[side].resize(count);
                    for(unsigned slot=0;slot<count;++slot) menu->locked_colors[side][slot]=slot+side;
                }
                menu->prepare_practice_bitmaps();
                menu->prepare_hud_portraits();
                menu->reset_practice();
                for(unsigned side=0;side<2;++side) {
                    menu->hud_stats[side].life=4000;
                    menu->hud_stats[side].displayed_life=5000;
                    menu->hud_stats[side].damage_trail=9000;
                    for(unsigned slot=0;slot<count;++slot)
                        menu->practice_teams[side].health[slot].reset_life(15500-slot*4000);
                }
                present();
                const auto name="linux-hud-"+std::to_string(count)+".png";
                capture(name.c_str());
            }
            std::fprintf(stderr,"Linux smoke test passed: title, menu, character select, training, and pause rendered.\n");
            return 0;
        }
        while(linux_running) {
            SDL_Event event;
            while(linux_running && SDL_PollEvent(&event)) {
                if(event.type==SDL_QUIT) linux_running=false;
                else if(event.type==SDL_KEYDOWN || event.type==SDL_KEYUP) {
                    if(auto mapped=key(event.key.keysym.sym)) window_proc(window.get(),event.type==SDL_KEYDOWN?WM_KEYDOWN:WM_KEYUP,mapped,event.key.repeat?(1L<<30):0);
                } else if(event.type==SDL_MOUSEBUTTONDOWN && event.button.button==SDL_BUTTON_LEFT)
                    window_proc(window.get(),WM_LBUTTONDOWN,0,0);
                else if(event.type==SDL_WINDOWEVENT && event.window.event==SDL_WINDOWEVENT_FOCUS_GAINED) window_proc(window.get(),WM_SETFOCUS,0,0);
                else if(event.type==SDL_WINDOWEVENT && event.window.event==SDL_WINDOWEVENT_FOCUS_LOST) window_proc(window.get(),WM_KILLFOCUS,0,0);
            }
            if(!linux_running)break;
            const auto now=Clock::now();
            if(now<deadline) { SDL_Delay(1); continue; }
            if(now-deadline>4*period) deadline=now;
            deadline+=period;
            menu->controller_frame(controllers.poll(),(SDL_GetWindowFlags(window.get())&SDL_WINDOW_INPUT_FOCUS)!=0,[&](WPARAM value){
                window_proc(window.get(),WM_KEYDOWN,value,0);window_proc(window.get(),WM_KEYUP,value,0);
            });
            const bool practicing=advance_host();
            if(!(SDL_GetWindowFlags(window.get())&SDL_WINDOW_MINIMIZED) &&
                (!practicing || render_practice_frame(Clock::now(),deadline,skipped))) present();
        }
        menu->retry_pending_progress();
        return 0;
    } catch(const std::exception& error) {
        std::fprintf(stderr,"Skullgirls: Rough Cut: %s\n",error.what()); return 1;
    }
}
#endif
