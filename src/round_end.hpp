#pragma once

#include <algorithm>
#include <string>

namespace skullgirls {

// UIHudHandler::OnMessage (FUN_00636210), native outcomes 1..6.
struct RoundEnd {
    enum class Outcome { none, p1_timeout, p2_timeout, draw, p1_ko, p2_ko, double_ko };
    Outcome outcome=Outcome::none;
    unsigned life_percent=0, frame=0;
    bool perfect=false;

    void start(bool timeout,bool p1_defeated,bool p2_defeated,unsigned life,bool flawless) {
        *this={};
        if(!p1_defeated&&!p2_defeated)return;
        if(p1_defeated&&p2_defeated)outcome=timeout?Outcome::draw:Outcome::double_ko;
        else if(timeout)outcome=p1_defeated?Outcome::p2_timeout:Outcome::p1_timeout;
        else outcome=p1_defeated?Outcome::p2_ko:Outcome::p1_ko;
        perfect=!timeout&&p1_defeated!=p2_defeated&&flawless;
        // Native non-perfect KO captions never select WinnerLife100, even
        // when a rounded life percentage happens to be 100.
        life_percent=perfect?100u:std::min(life,99u);
    }
    void advance() { if(visible())++frame; }
    bool visible() const { return outcome!=Outcome::none&&frame<208; }
    std::string header_key() const {
        switch(outcome) {
        case Outcome::p1_timeout:return "P1WinByTO";
        case Outcome::p2_timeout:return "P2WinByTO";
        case Outcome::draw:return "DrawTop";
        case Outcome::p1_ko:return "P1Win";
        case Outcome::p2_ko:return "P2Win";
        case Outcome::double_ko:return "DoubleKOTop";
        default:return {};
        }
    }
    std::string footer_key() const {
        switch(outcome) {
        case Outcome::p1_timeout:case Outcome::p2_timeout:return "TimeOut";
        case Outcome::draw:return "Draw";
        case Outcome::double_ko:return "DoubleKO";
        case Outcome::p1_ko:case Outcome::p2_ko:
            return life_percent<10?"WinnerLife1":life_percent<25?"WinnerLife10":
                life_percent<35?"WinnerLife25":life_percent<50?"WinnerLife35":
                life_percent<75?"WinnerLife50":life_percent<100?"WinnerLife75":"WinnerLife100";
        default:return {};
        }
    }
};

}
