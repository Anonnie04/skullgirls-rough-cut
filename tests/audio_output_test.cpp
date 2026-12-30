#include "audio.hpp"
#include <iostream>
int main(int argc,char** argv) {
    if(argc!=2)return 2;
    try {
#ifdef _WIN32
        // XAudio2 advances source counters even with a silent mastering voice.
        skullgirls::run_audio_smoke_test(argv[1],true);
#else
        // Linux checks the mixed samples through the SDL dummy driver.
        skullgirls::run_audio_smoke_test(argv[1]);
#endif
        return 0;
    } catch(const std::exception& e) {
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
