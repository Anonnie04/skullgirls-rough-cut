// Export the decoded native move tables for executable/data parity audits.
#include "sprite_asset.hpp"
#include <iomanip>
#include <iostream>

namespace {
using namespace skullgirls;
template<class Range,class Emit> void array(const Range& values,Emit emit) {
    std::cout<<'[';bool comma=false;
    for(const auto& value:values){if(comma)std::cout<<',';comma=true;emit(value);}
    std::cout<<']';
}
void operand(FoitOperand value){std::cout<<'['<<unsigned(value.flags)<<','<<value.value<<']';}
void script(const std::vector<FoitExpression>& expressions) {
    array(expressions,[](const auto& e){
        std::cout<<'['<<unsigned(e.opcode)<<','<<(e.comparison?"true":"false")<<',';
        operand(e.left);std::cout<<',';operand(e.right);std::cout<<',';operand(e.destination);std::cout<<']';
    });
}
void step(const FoitInputStep& value) {
    std::cout<<"{\"directions\":";array(value.directions,[](auto n){std::cout<<unsigned(n);});
    std::cout<<",\"buttons\":";array(value.buttons,[](auto n){std::cout<<unsigned(n);});
    std::cout<<",\"hold\":"<<value.hold<<",\"invert\":"<<(value.invert_direction?"true":"false")<<",\"tests\":";
    script(value.tests);std::cout<<'}';
}
void condition(const FoitCondition& value) {
    std::cout<<"{\"window\":"<<value.window<<",\"buffer\":"<<value.buffer<<",\"flags\":"<<unsigned(value.flags)<<",\"steps\":";
    array(value.steps,step);std::cout<<",\"reject\":";if(value.reject)step(*value.reject);else std::cout<<"null";std::cout<<'}';
}
template<class Data> void payload(const Data& value) {
    std::cout<<",\"serialized_flags\":"<<value.serialized_flags;
    if(value.draw_layer)std::cout<<",\"draw_layer\":"<<unsigned(*value.draw_layer);
    std::cout<<",\"flags\":"<<unsigned(value.script_flags)<<",\"script\":";script(value.script);
    std::cout<<",\"clear_hit\":"<<(value.clear_hit?"true":"false")<<",\"hit\":";
    if(value.hit) {
        const auto& hit=*value.hit;
        std::cout<<"{\"stun\":"<<hit.stun<<",\"stop\":"<<hit.stop<<",\"damage\":"<<hit.damage
            <<",\"height\":"<<unsigned(hit.height)<<",\"strength\":"<<unsigned(hit.strength)<<",\"meter\":"<<hit.meter
            <<",\"minimum_scaling\":"<<hit.minimum_scaling<<",\"chip\":"<<hit.chip
            <<",\"reaction\":"<<unsigned(hit.reaction)<<",\"effect\":"<<hit.effect
            <<",\"hit_flags\":"<<unsigned(hit.flags)<<",\"extra_flags\":"<<unsigned(hit.extra_flags)
            <<",\"child_on_hit\":"<<hit.child_on_hit
            <<",\"responses\":";array(hit.responses,[](auto n){std::cout<<unsigned(n);});std::cout<<",\"scripts\":";
        array(hit.scripts,script);std::cout<<'}';
    }else std::cout<<"null";
    std::cout<<",\"spawns\":";array(value.spawns,[](const auto& spawn){
        std::cout<<"{\"child\":"<<spawn.child<<",\"x\":"<<spawn.x<<",\"y\":"<<spawn.y<<",\"flags\":"<<unsigned(spawn.flags)<<",\"script\":";
        script(spawn.script);std::cout<<'}';
    });
    std::cout<<",\"sounds\":";array(value.sounds,[](auto n){std::cout<<n;});
    std::cout<<",\"destroy\":"<<(value.destroys_entity?"true":"false");
}
void frame(const FoitAnimationFrame& value) {
    std::cout<<"{\"ticks\":"<<value.ticks<<",\"sprites\":";array(value.sprites,[](auto n){std::cout<<n;});payload(value);
    std::cout<<",\"variants\":";array(value.variants,[](const auto& variant){
        std::cout<<"{\"condition\":";condition(variant.condition);std::cout<<",\"duration\":";
        if(variant.duration)std::cout<<*variant.duration;else std::cout<<"null";
        payload(variant);std::cout<<'}';
    });std::cout<<'}';
}
void table(const FoitMoveTable& value) {
    std::cout<<"{\"entity_name\":"<<std::quoted(value.entity_name)<<",\"initial\":";array(value.initial_variables,[](auto n){std::cout<<n;});
    std::cout<<",\"draw_layer\":"<<unsigned(value.draw_layer);
    std::cout<<",\"camera_bounds\":";array(value.camera_bounds,[](auto n){std::cout<<n;});
    std::cout<<",\"entity_scripts\":";array(value.entity_scripts,script);
    std::cout<<",\"moves\":[";
    for(unsigned i=0;i<value.animations.size();++i) {
        if(i)std::cout<<',';
        std::cout<<"{\"index\":"<<i<<",\"name\":"<<std::quoted(value.names.at(i))<<",\"successor\":"<<value.successors.at(i)<<",\"script\":";
        script(value.scripts.at(i));std::cout<<",\"categories\":";array(value.categories.at(i),[](auto n){std::cout<<n;});
        std::cout<<",\"transitions\":";array(value.transitions.at(i),[](const auto& link){
            std::cout<<"{\"target\":"<<link.target<<",\"condition\":";condition(link.condition);std::cout<<'}';
        });
        std::cout<<",\"tick\":";
        if(value.tick_overrides.at(i)) {
            std::cout<<"{\"condition\":";condition(value.tick_overrides.at(i)->condition);
            std::cout<<",\"frame\":";frame(value.tick_overrides.at(i)->frame);std::cout<<'}';
        }else std::cout<<"null";
        std::cout<<",\"frames\":";array(value.animations[i],frame);std::cout<<'}';
    }
    std::cout<<"],\"children\":";array(value.children,table);std::cout<<'}';
}
}
int main(int argc,char** argv) {
    if(argc!=3){std::cerr<<"Usage: skullgirls-foit-dump <data-directory> <character>\n";return 2;}
    try {
        std::cout<<std::setprecision(9);
        table(skullgirls::CharacterAssets(argv[1],argv[2]).read_animations(true));std::cout<<'\n';
        return std::cout?0:1;
    }catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 1;}
}
