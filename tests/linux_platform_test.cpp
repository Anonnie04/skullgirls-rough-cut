#include "linux_platform.hpp"
#include "controller_linux.hpp"
#include "controls_device.hpp"
#include <iostream>

namespace {
void check(bool result, const char* message) { if (!result) throw std::runtime_error(message); }
Gdiplus::Color pixel(Gdiplus::Bitmap& image, int x, int y) {
    Gdiplus::Color result; check(image.GetPixel(x,y,&result)==Gdiplus::Ok,"Read Cairo pixel"); return result;
}
}

int main() {
    using namespace Gdiplus;
    try {
        // Exercise the same SDL2 ordinal loop as a connected pad, without hardware.
        skullgirls::ControllerSample sample;
        sample.connected=true;
        sample.buttons=skullgirls::linux_controller_buttons([](SDL_GameControllerButton b) {
            check(unsigned(b)<unsigned(SDL_CONTROLLER_BUTTON_MAX),"Read outside SDL2 button range");
            return b==SDL_CONTROLLER_BUTTON_A || unsigned(b)>=15;
        });
        const auto slots=skullgirls::controls_native_slots(sample);
        check(slots[12]==1 && slots[13]==0,"Standard controller buttons keep their mappings");
        for(unsigned b=15;b<25;++b)
            check(slots[b+15]==(b<unsigned(SDL_CONTROLLER_BUTTON_MAX)?1.f:0.f),
                  "SDL2 extra buttons reach the generic controller slots");
        Bitmap image(8,4,PixelFormat32bppPARGB);
        Graphics draw(&image);
        draw.Clear(Color(0xff001122));
        const auto saved=draw.Save();
        const Rect region(2,1,3,2);
        draw.SetClip(region);
        draw.SetCompositingMode(CompositingModeSourceCopy);
        const SolidBrush clear(Color::Transparent);
        draw.FillRectangle(&clear,region);
        check(pixel(image,2,1).GetAlpha()==0 && pixel(image,4,2).GetAlpha()==0,
              "Clipped HUD clearing removes prior transparent pixels");
        check(pixel(image,1,1).value==0xff001122 && pixel(image,5,1).value==0xff001122,
              "Partial HUD redraw preserves pixels outside the integer clip");
        draw.SetInterpolationMode(InterpolationModeNearestNeighbor);
        draw.SetPixelOffsetMode(7);
        const auto nested=draw.Save();
        draw.SetInterpolationMode(InterpolationModeBilinear);
        draw.SetCompositingMode(CompositingModeSourceOver);
        draw.Restore(nested);
        check(draw.GetInterpolationMode()==InterpolationModeNearestNeighbor && draw.GetPixelOffsetMode()==7 &&
              draw.GetCompositingMode()==CompositingModeSourceCopy,"Nested graphics state restores drawing modes");
        draw.Restore(saved);
        check(draw.GetInterpolationMode()==InterpolationModeBilinear && draw.GetPixelOffsetMode()==PixelOffsetModeHalf &&
              draw.GetCompositingMode()==CompositingModeSourceOver,"Outer graphics state restores modes");
        const SolidBrush red(Color(128,255,0,0));
        draw.FillRectangle(&red,Rect(0,0,1,1));
        const auto blended=pixel(image,0,0);
        check(blended.GetAlpha()==255 && blended.GetR()>=127 && blended.GetB()>0 && blended.GetB()<34,
              "Restore returns Cairo to source-over compositing and removes the clip");

        Bitmap source(2,1,PixelFormat32bppPARGB);
        const std::uint32_t colors[]={0xffff0000,0xff0000ff};
        std::memcpy(source.bytes,colors,sizeof(colors));
        Bitmap scaled(4,1,PixelFormat32bppPARGB);
        Graphics resize(&scaled);
        resize.SetInterpolationMode(InterpolationModeNearestNeighbor);
        resize.DrawImage(&source,RectF(0,0,4,1));
        check(pixel(scaled,0,0).value==colors[0] && pixel(scaled,1,0).value==colors[0] &&
              pixel(scaled,2,0).value==colors[1] && pixel(scaled,3,0).value==colors[1],
              "Nearest-neighbor copying preserves rasterized HUD colors");
        resize.SetInterpolationMode(InterpolationModeBilinear);
        resize.Clear(Color::Transparent);
        resize.DrawImage(&source,RectF(0,0,4,1));
        check(pixel(scaled,1,0).GetR()>0 && pixel(scaled,1,0).GetB()>0,
              "Bilinear scaling remains available for source sprite rendering");
        ImageAttributes panel;
        panel.SetWrapMode(WrapModeTileFlipXY);
        resize.Clear(Color::Transparent);
        resize.DrawImage(&source,RectF(0,0,4,1),0,0,2,1,UnitPixel,&panel);
        check(pixel(scaled,0,0).value==colors[0] && pixel(scaled,3,0).value==colors[1],
              "Reflected panel edges stay opaque during bilinear scaling");
        resize.Clear(Color::Transparent);
        resize.DrawImage(&source,RectF(0,0,4,1));
        check(pixel(scaled,0,0).GetAlpha()<255 && pixel(scaled,3,0).GetAlpha()<255,
              "Panel wrapping does not affect the next unwrapped draw");
        Bitmap polygon(8,8,PixelFormat32bppPARGB);Graphics polygon_draw(&polygon);polygon_draw.Clear(Color::Transparent);
        const SolidBrush green(Color(0xff00ff00));const PointF vertices[]={{1,1},{6,1},{6,6},{1,6}};
        polygon_draw.FillPolygon(&green,vertices,4);
        check(pixel(polygon,3,3).value==0xff00ff00&&pixel(polygon,0,0).GetAlpha()==0,
            "HUD arc polygon filling respects bounds and color");
        std::cout<<"Linux HUD polygons, clipping, compositing, scaling and state restoration passed\n";
        return 0;
    } catch(const std::exception& error) { std::cerr<<error.what()<<'\n'; return 1; }
}
