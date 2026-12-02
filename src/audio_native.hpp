#pragma once
#include <filesystem>
#include <stdexcept>
#include <string>
#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <xaudio2.h>
#include <stdexcept>
using FAudio=IXAudio2;
using FAudioSourceVoice=IXAudio2SourceVoice;
using FAudioMasteringVoice=IXAudio2MasteringVoice;
using FAudioWaveFormatEx=WAVEFORMATEX;
using FAudioBuffer=XAUDIO2_BUFFER;
using FAudioVoiceState=XAUDIO2_VOICE_STATE;
constexpr auto FAUDIO_DEFAULT_PROCESSOR=XAUDIO2_DEFAULT_PROCESSOR;
constexpr auto FAUDIO_LOOP_INFINITE=XAUDIO2_LOOP_INFINITE;
constexpr auto FAUDIO_END_OF_STREAM=XAUDIO2_END_OF_STREAM;
struct FAudioApi {
    HMODULE library=nullptr;bool com=false;
    using Create=HRESULT(WINAPI*)(IXAudio2**,UINT32,XAUDIO2_PROCESSOR);
    Create create=nullptr;
    explicit FAudioApi(const std::filesystem::path&) {
        const auto result=CoInitializeEx(nullptr,COINIT_MULTITHREADED);com=SUCCEEDED(result);
        library=LoadLibraryExW(L"xaudio2_9.dll",nullptr,LOAD_LIBRARY_SEARCH_SYSTEM32);
        if(!library)library=LoadLibraryExW(L"xaudio2_8.dll",nullptr,LOAD_LIBRARY_SEARCH_SYSTEM32);
        if(library)create=reinterpret_cast<Create>(GetProcAddress(library,"XAudio2Create"));
        if(!create){if(library)FreeLibrary(library);if(com)CoUninitialize();throw std::runtime_error("Cannot load Windows XAudio2");}
    }
    ~FAudioApi(){if(library)FreeLibrary(library);if(com)CoUninitialize();}
    unsigned FAudioCreate(FAudio** out,unsigned flags,unsigned processor){return create(out,flags,processor);}
    void FAudio_Release(FAudio* audio){audio->Release();}
    unsigned FAudio_CreateMasteringVoice(FAudio* audio,FAudioMasteringVoice** out,unsigned channels,unsigned rate,unsigned flags,unsigned,const void*){
        return audio->CreateMasteringVoice(out,channels,rate,flags,nullptr,nullptr,AudioCategory_GameEffects);
    }
    unsigned FAudio_CreateSourceVoice(FAudio* audio,FAudioSourceVoice** out,const FAudioWaveFormatEx* format,unsigned flags,float ratio,void*,void*,void*){
        return audio->CreateSourceVoice(out,format,flags,ratio);
    }
    void FAudioVoice_DestroyVoice(IXAudio2Voice* voice){voice->DestroyVoice();}
    unsigned FAudioVoice_SetVolume(IXAudio2Voice* voice,float gain,unsigned op){return voice->SetVolume(gain,op);}
    unsigned FAudioVoice_SetOutputMatrix(IXAudio2Voice* voice,FAudioMasteringVoice* master,unsigned in,unsigned out,const float* matrix,unsigned op){return voice->SetOutputMatrix(master,in,out,matrix,op);}
    unsigned FAudioSourceVoice_Start(FAudioSourceVoice* voice,unsigned flags,unsigned op){return voice->Start(flags,op);}
    unsigned FAudioSourceVoice_Stop(FAudioSourceVoice* voice,unsigned flags,unsigned op){return voice->Stop(flags,op);}
    unsigned FAudioSourceVoice_SubmitSourceBuffer(FAudioSourceVoice* voice,const FAudioBuffer* buffer,void*){return voice->SubmitSourceBuffer(buffer);}
    void FAudioSourceVoice_GetState(FAudioSourceVoice* voice,FAudioVoiceState* state,unsigned flags){voice->GetState(state,flags);}
};
#else
#include "third_party/FAudio.h"
#include <dlfcn.h>
struct FAudioApi {
    void* library = nullptr;
#define AUDIO_FUNCTION(name) decltype(&::name) name = nullptr
    AUDIO_FUNCTION(FAudioCreate);
    AUDIO_FUNCTION(FAudio_Release);
    AUDIO_FUNCTION(FAudio_CreateMasteringVoice);
    AUDIO_FUNCTION(FAudio_CreateSourceVoice);
    AUDIO_FUNCTION(FAudioVoice_DestroyVoice);
    AUDIO_FUNCTION(FAudioVoice_SetVolume);
    AUDIO_FUNCTION(FAudioVoice_SetOutputMatrix);
    AUDIO_FUNCTION(FAudioSourceVoice_Start);
    AUDIO_FUNCTION(FAudioSourceVoice_Stop);
    AUDIO_FUNCTION(FAudioSourceVoice_SubmitSourceBuffer);
    AUDIO_FUNCTION(FAudioSourceVoice_GetState);
    AUDIO_FUNCTION(FAudio_SetEngineProcedureEXT);
    AUDIO_FUNCTION(FAudio_GetProcessingQuantum);
#undef AUDIO_FUNCTION
    explicit FAudioApi(const std::filesystem::path& data) {
        library=dlopen("libFAudio.so.0",RTLD_NOW|RTLD_LOCAL);
        if(!library) {
            const auto game=std::filesystem::canonical(data).parent_path();
            const auto local=game/"lib/x86_64-pc-linux-gnu/libFAudio.so.0";
            library=dlopen(local.c_str(),RTLD_NOW|RTLD_LOCAL);
        }
        if(!library) throw std::runtime_error(std::string("Cannot load FAudio: ")+dlerror());
        try {
#define LOAD_AUDIO(name) name=reinterpret_cast<decltype(name)>(dlsym(library,#name)); if(!name)throw std::runtime_error("FAudio is missing " #name)
            LOAD_AUDIO(FAudioCreate); LOAD_AUDIO(FAudio_Release);
            LOAD_AUDIO(FAudio_CreateMasteringVoice); LOAD_AUDIO(FAudio_CreateSourceVoice);
            LOAD_AUDIO(FAudioVoice_DestroyVoice); LOAD_AUDIO(FAudioVoice_SetVolume);
            LOAD_AUDIO(FAudioVoice_SetOutputMatrix); LOAD_AUDIO(FAudioSourceVoice_Start);
            LOAD_AUDIO(FAudioSourceVoice_Stop); LOAD_AUDIO(FAudioSourceVoice_SubmitSourceBuffer);
            LOAD_AUDIO(FAudioSourceVoice_GetState);
            // Diagnostic capture is optional during normal playback.
            FAudio_SetEngineProcedureEXT=reinterpret_cast<decltype(FAudio_SetEngineProcedureEXT)>(dlsym(library,"FAudio_SetEngineProcedureEXT"));
            FAudio_GetProcessingQuantum=reinterpret_cast<decltype(FAudio_GetProcessingQuantum)>(dlsym(library,"FAudio_GetProcessingQuantum"));
#undef LOAD_AUDIO
        } catch(...) { dlclose(library); library=nullptr; throw; }
    }
    ~FAudioApi(){if(library)dlclose(library);}
};
#endif
