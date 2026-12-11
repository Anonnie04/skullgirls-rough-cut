#include "linux_sprite_gpu.hpp"

namespace {
void expect_pixel(const LinuxDib& canvas,int x,int y,unsigned expected) {
    const auto actual=canvas.pixels[y*canvas.width+x];
    for(unsigned shift=0;shift<32;shift+=8) {
        if(std::abs(int((actual>>shift)&255)-int((expected>>shift)&255))>1) {
            std::fprintf(stderr,"Pixel (%d,%d): expected %08x, got %08x\n",x,y,expected,actual);
            throw std::runtime_error("Unexpected OpenGL composition");
        }
    }
}

void test_frame() {
    LinuxDib canvas{1280,720,std::vector<unsigned>(1280*720)};
    LinuxDc dc{&canvas};
    skullgirls::SpriteGpu gpu;
    gpu.begin_frame(canvas.pixels.data());
    {
        Gdiplus::Graphics raster(&dc);
        const unsigned stage_pixels[]{0xff0000ff,0xff000000};
        GLuint stage;
        glGenTextures(1,&stage);
        glBindTexture(GL_TEXTURE_2D,stage);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
        glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,1,2,0,GL_BGRA,GL_UNSIGNED_BYTE,stage_pixels);
        gpu.composite_stage(stage);
        glDeleteTextures(1,&stage);

        const Gdiplus::SolidBrush green(Gdiplus::Color(0xff00ff00));
        raster.FillRectangle(&green,20,20,40,40);
        gpu.flush_overlay(raster);

        unsigned sprite_pixels[]{0xffff0000,0xffffff00};
        Gdiplus::Bitmap sprite(2,1,8,PixelFormat32bppPARGB,reinterpret_cast<BYTE*>(sprite_pixels));
        skullgirls::SpriteGpu::Texture texture;
        const auto saved=raster.Save();
        raster.TranslateTransform(60,20);
        raster.ScaleTransform(-1,1);
        gpu.begin();
        gpu.queue(raster,sprite,{0,0,40,40},{1,1,1,0.5f},texture);
        raster.Restore(saved);
        gpu.finish(raster);

        const Gdiplus::SolidBrush white(Gdiplus::Color(0xffffffff));
        raster.FillRectangle(&white,40,40,10,10);
        gpu.flush_overlay(raster);
    }
    gpu.end_frame(true);
    expect_pixel(canvas,100,100,0xff000000);
    expect_pixel(canvas,100,600,0xff0000ff);
    expect_pixel(canvas,56,23,0xff807f00);
    expect_pixel(canvas,23,23,0xff80ff00);
    expect_pixel(canvas,43,43,0xffffffff);
}
}

int main() {
    if(SDL_Init(SDL_INIT_VIDEO)!=0) {
        std::fprintf(stderr,"SDL video unavailable: %s\n",SDL_GetError());
        return 77;
    }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION,2);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION,1);
    auto* window=SDL_CreateWindow("Linux sprite composition",0,0,64,64,SDL_WINDOW_OPENGL|SDL_WINDOW_HIDDEN);
    const auto context=window?SDL_GL_CreateContext(window):nullptr;
    int result=0;
    if(!context) {
        std::fprintf(stderr,"OpenGL context unavailable: %s\n",SDL_GetError());
        result=77;
    } else {
        try { test_frame(); }
        catch(const std::exception& error) {
            std::fprintf(stderr,"%s\n",error.what());
            result=1;
        }
        SDL_GL_DeleteContext(context);
    }
    if(window) SDL_DestroyWindow(window);
    SDL_Quit();
    return result;
}
