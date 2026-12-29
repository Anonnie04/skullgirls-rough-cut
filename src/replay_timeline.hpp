#pragma once
#include "replay_file.hpp"
#include "replay_host.hpp"
#include <map>

namespace skullgirls {
// Only this cursor belongs in rollback snapshots. The recording itself is an
// indexed side effect, like the replace/append branch in 0058A190. In
// particular, snapshots must not copy a growing recording on every frame.
struct ReplayRecordingCursor {
    std::int64_t round=-1;
    unsigned frames=0,end=0;
};
class ReplayTimeline {
public:
    struct Round {
        ReplayFile file;
        ReplayHostData host;
        unsigned end=0,frames=0;
        bool queued=false;
    };
    ReplayRecordingCursor cursor()const{return cursor_;}
    unsigned confirmed()const{return confirmed_;}
    void clear(){rounds_.clear();cursor_={};confirmed_=0;}
    void begin(unsigned frame,ReplayFile file,ReplayHostData host) {
        if(frame<confirmed_)throw std::logic_error("Replay round precedes confirmed input");
        auto found=rounds_.find(frame);
        if(found!=rounds_.end()&&found->second.queued)throw std::logic_error("Replay round is already queued");
        rounds_.insert_or_assign(frame,Round{std::move(file),std::move(host)});
        cursor_={frame,0,0};
    }
    Round* active() {
        if(cursor_.round<0||cursor_.end)return nullptr;
        auto found=rounds_.find(unsigned(cursor_.round));
        return found==rounds_.end()||found->second.queued?nullptr:&found->second;
    }
    std::array<unsigned,2> previous() {
        const auto* round=active();if(!round)return {};
        if(round->host.frames.empty())return round->host.initial.previous;
        return {round->host.frames.back().inputs[0].held,round->host.frames.back().inputs[1].held};
    }
    void append() {
        auto* round=active();if(!round)return;
        if(cursor_.frames>=1000000)throw std::runtime_error("Replay frame limit reached");
        round->file.round.frames.emplace_back();
        try{round->host.frames.emplace_back();}catch(...){round->file.round.frames.pop_back();throw;}
        ++cursor_.frames;
    }
    void abort_frame() {
        auto* round=active();if(!round||!cursor_.frames)return;
        round->file.round.frames.pop_back();round->host.frames.pop_back();--cursor_.frames;
    }
    void finish(unsigned frame) {
        auto* round=active();if(!round)return;
        if(!cursor_.frames||frame<=unsigned(cursor_.round))throw std::logic_error("Invalid replay round end");
        cursor_.end=round->end=frame;round->frames=cursor_.frames;
    }
    void restore(ReplayRecordingCursor saved,unsigned frame) {
        if(frame<confirmed_)throw std::logic_error("Cannot replace confirmed replay input");
        if(saved.round<0){rounds_.clear();cursor_=saved;return;}
        const auto at=rounds_.find(unsigned(saved.round));
        if(at==rounds_.end())throw std::logic_error("Replay rollback round is unavailable");
        auto& round=at->second;
        if(round.queued) {
            if(saved.end!=round.end||saved.frames!=round.frames)throw std::logic_error("Cannot replace a queued replay");
        }else {
            if(saved.frames>round.file.round.frames.size()||saved.frames>round.host.frames.size())throw std::logic_error("Replay rollback exceeds recorded input");
            round.file.round.frames.resize(saved.frames);round.host.frames.resize(saved.frames);
            round.end=saved.end;round.frames=saved.frames;
        }
        for(auto next=std::next(at);next!=rounds_.end();++next)if(next->second.queued)throw std::logic_error("Cannot discard a queued replay");
        rounds_.erase(std::next(at),rounds_.end());cursor_=saved;
    }
    template<class Enqueue> void confirm(unsigned frame,Enqueue enqueue) {
        confirmed_=std::max(confirmed_,frame);
        for(auto& [start,round]:rounds_)if(round.end&&round.end<=confirmed_&&!round.queued) {
            round.file.round.trailer=write_replay_host(round.host);
            // A failed enqueue leaves the complete recording available. Only
            // confirmed, settled rounds enter the caller's save/retry queue.
            enqueue(std::as_const(round.file));round.queued=true;
            round.file.round={};std::vector<ReplayHostFrame>{}.swap(round.host.frames);
        }
    }
private:
    std::map<unsigned,Round> rounds_;
    ReplayRecordingCursor cursor_;
    unsigned confirmed_=0;
};
}
