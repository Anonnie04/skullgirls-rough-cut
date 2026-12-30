    struct DialogueResources {
        skullgirls::StoryDialogue layout;
        std::map<unsigned,std::unique_ptr<Texture>> textures;
        std::map<std::pair<unsigned,unsigned>,std::unique_ptr<Texture>> fonts;
        bool japanese;
        unsigned serial=0;
        DialogueResources(const skullgirls::SpriteBytes& bytes,bool jp):layout(bytes,jp),japanese(jp){}

        // A handful of localized characters have no glyph in the selected font.
        // Supplement only those characters, preserving all of the stored metrics
        // for the rest of the line. Each extra page has the same logical grid.
        void supplement(unsigned id,const std::string& text) {
            auto& font=layout.scene.fonts.at(id);
            constexpr unsigned cell=40;
            const unsigned columns=font.width/cell,rows=font.height/cell;
            if(!columns||!rows)return;
            for(const auto cp:skullgirls::original_credits_text(text)) {
                if(cp<=32||cp>0xffff||font.glyphs.count(cp))continue;
                if(cp==0xa0&&font.glyphs.count(' ')) {
                    font.glyphs.emplace(cp,font.glyphs.at(' '));
                    continue;
                }
                const unsigned slot=extras[id]++;
                const auto page=font.pages+slot/(columns*rows);
                const unsigned x=slot%columns*cell,y=slot/columns%rows*cell;
                auto& atlas=fonts[{id,page}];
                if(!atlas) {
                    atlas=std::make_unique<Texture>();
                    atlas->width=int(font.width);atlas->height=int(font.height);
                    atlas->image=std::make_unique<Gdiplus::Bitmap>(atlas->width,atlas->height,PixelFormat32bppPARGB);
                    Gdiplus::Graphics clear(atlas->image.get());clear.Clear(Gdiplus::Color::Transparent);
                }
                const auto step=unsigned(std::clamp(font.line_height,10,32));
                const auto width=cp==0xb4?step/2:step;
                Gdiplus::Graphics dc(atlas->image.get());
                int style=Gdiplus::FontStyleRegular;
#ifdef _WIN32
                // The page has transparent pixels. LCD subpixel antialiasing
                // would leave colored edges against its eventual background.
                dc.SetTextRenderingHint(Gdiplus::TextRenderingHintAntiAliasGridFit);
                if(japanese)style=Gdiplus::FontStyleBold;
#endif
                Gdiplus::Font face(japanese?L"Meiryo":L"Arial",step*(japanese?.86f:.8f),style,Gdiplus::UnitPixel);
                Gdiplus::StringFormat format;format.SetAlignment(Gdiplus::StringAlignmentCenter);
                Gdiplus::SolidBrush brush(Gdiplus::Color(255,255,255,255));
                const wchar_t value[2]={wchar_t(cp),0};
                dc.DrawString(value,1,&face,Gdiplus::RectF(float(x),float(y),float(width)+4,36),&format,&brush);
                font.glyphs.emplace(cp,skullgirls::CombatScene::Glyph{x,y,width+4,36,page,font.top,int(width),-2});
            }
        }
        std::map<unsigned,unsigned> extras;
    };
    std::unique_ptr<DialogueResources> story_dialogue;

    void load_story_dialogue(const skullgirls::SpriteBytes& gbs,skullgirls::SpriteArchive& win) {
        const bool jp=active_language=="jp";
        if(!story_dialogue||story_dialogue->japanese!=jp) {
            auto next=std::make_unique<DialogueResources>(gbs,jp);
            load_authored_ui_assets(next->layout.scene,win,next->textures,next->fonts);
            story_dialogue=std::move(next);
        }
        story_dialogue->serial=0;
    }
    void paint_story_dialogue(Gdiplus::Graphics& dc) const {
        const auto& data=*story_dialogue;
        const auto& layout=data.layout;
        const auto& line=*story;
        const auto paint=[&](const auto& node) {
            paint_authored_controls_node(dc,node,layout.scene,data.textures,data.fonts);
        };
        paint(layout.panel(line.cinematic,line.speaker_right,line.speaker,line.text,
                           line.panel_ticks,line.speaker_ticks,line.line_ticks));
        if(line.line_ticks>=9)paint(layout.arrow(line.cinematic,line.line_ticks-9));
    }
