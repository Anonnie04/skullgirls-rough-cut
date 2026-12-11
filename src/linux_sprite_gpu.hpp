#pragma once

#include "linux_platform.hpp"

#include <array>

namespace skullgirls {

// The frame stays in an OpenGL framebuffer. Cairo draws the UI into a
// transparent overlay which is composited between the ordered sprite layers.
class SpriteGpu {
    struct Image {
        GLuint name=0;
        Image() { glGenTextures(1,&name); }
        ~Image() { if(name) glDeleteTextures(1,&name); }
    };
public:
    struct Texture { std::shared_ptr<Image> image; };

private:
    static constexpr int width=1280,height=720;
    struct Quad {
        std::shared_ptr<Image> image;
        std::array<float,8> position;
        std::array<float,4> uv,tint;
    };
    Image frame,overlay;
    GLuint framebuffer=0;
    unsigned* pixels=nullptr;
    std::vector<Quad> commands;

    static void check(const char* operation) {
        if(glGetError()!=GL_NO_ERROR) throw std::runtime_error(operation);
    }
    static void configure(GLuint texture) {
        glBindTexture(GL_TEXTURE_2D,texture);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
    }
    static void draw(GLuint texture,const std::array<float,8>& p,
                     const std::array<float,4>& uv,const std::array<float,4>& tint) {
        glBindTexture(GL_TEXTURE_2D,texture);
        glColor4f(tint[0]*tint[3],tint[1]*tint[3],tint[2]*tint[3],tint[3]);
        glBegin(GL_QUADS);
        glTexCoord2f(uv[0],uv[1]);glVertex2f(p[0],p[1]);
        glTexCoord2f(uv[2],uv[1]);glVertex2f(p[2],p[3]);
        glTexCoord2f(uv[2],uv[3]);glVertex2f(p[4],p[5]);
        glTexCoord2f(uv[0],uv[3]);glVertex2f(p[6],p[7]);
        glEnd();
    }
    static constexpr std::array<float,8> fullscreen{-1,1,1,1,1,-1,-1,-1};
    static constexpr std::array<float,4> white{1,1,1,1}, flipped_uv{0,1,1,0};

    void bind_frame() const {
        glBindFramebuffer(GL_FRAMEBUFFER,framebuffer);
        glViewport(0,0,width,height);
        prepare_quads();
    }

public:
    static void prepare_quads() {
        glDisable(GL_DEPTH_TEST);glDisable(GL_ALPHA_TEST);glDisable(GL_CULL_FACE);
        glEnable(GL_TEXTURE_2D);
        glTexEnvi(GL_TEXTURE_ENV,GL_TEXTURE_ENV_MODE,GL_MODULATE);
        glMatrixMode(GL_PROJECTION);glLoadIdentity();
        glMatrixMode(GL_MODELVIEW);glLoadIdentity();
    }
    SpriteGpu() {
        if(!SDL_GL_GetProcAddress("glGenFramebuffers"))
            throw std::runtime_error("OpenGL framebuffer support is unavailable");
        for(const auto* image:{&frame,&overlay}) {
            configure(image->name);
            glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,width,height,0,GL_BGRA,GL_UNSIGNED_BYTE,nullptr);
        }
        // Overlay regions are composed at a one-to-one pixel scale.
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
        glGenFramebuffers(1,&framebuffer);
        glBindFramebuffer(GL_FRAMEBUFFER,framebuffer);
        glFramebufferTexture2D(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_TEXTURE_2D,frame.name,0);
        const auto status=glCheckFramebufferStatus(GL_FRAMEBUFFER);
        glBindFramebuffer(GL_FRAMEBUFFER,0);
        if(status!=GL_FRAMEBUFFER_COMPLETE || glGetError()!=GL_NO_ERROR) {
            glDeleteFramebuffers(1,&framebuffer);
            throw std::runtime_error("Cannot allocate OpenGL sprite framebuffer");
        }
    }
    ~SpriteGpu() { glDeleteFramebuffers(1,&framebuffer); }
    SpriteGpu(const SpriteGpu&)=delete;
    SpriteGpu& operator=(const SpriteGpu&)=delete;

    bool presenting() const { return pixels!=nullptr; }
    void begin_frame(unsigned* canvas) {
        pixels=canvas;
        std::fill_n(pixels,width*height,0u);
        bind_frame();
        glClearColor(0,0,0,1);
        glClear(GL_COLOR_BUFFER_BIT);
        glBindFramebuffer(GL_FRAMEBUFFER,0);
    }
    void begin() { commands.clear(); }
    void queue(Gdiplus::Graphics& dc,Gdiplus::Bitmap& bitmap,const Gdiplus::RectF& bounds,
               const std::array<float,4>& tint,Texture& cache,const std::array<float,4>& uv={0,0,1,1},
               std::shared_ptr<Gdiplus::Bitmap> = {}) {
        if(!cache.image) {
            auto image=std::make_shared<Image>();
            cairo_surface_flush(bitmap.surface);
            configure(image->name);
            glPixelStorei(GL_UNPACK_ROW_LENGTH,bitmap.stride/4);
            glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,bitmap.width,bitmap.height,0,GL_BGRA,GL_UNSIGNED_BYTE,bitmap.bytes);
            glPixelStorei(GL_UNPACK_ROW_LENGTH,0);
            check("Cannot upload OpenGL sprite pixels");
            cache.image=std::move(image);
        }
        const auto m=dc.transform();
        const auto point=[&](float x,float y) {
            return std::array<float,2>{float((x*m.xx+y*m.xy+m.x0)/640-1),float(1-(x*m.yx+y*m.yy+m.y0)/360)};
        };
        const auto a=point(bounds.X,bounds.Y),b=point(bounds.X+bounds.Width,bounds.Y);
        const auto c=point(bounds.X+bounds.Width,bounds.Y+bounds.Height),d=point(bounds.X,bounds.Y+bounds.Height);
        commands.push_back({cache.image,{a[0],a[1],b[0],b[1],c[0],c[1],d[0],d[1]},uv,tint});
    }
    void finish(Gdiplus::Graphics&) {
        if(commands.empty()) return;
        bind_frame();
        glEnable(GL_BLEND);glBlendFunc(GL_ONE,GL_ONE_MINUS_SRC_ALPHA);
        for(const auto& command:commands) draw(command.image->name,command.position,command.uv,command.tint);
        glBindFramebuffer(GL_FRAMEBUFFER,0);
        commands.clear();
        check("OpenGL sprite rendering failed");
    }
    void composite_stage(GLuint texture) {
        bind_frame();
        glDisable(GL_BLEND);
        draw(texture,fullscreen,flipped_uv,white);
        glBindFramebuffer(GL_FRAMEBUFFER,0);
        check("OpenGL stage composition failed");
    }
    void flush_overlay(Gdiplus::Graphics& dc) {
        dc.flush();
        int left=width,top=height,right=0,bottom=0;
        for(int y=0;y<height;++y) for(int x=0;x<width;++x) {
            if(!(pixels[y*width+x]>>24)) continue;
            left=std::min(left,x);right=std::max(right,x+1);
            top=std::min(top,y);bottom=std::max(bottom,y+1);
        }
        if(right<=left) return;
        bind_frame();
        glBindTexture(GL_TEXTURE_2D,overlay.name);
        glPixelStorei(GL_UNPACK_ROW_LENGTH,width);
        glTexSubImage2D(GL_TEXTURE_2D,0,left,top,right-left,bottom-top,GL_BGRA,GL_UNSIGNED_BYTE,pixels+top*width+left);
        glPixelStorei(GL_UNPACK_ROW_LENGTH,0);
        glEnable(GL_BLEND);glBlendFunc(GL_ONE,GL_ONE_MINUS_SRC_ALPHA);
        const float l=left/640.f-1,r=right/640.f-1,t=1-top/360.f,b=1-bottom/360.f;
        draw(overlay.name,{l,t,r,t,r,b,l,b},{float(left)/width,float(top)/height,float(right)/width,float(bottom)/height},white);
        glBindFramebuffer(GL_FRAMEBUFFER,0);
        dc.clear_overlay();
        check("OpenGL overlay composition failed");
    }
    void end_frame(bool capture) {
        if(capture) {
            glBindFramebuffer(GL_FRAMEBUFFER,framebuffer);
            glReadPixels(0,0,width,height,GL_BGRA,GL_UNSIGNED_BYTE,pixels);
            glBindFramebuffer(GL_FRAMEBUFFER,0);
            for(int y=0;y<height/2;++y) {
                auto* row=pixels+y*width;
                std::swap_ranges(row,row+width,pixels+(height-1-y)*width);
            }
        }
        pixels=nullptr;
        check("OpenGL frame completion failed");
    }
    void present() const { draw(frame.name,fullscreen,flipped_uv,white); }
};

}
