#pragma once
#ifndef _WIN32
#include "controller_input.hpp"
#include <SDL2/SDL.h>
namespace skullgirls {
class LinuxControllers {
    std::array<SDL_GameController*,5> pads{};
public:
    ~LinuxControllers(){for(auto* p:pads)if(p)SDL_GameControllerClose(p);}
    std::array<ControllerSample,5> poll(){
        SDL_GameControllerUpdate();
        for(auto& p:pads)if(p&&!SDL_GameControllerGetAttached(p)){SDL_GameControllerClose(p);p=nullptr;}
        for(int i=0;i<SDL_NumJoysticks();++i){
            if(!SDL_IsGameController(i))continue;
            const auto id=SDL_JoystickGetDeviceInstanceID(i);bool known=false;
            for(auto* p:pads)if(p&&SDL_JoystickInstanceID(SDL_GameControllerGetJoystick(p))==id)known=true;
            if(known)continue;
            for(auto& p:pads)if(!p){p=SDL_GameControllerOpen(i);break;}
        }
        std::array<ControllerSample,5> samples{};
        for(unsigned i=0;i<pads.size();++i)if(auto* p=pads[i]){
            auto& s=samples[i];s.connected=true;if(const char* name=SDL_GameControllerName(p))s.name=name;
            s.instance_id=std::uint32_t(SDL_JoystickInstanceID(SDL_GameControllerGetJoystick(p)));
            // SDL2/SDL3 share the first fifteen gamepad buttons and six axes.
            for(unsigned b=0;b<15;++b)if(SDL_GameControllerGetButton(p,SDL_GameControllerButton(b)))s.buttons|=1u<<b;
            for(unsigned a=0;a<6;++a)s.axes[a]=SDL_GameControllerGetAxis(p,SDL_GameControllerAxis(a));
        }
        return samples;
    }
};
}
#endif
