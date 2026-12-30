// Optional full layout sweep. Navigate story scripts without fighting or
// awarding progress. Load the large shot textures only for the sample images.
void audit_dialogue(Menu& menu) {
 using namespace skullgirls;
 SpriteArchive core(menu.game_data/"core.gfs");
 for(const std::string language:{"English","Japanese","German","Spanish","French","Italian","Portuguese"}) {
  menu.audio_preferences.original_settings["OPT_STR_GAME_LANGUAGE"]=language;
  menu.load_settings_localization(core);
  const auto lang=menu.active_language;
  check(lang==settings_language_code(language,"en"),"Language "+language);
  unsigned total=0,cine=0,left=0,right=0,symbols=0,scaled=0,knocks=0;
  for(const auto& c:story_characters) {
   menu.begin_story(c.id);
   auto& story=*menu.story;
   auto& data=*menu.story_dialogue;
   auto& layout=data.layout;
   unsigned ticks=0;
   while(story.phase!=StoryPlayback::Phase::complete&&++ticks<=1000000) {
    if(story.phase!=StoryPlayback::Phase::scene){story.advance();continue;}
    if(story.text.empty()){story.tick();continue;}
    ++total;cine+=story.cinematic;
    const auto place=lang+" "+story.character_id+" "+std::to_string(story.line_serial);
    check(story.dialogue && story.line_ticks==0,"Caption start "+place);
    if(!story.speaker.empty()){if(story.speaker_right)++right;else ++left;}
    const bool knock=story.text_key=="Marie_Flashback4_0"||story.text_key=="Marie_Flashback4_10";
    if(knock) {
     ++knocks;
     if(lang=="de")check(story.text==(story.text_key=="Marie_Flashback4_0"?"[Klopf, klopf]":"[Klopf, klopf, klopf]"),
                          "Missing translated knock "+place);
    }
    data.supplement(layout.body_font,story.text);
    data.supplement(layout.header_font,story.speaker);
    const auto frame=layout.panel(story.cinematic,story.speaker_right,story.speaker,story.text,9,9,9);
    const auto arrow=layout.arrow(story.cinematic,0);
    unsigned labels=0;
    const auto visit=[&](auto&& self,const auto& n,float x,float y)->void {
     const auto& t=n.transform;
     if(t.opacity<=0)return;
     x+=t.x-t.pivot_x;y+=t.y-t.pivot_y;
     if(n.font) {
      ++labels;
      const bool title=n.font==layout.header_font;
      check(n.text==(title?story.speaker:story.text)&&!n.text.empty(),"Caption contents "+place);
      if(title)check((x>=640.f)==story.speaker_right,"Header side "+place);
      else if(n.text_scale_x<1)++scaled;
      const auto& font=layout.scene.fonts.at(n.font);
      const auto text=original_credits_text(n.text);
      const auto tokens=original_credits_tokens(font,text);
      const auto quads=original_ui_glyphs(n,font,text);
      const auto count=std::count_if(tokens.begin(),tokens.end(),[](auto k){return k.named||k.code>32;});
      check(std::size_t(count)==quads.size(),"Truncated caption "+place);
      check(std::count(text.begin(),text.end(),U'?')==std::count_if(tokens.begin(),tokens.end(),
            [](auto k){return !k.named&&k.code=='?';}),"Substituted question mark "+place);
      for(const auto& token:tokens)if(token.named&&(token.code>>16)==0x686e)++symbols;
      for(const auto& q:quads) {
       const auto& g=*q.glyph;
       check(data.fonts.count({n.font,g.page})!=0,"Missing atlas "+place);
       const float last_x=x+q.x+q.width,last_y=y+q.y+q.height;
       check(x+q.x>=0 && y+q.y>=0 && last_x<=1280 && last_y<=720,"Offscreen caption "+place);
       if(!title)check(last_x<arrow.transform.x || last_y<arrow.transform.y,"Arrow overlap "+place);
      }
     }
     for(const auto& child:n.children)self(self,child,x,y);
    };
    visit(visit,frame,0,0);
    check(labels==1+unsigned(!story.speaker.empty()),"Extra label "+place);
#ifdef _WIN32
    const auto serial=story.line_serial;
    const bool neutral=story.text_key=="Marie_Fight3_Intro_180"||story.text_key=="Marie_Fight3_Intro_190";
    if(neutral || (story.character_id=="filia" && (serial==1||serial==2||serial==49)) ||
       (story.character_id=="marie" && (knock||serial==255||serial==542||serial==671)) ||
       story.text.rfind("{hn",0)==0) {
     menu.story_update_assets();
     for(int i=0;i<9;++i)story.tick();
     menu.story_update_assets();
     check(story.line_serial==serial && story.line_ticks==9,"Fade interrupted "+place);
     if(neutral)check(menu.story_art.at(story.portraits[1])->bitmap,"Missing Peacock after shadow "+place);
     snapshot(menu,lang+"-"+story.character_id+"-"+std::to_string(serial));
    }
#endif
    story.advance();
   }
   check(ticks<=1000000,"Dialogue traversal stalled");
   menu.leave_story();
  }
  std::cout<<"DIALOGUE "<<lang<<" "<<total<<" "<<cine<<" "<<left<<" "<<right<<" "
           <<symbols<<" "<<knocks<<" "<<scaled<<std::endl;
  check(total==3707 && cine==844 && left==1854 && right==1850 && symbols==28 && knocks==2,
        "Story dialogue coverage "+lang);
 }
}
