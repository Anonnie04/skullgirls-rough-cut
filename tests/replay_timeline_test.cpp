#include "replay_timeline.hpp"
#include <iostream>

void check(bool value,const char* message){if(!value)throw std::runtime_error(message);}
int main(){try{
    skullgirls::ReplayTimeline timeline;std::vector<skullgirls::ReplayFile> queued;
    const auto queue=[&](const auto& file){queued.push_back(file);};
    const auto append=[&](unsigned input){timeline.append();auto& r=*timeline.active();r.host.frames.back().inputs[0].held=input;r.file.round.frames.back().random[0]=input;};
    skullgirls::ReplayHostData setup;setup.initial.previous={7,9};
    timeline.begin(0,{},setup);check(timeline.previous()[0]==7,"Initial previous input");
    append(1);const auto before=timeline.cursor();append(2);timeline.finish(2);
    timeline.confirm(1,queue);check(queued.empty(),"Predicted settlement is never queued");
    timeline.begin(2,{},{});append(3);
    timeline.restore(before,1);check(timeline.active()&&timeline.previous()[0]==1,"Rollback crosses a predicted round boundary");
    append(4);timeline.finish(3);const auto settled=timeline.cursor();
    bool failed=false;try{timeline.confirm(3,[](const auto&){throw std::runtime_error("queue unavailable");});}catch(const std::runtime_error&){failed=true;}
    check(failed&&queued.empty(),"Failed enqueue retains a confirmed round");
    timeline.confirm(3,queue);timeline.confirm(4,queue);
    check(queued.size()==1&&queued[0].round.frames.size()==2&&queued[0].round.frames[1].random[0]==4,"Corrected round is queued exactly once");
    check(skullgirls::read_replay_host(queued[0].round.trailer,2)->frames[1].inputs[0].held==4,"Host trailer contains corrected input");
    timeline.restore(settled,4);check(!timeline.active(),"Restoring a confirmed results state cannot resume recording");
    timeline.begin(4,{},{});append(8);const auto next=timeline.cursor();append(16);timeline.abort_frame();
    check(timeline.cursor().frames==next.frames&&timeline.previous()[0]==8,"Aborted tick leaves no frame");
    failed=false;try{timeline.restore(before,1);}catch(const std::logic_error&){failed=true;}
    check(failed,"Rollback cannot overwrite confirmed input");
    timeline.finish(6);timeline.confirm(5,queue);check(queued.size()==1,"Second round waits for its own confirmation");
    timeline.confirm(6,queue);check(queued.size()==2,"Second confirmed round is saved independently");
    timeline.clear();check(timeline.cursor().round<0&&timeline.confirmed()==0,"New session clears the timeline");
    std::cout<<"Indexed replay rollback, round boundaries, confirmation, retry and release pass\n";
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
