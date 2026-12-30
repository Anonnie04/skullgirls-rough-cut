#pragma once
#include "foit_script.hpp"
#include <functional>
#include <string_view>

namespace skullgirls {
// A live view of one engine sprite. Lua retains handles, never these pointers.
struct AiSprite {
    std::string name;
    FoitScriptState state;
    std::array<float,0xb1> defaults{};
    float x=0,y=0;
    std::uint64_t id=0,hit_id=0,last_attacker=0;
    unsigned hit_stun=0,hit_type=0;
    std::vector<std::uint32_t> tags,assist_tags;
    std::vector<AiSprite> children;
};
struct AiFrame {
    std::array<std::optional<AiSprite>,6> characters;
    float width=3750,height=2000,floor=0;
    int difficulty=3;
};
struct AiInput { unsigned held=0,pressed=0; };
struct AiWrite {std::uint64_t id=0;unsigned slot=0;float value=0;bool bit=false;};
struct LessonProgress {
    struct Row {
        std::string text;
        int count=0,goal=0;
        bool done=false;
        std::string argument;
    };
    struct Fade {
        float progress=0;
        bool reverse=false;
        unsigned alpha=255;
        // 0056CDB0 staggers 21 rows of diamonds along the wipe.
        float scale(unsigned row) const {
            const float offset=float(reverse?20-row:row)*0.0325f;
            const float value=(progress-offset)/0.35000002f;
            return value<0?0:value>1?1:value;
        }
    } fade;
    std::vector<Row> rows;
    // Two sections can have identical instructions. Only ClearAll
    // replaces the list. A retry resets checks on the existing rows.
    unsigned list_generation=0;
    std::string explanation,details;
    bool explaining=false,disabled=false,finished=false;
    unsigned checkpoint=0,restore=0;
    unsigned first=0,max_rows=10,input_display=0;
    std::array<bool,2> blocking{true,true};
    // getChar indices rotate when a reserve tags in. Keep restrictions
    // with the stable entity ID, including independently controlled children.
    std::map<std::uint64_t,MoveCategories> forbidden;
    const MoveCategories& locks(std::uint64_t id) const {
        static const MoveCategories empty;
        const auto it=forbidden.find(id);
        return it==forbidden.end()?empty:it->second;
    }
};
class OriginalAi {
public:
    struct Saved;
    using Snapshot=std::shared_ptr<const Saved>;
    using Reader=std::function<SpriteBytes(const std::string&)>;
    explicit OriginalAi(Reader reader,std::uint32_t seed=1);
    ~OriginalAi();
    OriginalAi(const OriginalAi&)=delete;
    OriginalAi& operator=(const OriginalAi&)=delete;
    AiInput tick(const AiFrame& frame);
    // 00532D70 consumes the same match RNG as authored move scripts.
    AiInput tick(const AiFrame& frame,std::uint32_t& shared_random);
    void reset(std::uint32_t seed=1);
    void load_lesson(const std::string& path);
    LessonProgress& lesson();
    bool lesson_checkpoint_live(unsigned id) const;
    Snapshot save() const;
    void restore(const Snapshot& snapshot);
    const std::string& error() const;
    const std::string& diagnostic() const;
    const std::vector<std::string>& modules() const;
    const std::vector<std::string>& patches() const;
    const std::vector<AiWrite>& writes() const;
    // Tests can exercise the recovered engine API without redistributing scripts.
    void load(const std::string& script,const std::string& name="AI probe");
    static std::uint32_t hash(std::string_view text);
private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};
}
