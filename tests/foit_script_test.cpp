#include "foit_script.hpp"
#include "foit_effects.hpp"
#include "foit_push.hpp"

#include <iostream>
#include <cmath>
#include <stdexcept>

namespace {

void check(bool result, const char* message)
{
    if (!result) throw std::runtime_error(message);
}

skullgirls::FoitInputStep step(std::uint8_t direction)
{
    skullgirls::FoitInputStep result{};
    result.directions = {direction, 10, 10};
    result.buttons.fill(10);
    return result;
}

}

int main(int argc,char** argv)
{
    using namespace skullgirls;
    try {
        if(argc==2 && std::string_view(argv[1])=="--timers") {
            constexpr unsigned slots[]{0x80,0x81,0x82,0x89,0x8a};
            std::uint32_t bits;
            while(std::cin>>bits) {
                FoitScriptState state;
                for(unsigned i=0;i<5;++i) {
                    if(i)std::cin>>bits;
                    float value;std::memcpy(&value,&bits,sizeof(value));state.variables[slots[i]]=value;
                }
                advance_foit_record_timers(state);
                for(unsigned i=0;i<5;++i) {
                    const float value=*state.variables[slots[i]];std::memcpy(&bits,&value,sizeof(bits));
                    std::cout<<(i?" ":"")<<bits;
                }
                std::cout<<'\n';
            }
            return 0;
        }
        if(argc==2 && std::string_view(argv[1])=="--select") {
            unsigned count;
            while(std::cin>>count) {
                std::vector<FoitTransition> links;
                for(unsigned i=0;i<count;++i) {
                    unsigned flags,buffer,direction,button;
                    std::cin>>flags>>buffer>>direction>>button;
                    auto input=step(std::uint8_t(direction));
                    if(button<6)input.buttons[button]=0;
                    FoitCondition condition{1,std::uint16_t(buffer),std::uint8_t(flags),{input},{}};
                    links.push_back({std::uint16_t(i),condition});
                }
                FoitInputHistory history;
                for(auto& input:history) {
                    unsigned direction,pressed;std::cin>>direction>>pressed;
                    input=foit_input_sample(direction,pressed,pressed,0);
                }
                const auto selected=select_foit_transition(links,history,true,FoitScriptState{},[](unsigned){return true;});
                std::cout<<(selected?int(*selected):-1)<<'\n';
            }
            return 0;
        }
        {
            // These identifiers have an all-ones float exponent. The
            // interpreter passes each complete word to the child selector.
            FoitEffectPlayback effect;
            FoitScriptState owner;
            owner.variables[0xad]=0.f;
            for(const std::uint32_t id:{0x7fdbbbfau,0xfff729feu,0xffa167b0u}) {
                apply_foit_assignment({1,false,{0x24,id},{0,0},{1,0xad}},owner);
                auto signal=step(9);
                signal.tests.push_back({0x16,true,{0x91,0xad},{0,0},{0x24,id}});
                FoitCondition link{1,0,4,{signal},{}};
                check(effect.matches(link,owner),"Non-numeric child identifier did not survive the handoff");
                auto& test=link.steps[0].tests[0];
                test.destination.value^=1;
                check(!effect.matches(link,owner),"Different child identifiers compared equal");
                test.opcode=0x17;
                check(effect.matches(link,owner),"Unequal identifier test failed");
            }
            auto zero=step(9);
            zero.tests.push_back({0x16,true,{0,0x80000000u},{0,0},{0,0}});
            FoitCondition link{1,0,0,{zero},{}};
            check(!effect.matches(link,owner),"Word equality merged signed zeros");
            link.steps[0].tests[0].opcode=0x12;
            check(effect.matches(link,owner),"Numeric equality split signed zeros");
        }
        {
            // Original FUN_0049d2b0 corrections. The initial overlap is
            // retained when both actors freeze. A growing pose still pushes.
            using Pair=std::array<FoitPushBox,2>;
            const Pair overlap{{{1425,0,{285,-6,1381,1478}},{1500,0,{285,-6,1447,1544}}}};
            check(foit_point_push(overlap,overlap,false)==std::array{-8,7},"Stationary point separation");
            check(foit_point_push(overlap,overlap,true)==std::array{0,0},"Frozen overlap retained");
            const Pair before{{{3312,0,{285,-6,3268,3365}},{3510,0,{326,-5,3365,3637}}}};
            auto impact=before;
            impact[1].edges={365,28,3344,3681};
            check(foit_point_push(before,impact,true)==std::array{-11,10},"Big Band impact pose expands");
            const Pair leap{{{1355,450,{735,444,1311,1408}},{1615,0,{285,-6,1562,1659}}}};
            const Pair descent{{{1725,225,{510,219,1681,1778}},{1615,40,{325,34,1610,1749}}}};
            check(foit_point_push(leap,descent,false)==std::array{-74,73},"Fast cross with late vertical contact");
        }
        {
            FoitMoveTable table;
            table.animations.resize(1);
            auto& frame=table.animations[0].emplace_back();
            const auto enabled=[](const FoitCondition& c){return c.window==1;};
            const auto pushes=[&]{return foit_frame_pushes(table,0,1,enabled);};
            check(!pushes(),"Disabled body flag permits crossing");
            frame.serialized_flags=2;
            auto& conditional=frame.variants.emplace_back();
            conditional.condition.window=0;
            check(pushes(),"Inactive variant preserves the body flag");
            conditional.condition.window=1;
            check(!pushes(),"Enabled variant can suppress separation");
            conditional.serialized_flags=2;
            auto& tick=table.tick_overrides.emplace_back().emplace();
            tick.condition.window=1;
            check(!pushes(),"Enabled tick record suppresses separation");
            tick.frame.serialized_flags=2;
            check(pushes(),"All enabled records preserve separation");
            tick.frame.variants.emplace_back().condition.window=1;
            check(!pushes(),"Conditional tick variant can suppress separation");
        }
        {
            FoitMoveTable definition;
            definition.categories.resize(3);
            definition.initial_variables[0xa4]=definition.initial_variables[0xa5]=1.0f;
            FoitEffectPlayback head;head.initialize(definition);head.persistent_owner=true;
            head.state.variables[0xa4]=0.0f;
            head.start(2);
            check(head.value(0xa4)==1.0f && head.value(0xa5)==1.0f,
                  "Detaching a hidden persistent head restores native render scale");
            definition.animations.resize(3);definition.transitions.resize(3);definition.scripts.resize(3);
            definition.tick_overrides.resize(3);definition.successors.resize(3,2);
            FoitAnimationFrame frame{};frame.ticks=100;definition.animations[2].push_back(frame);
            definition.initial_variables[0x36]=definition.initial_variables[0x37]=1.5f;
            for (float facing : {-1.0f,1.0f}) for (unsigned mode : {1u,2u,3u,4u}) {
                head.initialize(definition);head.combat_entity=true;head.start(2);
                head.x=500;head.y=100;head.state.variables[0x38]=facing;
                head.state.variables[0x3b]=float(mode);
                head.state.variables[0x9e]=16.0f;head.state.variables[0x9f]=10.0f;
                const auto saved=head;
                head.advance({},true);
                check(head.x==(mode==4?500.0f:500.0f+facing*16.0f) && head.y==(mode==4?100.0f:110.0f),
                      "Head physics applies native facing and movement-mode displacement");
                check(head.value(0x9f)==(mode==1||mode==2?8.5f:10.0f) &&
                      head.value(0x9e)==(mode==1||mode==3?14.5f:16.0f),
                      "Head physics applies native gravity and friction by movement mode");
                auto restored=saved;restored.advance({},true);
                check(restored.x==head.x && restored.y==head.y && restored.value(0x9f)==head.value(0x9f),
                      "Restoring the head reproduces its physics step");
            }
            head.initialize(definition);head.start(2);head.native_point_attachments=true;
            head.state.variables[0x39]=7.0f;head.state.variables[0x3b]=4.0f;
            const std::uint32_t tag=0x12345678u;float encoded;std::memcpy(&encoded,&tag,4);
            head.state.variables[0x2d]=encoded;
            FoitScriptState parent;parent.points={{tag,{-20,40}}};parent.point_offset={-3,-2};
            parent.variables[0xa0]=1000.0f;parent.variables[0xa1]=200.0f;
            parent.variables[0xa4]=0.75f;parent.variables[0xa5]=0.6f;parent.variables[0x38]=2.0f;
            head.advance(parent,true);
            check(head.x==1017.0f && head.y==178.0f,"Native head attachment shares integer point transform and exact-one facing");
        }
        {
            FoitEffectPlayback head;
            head.persistent_owner = true;
            FoitScriptState parent;
            parent.move_categories = std::vector<std::uint32_t>{0xf4427707u};
            auto test = step(9);
            test.tests.push_back({0x21,true,{9,0x27},{0,0},{0x24,0xf4427707u}});
            FoitCondition condition{1,0,0,{test},{}};
            check(!head.matches(condition,parent),"Persistent head respects excluded owner move categories");
            parent.move_categories->clear();
            check(head.matches(condition,parent),"Head exclusion permits an owner outside the category");
            condition.steps[0].tests[0].opcode=0x20;
            check(!head.matches(condition,parent),"Head requires positive owner category membership");
            parent.move_categories->push_back(0xf4427707u);
            check(head.matches(condition,parent),"Head accepts a matching required owner category");
            parent.move_categories.reset();
            check(!head.matches(condition,parent),"Unavailable owner categories do not bypass the head condition");
            condition.steps={step(9)};condition.window=2;
            condition.reject=test;condition.reject->tests[0].opcode=0x20;
            parent.move_categories=std::vector<std::uint32_t>{0xf4427707u};
            check(!head.matches(condition,parent),"Owner category checks also bind in a rejection step");
            parent.move_categories->clear();
            check(head.matches(condition,parent),"A nonmatching owner category does not reject the command");
        }
        {
            FoitScriptState state, defaults;
            defaults.variables[0x40] = -3.5f;
            state.variables[0x41] = 99.0f;
            state.team_variables[2] = 99.0f;
            state.bits[0] = false;
            const auto restore = [&](FoitOperand destination) {
                apply_foit_script({{8,false,{1,0x40},{0,0},destination}},state,defaults);
            };
            restore({1,0x41});
            restore({0x19,2});
            restore({0x20,0});
            check(state.variables[0x41]==-3.5f && state.team_variables[2]==-3.5f && state.bits[0]==true,
                  "Default lookup writes through numeric, team and bit destinations");
            defaults.variables[0x40]=0.0f;
            restore({0x20,0});
            check(state.bits[0]==false,"Zero default clears the destination bit");
            defaults.variables[0x40].reset();
            restore({1,0x41});
            check(state.variables[0x41]==-3.5f,"Unavailable default preserves the destination");
            defaults.variables[0x40]=2.0f;
            restore({1,0x42});
            check(!state.variables[0x42],"Default lookup does not enable an unsupported destination");
            state.move_categories=std::vector<std::uint32_t>{0xdeadbeefu};
            apply_foit_assignment({0x26,false,{1,0x27},{0x24,0xdeadbeefu},{0x20,0}},state);
            check(state.bits[0]==true,"Category membership writes an enabled boolean destination");
            apply_foit_assignment({0x27,false,{1,0x27},{0x24,0xdeadbeefu},{0x20,0}},state);
            check(state.bits[0]==false,"Negated category membership clears a matching boolean destination");
            apply_foit_assignment({0x27,false,{1,0x27},{0x24,0x12345678u},{0x19,2}},state);
            check(state.team_variables[2]==1.0f,"Negated category membership writes team state");
        }
        FoitScriptState state;
        FoitInputHistory inputs{};
        auto punch = step(9);
        punch.buttons[1] = 0;
        punch.buttons[6] = 5;
        // The right comparison operand is C, even when B is present.
        punch.tests.push_back({0x10, true, {1, 0x7f}, {0, 0}, {0, 0x40400000}});
        const FoitCondition buffered{1, 5, 0, {punch}, {}};
        inputs[5] = foit_input_sample(8, 2, 2, 0);
        check(!match_foit_condition(buffered, inputs, true, state), "Unknown variables gate the rule");
        state.variables[0x7f] = 1.0f;
        check(match_foit_condition(buffered, inputs, true, state) == 5, "The last buffered sample matches");
        check(!match_foit_condition(buffered, inputs, true, state, 4), "The initiating edge is outside the new move");
        inputs[5] = foit_input_sample(8, 2 | 8, 2 | 8, 0);
        check(!match_foit_condition(buffered, inputs, true, state), "A simultaneous kick suppresses the punch rule");

        auto forward_punch = step(0);
        forward_punch.buttons[0] = 2;
        auto down = step(2);
        down.hold = 1;
        const FoitCondition motion{5, 0, 2, {forward_punch, step(1), down}, step(4)};
        inputs = {};
        inputs[0] = foit_input_sample(4, 1, 1, 0);
        inputs[1].direction = 3;
        inputs[2].direction = inputs[3].direction = 2;
        check(match_foit_condition(motion, inputs, false, state) == 0, "The mirrored motion and held step match");
        check(!match_foit_condition(motion, inputs, true, state), "Facing changes the matched directions");
        inputs[3].direction = 0;
        check(!match_foit_condition(motion, inputs, false, state), "A missing hold fails the motion");
        inputs[1].direction = 0;
        inputs[2].direction = 3;
        inputs[3].direction = inputs[4].direction = 2;
        check(!match_foit_condition(motion, inputs, false, state), "The reject pattern interrupts an otherwise valid motion");

        // A 48-frame command accepts a held step whose 35 additional
        // samples end on the boundary, including a release edge.
        auto back = step(4);
        back.hold = 35;
        const FoitCondition charge{48, 0, 0, {forward_punch, back}, {}};
        for (bool facing : {false, true}) for (bool release : {false, true}) {
            inputs = {};
            inputs[0] = foit_input_sample(facing ? 0 : 4, release ? 0 : 1, release ? 0 : 1, release ? 1 : 0);
            for (unsigned i = 13; i <= 48; ++i) inputs[i].direction = facing ? 4 : 0;
            check(match_foit_condition(charge, inputs, facing, state) == 0, "The final held sample may reach age 48");
            inputs[13].direction = 8;
            inputs[49].direction = facing ? 4 : 0;
            check(!match_foit_condition(charge, inputs, facing, state), "The charge cannot end one sample later");
            inputs[13].direction = facing ? 4 : 0;
            inputs[42].direction = 8;
            check(!match_foit_condition(charge, inputs, facing, state), "A gap inside a charge interrupts the hold");
        }

        const auto held_punch = foit_input_sample(8, 0, 3, 0);
        const auto released_punch = foit_input_sample(8, 0, 0, 3);
        check(held_punch.buttons[0] == 3 && held_punch.buttons[9] == 3,
            "Native state 3 means held, including synthesized two-punch input");
        check(released_punch.buttons[0] == 1 && released_punch.buttons[9] == 1,
            "Native state 1 means released, including synthesized two-punch input");
        auto negative_edge = step(9); negative_edge.buttons[0] = 2;
        inputs = {}; inputs[0] = released_punch;
        check(match_foit_condition({1, 0, 0, {negative_edge}, {}}, inputs, true, state) == 0,
            "State 2 accepts a release edge");
        inputs[0] = held_punch;
        check(!match_foit_condition({1, 0, 0, {negative_edge}, {}}, inputs, true, state),
            "Holding a button does not create another command edge");
        const auto mixed = foit_input_sample(8, 1, 3, 0);
        check(mixed.buttons[7] == 0 && mixed.buttons[9] == 4, "Two-punch edge requires two fresh presses");
        const auto two_punches = foit_input_sample(8, 3, 3, 0);
        check(two_punches.buttons[9] == 0, "Two fresh punches set the two-punch slot");

        // Native slot 0x0f (buttons[12]): LP+LK plus MP/HP/MK/HK.
        // Exhaust all four physical states across six buttons.
        for (unsigned pattern=0; pattern<4096; ++pattern) {
            unsigned press=0, hold=0, release=0;
            for (unsigned button=0; button<6; ++button) {
                const unsigned physical=(pattern>>(button*2))&3;
                if (physical==0) press|=1u<<button;
                if (physical==1) release|=1u<<button;
                if (physical==2) hold|=1u<<button;
            }
            const auto chord=[](unsigned mask) {
                for (unsigned combination : {0x0bu,0x0du,0x19u,0x29u})
                    if ((mask&combination)==combination) return true;
                return false;
            };
            const unsigned expected=chord(press)?0:chord(release)?1:chord(hold)?3:4;
            const auto sample=foit_input_sample(8,press,hold,release);
            check(sample.buttons[12]==expected,"Native chord covers simultaneous press, hold, release and mixed states");
            check(sample.buttons[13]==4&&sample.buttons[14]==4,"Chord synthesis leaves unrelated input slots untouched");
        }
        for (bool facing : {false,true}) {
            auto chord_step=step(0);chord_step.buttons[12]=2;
            inputs={};inputs[2]=foit_input_sample(facing?0:4,0x19,0x19,0);
            const FoitCondition chord_command{1,2,0,{chord_step},{}};
            check(match_foit_condition(chord_command,inputs,facing,state)==2,
                  "Buffered chord press matches in either facing");
            const auto snapshot=inputs;
            inputs[2]=foit_input_sample(facing?0:4,0,0x19,0);
            check(!match_foit_condition(chord_command,inputs,facing,state),"Holding the chord does not repeat its edge");
            inputs[2]=foit_input_sample(facing?0:4,0,0,0x19);
            check(match_foit_condition(chord_command,inputs,facing,state)==2,"Chord release supports negative-edge commands");
            inputs=snapshot;
            check(match_foit_condition(chord_command,inputs,facing,state)==2,"Restored input history reproduces the chord command");
        }

        state.bits[0] = false;
        apply_foit_assignment({1, false, {0, 0x3f800000}, {0, 0}, {0x20, 0}}, state);
        check(state.bits[0] == true, "The frame script can open the rapid-fire flag");
        apply_foit_assignment({3, false, {1, 0x7f}, {0, 0x3f800000}, {1, 0x7f}}, state);
        check(state.variables[0x7f] == 0.0f, "The frame script updates an enabled variable");

        state.variables[0xa8] = 90.0f; state.variables[0x9e] = state.variables[0x9f] = 0.0f;
        apply_foit_assignment({9, false, {1, 0xa8}, {0, 0}, {1, 0x9f}}, state);
        apply_foit_assignment({10, false, {1, 0xa8}, {0, 0}, {1, 0x9e}}, state);
        check(std::abs(*state.variables[0x9f] - 1.0f) < 0.00001f &&
              std::abs(*state.variables[0x9e]) < 0.00001f,
              "Authored projectile angles use sine/cosine in degrees");
        auto defaults = state;
        defaults.variables[0x7f] = 3.0f;
        apply_foit_script({{0x10, true, {0, 0x3f800000}, {0, 0}, {0, 0}},
                          {8, false, {1, 0x7f}, {0, 0}, {1, 0x7f}}}, state, defaults);
        check(state.variables[0x7f] == 3.0f, "Default-slot assignment executes in the arithmetic list");
        auto team_check = step(9);
        team_check.tests.push_back({0x13, true, {0x19, 0x42}, {0, 0}, {0, 0x42c80000}});
        inputs = {};
        inputs[0] = foit_input_sample(8, 0, 0, 0);
        const FoitCondition team_meter{1, 0, 0, {team_check}, {}};
        check(!match_foit_condition(team_meter, inputs, true, state), "Unknown team resources gate a command");
        state.team_variables[0x42] = 100.0f;
        check(match_foit_condition(team_meter, inputs, true, state) == 0, "Team meter can enable Snapback");

        apply_foit_assignment({3,false,{0x19,0x42},{0,0x42c80000},{0x19,0x42}},state);
        check(state.team_variables[0x42]==0.0f,"Authored team meter debit is writable");
        state.move_categories=std::vector<std::uint32_t>{0x13bbb042};
        FoitExpression category{0x20,true,{1,0x27},{0,0},{0x24,0x13bbb042}};
        check(test_foit_expressions({category},state),"Move category membership uses authored tags");
        category.opcode=0x21;
        check(!test_foit_expressions({category},state),"Negated move category membership rejects a tagged move");
        state.variables[4]=0.0f;
        apply_foit_assignment({0x26,false,{1,0x27},{0x24,0x13bbb042},{1,4}},state);
        check(state.variables[4]==1.0f,"Arithmetic category test produces a boolean value");
        {
            FoitScriptState actor, opponent;
            actor.variables[0x3a] = 1.f;
            actor.move_categories = std::vector<std::uint32_t>{0x26dcc58c};
            opponent.move_categories.emplace();
            actor.bind_opponent(opponent);
            opponent.move_categories->push_back(0x26dcc58c);
            FoitExpression test{0x26,false,{0x11,0x27},{0x24,0x26dcc58c},{1,0x3a}};
            apply_foit_assignment(test,actor);
            check(actor.variables[0x3a]==0.f,"Opponent query reads the sampled empty category list");
            actor.bind_opponent(opponent);
            apply_foit_assignment(test,actor);
            check(actor.variables[0x3a]==1.f,"Opponent query sees the next sampled category list");
        }
        // Parasoul child 60 stages the PushBlock hash in slot 5d, then
        // overwrites it with the query result before selecting hitstop.
        {
            FoitScriptState victim;
            victim.variables[0x34]=9.f;
            victim.variables[0x5d]=0.f;
            victim.move_categories.emplace();
            const auto response=[&] {
                apply_foit_script({{1,false,{0x24,28093938},{0,0},{1,0x5d}},
                                   {0x26,false,{1,0x27},{1,0x5d},{1,0x5d}},
                                   {0x0e,false,{0,0x40800000},{1,0x5d},{1,0x34}}},victim,defaults);
            };
            response();
            check(victim.variables[0x5d]==0.f && victim.variables[0x34]==9.f,
                  "An ordinary Brigade hit keeps its full stop");
            victim.move_categories->push_back(28093938);
            response();
            check(victim.variables[0x5d]==1.f && victim.variables[0x34]==4.f,
                  "A matching pushblock category selects the short stop");
        }

        FoitExpression integer_op{0x1c, false, {1, 0}, {1, 1}, {1, 2}};
        state.variables[0] = 5.75f;
        state.variables[1] = 3.25f;
        state.variables[2] = 0.0f;
        apply_foit_assignment(integer_op, state);
        check(state.variables[2] == 7.0f, "Bitwise OR truncates fractional inputs");
        integer_op.opcode = 0x1d;
        apply_foit_assignment(integer_op, state);
        check(state.variables[2] == 1.0f, "Bitwise AND truncates fractional inputs");
        state.variables[0] = 2147483648.0f;
        apply_foit_assignment(integer_op, state);
        check(state.variables[2] == 1.0f, "An out-of-range integer operand leaves the destination unchanged");
        integer_op.opcode = 0x1e;
        state.variables[0] = -2147483648.0f;
        state.variables[1] = -1.0f;
        apply_foit_assignment(integer_op, state);
        check(state.variables[2] == 0.0f, "The minimum script integer has zero remainder when divided by -1");

        state.variables[0]=25.0f;state.variables[2]=0.0f;
        apply_foit_assignment({0x1f,false,{1,0},{0,0},{1,2}},state);
        check(state.variables[2]==5.0f,"Square root normalizes the homing projectile's 3-4-5 direction");
        state.variables[0]=10.0f;state.variables[1]=6.0f;
        apply_foit_assignment({0x22,false,{1,0},{1,1},{1,2}},state);
        check(state.variables[2]==1000000.0f,"Power extracts native decimal ammunition slots");
        state.variables[1]=1000.0f;
        apply_foit_assignment({0x22,false,{1,0},{1,1},{1,2}},state);
        check(state.variables[2]==1000000.0f,"Overflowing power preserves the last finite script value");
        state.variables[0]=10.0f;state.variables[1]=30.0f;state.variables[2]=0.25f;
        apply_foit_assignment({0x73,false,{1,0},{1,1},{1,2}},state);
        check(state.variables[2]==15.0f,"Interpolation reads its destination as the weight before writing");
        state.variables[2]=1.5f;
        apply_foit_assignment({0x73,false,{1,0},{1,1},{1,2}},state);
        check(state.variables[2]==40.0f,"Native interpolation permits trajectory extrapolation");
        state.variables[2]=15.0f;
        apply_foit_assignment({0x74,false,{1,0},{1,1},{1,2}},state);
        check(state.variables[2]==0.25f,"Inverse interpolation reads the old destination");
        state.variables[2]=40.0f;
        apply_foit_assignment({0x74,false,{1,0},{1,1},{1,2}},state);
        check(state.variables[2]==1.5f,"Inverse interpolation does not clamp");
        state.variables[0]=30.0f;state.variables[1]=10.0f;state.variables[2]=15.0f;
        apply_foit_assignment({0x74,false,{1,0},{1,1},{1,2}},state);
        check(state.variables[2]==0.75f,"Inverse interpolation supports reversed endpoints");
        state.variables[1]=30.0f;
        apply_foit_assignment({0x74,false,{1,0},{1,1},{1,2}},state);
        check(state.variables[2]==0.0f,"Equal endpoints produce zero");
        const float vectors[][3] = {{1,0,0},{0,1,90},{-1,0,180},{0,-1,-90},
                                    {1,1,45},{-1,1,135},{-1,-1,-135},{1,-1,-45},
                                    {0,0,0},{-0.0f,-0.0f,0}};
        for (const auto& vector : vectors) {
            state.variables[0]=vector[0];state.variables[1]=vector[1];
            apply_foit_assignment({0x0d,false,{1,0},{1,1},{1,2}},state);
            check(std::abs(*state.variables[2]-vector[2])<0.00002f,
                  "Two-operand angle uses atan2(B,A) in degrees across quadrants");
        }
        for (float input : {-1.0f,0.0f,1.0f}) {
            state.variables[0]=input;
            apply_foit_assignment({0x75,false,{1,0},{0,0},{1,2}},state);
            check(std::abs(*state.variables[2]-(1.0f-input)*90.0f)<0.00002f,
                  "Inverse cosine returns degrees including both domain endpoints");
        }
        state.variables[0]=0.5f;
        apply_foit_assignment({0x75,false,{1,0},{0,0},{1,2}},state);
        check(std::abs(*state.variables[2]-60.0f)<0.00001f,
              "Inverse cosine handles an interior nonzero operand");
        state.variables[0]=2.0f;state.variables[2]=123.0f;
        apply_foit_assignment({0x75,false,{1,0},{0,0},{1,2}},state);
        check(state.variables[2]==123.0f,"Out-of-domain inverse cosine preserves the destination");
        state.variables[1].reset();state.variables[2]=123.0f;
        apply_foit_assignment({0x0d,false,{1,0},{1,1},{1,2}},state);
        check(state.variables[2]==123.0f,"Unknown angle operands preserve the destination");
        state.points={{0x989071a9u,{70023,-98}}};state.variables[0xa8]=0.0f;
        apply_foit_assignment({0x2c,false,{1,0x27},{0x24,0x989071a9u},{1,0xa8}},state);
        check(state.variables[0xa8]==70023.0f,"Native named attachment point X is retained");
        FoitEffectPlayback attached;
        for(auto& slot:attached.state.variables)slot=0.0f;
        attached.apply({{0x2d,false,{9,0x27},{0x24,0x989071a9u},{1,0xa8}}},state);
        check(attached.value(0xa8)==-98.0f,"Child attachment point Y reads its parent's current sprite");
        state.points.push_back({0xb1271b38u,{20,40}});state.point_offset={-3,-2};
        state.variables[0x38]=-1.0f;state.variables[0xa4]=2.0f;state.variables[0xa5]=0.5f;
        attached.apply({{0x28,false,{9,0x27},{0x24,0xb1271b38u},{1,0xa8}}},state);
        check(attached.value(0xa8)==-34.0f,"World point X subtracts sprite origin, scales and mirrors");
        attached.apply({{0x29,false,{9,0x27},{0x24,0xb1271b38u},{1,0xa8}}},state);
        check(attached.value(0xa8)==-19.0f,"World point Y subtracts sprite origin before vertical conversion");
        for (float facing : {1.0f,-1.0f,0.0f,2.0f}) {
            state.variables[0x38]=facing;
            state.variables[0xa4]=0.75f;state.variables[0xa5]=0.6f;
            state.points.back().position={-20,40};
            state.variables[0xa8]=999.0f;
            apply_foit_assignment({0x28,false,{1,0x27},{0x24,0xb1271b38u},{1,0xa8}},state);
            check(state.variables[0xa8]==(facing==1.0f?-17.0f:17.0f),
                  "Fighter point X truncates scaled negative offsets and mirrors unless facing is exactly one");
            attached.apply({{0x28,false,{9,0x27},{0x24,0xb1271b38u},{1,0xa8}}},state);
            check(attached.value(0xa8)==*state.variables[0xa8],"Owner and fighter point queries agree");
            apply_foit_assignment({0x29,false,{1,0x27},{0x24,0xb1271b38u},{1,0xa8}},state);
            check(state.variables[0xa8]==-22.0f,"Fighter point Y truncates before coordinate conversion independently of facing");
        }
        state.team_variables[2]=0.0f;
        apply_foit_assignment({0x28,false,{1,0x27},{0x24,0xb1271b38u},{0x19,2}},state);
        check(state.team_variables[2]==17.0f,"Point query can write enabled team state");
        state.bits[0]=false;
        apply_foit_assignment({0x29,false,{1,0x27},{0x24,0xb1271b38u},{0x20,0}},state);
        check(state.bits[0]==true,"Point query can write enabled boolean state");
        const auto saved=state;
        state.points.clear();
        apply_foit_assignment({0x28,false,{1,0x27},{0x24,0xb1271b38u},{1,0xa8}},state);
        check(state.variables[0xa8]==0.0f,"Missing fighter point clears the previous pose offset");
        state=saved;
        state.variables[0xa8].reset();
        apply_foit_assignment({0x28,false,{1,0x27},{0x24,0xb1271b38u},{1,0xa8}},state);
        check(!state.variables[0xa8],"Point query does not enable unsupported host destinations");
        state.points.clear();
        attached.apply({{0x2c,false,{9,0x27},{0x24,0x989071a9u},{1,0xa8}}},state);
        check(attached.value(0xa8)==0.0f,"A missing attachment tag clears the previous sprite's point");
        FoitEffectPlayback child;
        child.state.bits[0]=true;
        child.spawner.emplace().bits[0]=false;
        FoitScriptState manager;manager.bits[0]=false;
        {
            FoitEffectPlayback effect;
            effect.spawner.emplace().bits.fill(false);
            effect.opponent.bits.fill(false);
            effect.state.bits[0]=true;
            FoitScriptState parent;
            parent.bits.fill(false);
            effect.apply({{1,false,{0x20,0},{0,0},{0x30,0}},
                          {1,false,{0x30,0},{0,0},{0x2a,0}},
                          {1,false,{0x28,0},{0,0},{0xb2,0x42800000}}},parent);
            for(const auto& write:effect.parent_writes)apply_foit_assignment(write,parent);
            check(parent.bits[31]==true && parent.bits[32]==false &&
                effect.spawner->bits[63]==false && effect.spawner->bits[95]==true,
                "Child forwards opponent flags to distinct parent and spawner words");
        }
        child.apply({{0x0e,false,{0,0x3f800000},{0x20,0},{0xb0,0}}},{});
        for(const auto& write:child.spawner_writes)apply_foit_assignment(write,manager);
        check(manager.bits[0].value_or(false),"Deferred manager write tests the child's bit, not the manager's bit");
        {
            FoitScriptState controller,source,defaults;
            controller.variables[0x7d]=10;controller.variables[0x7f]=0;
            source.variables[0x34]=7;source.variables[0x42]=100;source.variables[0x05]=1;
            source.bits[2]=false;source.move_categories=std::vector<std::uint32_t>{0x12345678};
            controller.last_contact=std::make_shared<const FoitScriptState>(source);
            const auto saved=controller;
            apply_foit_contact_expression({2,false,{0x81,0x34},{1,0x7d},{0x81,0x34}},controller,defaults);
            check(controller.last_contact->variables[0x34]==17 && controller.contact_writes.size()==1,
                "Hitstop arithmetic writes through the actual last-contact relation");
            check(saved.last_contact->variables[0x34]==7,"Saved contact state owns its immutable source context");
            check(test_foit_expressions({{0x20,true,{0x81,0x27},{0,0},{0x24,0x12345678}}},controller),
                "Counter eligibility can query the incoming source's move categories");
            apply_foit_contact_expression({1,false,{0,0},{0,0},{0x81,0x05}},controller,defaults);
            check(controller.last_contact->variables[0x05]==1,"Engine-owned source slots remain read-only");
            source.bits.fill(false);
            source.bits[35].reset();
            controller.bind_opponent(source);
            const auto snapshot=controller;
            controller.bits[0]=true;
            apply_foit_opponent_expression({1,false,{0x20,0},{0,0},{0x30,0x40000000}},controller,defaults);
            apply_foit_assignment({1,false,{0x30,0x40000000},{0,0},{1,0x7f}},controller);
            check(controller.variables[0x7f]==1 && (*snapshot.opponent_bits)[2]==false,
                "Opponent flag reads see writes without changing snapshots");
            apply_foit_opponent_expression({1,false,{0,0x3f800000},{0,0},{0x32,0x42000000}},controller,defaults);
            check(controller.opponent_writes.size()==32,"Only changed, modeled flags are queued");
            for(const auto& write:controller.opponent_writes)apply_foit_assignment(write,source);
            check(source.bits==*controller.opponent_bits && source.bits[31]==false && source.bits[32]==true &&
                !source.bits[35] && source.bits[63]==true && source.bits[64]==false,"Word boundaries and replay");
            controller.opponent_writes.clear();
            apply_foit_opponent_expression({1,false,{0,0x3f800000},{0,0},{0x32,0x42c00000}},controller,defaults);
            check(controller.opponent_writes.empty(),"Fourth word is outside native storage");
            apply_foit_opponent_expression({2,false,{0x11,0x42},{1,0x7d},{0x11,0x42}},controller,defaults);
            check((*controller.opponent_variables)[0x42]==110 && controller.opponent_writes.size()==1,
                "Authored opponent meter writes remain separate from projectile source writes");
            FoitInputHistory delayed;for(auto& input:delayed)input.direction=8;
            delayed[0].direction=0;FoitCondition forward;forward.window=1;forward.steps={step(0)};
            controller.variables[0x8d]=3;
            check(!match_foit_condition(forward,delayed,true,controller),"Poison delay hides a newly pressed direction");
            delayed[3].direction=0;
            check(match_foit_condition(forward,delayed,true,controller)==0,"Delayed input becomes visible at its native history offset");
            controller.native_hit_pending=true;
            apply_foit_assignment({0x2a,false,{1,0},{0,0},{1,0x7f}},controller);
            check(controller.variables[0x7f]==1 && controller.native_hit_pending==true,"Pending-hit query preserves the hit");
            apply_foit_assignment({0x2b,false,{1,0},{0,0},{1,0x7f}},controller);
            check(controller.variables[0x7f]==1 && controller.native_hit_pending==false,"Pending-hit consume cancels the hit once");
            apply_foit_assignment({0x2b,false,{1,0},{0,0},{1,0x7f}},controller);
            check(controller.variables[0x7f]==0,"An already consumed hit cannot be consumed again");
        }
        {
            // 004989B5: a stage button lock rejects an earlier ordinary
            // command, but accepts an authored exception or flag-2 link.
            FoitScriptState locked;
            locked.buttons_locked=true;locked.variables[0x1b]=1.f;
            std::vector<std::vector<std::uint32_t>> tags={{},{95925708u}};
            locked.category_definitions=&tags;
            std::vector<FoitTransition> links(2);
            links[0].target=0;links[1].target=1;
            const auto choose=[&] {
                return select_foit_transition(links,[](unsigned){return true;},
                    [](const FoitCondition&){return std::optional<unsigned>{0};},&locked);
            };
            check(choose()==1,"Stage lock selects OKWithButtonsLocked despite earlier input match");
            links[0].condition.flags=2;
            check(choose()==0,"Flag-2 transition remains available during the stage lock");
            links[0].condition.flags=0;locked.variables[0x1b]=0.f;
            check(choose()==0,"Offscreen selectors are exempt from the point button lock");
            locked.variables[0x1b]=1.f;locked.buttons_locked=false;
            check(choose()==0,"Ordinary priority is restored when the stage unlocks");
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
