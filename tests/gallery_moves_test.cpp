#ifndef _WIN32
#define SKULLGIRLS_NO_MAIN
#endif
#include "../src/main_menu.cpp"
#include <iostream>

void check(bool value,const std::string& message){if(!value)throw std::runtime_error(message);}
struct GalleryAudioProbe final:skullgirls::AudioOutput {
    std::string intro,loop;unsigned restarts=0,stops=0;
    void ui(const std::string&)override{}void music(const std::string& a,const std::string& b)override{intro=a;loop=b;++restarts;}
    void stage_music(const std::string&,const std::string&)override{}void prepare_character(const std::string&)override{}
    skullgirls::AudioEventResult event(const std::string&,std::uint32_t,const skullgirls::FoitScriptState&,float,unsigned,const skullgirls::AudioEventNames&)override{return {};}
    void volumes(float,float,float)override{}void pause_combat(bool)override{}void stop_combat()override{}void tick()override{}
    void stop_music()override{++stops;}
};
void capture(Menu& menu,const std::string& name) {
#ifdef _WIN32
    std::filesystem::create_directories("gallery-preview");
    const CLSID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
    Gdiplus::Bitmap image(1280,720,PixelFormat32bppPARGB);
    {Gdiplus::Graphics dc(&image);if(menu.story)menu.paint_story(dc);else menu.paint_gallery(dc);}
    check(image.Save((std::filesystem::path("gallery-preview")/(name+".png")).c_str(),&png,nullptr)==Gdiplus::Ok,"Capture Gallery screen");
#endif
}
#ifdef _WIN32
int wmain(int argc,wchar_t** argv)
#else
int main(int argc,char** argv)
#endif
{
    if(argc<2)return 2;
    Gdiplus::GdiplusStartupInput init;ULONG_PTR token;Gdiplus::GdiplusStartup(&token,&init,nullptr);int result=0;
    try {
        const auto dir=std::filesystem::absolute("gallery-test")/std::to_string(Menu::Clock::now().time_since_epoch().count());
        std::filesystem::create_directories(dir);auto menu=std::make_unique<Menu>();auto& m=*menu;m.load(argv[1],dir/"preferences.ini");
        m.controls_profile=skullgirls::ControlsProfile{};m.selected=3;m.submenu=true;
        auto audio=std::make_shared<GalleryAudioProbe>();m.audio=audio;
        const auto action=std::find_if(m.options[3].begin(),m.options[3].end(),[](const auto& r){return r.keyword=="Official Art Gallery";});
        if(action==m.options[3].end()){for(const auto& r:m.options[3])std::cerr<<"Extras: "<<r.keyword<<'\n';}
        check(action!=m.options[3].end(),"Original Extras Gallery action");m.cursor=std::size_t(action-m.options[3].begin());m.activate_menu_option();
        check(m.gallery_open&&m.gallery_error.empty(),"Gallery entry: "+m.gallery_error);
        std::array<skullgirls::ControllerSample,2> pads{};
        const auto frame=[&](unsigned ticks=1){for(unsigned i=0;i<ticks;++i){m.gallery_frame(pads,true);check(m.gallery_error.empty(),m.gallery_error);}};
        const auto key=[&](unsigned vk){m.controls_key_event(vk,true);m.gallery_input(vk,false);frame();m.controls_key_event(vk,false);m.gallery_input(vk,false,false);frame();};
        const auto action_key=[&](unsigned which,unsigned side=0){return unsigned(m.controls_profile.tables.keyboard[m.controls_profile.keyboard_slots[side]][which].code);};
        const auto pulse=[&](unsigned vk){
            check(m.accept_key_down(vk,false)&&m.gallery_input(vk,false),"Gallery accepts a configured press");
            m.controls_key_event(vk,false);m.gallery_input(vk,false,false);
        };
        const auto tap=[&](unsigned vk){pulse(vk);frame();};
        frame(40);check(m.gallery_phase==Menu::GalleryPhase::browser,"Gallery waits for original intro");
        check(m.gallery_entries.size()==1111&&m.gallery_categories.size()==36,"Installed Gallery catalog and categories");
        check(std::count_if(m.gallery_entries.begin(),m.gallery_entries.end(),[](const auto& e){return !e.locked;})==64,"Fresh profile retains original unlock criteria");
        capture(m,"fresh");
        // Two devices can target the same Gallery view before it is drawn.
        // Only the image actually reached may lose its NEW marker.
        {
            const auto first=m.gallery_filtered.at(0),next=m.gallery_filtered.at(1),third=m.gallery_filtered.at(2);
            pads[1].connected=true;pads[1].instance_id=72;frame();
            tap(action_key(8));frame(12);
            check(m.gallery_phase==Menu::GalleryPhase::viewer&&!m.gallery_entries[first].unviewed,"Open the first fresh Gallery image");
            pads[1].buttons=1;pulse(action_key(8));frame(20);
            check(m.gallery_index()==1&&!m.gallery_entries[next].unviewed&&m.gallery_entries[third].unviewed,
                  "Overlapping next commands show one image and leave the unseen image new");
            const auto saved=skullgirls::read_progress_records(m.progression_file());
            check(saved.at("GalleryViewed_"+std::to_string(third/128+1))[third%128]=='0',"An unseen image stays new on disk");
            pads[1].buttons=0;frame();pads[1].buttons=1;frame();
            check(m.gallery_index()==2&&!m.gallery_entries[third].unviewed,"A fresh P2 press advances again");
            pads[1].buttons=0;frame();pads[1].buttons=(1u<<6)|1u;
            pulse(action_key(14));pulse(action_key(8));frame();
            check(m.gallery_index()==1,"Overlapping Start and accept chords go back one image");
            pads[1].buttons=0;frame();pads[1].buttons=1u<<6;tap(action_key(14));
            check(!m.gallery_info,"Overlapping Start presses toggle information once");
            pads[1].buttons=0;frame();tap(action_key(9));frame(50);
            check(m.gallery_phase==Menu::GalleryPhase::browser,"Viewer returns to browser");
            pads[1].buttons=1u<<14;tap(action_key(3));
            check(m.gallery_index()==2,"Overlapping Right presses move the browser once");
            pads[1].buttons=0;frame();tap(action_key(14));frame(10);
            pads[1].buttons=1u<<12;tap(action_key(1));
            check(m.gallery_bgm.dialog_open&&m.gallery_bgm_cursor==1,"Overlapping Down presses select the next BGM once");
            pads[1].buttons=0;frame();pads[1].buttons=1;tap(action_key(1));frame(5);
            check(m.gallery_bgm_cursor==2&&!audio->restarts&&!audio->stops,"A second player cannot start an unseen BGM row");
            pads[1]={};frame();tap(action_key(9));frame(10);
        }
        bool tested_lock=false;
        for(unsigned category=0;category<m.gallery_categories.size()&&!tested_lock;++category) {
            m.gallery_set_category(category);
            for(unsigned i=0;i<m.gallery_filtered.size()&&i<15;++i)if(m.gallery_entries[m.gallery_filtered[i]].locked) {
                m.gallery_selection={int(i),int(i/5)+1,1};key(action_key(8));
                check(m.gallery_phase==Menu::GalleryPhase::browser&&!m.story,"Locked Gallery entries cannot open");tested_lock=true;break;
            }
        }
        check(tested_lock,"Locked entry exercised");m.close_gallery();
        // Keep the unlocked browser captures independent of the fresh-profile views.
        std::filesystem::rename(m.progression_file(),dir/"fresh-views.ini");
        skullgirls::merge_progress_records(m.progression_file(),{{"GalleryTroll","C"},{"UnknownFutureRecord","keep"}});
        m.activate_menu_option();check(m.gallery_error.empty(),m.gallery_error);frame(40);
        check(std::none_of(m.gallery_entries.begin(),m.gallery_entries.end(),[](const auto& e){return e.locked;}),"Troll completion unlocks installed Gallery");
        std::set<std::size_t> categorized;
        for(unsigned category=0;category<m.gallery_categories.size();++category) {
            m.gallery_set_category(category);categorized.insert(m.gallery_filtered.begin(),m.gallery_filtered.end());
            const auto thumbnails=std::distance(m.gallery_browser.textures.lower_bound(Menu::gallery_dynamic_texture),m.gallery_browser.textures.lower_bound(Menu::gallery_dynamic_texture+15));
            check(thumbnails<=15,"Gallery holds at most fifteen thumbnails");
            check(m.gallery_browser.textures.count(m.gallery_browser.ui->scene.texture_names.at("Textures/ArtGallery/art_frame01.png"))&&
                m.gallery_browser.textures.count(m.gallery_browser.ui->scene.texture_names.at("Textures/ArtGallery/art_frame_highlight01.png")),"Refreshing thumbnails preserves authored frames and selector artwork");
            for(const auto index:m.gallery_filtered)check(index<m.gallery_entries.size(),"Category has valid canonical indices");
        }
        std::cout<<m.gallery_categories.size()<<" categories; "<<categorized.size()<<" categorized entries\n";
        m.gallery_set_category(0);key(action_key(13));frame(44);check(m.gallery_category==1,"Configured HK reaches next category");
        key(action_key(10));frame(44);check(m.gallery_category==0,"Configured HP reaches previous category");
        // Both logical players, configured keyboard bindings, native direction
        // repeat and focus/reconnect guards reach the actual Gallery consumer.
        const auto old_right=action_key(3);const auto bank=m.controls_profile.keyboard_slots[0];
        m.controls_profile.tables.keyboard[bank][3]=m.controls_profile.tables.keyboard[bank][7]={false,'Q'};
        key(old_right);check(m.gallery_selection.cursor==0,"Removed direction binding cannot move Gallery");
        key('Q');check(m.gallery_selection.cursor==1,"Configured direction moves Gallery");
        tap('Q');tap('Q');check(m.gallery_selection.cursor==3,"Each remapped tap between polls moves once");
        tap(action_key(2));tap(action_key(2));
        m.controls_profile.tables.keyboard[bank][3]=m.controls_profile.tables.keyboard[bank][7]={false,int(old_right)};
        pads[1].connected=true;pads[1].instance_id=72;frame();pads[1].buttons=1u<<14;frame();pads[1].buttons=0;frame();
        check(m.gallery_selection.cursor==2,"Player-two controller moves Gallery");
        pads[1].buttons=1u<<14;m.gallery_frame(pads,false);frame(40);check(m.gallery_selection.cursor==2,"Focus regain requires neutral controller");
        pads[1].buttons=0;frame();pads[1].buttons=1u<<13;frame();pads[1].buttons=0;frame();check(m.gallery_selection.cursor==1,"Rearmed controller resumes Gallery input");
        m.gallery_set_category(0);m.controls_key_event(old_right,true);frame();check(m.gallery_selection.cursor==1,"Held direction starts once");
        frame(30);check(m.gallery_selection.cursor==1,"Gallery waits thirty frames before direction repeat");frame(5);check(m.gallery_selection.cursor==2,"Gallery repeats every five frames after delay");
        m.controls_key_event(old_right,false);frame();m.gallery_set_category(0);
        capture(m,"unlocked");
        {
            auto short_audio=std::make_shared<GalleryAudioProbe>();m.audio=short_audio;
            pads[1].buttons=1;tap(action_key(14));frame(10);
            check(m.gallery_bgm.dialog_open&&!short_audio->restarts,"Short Start opens BGM without consuming P2 accept");
            pads[1].buttons=0;frame();tap(action_key(1));
            check(m.gallery_bgm_cursor==1,"Short Down selects the next BGM");
            tap(action_key(8));tap(action_key(8));
            check(short_audio->restarts==2&&short_audio->stops==2&&!short_audio->loop.empty()&&short_audio->loop!="blankmusic",
                  "Consecutive accept taps restart BGM once each");
            pulse(action_key(8));pulse(action_key(11,1));pads[1].buttons=1;frame(20);
            check(short_audio->restarts==3&&short_audio->stops==3,"Two keyboard taps and a held pad share one BGM restart");
            pads[1].buttons=0;frame();pulse(action_key(8));m.gallery_frame(pads,false);frame();
            pulse(VK_ESCAPE);m.release_practice_inputs();frame(10);
            check(short_audio->restarts==3&&short_audio->stops==3&&m.gallery_bgm.dialog_open,
                  "Focus loss discards pending accept and Escape even if focus returns before the next poll");
            tap(action_key(9));frame(10);
            check(!m.gallery_bgm.dialog_open&&m.gallery_phase==Menu::GalleryPhase::browser,"Short cancel closes only BGM");
            m.audio=audio;
        }
        const auto choose=[&](std::size_t canonical){
            bool found=false;for(unsigned c=0;c<m.gallery_categories.size()&&!found;++c) {
                auto indices=skullgirls::original_gallery_category(m.gallery_entries,m.gallery_categories[c]);
                const auto at=std::find(indices.begin(),indices.end(),canonical);if(at==indices.end())continue;
                m.gallery_set_category(c);const auto i=int(at-indices.begin());const int maxscroll=1+std::max(0,(int(indices.size())-15+4)/5);
                m.gallery_selection.scroll=std::min(maxscroll,i/5+1);m.gallery_selection.cursor=i-(m.gallery_selection.scroll-1)*5;m.gallery_selection.row=m.gallery_selection.cursor/5+1;
                m.gallery_refresh_thumbnails();found=true;
            }check(found,"Entry has a browser category");
        };
        const auto image=std::find_if(m.gallery_entries.begin(),m.gallery_entries.end(),[](const auto& e){return e.type==1&&e.index>=1024;});
        check(image!=m.gallery_entries.end(),"Extended-range texture exists");const auto image_index=std::size_t(image-m.gallery_entries.begin());choose(image_index);
        key(action_key(8));frame(20);check(m.gallery_phase==Menu::GalleryPhase::viewer&&!m.gallery_entries[image_index].unviewed,"Texture opens and marks canonical entry viewed");
        capture(m,"viewer");const auto before=m.gallery_geometry;
        m.controls_key_event(action_key(13),true);frame(8);m.controls_key_event(action_key(13),false);frame();
        check(m.gallery_geometry.width>before.width,"Held configured HK zooms image");
        m.controls_key_event(action_key(3),true);frame(10);m.controls_key_event(action_key(3),false);frame();
        check(m.gallery_geometry.x!=before.x,"Configured direction pans image");capture(m,"zoomed");
        key(action_key(14));check(!m.gallery_info,"Start toggles viewer information");key(action_key(14));
        tap(action_key(14));check(!m.gallery_info,"Short Start hides viewer information");
        tap(action_key(14));check(m.gallery_info,"Second short Start restores viewer information");
        key(action_key(8));check(m.gallery_phase==Menu::GalleryPhase::viewer,"Viewer cycles through unlocked textures");
        key(VK_ESCAPE);frame(50);check(m.gallery_phase==Menu::GalleryPhase::browser,"Viewer returns through original exit/intro clips");
        const auto before_open=audio->restarts;
        pads[1].buttons=1;key(action_key(14));frame(10);
        check(m.gallery_bgm.dialog_open&&!m.gallery_bgm_closing,"Start opens authored BGM options");
        check(audio->stops==0&&audio->restarts==before_open,"P2 confirm held from opening cannot start the first track");
        pads[1].buttons=0;frame();capture(m,"bgm");
        skullgirls::SpriteArchive music(m.game_data/"music-win.gfs");std::set<std::string> music_assets;
        for(unsigned i=0;i<m.gallery_bgm_rows.size();++i){
            m.gallery_bgm_cursor=i;key(action_key(8));check(!audio->intro.empty()&&!audio->loop.empty(),"BGM selection reaches existing audio pair");
            for(const auto& name:{audio->intro,audio->loop})if(music_assets.insert(name).second) {
                const auto wave=skullgirls::read_audio_wave(music.read("music/"+name+".wav"));check(wave.sample_rate&&wave.channels&&wave.frames,"BGM pair resolves a valid installed wave");
            }
        }
        check(audio->stops==49,"All forty-nine BGM callbacks stop and restart playback");
        const auto prior_starts=audio->restarts;
        const auto p1=action_key(8),p2=action_key(11,1);
        check(p1&&p2&&p1!=p2,"Independent Gallery confirmation bindings");
        m.controls_key_event(p1,true);m.controls_key_event(p2,true);frame(20);
        check(audio->stops==50&&audio->restarts==prior_starts+1,"Simultaneous held confirms restart a shared track once");
        m.controls_key_event(p1,false);m.controls_key_event(p2,false);frame();
        key(p2);
        check(audio->stops==51&&audio->restarts==prior_starts+2,"Later deliberate P2 confirmation restarts the track");
        const auto selected_intro=audio->intro,selected_loop=audio->loop;key(VK_ESCAPE);frame(10);check(!m.gallery_bgm.dialog_open,"BGM cancel returns to Gallery");
        pads[1].buttons=2;key(action_key(14));frame(10);
        check(m.gallery_bgm.dialog_open&&!m.gallery_bgm_closing,"P2 cancel held from opening cannot dismiss the BGM dialog");
        pads[1].buttons=0;frame();pads[1].buttons=2;frame();pads[1].buttons=0;frame(10);
        check(!m.gallery_bgm.dialog_open&&m.gallery_phase==Menu::GalleryPhase::browser,"A fresh P2 cancel dismisses only the BGM dialog");
        const auto movie=std::find_if(m.gallery_entries.begin(),m.gallery_entries.end(),[](const auto& e){return e.path=="arcade/story/hatworks.ini";});
        check(movie!=m.gallery_entries.end(),"Hatworks movie is in catalog");choose(std::size_t(movie-m.gallery_entries.begin()));
        const auto selected_category=m.gallery_category;const auto selected_cursor=m.gallery_selection;key(action_key(8));frame(12);
        check(m.story&&m.story->source==skullgirls::StoryPlayback::Source::gallery&&m.gallery_phase==Menu::GalleryPhase::movie,"Gallery movie hands off after outro");
        for(unsigned i=0;i<45;++i)m.story_tick();capture(m,"movie");
        const auto before_return=audio->restarts;
        for(unsigned i=0;m.story&&i<200;++i)m.story_tick();
        check(!m.story&&m.gallery_phase==Menu::GalleryPhase::entering,"Movie completion resumes browser");frame(40);
        check(m.gallery_category==selected_category&&m.gallery_selection.cursor==selected_cursor.cursor&&m.gallery_selection.scroll==selected_cursor.scroll,"Movie return preserves category and cursor");
        check(audio->intro==selected_intro&&audio->loop==selected_loop,"Movie return restores selected BGM");
        check(audio->restarts==before_return+1,"Movie return starts only the selected Gallery track");
        key(action_key(8));frame(12);
        check(m.story&&m.gallery_phase==Menu::GalleryPhase::movie,"Replay Gallery movie for early exit");
        const auto before_cancel=audio->restarts;
        m.story_input(VK_ESCAPE,false);frame(40);
        check(!m.story&&audio->restarts==before_cancel+1&&audio->intro==selected_intro&&audio->loop==selected_loop,
              "Cancel returns directly to Gallery music without briefly starting the main menu");
        const auto saved=skullgirls::read_progress_records(m.progression_file());
        check(saved.at("GalleryViewed_9")[image_index%128]=='1'&&saved.at("UnknownFutureRecord")=="keep"&&!saved.count("StoryFilia"),"Gallery extension saves without awarding Story completion");
        capture(m,"movie-return");key(VK_ESCAPE);frame(22);check(!m.gallery_open&&m.selected==3,"Gallery exit returns to Extras");
        check(audio->restarts==before_cancel+2&&audio->intro=="menu_intro"&&audio->loop=="menu_loop",
              "Leaving Gallery starts the main menu once");
        m.activate_menu_option();frame(40);check(!m.gallery_entries[image_index].unviewed,"Viewed entry beyond 1024 survives reopening");
        // Simulate a movie disappearing between browsing and playback.
        const auto library=m.game_data;
        const auto missing=dir/"unavailable";
        const auto movie_slot=std::size_t(std::find_if(m.gallery_entries.begin(),m.gallery_entries.end(),
            [](const auto& e){return e.path=="arcade/story/hatworks.ini";})-m.gallery_entries.begin());
        const auto broken_movie=[&](bool on_return) {
            choose(movie_slot);
            const auto music_before=audio->restarts;
            key(action_key(8));
            if(on_return) {
                frame(12);
                check(m.story&&m.gallery_phase==Menu::GalleryPhase::movie,"Open Gallery movie before return failure");
            }
            m.game_data=missing;
            if(on_return)m.story_input(VK_ESCAPE,false);
            else for(unsigned i=0;i<12;++i)m.gallery_frame(pads,true);
            m.game_data=library;
            check(!m.story&&!m.gallery_error.empty()&&m.gallery_open&&m.gallery_phase!=Menu::GalleryPhase::movie,
                  "A missing movie or thumbnail archive leaves a visible, dismissible Gallery error");
            check(audio->restarts==music_before,"Loading failure cannot restart music");
            capture(m,on_return?"thumbnail-error":"movie-error");
            check(m.gallery_input(VK_ESCAPE,false),"Gallery accepts Escape after an archive failure");
            m.gallery_frame(pads,true);
            check(!m.gallery_open&&audio->restarts==music_before+1&&audio->intro=="menu_intro",
                  "A single Escape returns to Extras with one menu track");
            m.activate_menu_option();frame(40);
            check(m.gallery_phase==Menu::GalleryPhase::browser&&m.gallery_error.empty(),"Reopen the restored Gallery");
        };
        broken_movie(false);
        broken_movie(true);
        const auto backup=dir/"saved-progress.ini";std::filesystem::rename(m.progression_file(),backup);std::filesystem::create_directory(m.progression_file());
        m.gallery_mark_viewed(0);check(m.progression_save_failed&&!m.progression_pending.empty(),"Failed Gallery save retains pending viewed changes");
        const auto pending=m.progression_pending;
        m.submenu=false;m.selected=0;
        m.front_menu_input('A');
        check(std::wstring(m.front_menu_caption()).find(L"unavailable")!=std::wstring::npos,"An unavailable action stays visible during save failure");
        m.front_menu_input(VK_ESCAPE);m.front_menu_input(VK_ESCAPE);
        check(m.exit_prompt&&std::wstring(m.front_menu_caption())==L"Exit Skullgirls?","Pending progress cannot hide an active exit confirmation");
        m.front_menu_input(VK_ESCAPE);
        check(!m.exit_prompt&&std::wstring(m.front_menu_caption()).find(L"could not be saved")!=std::wstring::npos&&
              m.progression_pending==pending,"Cancel restores the warning without losing pending progress");
        m.submenu=true;m.selected=3;
        std::filesystem::remove(m.progression_file());std::filesystem::rename(backup,m.progression_file());m.persist_progression();
        check(!m.progression_save_failed&&m.progression_pending.empty()&&skullgirls::read_progress_records(m.progression_file()).at("UnknownFutureRecord")=="keep","Gallery retry merges viewed changes without losing prior records");
        // Exercise every installed thumbnail page and full-size texture through
        // the actual loader, one image at a time, retaining bounded residency.
        unsigned pages=0,images=0,large_images=0;
        for(unsigned c=0;c<m.gallery_categories.size();++c) {
            m.gallery_set_category(c);
            for(std::size_t first=0;first<m.gallery_filtered.size();first+=15) {
                m.gallery_selection={0,1,int(first/5+1)};m.gallery_refresh_thumbnails();++pages;
            }
        }
        for(std::size_t i=0;i<m.gallery_entries.size();++i)if(m.gallery_entries[i].type==1) {
            m.gallery_filtered={i};m.gallery_selection={};m.gallery_phase=Menu::GalleryPhase::viewer;m.gallery_open_selected();
            check(m.gallery_geometry.width>0&&m.gallery_geometry.height>0&&m.gallery_geometry.width<=1129&&m.gallery_geometry.height<=636,"Installed full-size Gallery image fits viewport");++images;
            if(m.gallery_viewer.textures.at(Menu::gallery_dynamic_texture)->width>4096||m.gallery_viewer.textures.at(Menu::gallery_dynamic_texture)->height>4096) {
                ++large_images;check(m.gallery_geometry.max_zoom==4,"Large Gallery image retains original dimensions and four-times zoom limit");
            }
            const auto before=m.gallery_index();m.gallery_cycle_image(true);m.gallery_cycle_image(false);check(m.gallery_index()==before,"A one-image category does not wrap or change selection");
        }
        check(images==930,"All installed Gallery textures load");
        check(large_images==2,"Both Gallery textures above the old 4096 limit load");
        std::cout<<images<<" full-size images ("<<large_images<<" above 4096); "<<pages<<" thumbnail pages; "<<music_assets.size()<<" original audio assets passed\n";
        m.close_gallery();
        std::cout<<"Gallery browser, viewer, viewed persistence, BGM and movie return passed\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';result=1;}
    Gdiplus::GdiplusShutdown(token);return result;
}
