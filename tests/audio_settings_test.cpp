#include "audio.hpp"
#include <iostream>
int main(int argc,char** argv){if(argc<2)return 2;try{skullgirls::run_audio_settings_test(argv[1]);return 0;}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
