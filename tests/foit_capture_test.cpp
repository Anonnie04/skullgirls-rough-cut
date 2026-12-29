#include "cerebella.hpp"
#include <iostream>
#include <stdexcept>

namespace {
using namespace skullgirls;
std::uint32_t bits(float value){std::uint32_t result;std::memcpy(&result,&value,4);return result;}
float number(std::uint32_t value){float result;std::memcpy(&result,&value,4);return result;}
void check(bool ok,const char* message){if(!ok)throw std::runtime_error(message);}
void evaluate(bool contact=false){
    unsigned opcode,af,bf,df;std::uint32_t av,bv,dv;
    while(std::cin>>opcode>>af>>bf>>df>>av>>bv>>dv){
        FoitScriptState state,target;
        for(auto* context:{&state,&target}) {
            context->variables[0x7d]=number(av);context->variables[0x7e]=number(bv);context->variables[0x7f]=number(dv);
            for(auto& bit:context->bits)bit=false;
            context->bits[2]=number(av)!=0;context->bits[3]=number(bv)!=0;context->bits[4]=number(dv)!=0;
        }
        const auto defaults=state;
        std::array<float,0xb1> target_defaults{};target_defaults[0x7d]=number(bv);
        if(opcode==8) {
            state.variables[0x7d]=number(av)*2;
            target.variables[0x7d]=number(bv)*2;
        }
        const auto slot=[](unsigned flags,unsigned slot,unsigned bit){return flags&0x20?bits(float(bit)):slot;};
        const FoitExpression expression{std::uint8_t(opcode),false,{std::uint8_t(af),slot(af,0x7d,2)},
            {std::uint8_t(bf),slot(bf,0x7e,3)},{std::uint8_t(df),slot(df,0x7f,4)}};
        if(contact) {
            state.last_contact=std::make_shared<const FoitScriptState>(target);
            state.last_contact_defaults=std::make_shared<const std::array<float,0xb1>>(target_defaults);
            apply_foit_contact_expression(expression,state,defaults);
        } else apply_foit_capture_expression(expression,state,defaults,&target,&target_defaults);
        const auto& result=contact?(df&0x80?*state.last_contact:state):(df&0x40?target:state);
        if((df&0x22)==0x22) {
            std::uint32_t word=0;
            for(unsigned i=0;i<32;++i)if(result.bits[i].value_or(false))word|=1u<<i;
            std::cout<<word<<'\n';
            continue;
        }
        std::cout<<bits(df&0x20?float(*result.bits[4]):*result.variables[0x7f])<<'\n';
    }
}
void positions(){
    std::array<float,22> values;
    const auto hash=[](const char* name){std::uint32_t h=0x1505;while(*name){unsigned ch=*name++;h=h*33u^(ch>='a'&&ch<='z'?ch-'a'+'A':ch);}return h;};
    while(std::cin>>values[0]) {
        for(unsigned i=1;i<values.size();++i)if(!(std::cin>>values[i]))throw std::runtime_error("Invalid capture position input");
        FoitScriptState controller,victim;
        controller.variables[0x38]=values[0];controller.variables[0x70]=values[6];
        controller.variables[0x71]=values[7];controller.variables[0x72]=values[2];
        victim.variables[0x38]=values[1];victim.variables[0x7a]=values[3];
        victim.variables[0xa4]=values[4];victim.variables[0xa5]=values[5];
        SpriteFrame attacker{},target{};
        attacker.origin={int(values[10]),int(values[11])};attacker.primary_layer_offset={int(values[12]),int(values[13])};
        attacker.points.push_back({hash("Victim"),{int(values[14]),int(values[15])}});
        target.origin={int(values[16]),int(values[17])};target.primary_layer_offset={int(values[18]),int(values[19])};
        unsigned i=0;for(auto name:{"Head","Shoulder","Hips","Knees","Feet","Victim"}){
            target.points.push_back({hash(name),{int(values[20])+int(i)*3,int(values[21])-int(i)*2}});++i;
        }
        const auto position=foit_capture_position(controller,victim,&attacker,&target,values[8],values[9]);
        std::cout<<bits(position[0])<<' '<<bits(position[1])<<'\n';
    }
}
void verify(){
    CerebellaPlayback actor;actor.captured_target=true;
    for(auto& slot:actor.state.variables)slot=0.0f;
    for(auto& slot:actor.target_state.variables)slot=0.0f;
    for(auto& bit:actor.target_state.bits)bit=false;
    std::array<float,0xb1> defaults{};defaults[0x36]=1.75f;actor.captured_defaults=&defaults;
    actor.state.variables[0x36]=99.0f;actor.state.variables[0x6f]=1.0f;
    actor.apply({{8,false,{0x41,0x36},{0,0},{0x41,0x9f}},
        {4,false,{0x41,0x9f},{0,bits(34)},{0x41,0x9f}},
        {1,false,{0x41,0x9f},{0,0},{1,0xa8}},
        {1,false,{0,bits(7)},{0,0},{1,0xa9}},
        {1,false,{1,0xa9},{0,0},{0x41,0xa9}},
        {1,false,{0,bits(3)},{0,0},{0x41,0xb0}},
        {1,false,{0,bits(1)},{0,0},{0x60,bits(6)}}});
    check(actor.value(0xa8)==59.5f,"Captured default/read chain must use the victim's gravity");
    check(actor.target_state.variables[0xa9]==7,"Victim writes must see the preceding attacker assignment");
    check(actor.target_state.bits[6]==true,"Captured bit destination must be writable");
    actor.apply({{1,false,{0x60,bits(6)},{0,0},{0x62,bits(63)}},
                 {1,false,{0x62,bits(32)},{0,0},{1,0x7d}}});
    check(actor.value(0x7d)==1 && actor.target_state.bits[31]==false &&
        actor.target_state.bits[63]==true && actor.target_state.bits[64]==false,
        "Captured word write must be visible before the next expression");
    FoitEffectPlayback effect;
    effect.captured_target=true;
    effect.capture_state=actor.target_state;
    effect.state.variables[0x7d]=1;
    effect.apply({{1,false,{0,bits(0.75f)},{0,0},{0x62,bits(32)}},
                  {1,false,{0x60,bits(63)},{0,0},{1,0x7d}}},{});
    check(effect.state.variables[0x7d]==0 && effect.capture_state.bits[32]==false &&
        effect.capture_state.bits[6]==true,"Effect capture clears only the selected word after truncation");
    FoitScriptState receiver,contact;
    contact.bits.fill(false);
    contact.bits[68].reset();
    receiver.last_contact=std::make_shared<const FoitScriptState>(contact);
    const auto saved=receiver;
    apply_foit_contact_expression({1,false,{0,bits(-2)},{0,0},{0xa2,bits(95)}},receiver,{});
    check(receiver.contact_writes.size()==31 && saved.last_contact->bits[95]==false,
        "Last-contact writes preserve unknown bits and saved snapshots");
    for(const auto& write:receiver.contact_writes)apply_foit_assignment(write,contact);
    check(contact.bits==receiver.last_contact->bits && contact.bits[63]==false &&
        contact.bits[64]==true && contact.bits[95]==true,"Deferred contact writes reproduce the word");
    apply_foit_contact_expression({1,false,{0xa2,bits(95)},{0,0},{0xa2,bits(64)}},receiver,{});
    check(receiver.contact_writes.size()==31,"Idempotent contact writes stay out of the queue");
    actor.target_state.variables[0x19]=2.0f;
    actor.apply({{1,false,{0,bits(99)},{0,0},{0x41,0x19}}});
    check(actor.target_state.variables[0x19]==2,"Engine-owned victim slots must stay read-only");
    check(!actor.release_target,"Victim reaction selector must not sever a positive capture pose");
    actor.apply({{1,false,{0,bits(-21)},{0,0},{1,0x6f}}});
    check(actor.release_target,"Negative capture pose requests attachment followed by release");
    actor.apply({{1,false,{0,bits(4)},{0,0},{1,0x6f}}});
    check(actor.release_target && actor.release_pose==-21,"Move scripts must not erase a pending frame release");
    actor.captured_target=false;actor.state.variables[0xa8]=123.0f;
    actor.apply({{1,false,{0x41,0x9f},{0,0},{1,0xa8}}});
    check(actor.value(0xa8)==123,"Missing capture relation must not resolve to self");
    FoitEffectPlayback child;FoitMoveTable table;child.initialize(table);
    child.captured_target=true;child.captured_defaults=&defaults;child.capture_state=actor.target_state;
    child.apply({{8,false,{0x41,0x36},{0,0},{0x41,0x9f}},
        {4,false,{0x41,0x9f},{0,bits(34)},{0x41,0x9f}},
        {1,false,{0x41,0x9f},{0,0},{1,0xa8}}},{});
    check(child.value(0xa8)==59.5f,"Child capture scripts must share ordered default/read semantics");
    auto snapshot=actor;actor.target_state.variables[0x9f]=0;
    check(snapshot.target_state.variables[0x9f]==59.5f,"Snapshot must own its victim variables");
    CerebellaPlayback request;request.captured_target=true;request.throw_damage_slot=0x73;
    request.target_state.variables[0x53]=1.0f;
    const std::vector<FoitExpression> impact{{1,false,{0,bits(1)},{0,0},{1,0x73}},
        {1,false,{0,bits(2000)},{0,0},{1,0x74}}};
    const std::vector<FoitExpression> later{{1,false,{0,bits(0.55f)},{0,0},{0x41,0x53}}};
    request.apply(impact);request.apply(later);
    check(request.throw_damage==2000 && request.throw_damage_requests.size()==1 &&
        request.throw_damage_requests[0].victim.variables[0x53]==1.0f && request.target_state.variables[0x53]==0.55f,
        "A later immediate record must not change a prior root damage request's scaling");
    const auto queued_snapshot=request;request.throw_damage_requests[0].victim.variables[0x53]=0.1f;
    check(queued_snapshot.throw_damage_requests[0].victim.variables[0x53]==1.0f,
        "Snapshots must own queued damage inputs");
    child.capture_state.variables[0x53]=1.0f;child.apply(impact,{});child.apply(later,{});
    check(child.capture_damage==2000 && child.capture_damage_requests.size()==1 &&
        child.capture_damage_requests[0].victim.variables[0x53]==1.0f && child.capture_state.variables[0x53]==0.55f,
        "A later immediate record must not change a prior child damage request's scaling");
    child.capture_state.points={{0x12345678u,{70,100}}};
    child.capture_state.point_offset={-10,-20};
    child.capture_state.variables[0xa4]=2.0f;child.capture_state.variables[0xa5]=0.5f;
    child.capture_state.variables[0x38]=-1.0f;
    child.state.variables[0xac]=child.state.variables[0xad]=0.0f;
    child.apply({{0x19,false,{0x24,0x12345678u},{0,0},{1,0xac}},
        {0x1a,false,{0x24,0x12345678u},{0,0},{1,0xad}}},{});
    check(child.value(0xac)==-120.0f && child.value(0xad)==-40.0f,
        "Implicit capture point queries use the victim's origin, scale and facing");
    child.captured_target=false;
    child.apply({{0x19,false,{0x24,0x12345678u},{0,0},{1,0xac}}},{});
    check(child.value(0xac)==0.0f,"A missing capture relation returns the native zero point");
    // 004984b0 accumulates record offsets before 0049c7b0 commits them to
    // both captor and victim. A child uses the same staged world origin.
    for(bool nested:{false,true})for(bool authored:{false,true})for(float facing:{1.f,-1.f}) {
        FoitMoveTable root,motion;
        motion.animations.resize(1);motion.animations[0].resize(2);
        motion.scripts.resize(1);motion.transitions.resize(1);motion.tick_overrides.resize(1);
        motion.successors={0};motion.names={"LinkedMotion"};
        auto& first=motion.animations[0][0];first.ticks=1;
        first.script={{3,false,{1,0xa0},{0,bits(20)},{1,0xa0}},
                      {2,false,{1,0xa1},{0,bits(5)},{1,0xa1}},
                      {1,false,{0,bits(1)},{0,0},{1,0x3a}}};
        auto& second=motion.animations[0][1];second.ticks=4;
        second.script={{1,false,{1,0xa0},{0,0},{1,0xac}},
                       {1,false,{1,0xa1},{0,0},{1,0xad}}};
        FoitEffectPlayback linked;linked.initialize(motion);
        linked.root=nested?&root:&motion;linked.authored_timeline=authored;linked.combat_entity=true;
        linked.independent_capture_damage=true;linked.captured_target=true;
        linked.x=1000.25f;linked.y=30.25f;
        linked.state.variables[0x38]=facing;linked.state.variables[0x3b]=3.f;
        linked.state.variables[0x9e]=1.5f;linked.state.variables[0x9f]=2.f;
        std::array<float,2> step{};
        linked.advance({},true,false,100.f,nullptr,&step);
        check(linked.value(0xac)==1000.25f && linked.value(0xad)==130.25f,
            "Immediate capture records must reread the uncommitted world origin");
        check(step[0]==-18.5f*facing && step[1]==7.f &&
            linked.x==1000.25f+step[0] && linked.y==37.25f,
            "Child and fighter captures must propagate authored offsets and velocity together");
    }
}
}
int main(int argc,char** argv){try{
    if(argc==2&&std::string(argv[1])=="--evaluate")evaluate();
    else if(argc==2&&std::string(argv[1])=="--evaluate-contact")evaluate(true);
    else if(argc==2&&std::string(argv[1])=="--position")positions();
    else {verify();std::cout<<"Captured operands, defaults, bit writes, ordering and release passed\n";}
}catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 1;}}
