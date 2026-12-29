#pragma once
#include "original_replay_controls.hpp"
#include <algorithm>
#include <memory>
#include <utility>

namespace skullgirls {
// Host snapshot storage for the original replay actions. Snapshot is supplied
// by the existing simulation/rollback implementation; this layer never stores
// native pointers or invents a second serialization of fighter state.
template<class Snapshot> class ReplayCheckpoints {
public:
    enum class Notice {none,begin_takeover,restart_takeover,clear_takeover};
    struct Entry {
        int cursor=0;
        std::array<std::uint32_t,2> random{};
        std::size_t next_checkpoint=0;
        int checkpoint_ticks=-1;
        std::shared_ptr<const Snapshot> state;
    };
    std::vector<Entry> checkpoints;
    std::optional<Entry> takeover;
    std::size_t next_checkpoint=0;

    void clear_checkpoints() {checkpoints.clear();next_checkpoint=0;}
    void clear() {clear_checkpoints();takeover.reset();}

    // 005BEBF0 retains later entries after a rewind and overwrites them as
    // capture advances. A failed capture changes neither slot nor cursor.
    template<class Capture> bool capture(bool take,int cursor,const std::array<std::uint32_t,2>& random,
            const OriginalReplayControls& controls,Capture&& save) {
        auto state=save();if(!state)return false;
        Entry entry{cursor,random,next_checkpoint,controls.checkpoint_ticks,std::move(state)};
        if(take)takeover=std::move(entry);
        else {
            next_checkpoint=std::min(next_checkpoint,checkpoints.size());entry.next_checkpoint=next_checkpoint+1;
            if(next_checkpoint==checkpoints.size())checkpoints.push_back(std::move(entry));
            else checkpoints[next_checkpoint]=std::move(entry);
            ++next_checkpoint;
        }
        return true;
    }
    template<class Restore> bool restore(const Entry* entry,int& cursor,std::array<std::uint32_t,2>& random,
            OriginalReplayControls& controls,Restore&& load) {
        if(!entry||!entry->state)return false;
        load(*entry->state);cursor=entry->cursor;random=entry->random;
        next_checkpoint=entry->next_checkpoint;controls.checkpoint_ticks=entry->checkpoint_ticks;return true;
    }
    // 005BEE20 subtracts distance plus one, then clamps at the first saved
    // checkpoint. It does not choose a checkpoint by wall-clock time.
    template<class Restore> bool back(unsigned distance,int& cursor,std::array<std::uint32_t,2>& random,
            OriginalReplayControls& controls,Restore&& load) {
        const auto index=next_checkpoint>distance?next_checkpoint-distance-1:0;
        return restore(index<checkpoints.size()?&checkpoints[index]:nullptr,cursor,random,controls,std::forward<Restore>(load));
    }
    // 005A3D40 processes checkpoint work before takeover work, then clears
    // the two requests. Rendering its brief status flash remains the caller's
    // responsibility; the returned notice selects that presentation.
    template<class Capture,class Restore> Notice apply(int& cursor,std::array<std::uint32_t,2>& random,
            OriginalReplayControls& controls,Capture&& save,Restore&& load) {
        if(controls.checkpoint_action==1)capture(false,cursor,random,controls,save);
        else if(controls.checkpoint_action==2)back(1,cursor,random,controls,load);
        else if(controls.checkpoint_action==3)back(5,cursor,random,controls,load);
        auto notice=Notice::none;
        if(controls.takeover_action==1) {
            if(takeover) {restore(&*takeover,cursor,random,controls,load);notice=Notice::restart_takeover;}
            else {capture(true,cursor,random,controls,save);notice=Notice::begin_takeover;}
            controls.takeover_ticks=2232;
        }else if(controls.takeover_action==2) {
            restore(takeover?&*takeover:nullptr,cursor,random,controls,load);
            takeover.reset();controls.takeover_ticks=0;notice=Notice::clear_takeover;
        }
        controls.has_takeover=takeover.has_value();controls.checkpoint_action=controls.takeover_action=0;
        return notice;
    }
};
} // namespace skullgirls
