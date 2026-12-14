#include "foit_damage.hpp"
#include <cstring>
#include <iostream>
#include <stdexcept>

namespace {
using namespace skullgirls;
std::uint32_t bits(float value){std::uint32_t out;std::memcpy(&out,&value,4);return out;}
float number(std::uint32_t value){float out;std::memcpy(&out,&value,4);return out;}
void check(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
void evaluate(){
    std::int32_t damage;std::array<std::uint32_t,11> input;
    while(std::cin>>damage){
        for(auto& word:input)if(!(std::cin>>word))throw std::runtime_error("Invalid damage case");
        FoitDamageContext c;c.scaling=number(input[0]);c.minimum_scaling=number(input[1]);
        c.undizzy=number(input[2]);c.undizzy_limit=number(input[3]);c.point=number(input[4]);
        c.state_16=number(input[5]);c.state_83=number(input[6]);c.capture_minimum=number(input[7]);
        const auto flags=input[8];c.victim_is_owner=flags&1;c.attacker_present=flags&2;
        c.reciprocal_capture=flags&4;c.attacker_has_linked_entity=flags&8;c.attacker_flag25=flags&16;
        c.attacker_categories=input[9];c.victim_categories=input[10];
        const auto out=foit_scale_damage(damage,c);std::cout<<out.damage<<' '<<bits(out.scaling)<<'\n';
    }
}
void combo_records() {
    unsigned hits,scale,flags,excluded;
    while(std::cin>>hits>>scale>>flags>>excluded) {
        FoitScriptState victim,source;
        victim.variables[0x53]=number(scale);
        if(excluded)source.move_categories=std::vector<std::uint32_t>{category_hash("NoComboHit")};
        foit_combo_record(hits,victim,flags,foit_damage_categories(source));
        std::cout<<hits<<' '<<bits(*victim.variables[0x53])<<'\n';
    }
}
void verify(){
    FoitScriptState victim,source;
    victim.variables[0x53]=1.f;
    unsigned hits=0;
    foit_combo_record(hits,victim,0xa0001a,foit_damage_categories(source));
    check(!hits,"BlockStunStart must not count a hit");
    for(unsigned i=0;i<2;++i)foit_combo_record(hits,victim,0x84001a,foit_damage_categories(source));
    check(hits==2 && victim.variables[0x53]==1.f,"First two reactions preserve the starting scale");
    foit_combo_record(hits,victim,0x84001a,foit_damage_categories(source));
    check(hits==3 && victim.variables[0x53]==.875f,"Third hit changes the following damage scale");
    source.move_categories=std::vector<std::uint32_t>{category_hash("NoComboHit")};
    foit_combo_record(hits,victim,0x84001a,foit_damage_categories(source));
    check(hits==3 && victim.variables[0x53]==.875f,"NoComboHit leaves count and scale unchanged");
    source.move_categories.reset();
    for(unsigned i=0;i<40;++i)foit_combo_record(hits,victim,0x84001a,foit_damage_categories(source));
    check(victim.variables[0x53]==.2f,"Long combo clamps the carried scale");
    FoitDamageContext c;c.scaling=0;
    check(foit_scale_damage(999,c).damage==199,"Sub-1000 damage has 20 percent minimum");
    check(foit_scale_damage(1000,c).damage==275,"1000 damage has 27.5 percent minimum");
    check(foit_scale_damage(-1000,c).damage==-275,"Signed damage retains its sign");
    c.minimum_scaling=0.7f;check(foit_scale_damage(1000,c).damage==700,"Descriptor minimum overrides the ordinary floor");
    c.attacker_present=false;check(foit_scale_damage(1000,c).damage==275,"Missing attacker ignores descriptor overrides");
    c.attacker_present=true;c.minimum_scaling=0;c.attacker_categories=damage_level3;
    check(foit_scale_damage(1000,c).damage==450,"Lv3 minimum");
    c.attacker_categories=damage_level3_flag25;c.attacker_flag25=true;
    check(foit_scale_damage(1000,c).damage==375,"Conditional Lv3 flag-25 minimum");
    c.attacker_categories=damage_level5;
    check(foit_scale_damage(1000,c).damage==550,"Lv5 minimum");
    c.attacker_categories=damage_respect_capture_minimum;c.capture_minimum=-0.8f;
    check(foit_scale_damage(1000,c).damage==275,"Capture minimum requires a reciprocal relation");
    c.reciprocal_capture=true;check(foit_scale_damage(1000,c).damage==800,"Native negative capture minimum");
    c={};c.undizzy=240;check(foit_scale_damage(1000,c).damage==550,"Maximum-undizzy scaling");
    c.state_83=1;check(foit_scale_damage(1000,c).damage==450,"Maximum-undizzy timer branch");
    c.state_16=2;check(foit_scale_damage(1000,c).damage==225,"State-16 halving occurs after the minimum clamp");
    c.point=0;check(foit_scale_damage(1000,c).damage==1000,"Non-point entities skip owner-only scaling");
    FoitScriptState tags;tags.move_categories=std::vector<std::uint32_t>{};
    check(foit_damage_categories(tags)==0,"Unknown/empty categories do not grant a super minimum");
}
}
int main(int argc,char** argv){try{
    if(argc==2&&std::string(argv[1])=="--evaluate")evaluate();
    else if(argc==2&&std::string(argv[1])=="--combo")combo_records();
    else {verify();std::cout<<"Original damage minima, capture, signed and undizzy branches passed\n";}
}catch(const std::exception& error){std::cerr<<error.what()<<'\n';return 1;}}
