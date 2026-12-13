#include "round_end.hpp"
#include <iostream>
#include <stdexcept>
#include <utility>

void check(bool value,const char* message){if(!value)throw std::runtime_error(message);}
int main() {
    using skullgirls::RoundEnd;
    try {
        struct Case { bool timeout,p1,p2;const char* header;const char* footer; };
        for(const auto& c:{Case{false,false,true,"P1Win","WinnerLife50"},
                            Case{false,true,false,"P2Win","WinnerLife50"},
                            Case{true,false,true,"P1WinByTO","TimeOut"},
                            Case{true,true,false,"P2WinByTO","TimeOut"},
                            Case{true,true,true,"DrawTop","Draw"},
                            Case{false,true,true,"DoubleKOTop","DoubleKO"}}) {
            RoundEnd result;result.start(c.timeout,c.p1,c.p2,74,false);
            check(result.header_key()==c.header&&result.footer_key()==c.footer,"Match original outcome caption keys");
            check(result.frame==0&&result.visible(),"Round-end timeline starts on its first frame");
            for(unsigned i=0;i<207;++i)result.advance();
            check(result.visible()&&result.frame==207,"Last authored frame remains visible");
            result.advance();check(!result.visible()&&result.frame==208,"Timeline completes after 208 ticks");
            result.advance();check(result.frame==208,"Completed timeline does not restart");
        }
        for(const auto& item:{std::pair<unsigned,const char*>{0,"WinnerLife1"},{9,"WinnerLife1"},{10,"WinnerLife10"},
              {24,"WinnerLife10"},{25,"WinnerLife25"},{34,"WinnerLife25"},{35,"WinnerLife35"},{49,"WinnerLife35"},
              {50,"WinnerLife50"},{74,"WinnerLife50"},{75,"WinnerLife75"},{100,"WinnerLife75"}}) {
            RoundEnd result;result.start(false,false,true,item.first,false);
            check(result.footer_key()==item.second,"Native remaining-life caption thresholds");
        }
        RoundEnd result;result.start(false,false,true,99,true);
        check(result.perfect&&result.footer_key()=="WinnerLife100","Perfect flag overrides rounded life percentage");
        result.start(true,false,true,100,true);check(!result.perfect,"Timeout victory cannot select Perfect");
        result.start(false,true,true,100,true);check(!result.perfect,"Double KO cannot select Perfect");
        result.start(false,false,false,100,true);check(!result.visible()&&result.header_key().empty(),"No winner does not begin an ending");
        std::cout<<"All six native outcomes, life-caption thresholds, Perfect gates and round-end timeline passed\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
