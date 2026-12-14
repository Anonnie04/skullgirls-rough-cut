#pragma once

#include "foit.hpp"
#include <algorithm>
#include <cmath>

namespace skullgirls {

// FUN_0049d250 saves the integer origin as well as the local edges.
// Keep world edges here so the broad-phase checks can use them directly.
struct FoitPushBox {
    int x, y;
    WorldBox edges;
};

// FUN_0049d2b0 for two uncaptured point fighters. Each takes half of
// the correction. The movement routine clips the resulting steps later.
inline std::array<int,2> foit_point_push(const std::array<FoitPushBox,2>& from,
                                        const std::array<FoitPushBox,2>& to,
                                        bool both_frozen) {
    std::int64_t steps=1;
    for(unsigned i=0;i<2;++i) {
        const auto& a=from[i].edges;
        const auto& b=to[i].edges;
        const auto& c=from[1-i].edges;
        const auto& d=to[1-i].edges;
        if((a[1]>c[0] && b[1]>d[0]) || (a[2]>c[3] && b[2]>d[3]))return {};
        for(unsigned edge:{2u,3u})steps=std::max(steps,std::abs(b[edge]-a[edge]));
    }

    // The executable repeatedly adds the origin step and interpolates
    // the local edges. Interpolating absolute edges instead changes the
    // final integer correction, particularly on fast crosses.
    float x[2],y[2],dx[2],dy[2];
    for(unsigned i=0;i<2;++i) {
        x[i]=float(from[i].x);y[i]=float(from[i].y);
        dx[i]=float(to[i].x-from[i].x)/float(steps);
        dy[i]=float(to[i].y-from[i].y)/float(steps);
    }
    unsigned left=0;
    bool contact=false;
    float allowed=0;
    for(std::int64_t step=1;step<=steps;++step) {
        const float t=float(step)/float(steps);
        float box[2][4];
        for(unsigned i=0;i<2;++i) {
            x[i]+=dx[i];y[i]+=dy[i];
            for(unsigned edge=0;edge<4;++edge) {
                const auto start=from[i].edges[edge]-(edge<2?from[i].y:from[i].x);
                const auto end=to[i].edges[edge]-(edge<2?to[i].y:to[i].x);
                box[i][edge]=float(end)*t+float(start)*(1.f-t)+(edge<2?y[i]:x[i]);
            }
        }
        if(box[0][0]<box[1][1] || box[1][0]<box[0][1])continue;
        if(!contact)left=x[0]<=x[1]?0:1;
        const auto right=1-left;
        const auto overlap=box[left][3]-box[right][2];
        if(!contact) {
            allowed=std::max(0.f,overlap)*(both_frozen?1.f:0.5f);
            contact=true;
        }
        if(overlap<=allowed)continue;
        const float correction=(overlap-allowed)*0.5f;
        x[left]-=correction;
        x[right]+=correction;
    }
    return {int(x[0])-to[0].x,int(x[1])-to[1].x};
}

}
