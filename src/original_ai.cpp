#include "original_ai.hpp"
#include "original_ai_patches.hpp"
extern "C" {
#include "lua.h"
#include "lauxlib.h"
#include "lualib.h"
}
#include <algorithm>
#include <atomic>
#include <cctype>
#include <cstddef>
#include <cstring>
#include <deque>
#include <map>
#include <stdexcept>
#include <unordered_map>

namespace skullgirls {
std::uint32_t OriginalAi::hash(std::string_view text) {
    std::uint32_t value=5381;
    for(unsigned char ch:text)value=value*33u^unsigned(std::toupper(ch));
    return value;
}
namespace {
std::string lower(std::string text) {
    for(auto& c:text)c=char(std::tolower(static_cast<unsigned char>(c)));
    return text;
}
const std::map<std::string,unsigned> fields={
#include "original_ai_fields.inc"
};
unsigned direction_mask(int direction,bool right) {
    constexpr unsigned masks[]={2,6,4,5,1,9,8,10,0};
    unsigned mask=direction>=0&&direction<9?masks[direction]:0;
    if(!right)mask=(mask&12)|((mask&1)<<1)|((mask&2)>>1);
    return mask;
}
}
struct OriginalAi::Impl {
    struct Allocation {
        std::unique_ptr<std::max_align_t[]> data;
        std::size_t capacity=0,size=0;
        bool active=false;
    };
    std::vector<Allocation> allocations;
    std::unordered_map<void*,std::size_t> allocation_index;
    std::multimap<std::size_t,std::size_t> free_blocks;
    std::size_t allocated=0;
    inline static std::atomic<std::uint64_t> next_identity{1};
    const std::uint64_t identity=next_identity++;
    static void* allocate(void* user,void* pointer,std::size_t,std::size_t size) noexcept {
        auto& p=*static_cast<Impl*>(user);
        try {
            std::size_t old=p.allocations.size();
            if(pointer){auto it=p.allocation_index.find(pointer);if(it==p.allocation_index.end())return nullptr;old=it->second;}
            if(!size){if(old<p.allocations.size()){p.allocations[old].active=false;p.free_blocks.emplace(p.allocations[old].capacity,old);}return nullptr;}
            if(old<p.allocations.size()&&size<=p.allocations[old].capacity){p.allocations[old].size=size;return pointer;}
            const auto old_size=old<p.allocations.size()?p.allocations[old].size:0;
            std::size_t best=p.allocations.size();
            auto available=p.free_blocks.lower_bound(size);
            if(available!=p.free_blocks.end()){best=available->second;p.free_blocks.erase(available);}
            if(best==p.allocations.size()) {
                constexpr std::size_t limit=64*1024*1024;
                if(size>limit-p.allocated)return nullptr;
                const auto units=(size+sizeof(std::max_align_t)-1)/sizeof(std::max_align_t);
                Allocation block;block.data=std::make_unique<std::max_align_t[]>(units);block.capacity=units*sizeof(std::max_align_t);
                p.allocated+=block.capacity;p.allocations.push_back(std::move(block));
                p.allocation_index.emplace(p.allocations.back().data.get(),best);
            }
            auto& block=p.allocations[best];block.size=size;block.active=true;
            if(pointer){std::memcpy(block.data.get(),pointer,std::min(size,old_size));p.allocations[old].active=false;p.free_blocks.emplace(p.allocations[old].capacity,old);}
            return block.data.get();
        }catch(...){return nullptr;}
    }
    Reader reader;
    lua_State* lua=nullptr;
    AiFrame frame;
    std::string failure;
    std::string diagnostic;
    std::optional<LessonProgress> lesson;
    std::vector<std::string> loaded;
    std::vector<std::string> applied_patches;
    std::uint32_t rng=1;
    int init=LUA_NOREF,update=LUA_NOREF;
    bool started=false;
    unsigned instructions=0;
    struct Step {int direction=8;unsigned buttons=0,pressed=0,released=0,any=0;std::uint64_t id=0;};
    std::uint64_t next_input_id=1;
    std::map<std::string,std::deque<Step>> sequences;
    std::deque<Step> motion;
    std::optional<Step> direct;
    unsigned previous=0;
    std::vector<AiWrite> writes;
    struct Handle {std::uint64_t id;};
    static Impl& self(lua_State* l) {
        lua_getfield(l,LUA_REGISTRYINDEX,"rough-cut-ai");
        auto* p=static_cast<Impl*>(lua_touserdata(l,-1));lua_pop(l,1);return *p;
    }
    static void budget(lua_State* l,lua_Debug*) {
        auto& p=self(l);p.instructions+=1000;
        if(p.instructions>500000){p.failure="AI instruction limit exceeded";luaL_error(l,"AI instruction limit exceeded");}
    }
    const AiSprite* find(std::uint64_t id) const {
        const auto visit=[&](const auto& visit,const AiSprite& s)->const AiSprite* {
            if(s.id==id)return &s;
            for(const auto& child:s.children)if(auto* found=visit(visit,child))return found;
            return nullptr;
        };
        for(const auto& s:frame.characters)if(s)if(auto* found=visit(visit,*s))return found;
        return nullptr;
    }
    static const AiSprite* sprite(lua_State* l,int index=1) {
        auto* h=static_cast<Handle*>(luaL_checkudata(l,index,"RoughCut.AiSprite"));
        return self(l).find(h->id);
    }
    static void push(lua_State* l,const AiSprite* s) {
        if(!s){lua_pushnil(l);return;}
        auto* h=static_cast<Handle*>(lua_newuserdata(l,sizeof(Handle)));h->id=s->id;
        luaL_getmetatable(l,"RoughCut.AiSprite");lua_setmetatable(l,-2);
    }
    static int reference(lua_State* l) {
        auto* h=static_cast<Handle*>(luaL_checkudata(l,1,"RoughCut.AiSprite"));
        lua_pushnumber(l,lua_Number(h->id));return 1;
    }
    static int equal(lua_State* l) {
        auto* a=static_cast<Handle*>(luaL_checkudata(l,1,"RoughCut.AiSprite"));
        auto* b=static_cast<Handle*>(luaL_checkudata(l,2,"RoughCut.AiSprite"));
        lua_pushboolean(l,a->id==b->id);return 1;
    }
    static int has_tag(lua_State* l) {
        const auto* s=sprite(l);
        const bool assist=lua_toboolean(l,lua_upvalueindex(1))!=0;
        const auto* tags=s?(assist?&s->assist_tags:&s->tags):nullptr;
        bool found=s!=nullptr;
        for(int i=2;i<=lua_gettop(l);++i) {
            const auto h=hash(luaL_checkstring(l,i));
            if(!tags||std::find(tags->begin(),tags->end(),h)==tags->end())found=false;
        }
        lua_pushboolean(l,found);return 1;
    }
    static int children(lua_State* l) {
        const auto* s=sprite(l);lua_newtable(l);int n=0;
        if(s)for(const auto& child:s->children){push(l,&child);lua_rawseti(l,-2,++n);}
        return 1;
    }
    static int hit_info(lua_State* l) {
        const auto* s=sprite(l);
        if(!s||!s->hit_id){lua_pushnil(l);return 1;}
        // 00536790 reads actor +378, even before the descriptor connects.
        // The reference identifies that descriptor, not a contact counter.
        lua_newtable(l);lua_pushnumber(l,lua_Number(s->hit_id));lua_setfield(l,-2,"ref");
        lua_pushnumber(l,s->hit_stun);lua_setfield(l,-2,"hitstun");
        static constexpr const char* types[]={"none","high","low","mid","grab"};
        if(s->hit_type<std::size(types))lua_pushstring(l,types[s->hit_type]);else lua_pushnil(l);
        lua_setfield(l,-2,"hittype");return 1;
    }
    static int index(lua_State* l) {
        const auto key=lower(luaL_checkstring(l,2));
        if(self(l).lesson && key=="blockingallowed") {
            lua_pushcfunction(l,[](lua_State* l)->int {
                const auto* actor=sprite(l);
                if(actor)self(l).lesson->blocking[actor->id>3]=lua_toboolean(l,2)!=0;
                return 0;
            });
            return 1;
        }
        if(self(l).lesson && (key=="addforbiddentag"||key=="clearforbiddentags")) {
            lua_pushboolean(l,key=="clearforbiddentags");
            lua_pushcclosure(l,[](lua_State* l)->int {
                const auto* actor=sprite(l);
                if(!actor)return 0;
                auto& locks=self(l).lesson->forbidden;
                if(lua_toboolean(l,lua_upvalueindex(1)))locks.erase(actor->id);
                else {
                    auto& tags=locks[actor->id];
                    for(int i=2;i<=lua_gettop(l);++i) {
                        const auto* name=luaL_checkstring(l,i);
                        if(*name&&!tags.contains(name))tags.add(name);
                    }
                }
                return 0;
            },1);
            return 1;
        }
        if(key=="ref"){lua_pushcfunction(l,reference);return 1;}
        if(key=="hastag"||key=="hasassisttag") {
            lua_pushboolean(l,key=="hasassisttag");lua_pushcclosure(l,has_tag,1);return 1;
        }
        if(key=="getlastattacker") {
            lua_pushcfunction(l,[](lua_State* l)->int {
                const auto* actor=sprite(l);
                push(l,actor && actor->last_attacker?self(l).find(actor->last_attacker):nullptr);
                return 1;
            });
            return 1;
        }
        if(key=="getchildren"){lua_pushcfunction(l,children);return 1;}
        if(key=="gethitinfo"){lua_pushcfunction(l,hit_info);return 1;}
        const auto* s=sprite(l);
        if(!s){lua_pushnumber(l,0);return 1;}
        if(key=="myname"){lua_pushnumber(l,float(hash(s->name)));return 1;}
        if(key=="xpos"||key=="ypos"){lua_pushnumber(l,key=="xpos"?s->x:s->y);return 1;}
        if(key.rfind("flag",0)==0&&key.size()>4) {
            try {const auto n=std::stoul(key.substr(4));
                if(n<128){lua_pushboolean(l,s->state.bits[n].value_or(false));return 1;}
            }catch(const std::exception&){}
            return luaL_error(l,"Unknown AI flag: %s",key.c_str());
        }
        const bool defaults=key.rfind("default",0)==0;
        const auto name=defaults?key.substr(7):key;
        unsigned slot;
        if(name=="grd")slot=5;
        else if(name=="xvel")slot=0x9e;
        else if(name=="yvel")slot=0x9f;
        else {
            const auto f=fields.find(name);
            if(f==fields.end())return luaL_error(l,"Unknown AI sprite field: %s",key.c_str());
            slot=f->second;
        }
        float value=defaults?s->defaults[slot]:s->state.variables[slot].value_or(s->defaults[slot]);
        lua_pushnumber(l,value);return 1;
    }
    static int get_char(lua_State* l) {
        auto& p=self(l);const int i=luaL_checkint(l,1);
        push(l,i>=0&&i<6&&p.frame.characters[i]?&*p.frame.characters[i]:nullptr);return 1;
    }
    // 005330C0 follows the logical team order, as getChar does.
    static int set_char_hitpause(lua_State* l) {
        auto& p=self(l);
        const auto i=luaL_checkint(l,1);
        const auto value=float(luaL_checkint(l,2));
        if(i>=0 && i<6 && p.frame.characters[i]) {
            auto& target=*p.frame.characters[i];
            target.state.variables[0x34]=value;
            p.writes.push_back({target.id,0x34,value,false});
        }
        return 0;
    }
    static int new_index(lua_State* l) {
        auto& p=self(l);const auto* source=sprite(l);if(!source)return 0;
        const auto key=lower(luaL_checkstring(l,2));
        AiWrite write;write.id=source->id;
        if(key.rfind("flag",0)==0&&key.size()>4) {
            try{write.slot=unsigned(std::stoul(key.substr(4)));}catch(...){return luaL_error(l,"Unknown AI flag: %s",key.c_str());}
            if(write.slot>=128)return luaL_error(l,"Unknown AI flag: %s",key.c_str());
            write.bit=true;write.value=lua_toboolean(l,3)?1.0f:0.0f;
        } else {
            const auto found=fields.find(key);
            if(found==fields.end())return luaL_error(l,"Unknown writable AI sprite field: %s",key.c_str());
            write.slot=found->second;write.value=float(luaL_checknumber(l,3));
        }
        // Handles refer into this tick's owned frame. Publish writes back to
        // the host as well, so BossMarie's AssistDmgMod reaches its FOIT scripts.
        auto& target=const_cast<AiSprite&>(*source);
        if(write.bit)target.state.bits[write.slot]=write.value!=0;
        else target.state.variables[write.slot]=write.value;
        p.writes.push_back(write);return 0;
    }
    static int hash_text(lua_State* l){lua_pushnumber(l,float(hash(luaL_checkstring(l,1))));return 1;}
    static int random(lua_State* l) {
        auto& p=self(l);const int n=lua_gettop(l);
        if(n>2)return luaL_error(l,"Incorrect number of parameters passed to random");
        const int lo=n==2?luaL_checkint(l,1):1,hi=n?luaL_checkint(l,n):0;
        p.rng=p.rng*0x41c64e6du+0x3039u;
        const float r=float((p.rng>>16)&0x7fffu)/32768.0f;
        lua_pushnumber(l,n?int(r*float(double(hi)-lo+1))+lo:r);return 1;
    }
    static int set_callback(lua_State* l) {
        auto& p=self(l);luaL_checktype(l,1,LUA_TFUNCTION);
        int& ref=lua_toboolean(l,lua_upvalueindex(1))?p.init:p.update;
        luaL_unref(l,LUA_REGISTRYINDEX,ref);lua_pushvalue(l,1);ref=luaL_ref(l,LUA_REGISTRYINDEX);return 0;
    }
    static int dimensions(lua_State* l){auto& p=self(l);lua_pushnumber(l,p.frame.width);lua_pushnumber(l,p.frame.height);return 2;}
    static int floor_height(lua_State* l){lua_pushnumber(l,self(l).frame.floor);return 1;}
    static int difficulty(lua_State* l){lua_pushinteger(l,self(l).frame.difficulty);return 1;}
    static int complete(lua_State* l){lua_pushboolean(l,self(l).motion.empty());return 1;}
    struct InputHandle {std::uint64_t id;};
    static Step& input_step(lua_State* l) {
        const auto* handle=static_cast<InputHandle*>(luaL_checkudata(l,1,"RoughCut.AiInput"));
        auto& queue=self(l).motion;
        const auto found=std::find_if(queue.begin(),queue.end(),[&](const auto& step){return step.id==handle->id;});
        if(found==queue.end())luaL_error(l,"Queued AI input has expired");
        return *found;
    }
    static int next_input(lua_State* l) {
        auto& p=self(l);
        // 0053A2C0 returns a mutable reference to the next queued sample.
        if(p.motion.empty()){lua_pushnil(l);return 1;}
        auto* handle=static_cast<InputHandle*>(lua_newuserdata(l,sizeof(InputHandle)));
        handle->id=p.motion.front().id;
        luaL_getmetatable(l,"RoughCut.AiInput");lua_setmetatable(l,-2);return 1;
    }
    static int input_button(lua_State* l) {
        auto& step=input_step(l);const auto button=lower(luaL_checkstring(l,2));
        static const std::map<std::string,unsigned> buttons={{"jab",0},{"lp",0},{"wp",0},{"strong",1},{"mp",1},
            {"fierce",2},{"hp",2},{"short",3},{"lk",3},{"wk",3},{"fwd",4},{"mk",4},{"rh",5},{"hk",5}};
        const auto found=buttons.find(button);
        if(found==buttons.end())return luaL_error(l,"Unrecognized button name");
        const unsigned bit=16u<<found->second;
        if(lua_gettop(l)==2) {
            lua_pushstring(l,step.pressed&bit?"pressed":step.released&bit?"released":
                step.buttons&bit?"down":step.any&bit?"any":"up");return 1;
        }
        if(lua_gettop(l)!=3)return luaL_error(l,"Unsupported number of arguments for button state");
        const auto value=lower(luaL_checkstring(l,3));
        if(value!="pressed"&&value!="released"&&value!="down"&&value!="up"&&value!="any")return luaL_error(l,"Unrecognized button state");
        step.buttons&=~bit;step.pressed&=~bit;step.released&=~bit;step.any&=~bit;
        if(value=="pressed"){step.buttons|=bit;step.pressed|=bit;}
        else if(value=="down")step.buttons|=bit;
        else if(value=="released")step.released|=bit;
        else if(value=="any")step.any|=bit;
        return 0;
    }
    static int input_direction(lua_State* l) {
        auto& step=input_step(l);static constexpr const char* names[]={"f","df","d","db","b","ub","u","uf","n","x"};
        if(lua_gettop(l)==1){if(step.direction>=0&&step.direction<10)lua_pushstring(l,names[step.direction]);else lua_pushnil(l);return 1;}
        if(lua_gettop(l)!=2)return luaL_error(l,"Unsupported number of arguments for direction");
        const auto name=lower(luaL_checkstring(l,2));
        for(unsigned i=0;i<std::size(names);++i)if(name==names[i]){step.direction=int(i);return 0;}
        return luaL_error(l,"Unrecognized direction");
    }
    void stamp_motion(){for(auto& step:motion)step.id=next_input_id++;}
    static int add_input(lua_State* l) {
        // 00532AD0 uses the native permissive number conversion. In particular,
        // Beowulf's authored holdDirFor("B",10) supplies nonnumeric text -> 0.
        auto& p=self(l);Step s;s.direction=int(lua_tointeger(l,1));
        if(s.direction<0||s.direction>8)return luaL_error(l,"AI direction must be 0..8");
        for(int i=2;i<=lua_gettop(l);++i){const int b=int(lua_tointeger(l,i));if(b<0||b>5)return luaL_error(l,"AI button must be 0..5");s.buttons|=16u<<b;}
        if(p.motion.size()>=4096)return luaL_error(l,"AI input queue is full");
        s.pressed=s.buttons;s.id=p.next_input_id++;p.motion.push_back(s);return 0;
    }
    static std::deque<Step> parse_motion(const std::string& text) {
        std::deque<Step> result;std::size_t start=0;
        const std::map<std::string,int> dirs={{"f",0},{"df",1},{"d",2},{"db",3},{"b",4},{"ub",5},{"u",6},{"uf",7},{"n",8},{"x",9}};
        const std::map<std::string,int> buttons={{"jab",0},{"wp",0},{"lp",0},{"strong",1},{"mp",1},{"fierce",2},{"hp",2},{"short",3},{"wk",3},{"lk",3},{"fwd",4},{"forward",4},{"mk",4},{"rh",5},{"roundhouse",5},{"hk",5}};
        do {
            const auto end=text.find(',',start);auto part=lower(text.substr(start,end-start));
            part.erase(std::remove_if(part.begin(),part.end(),[](unsigned char c){return std::isspace(c);}),part.end());
            Step s;std::size_t pos=0;
            do {
                const auto next=part.find('+',pos);auto token=part.substr(pos,next-pos);
                const bool held=!token.empty()&&token.front()=='~';
                const bool release=!token.empty()&&token.front()=='^';
                if(held||release)token.erase(0,1);
                if(auto d=dirs.find(token);d!=dirs.end())s.direction=d->second;
                else if(auto b=buttons.find(token);b!=buttons.end()) {
                    if(!release)s.buttons|=16u<<b->second;
                    if(!held&&!release)s.pressed|=16u<<b->second;
                    if(release)s.released|=16u<<b->second;
                }
                else throw std::runtime_error("Unsupported AI motion token: "+token);
                if(next==std::string::npos)break;pos=next+1;
            }while(true);
            result.push_back(s);if(result.size()>4096)throw std::runtime_error("AI motion is too long");
            if(end==std::string::npos)break;start=end+1;
        }while(true);
        return result;
    }
    static int do_motion(lua_State* l) {
        auto& p=self(l);const std::string text=luaL_checkstring(l,1);
        try{p.motion=parse_motion(text);p.stamp_motion();}catch(const std::exception& e){p.failure=e.what();}
        if(!p.failure.empty())return luaL_error(l,"%s",p.failure.c_str());return 0;
    }
    static int print(lua_State* l) {
        auto& p=self(l);
        if(lua_isstring(l,1)) {
            const std::string text=lua_tostring(l,1);
            if(text.rfind("Error AI",0)==0||text.rfind("ERROR during update",0)==0)p.diagnostic=text;
            else if(text.rfind("stack traceback:",0)==0&&!p.diagnostic.empty())p.diagnostic+="\n"+text.substr(0,4096);
        }
        return 0;
    }
    static int loader(lua_State* l) {
        auto& p=self(l);std::string name=luaL_checkstring(l,1);
        if(name.empty()||name.find("..")!=std::string::npos||name.front()=='/'||name.find('\\')!=std::string::npos)
            return luaL_error(l,"Invalid AI module path");
        SpriteBytes bytes;
        try{bytes=p.reader(p.lesson && name=="TutorialLib" ? "core/training/TutorialLib.lua" : "core/AI/"+name+".lua");}catch(const std::exception& e){p.failure=e.what();}
        if(bytes.empty())return luaL_error(l,"AI module missing: %s",name.c_str());
        const auto source=patch_original_ai_module(name,std::string(bytes.begin(),bytes.end()),p.applied_patches,p.lesson.has_value());
        const int status=luaL_loadbuffer(l,source.data(),source.size(),name.c_str());
        if(status)return lua_error(l);
        p.loaded.push_back(name);return 1;
    }
    void read_sequence(const std::string& name) {
        if(sequences.count(name))return;
        if(name.empty()||name.find("..")!=std::string::npos||name.front()=='/'||name.find('\\')!=std::string::npos)
            throw std::runtime_error("Invalid AI sequence path");
        auto bytes=reader("core/sequences/"+name);
        if(bytes.size()<5||bytes[0]!=1)throw std::runtime_error("Unsupported AI sequence: "+name);
        const std::uint32_t count=bytes[1]|std::uint32_t(bytes[2])<<8|std::uint32_t(bytes[3])<<16|std::uint32_t(bytes[4])<<24;
        if(count>100000||count>(bytes.size()-5)/18)throw std::runtime_error("Truncated AI sequence: "+name);
        std::deque<Step> steps;
        for(std::size_t i=0;i<count;++i) {
            const auto offset=5+i*18;
            if(bytes[offset]>8||bytes[offset+5]!=0)throw std::runtime_error("Unsupported AI sequence record: "+name);
            Step step;step.direction=bytes[offset];
            for(unsigned b=0;b<6;++b) {
                const auto value=bytes[offset+6+b];
                if(value==0||value==3)step.buttons|=16u<<b;
                if(value==0)step.pressed|=16u<<b;
                if(value==1)step.released|=16u<<b;
                if(value==10)step.any|=16u<<b;
            }
            steps.push_back(step);
        }
        sequences.emplace(name,std::move(steps));
    }
    static int load_sequence(lua_State* l) {
        auto& p=self(l);
        try {
            if(lua_istable(l,1)) {
                for(std::size_t i=1;i<=lua_objlen(l,1);++i){lua_rawgeti(l,1,int(i));const char* name=lua_tostring(l,-1);if(!name)throw std::runtime_error("Sequence name must be text");p.read_sequence(name);lua_pop(l,1);}
            }else p.read_sequence(luaL_checkstring(l,1));
        }catch(const std::exception& e){p.failure=e.what();}
        if(!p.failure.empty())return luaL_error(l,"%s",p.failure.c_str());return 0;
    }
    static int play_sequence(lua_State* l) {
        auto& p=self(l);const std::string name=luaL_checkstring(l,1);
        auto it=p.sequences.find(name);
        if(it==p.sequences.end())return luaL_error(l,"Sequence has not been loaded: %s",name.c_str());
        p.motion=it->second;p.stamp_motion();return 0;
    }
    static int lesson_ui(lua_State* l) {
        auto& ui=*self(l).lesson;
        const std::string_view method=lua_tostring(l,lua_upvalueindex(1));
        const auto text=[&](int i){const auto* value=lua_tostring(l,i);return std::string(value?value:"");};
        const auto index=[&](){return std::size_t(lua_tointeger(l,1))-1;};
        const auto row=[&](int i){
            LessonProgress::Row result;
            result.text=text(i);
            // TutorialLib supplies numeric counters or a localized move name
            // and a hit count (Air Dash Cancelling 2).
            if(lua_type(l,i+1)==LUA_TSTRING)result.argument=text(i+1);
            else result.count=int(lua_tointeger(l,i+1));
            result.goal=int(lua_tointeger(l,i+2));
            return result;
        };
        const auto unit=[&](int i){return std::clamp(float(lua_tonumber(l,i)),0.f,1.f);};
        const auto scroll=[&](lua_Integer first){
            const auto last=ui.rows.size()>ui.max_rows?ui.rows.size()-ui.max_rows:0;
            ui.first=unsigned(std::clamp<lua_Integer>(first,0,lua_Integer(last)));
        };
        if(method=="clearall"){++ui.list_generation;ui.rows.clear();ui.first=0;}
        else if(method=="add")ui.rows.push_back(row(1));
        else if(method=="update" && index()<ui.rows.size()) {
            auto& current=ui.rows[index()];
            auto next=row(2);next.done=current.done;current=std::move(next);
        }
        else if(method=="complete" && index()<ui.rows.size())ui.rows[index()].done=lua_toboolean(l,2)!=0;
        else if(method=="setmax") {
            ui.max_rows=unsigned(std::clamp<lua_Integer>(lua_tointeger(l,1),0,10));
            scroll(ui.first);
        } else if(method=="scrollto")scroll(std::max<lua_Integer>(1,lua_tointeger(l,1))-1);
        else if(method=="displayplayerinputs")ui.input_display=(lua_toboolean(l,1)?1u:0u)|(lua_toboolean(l,2)?2u:0u);
        else if(method=="screenfade") {
            // 00535210 uses an integer direction, including numeric zero.
            ui.fade={unit(1),lua_tointeger(l,2)!=0,lua_isnoneornil(l,3)?255u:unsigned(unit(3)*255.f)};
        }
        else if(method=="setexplanation")ui.explanation=text(1);
        else if(method=="showexplanation")ui.explaining=lua_toboolean(l,1)!=0;
        else if(method=="getexplanationstatus"){lua_pushboolean(l,ui.explaining);return 1;}
        else if(method=="setdetails")ui.details=text(1);
        else if(method=="showdetails"&&!lua_toboolean(l,1))ui.details.clear();
        else if(method=="p1disable")ui.disabled=lua_toboolean(l,1)!=0;
        else if(method=="endmission")ui.finished=true;
        return 0;
    }
    void start_lesson(const std::string& path) {
        lesson.emplace();
        lua_newtable(lua);
        for(const char* method:{"loadcatalog","displayplayerinputs","setslowmopct","setmax","screenfade",
            "clearall","add","update","complete","scrollto","setexplanation","showexplanation",
            "getexplanationstatus","setdetails","showdetails","p1disable","endmission"}) {
            lua_pushstring(lua,method);lua_pushcclosure(lua,lesson_ui,1);lua_setfield(lua,-2,method);
        }
        lua_setglobal(lua,"ui");
        // Weak values let the host release combat snapshots when a script
        // replaces a restore closure. The Lua coroutine itself keeps running.
        lua_newtable(lua);lua_newtable(lua);
        lua_pushliteral(lua,"v");lua_setfield(lua,-2,"__mode");lua_setmetatable(lua,-2);
        lua_setfield(lua,LUA_REGISTRYINDEX,"lesson-checkpoints");
        bind("saveState",[](lua_State* l)->int {
            const auto id=++self(l).lesson->checkpoint;
            lua_pushinteger(l,id);
            lua_pushcclosure(l,[](lua_State* l)->int {
                self(l).lesson->restore=unsigned(lua_tointeger(l,lua_upvalueindex(1)));
                return 0;
            },1);
            lua_getfield(l,LUA_REGISTRYINDEX,"lesson-checkpoints");
            lua_pushvalue(l,-2);lua_rawseti(l,-2,int(id));lua_pop(l,1);
            return 1;
        });
        const auto bytes=reader(path);
        load(std::string(bytes.begin(),bytes.end()),path);
    }
    void bind(const char* name,lua_CFunction fn){lua_pushcfunction(lua,fn);lua_setglobal(lua,name);}
    explicit Impl(Reader r,std::uint32_t seed):reader(std::move(r)),rng(seed) {
        lua=lua_newstate(allocate,this);if(!lua)throw std::runtime_error("Cannot create AI Lua state");
        lua_pushlightuserdata(lua,this);lua_setfield(lua,LUA_REGISTRYINDEX,"rough-cut-ai");
        luaL_openlibs(lua);
        // Original assets only: no filesystem, process access or native module loading.
        for(const auto* name:{"io","os","dofile","loadfile"}){lua_pushnil(lua);lua_setglobal(lua,name);}
        lua_getglobal(lua,"package");
        lua_getfield(lua,-1,"loaded");for(const auto* name:{"io","os"}){lua_pushnil(lua);lua_setfield(lua,-2,name);}lua_pop(lua,1);
        lua_newtable(lua);lua_pushcfunction(lua,loader);lua_rawseti(lua,-2,1);lua_setfield(lua,-2,"loaders");
        lua_pushliteral(lua,"");lua_setfield(lua,-2,"path");lua_pushliteral(lua,"");lua_setfield(lua,-2,"cpath");
        lua_pushnil(lua);lua_setfield(lua,-2,"loadlib");lua_pop(lua,1);
        luaL_newmetatable(lua,"RoughCut.AiSprite");lua_pushcfunction(lua,index);lua_setfield(lua,-2,"__index");
        lua_pushcfunction(lua,new_index);lua_setfield(lua,-2,"__newindex");
        lua_pushcfunction(lua,equal);lua_setfield(lua,-2,"__eq");lua_pop(lua,1);
        luaL_newmetatable(lua,"RoughCut.AiInput");
        lua_pushvalue(lua,-1);lua_setfield(lua,-2,"__index");
        lua_pushcfunction(lua,input_button);lua_setfield(lua,-2,"button");
        lua_pushcfunction(lua,input_direction);lua_setfield(lua,-2,"direction");lua_pop(lua,1);
        bind("setCharHitpause",set_char_hitpause);
        bind("getChar",get_char);bind("hash",hash_text);bind("random",random);bind("print",print);bind("stprint",print);
        bind("levelDimensions",dimensions);bind("floorHeight",floor_height);bind("getDifficulty",difficulty);
        bind("addInput",add_input);bind("doMotion",do_motion);bind("sequenceComplete",complete);
        bind("getNextInput",next_input);
        bind("loadSequence",load_sequence);bind("playSequence",play_sequence);
        lua_pushboolean(lua,1);lua_pushcclosure(lua,set_callback,1);lua_setglobal(lua,"setInit");
        lua_pushboolean(lua,0);lua_pushcclosure(lua,set_callback,1);lua_setglobal(lua,"setUpdate");
        lua_getglobal(lua,"math");lua_pushcfunction(lua,random);lua_setfield(lua,-2,"random");lua_pop(lua,1);
        lua_sethook(lua,budget,LUA_MASKCOUNT,1000);
    }
    ~Impl(){if(lua)lua_close(lua);}
    void call(int ref) {
        if(ref==LUA_NOREF)return;
        lua_rawgeti(lua,LUA_REGISTRYINDEX,ref);
        if(lua_pcall(lua,0,0,0)){failure=lua_tostring(lua,-1);lua_pop(lua,1);}
    }
    void load(const std::string& script,const std::string& name) {
        instructions=0;
        if(luaL_loadbuffer(lua,script.data(),script.size(),name.c_str())||lua_pcall(lua,0,0,0)){
            failure=lua_tostring(lua,-1);lua_pop(lua,1);
        }
    }
    AiInput tick(const AiFrame& next) {
        frame=next;direct.reset();instructions=0;writes.clear();
        if(lesson) {
            auto& locks=lesson->forbidden;
            for(auto it=locks.upper_bound(6);it!=locks.end();)
                if(!find(it->first))it=locks.erase(it);else ++it;
        }
        if(!failure.empty())return {};
        if(!started){started=true;if(update==LUA_NOREF)load("require('ArcadeMode/Random')","Arcade AI");if(failure.empty())call(init);}
        // 0050FEEE consumes the pending controller sample before 00532160
        // resumes Lua. Motions queued by the lesson start on the next scan.
        Step s;
        if(lesson&&!motion.empty()){s=motion.front();motion.pop_front();}
        if(failure.empty())call(update);
        if(!failure.empty()){previous=0;motion.clear();return {};}
        if(direct)s=*direct;
        else if(!lesson&&!motion.empty()){s=motion.front();motion.pop_front();}
        const bool right=!frame.characters[3]||frame.characters[3]->state.variables[0x38].value_or(-1)<0;
        const unsigned held=direction_mask(s.direction,right)|s.buttons;
        const unsigned pressed=((held&~previous)|s.pressed)&0x3f0u;previous=held;
        return {held,pressed};
    }
};
struct OriginalAi::Saved {
    struct Block {void* address;std::vector<unsigned char> bytes;};
    std::uint64_t owner=0;
    std::vector<Block> blocks;
    AiFrame frame;
    std::deque<Impl::Step> motion;
    std::optional<Impl::Step> direct;
    std::map<std::string,std::deque<Impl::Step>> sequences;
    std::vector<std::string> loaded;
    std::vector<std::string> applied_patches;
    std::uint64_t next_input_id=1;
    std::string failure;
    std::string diagnostic;
    std::optional<LessonProgress> lesson;
    std::uint32_t rng=0;
    unsigned previous=0;
    std::vector<AiWrite> writes;
    int init=0,update=0;
    bool started=false;
};
void OriginalAi::load_lesson(const std::string& path){impl_->start_lesson(path);}
bool OriginalAi::lesson_checkpoint_live(unsigned id) const {
    if(!impl_->lesson)return false;
    auto* l=impl_->lua;
    lua_getfield(l,LUA_REGISTRYINDEX,"lesson-checkpoints");lua_rawgeti(l,-1,int(id));
    const bool live=lua_isfunction(l,-1);lua_pop(l,2);return live;
}
LessonProgress& OriginalAi::lesson(){return impl_->lesson.value();}
OriginalAi::OriginalAi(Reader reader,std::uint32_t seed):impl_(std::make_unique<Impl>(std::move(reader),seed)){}
OriginalAi::~OriginalAi()=default;
AiInput OriginalAi::tick(const AiFrame& frame){return impl_->tick(frame);}
AiInput OriginalAi::tick(const AiFrame& frame,std::uint32_t& shared_random){
    impl_->rng=shared_random;
    const auto input=impl_->tick(frame);
    shared_random=impl_->rng;
    return input;
}
void OriginalAi::reset(std::uint32_t seed){auto r=impl_->reader;impl_=std::make_unique<Impl>(std::move(r),seed);}
OriginalAi::Snapshot OriginalAi::save()const {
    auto saved=std::make_shared<Saved>();auto& p=*impl_;
    saved->owner=p.identity;
    for(const auto& block:p.allocations)if(block.active) {
        auto* bytes=reinterpret_cast<unsigned char*>(block.data.get());
        saved->blocks.push_back({block.data.get(),{bytes,bytes+block.size}});
    }
    saved->frame=p.frame;saved->motion=p.motion;saved->direct=p.direct;saved->sequences=p.sequences;
    saved->lesson=p.lesson;saved->loaded=p.loaded;saved->applied_patches=p.applied_patches;saved->next_input_id=p.next_input_id;
    saved->failure=p.failure;saved->diagnostic=p.diagnostic;saved->rng=p.rng;saved->previous=p.previous;
    saved->writes=p.writes;
    saved->init=p.init;saved->update=p.update;saved->started=p.started;return saved;
}
void OriginalAi::restore(const Snapshot& saved) {
    auto& p=*impl_;
    if(!saved||saved->owner!=p.identity)throw std::runtime_error("AI snapshot belongs to another controller");
    for(auto& block:p.allocations)block.active=false;
    for(const auto& saved_block:saved->blocks) {
        auto& block=p.allocations.at(p.allocation_index.at(saved_block.address));
        std::memcpy(block.data.get(),saved_block.bytes.data(),saved_block.bytes.size());
        block.size=saved_block.bytes.size();block.active=true;
    }
    p.free_blocks.clear();
    for(std::size_t i=0;i<p.allocations.size();++i)if(!p.allocations[i].active)p.free_blocks.emplace(p.allocations[i].capacity,i);
    p.frame=saved->frame;p.motion=saved->motion;p.direct=saved->direct;p.sequences=saved->sequences;
    p.lesson=saved->lesson;p.loaded=saved->loaded;p.applied_patches=saved->applied_patches;p.next_input_id=saved->next_input_id;
    p.failure=saved->failure;p.diagnostic=saved->diagnostic;p.rng=saved->rng;p.previous=saved->previous;
    p.init=saved->init;p.update=saved->update;p.started=saved->started;p.instructions=0;p.writes=saved->writes;
}
const std::string& OriginalAi::error()const{return impl_->failure;}
const std::string& OriginalAi::diagnostic()const{return impl_->diagnostic;}
const std::vector<std::string>& OriginalAi::modules()const{return impl_->loaded;}
const std::vector<std::string>& OriginalAi::patches()const{return impl_->applied_patches;}
const std::vector<AiWrite>& OriginalAi::writes()const{return impl_->writes;}
void OriginalAi::load(const std::string& script,const std::string& name){impl_->load(script,name);}
}
