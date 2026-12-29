#include "foit_script.hpp"
#include "netplay_hash.hpp"
#include <iostream>
#include <stdexcept>

using namespace skullgirls;
namespace {
void check(bool ok,const char* why) { if(!ok)throw std::runtime_error(why); }
const std::vector<std::vector<std::uint32_t>> definitions{{0x12345678u},{0x87654321u}};
FoitScriptState actor() {
    FoitScriptState s;
    s.category_definitions=&definitions;s.category_move=0;s.move_categories=definitions[0];
    s.variables[0x27]=0;s.variables[0x7f]=0;
    return s;
}
float change(FoitScriptState& s,unsigned opcode,unsigned move,std::uint32_t tag) {
    if (opcode==0) { s.enter_category_move(move);s.variables[0x27]=float(move);return 0; }
    s.category_move=move;s.variables[0x27]=float(move);s.move_categories=definitions.at(move);
    apply_foit_assignment({std::uint8_t(opcode),false,{1,0x27},{0x24,tag},{1,0x7f}},s);
    return *s.variables[0x7f];
}
bool query(const FoitScriptState& s,std::uint32_t tag) {
    return test_foit_expressions({{0x20,true,{1,0x27},{0,0},{0x24,tag}}},s);
}
}
int main(int argc,char** argv) {
    try {
        std::array<FoitScriptState,2> states{actor(),actor()};
        if(argc>1 && std::string(argv[1])=="--query") {
            unsigned character,opcode,relation,move;std::uint32_t tag;
            while(std::cin>>character>>opcode>>relation>>move>>tag) {
                auto s=actor();s.runtime_entity=bool(character);
                s.category_move=move;s.variables[0x27]=float(move);s.move_categories=definitions.at(move);
                FoitEffectPlayback effect;effect.state=s;effect.opponent=s;effect.spawner=s;
                effect.captured_target=true;effect.capture_state=s;
                effect.state.last_contact=std::make_shared<const FoitScriptState>(s);
                const bool comparison=opcode==0x20 || opcode==0x21;
                FoitExpression expression{std::uint8_t(opcode),comparison,{std::uint8_t(relation),0x27},
                    comparison?FoitOperand{0,0}:FoitOperand{0x24,tag},
                    comparison?FoitOperand{0x24,tag}:FoitOperand{1,0x7f}};
                if(comparison)std::cout<<test_foit_expressions({effect.bind(expression,s)},effect.state)<<'\n';
                else {effect.apply({expression},s);std::cout<<int(*effect.state.variables[0x7f])<<'\n';}
            }
            return 0;
        }
        if(argc>1) {
            unsigned opcode,side,move;std::uint32_t tag;
            while(std::cin>>opcode>>side>>move>>tag) {
                auto& s=states.at(side);
                const auto result=change(s,opcode,move,tag);
                std::cout<<int(result)<<' '<<query(s,tag)<<'\n';
            }
            return 0;
        }
        auto& s=states[0];
        check(change(s,0x76,0,0xabcdef01)==1 && query(s,0xabcdef01),"First insertion");
        check(change(s,0x76,0,0xabcdef01)==0,"Duplicate insertion");
        check(!query(states[1],0xabcdef01),"Actor isolation");
        auto saved=s;
        LogicalNetHash before;before.script(s);
        check(change(s,0x77,0,0xabcdef01)==1 && !query(s,0xabcdef01),"Removal");
        check(query(saved,0xabcdef01),"Snapshot owns its registry");
        LogicalNetHash after;after.script(s);
        check(before.value!=after.value,"Registry is included in rollback hash");
        s=saved;LogicalNetHash restored;restored.script(s);
        check(before.value==restored.value,"Restoration hash");
        check(change(s,0x77,1,0xabcdef01)==0 && !query(s,0xabcdef01),"Move isolation");
        check(change(s,0x77,0,0xabcdef01)==1,"Return to original move");
        check(change(s,0x77,0,0x12345678)==0 && query(s,0x12345678),"Cannot remove authored category");
        check(change(s,0x76,0,0x12345678)==1,"Authored and added categories are separate");
        check(change(s,0x77,0,0x12345678)==1 && query(s,0x12345678),"Authored category survives dynamic removal");
        s.category_move=0;
        apply_foit_assignment({0x76,false,{1,0x27},{0x24,0x11223344},{0,0}},s);
        check(query(s,0x11223344),"Callback precedes destination write eligibility");
        change(s,0x76,1,0xabcdef01);
        s.enter_category_move(0);
        check(!query(s,0x11223344) && query(s,0x12345678),"Entry clears incoming dynamic tags only");
        check(s.added_categories.count(1)==1,"Entry preserves other move additions");
        s.enter_category_move(1);
        check(!query(s,0xabcdef01),"Returning to a move clears its additions");
        change(s,0x76,1,0xabcdef01);s.enter_category_move(1);
        check(!query(s,0xabcdef01),"Self link clears additions");
        auto child=s;child.runtime_entity=false;
        check(!query(child,0x87654321),"Native category script query rejects a definition object");
        check(test_foit_expressions({{0x21,true,{1,0x27},{0,0},{0x24,0x87654321}}},child),
            "Negated definition category query retains the original boolean result");
        s.last_contact=std::make_shared<const FoitScriptState>(child);
        apply_foit_assignment({0x26,false,{0x81,0x27},{0x24,0x87654321},{1,0x7f}},s);
        check(s.variables[0x7f]==0,"Last-contact queries retain the contacted actor's type");
        LogicalNetHash character_hash,child_hash;character_hash.script(saved);saved.runtime_entity=false;child_hash.script(saved);
        check(character_hash.value!=child_hash.value,"Actor query type participates in rollback hashing");
        std::cout<<"Dynamic category checks passed\n";
        return 0;
    } catch(const std::exception& e) { std::cerr<<e.what()<<'\n';return 1; }
}
