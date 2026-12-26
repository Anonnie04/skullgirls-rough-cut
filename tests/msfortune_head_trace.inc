// Included by the Fortune test after the shared build is available.
// Inputs pass through practice_tick; no move, head mode or tag is seeded.
namespace fortune_head_trace {
#include "combat_fixture.inc"

void cancel_regression(Menu& m) {
    load_combat_data(m,"filia");load_combat_data(m,"msfortune");
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;m.training_options.clear();
    for(unsigned side:{0u,1u})for(bool right:{false,true})for(bool held:{false,true})for(bool restore:{false,true}) {
        m.fighters[side]={character("msfortune")};m.fighters[1-side]={character("filia")};
        m.locked_colors[0]=m.locked_colors[1]={0};
        m.practice_starts[side]=right?1200.f:2550.f;
        m.practice_starts[1-side]=m.practice_starts[side]+(right?1300.f:-1300.f);
        m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};
        m.practice_stage_tick=0;m.next_effect_id=1;m.reset_practice();m.practice_presentation={};
        m.practice_players[0].set_meter(500.f);m.practice_players[1].set_meter(500.f);
        const auto key=[&](unsigned tick) {
            unsigned value=tick==4||tick==180?4u:tick==5||tick==181?5u:
                tick==6||tick==182?17u:tick>=183&&tick<(held?332u:184u)?16u:0u;
            if(!right)value=(value&~3u)|((value&1u)<<1)|((value&2u)>>1);
            return value;
        };
        for(unsigned tick=0;tick<552;++tick) {
            if(restore&&tick==203) {
                const auto saved=m.capture_netplay_state();
                for(unsigned branch=0;branch<7;++branch) {
                    m.practice_keys_held={branch?0u:18u,branch?0u:129u};m.practice_tick();
                }
                m.load_netplay_state(saved);
            }
            m.practice_keys_held={};m.practice_keys_held[side]=key(tick);m.practice_tick();
            const auto& body=*m.practice_players[side].msfortune;
            if(tick==203)check(body.move==(held?161u:162u),
                "Legal Cat Call marker rescans the original attach/cancel links on tick203");
            if(tick==213&&!held)check(body.move==21,
                "Released Cat Call returns to Stand on the original tick213");
            if(tick==234&&!held) {
                const auto head=std::find_if(m.practice_effects.begin(),m.practice_effects.end(),[&](const auto& effect) {
                    return effect.alive&&effect.persistent_owner&&effect.side==side;
                });
                check(head!=m.practice_effects.end()&&head->move==18&&head->pose==1065,
                    "Released Cat Call preserves the original later visible head turn");
            }
        }
        check(m.practice_players[side].msfortune->value(0x8b)==(held?0.f:1.f),
            "Held Cat Call reattaches and short Cat Call remains headless after legal inputs");
    }
}

int run(Menu& m, bool restore) {
    load_combat_data(m,"filia");load_combat_data(m,"msfortune");
    m.practice_width=3750;m.practice_height=2000;m.practice_floor=64;
    m.local_versus=true;m.training_options.clear();
    std::cout.precision(std::numeric_limits<float>::max_digits10);
    for(std::string id;std::cin>>id;) {
        std::string opponent;unsigned side,count;bool right,team_mode;
        if(!(std::cin>>opponent>>side>>right>>team_mode>>count)||side>1||count>2400||!count||
           (opponent!="filia"&&opponent!="msfortune"))throw std::runtime_error("Invalid Fortune head input");
        const auto fortune=character("msfortune");
        m.fighters[side]=team_mode?std::vector<int>{fortune,character("filia")}:std::vector<int>{fortune};
        m.fighters[1-side]={character(opponent)};
        m.locked_colors[side]=team_mode?std::vector<std::size_t>{0,0}:std::vector<std::size_t>{0};
        m.locked_colors[1-side]={0};
        const float x=right?1200.f:2550.f;
        m.practice_starts[side]=x;m.practice_starts[1-side]=x+(right?1300.f:-1300.f);
        m.practice_keys_held=m.practice_keys_previous=m.practice_attack_edges={};
        m.practice_stage_tick=0;m.next_effect_id=1;m.reset_practice();m.practice_presentation={};
        m.practice_players[0].set_meter(500.f);m.practice_players[1].set_meter(500.f);
        for(unsigned tick=0;tick<count;++tick) {
            if(restore&&(tick==count/3||tick==count*2/3)) {
                const auto saved=m.capture_netplay_state();
                for(unsigned branch=0;branch<7;++branch) {
                    m.practice_keys_held={branch?0u:18u,branch?0u:129u};m.practice_tick();
                }
                m.load_netplay_state(saved);
            }
            for(auto& mask:m.practice_keys_held)
                if(!(std::cin>>mask)||mask>1023)throw std::runtime_error("Invalid Fortune head mask");
            m.practice_tick();
            const auto& team=m.practice_teams[side];
            const Menu::PracticeFighter* owner=team.active_slot==0?&m.practice_players[side]:
                team.assist&&team.assist->actor.slot==0?&team.assist->fighter:nullptr;
            const auto* body=owner&&owner->msfortune?&*owner->msfortune:nullptr;
            const auto* state=body?&body->state:team.effect_owners[0]?&*team.effect_owners[0]:nullptr;
            unsigned heads=0;const skullgirls::FoitEffectPlayback* head=nullptr;
            for(const auto& effect:m.practice_effects)
                if(effect.persistent_owner&&effect.side==side&&effect.palette_slot==0&&effect.alive) {
                    ++heads;head=&effect;
                }
            std::cout<<id<<' '<<tick<<' '<<team.active_slot<<' '
                <<(body?int(body->move):-1)<<' '
                <<(state?state->variables[0x8b].value_or(0.f):-1.f)<<' '
                <<(state?state->variables[0xb0].value_or(0.f):-1.f)<<' '
                <<heads<<' '<<(head?int(head->move):-1)<<' '<<(head?head->pose:0u)<<' '
                <<(head?head->x:0.f)<<' '<<(head?head->y:0.f)<<' '
                <<(head?head->facing_right:false)<<' '<<(head?head->value(0xa4):0.f)<<' '
                <<(head?head->value(0xa6):0.f)<<' '
                <<m.practice_players[side].exact_meter()<<' '
                <<m.hud_stats[0].life<<' '<<m.hud_stats[1].life<<' '
                <<Menu::online_state_checksum(m.capture_netplay_state())<<'\n';
        }
    }
    return 0;
}
}
