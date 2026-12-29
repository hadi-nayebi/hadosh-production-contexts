#pragma once
// Unit 10, 35 mm / 36 mm sensor. The inputs are read from evaluated Blender
// objects and node sockets. The output uses linear RGB in top-to-bottom rows.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>

namespace direction_sky {
constexpr int W=1280, H=720, N=W*H;
constexpr float F=W*35.f/36.f;
inline float sq(float x){return x*x;}
inline float mix1(float a,float b,float w){return a+(b-a)*w;}
inline float sat(float v){return std::min(1.f,std::max(0.f,v));}
inline float fade(float z){return z*z*z*(10.f+z*(6.f*z-15.f));}

// 4D gradient noise sampled on Window.z=0.  The integer lattice uses Bob
// Jenkins' public-domain lookup3 mixing, with the same seed as the Noise
// Texture socket in Cycles. Fold the fourth dimension once per grid vertex.
inline unsigned rotl32(unsigned a,unsigned b){return (a<<b)|(a>>(32-b));}
inline unsigned lattice(unsigned x,unsigned y,unsigned w) {
    const unsigned h=0xdeadbeefu+29;
    unsigned t[3]={h+x,h+y,h};
    const unsigned shift[6]={4,6,8,16,19,4};
    for(int i=0;i<6;++i) {
        unsigned &a=t[i%3],&b=t[(i+1)%3],&c=t[(i+2)%3];
        a=(a-c)^rotl32(c,shift[i]); c+=b;
    }
    t[0]+=w;
    const unsigned end[7]={14,11,25,16,4,14,24};
    for(int i=0;i<7;++i) {
        unsigned &a=t[(i+2)%3],b=t[(i+1)%3];
        a=(a^b)-rotl32(b,end[i]);
    }
    return t[2]&31;
}
struct Gradient {
    float dx,dy,offset;
    float at(float x,float y) const {return x*dx+y*dy+offset;}
    static Gradient make(int x,int y,int w,float z){
        int h=lattice(x,y,w);
        float a=(h&1)?-1.f:1.f,b=(h&2)?-1.f:1.f,c=(h&4)?-1.f:1.f;
        return {h<24?a:0.f,h<16?b:h>=24?a:0.f,h<8?0.f:c*z};
    }
};
struct Octave {
    Gradient grid[33][33];
    float scale;
    void init(float freq,float W4){
        scale=freq;
        const int w=int(std::floor(freq*W4));
        const float f=freq*W4-w, u=fade(f);
        for(int y=0;y<=int(freq)+1;++y)for(int x=0;x<=int(freq)+1;++x){
            auto a=Gradient::make(x,y,w,f), b=Gradient::make(x,y,w+1,f-1.f);
            grid[y][x]={mix1(a.dx,b.dx,u),mix1(a.dy,b.dy,u),mix1(a.offset,b.offset,u)};
        }
    }
    float sample(float x,float y)const{
        x*=scale;y*=scale;
        int ix=int(x),iy=int(y);
        x-=ix; y-=iy;
        const Gradient *a=grid[iy]+ix,*b=grid[iy+1]+ix;
        const float u=fade(x);
        return mix1(mix1(a[0].at(x,y),a[1].at(x-1,y),u),
                    mix1(b[0].at(x,y-1),b[1].at(x-1,y-1),u),fade(y));
    }
};
struct World {
    std::array<float,3*N> base;
    std::array<float,N> horizon;
    World(){
        for(int j=0;j<H;++j)for(int i=0;i<W;++i) {
            float x=(i+.5f)/W,y=1.f-(j+.5f)/H;
            int p=j*W+i;
            float r=std::min(1.f,std::sqrt(sq(x-.5f)+sq(y-.52f))/.68f);
            base[3*p]=.004f-.0028f*r;base[3*p+1]=.024f-.02f*r;base[3*p+2]=.036f-.027f*r;
            horizon[p]=std::max(0.f,1.f-std::sqrt(sq(x-.025f)+sq(y-.59f))/.63f);
        }
    }
    void render(float* rgb,float gain,float w)const{
        std::copy(base.begin(),base.end(),rgb);
        if(gain<=0.f)return;
        // At its highest octave the pattern has a 23.7-pixel wavelength.
        // Integrate on a 5 px grid, then filter into the screen-space ramp.
        constexpr int D=5, NX=170, NY=H/D;
        float grid[NY+1][NX+1];
        Octave f[4];
        for(int k=0;k<4;++k)f[k].init(3.8f*(1<<k),w);
        for(int j=0;j<=NY;++j)for(int i=0;i<=NX;++i){
            float x=float(i*D)/W,y=1-float(j*D)/H;
            float v=f[0].sample(x,y)+f[1].sample(x,y)*.5f+f[2].sample(x,y)*.25f+f[3].sample(x,y)*.125f;
            grid[j][i]=gain*(.5f+(.8344f*.5f/1.875f)*v);
        }
        for(int j=0;j<H;++j){
            float line[NX+1],dy=(j%D+.5f)/D;
            for(int i=0;i<=NX;++i)line[i]=mix1(grid[j/D][i],grid[j/D+1][i],dy);
            for(int i=0;i<NX;++i){
                float a=line[i],b=line[i+1];
                for(int z=0;z<D;++z){
                    int p=W*j+D*i+z;
                    float l=mix1(a,b,(z+.5f)/D)*horizon[p];
                    rgb[3*p]=mix1(rgb[3*p],.044f,l);
                    rgb[3*p+1]=mix1(rgb[3*p+1],.2f,l);
                    rgb[3*p+2]=mix1(rgb[3*p+2],.229f,l);
                }
            }
        }
    }
};
inline void paper(float* __restrict__ rgb,float* __restrict__ depth,const float* A,float alpha,float R){
    const float cx=A[3],cy=-A[7],cz=-A[11];
    const float q=cx*cx+cy*cy+cz*cz-R*R;
    const bool outside=q>0.f;
    const float exposure=outside?alpha*(2-alpha):alpha;
    const float ir=1.f/R;
    for(int j=0;j<H;++j){
        float y=(j+.5f-.5f*H)/F;
        int first=0, last=W;
        float center=y*cy+cz, coeff=q-cx*cx;
        if(outside && coeff>0.f){
            // The visible row range is the nonnegative interval of a quadratic.
            float dm=center*center-coeff*(1.f+y*y);
            if(dm<-.01f*coeff)continue;
            float mid=F*cx*center/coeff + W*.5f-.5f;
            float radius=F*std::sqrt(std::max(0.f,dm*q))/coeff;
            first=int(std::min(float(W),std::max(0.f,mid-radius-1.f)));
            last=int(std::min(float(W),std::max(0.f,mid+radius+2.f)));
        }
        #if defined(__GNUC__) && !defined(__clang__)
        #pragma GCC ivdep
        #endif
        for(int i=first;i<last;++i){
            float x=(i+.5f-.5f*W)/F;
            float l=1+x*x+y*y, b=x*cx+y*cy+cz;
            float delta=b*b-l*q;
            float edge=(2.f/F)*std::sqrt(sq(b*cx-x*q)+sq(b*cy-y*q)+1e-16f);
            float root=std::sqrt(std::max(0.f,delta));
            float t=outside?q/std::max(.00001f,b+root):(b+root)/l;
            int p=W*j+i;
            depth[p]=((t>=.0008f)&(delta>=0.f))?t:1.e9f;
            float invLen=ir/std::sqrt(l);
            float low=sat((1.f-root*invLen)/.88f);
            float rim=std::max(0.f,1.f-std::sqrt(std::max(delta-.08f*edge,edge*.11f))*(1.f/.12f)*invLen);
            float blend=exposure*sat(delta/edge+.42f);
            if(outside)blend=b>0.f?blend:0.f;
            rgb[3*p]=mix1(rgb[3*p],.004f+.001f*low+.068f*rim,blend);
            rgb[3*p+1]=mix1(rgb[3*p+1],.022f+.019f*low+.318f*rim,blend);
            rgb[3*p+2]=mix1(rgb[3*p+2],.039f+.025f*low+.324f*rim,blend);
        }
    }
}

// The chart is the actual 176x116 tessellation, distinct from the analytic
// shell. Perspective interpolation of the point attributes keeps the bends
// in the printed contour strokes fixed even at the closest camera position.
struct V3 {float x,y,z;};
struct Print {
    V3 v[117*177];
    Print(){
        for(int j=0;j<=116;++j)for(int i=0;i<=176;++i){
            double u=3.16*i/176.-1.58, w=1.975*j/116.-1.525;
            v[j*177+i]={float(std::sin(u)*std::cos(w)),float(std::sin(w)),float(std::cos(u)*std::cos(w))};
        }
    }
};
struct Node {
    float x,y,z;
    const float *attr;
};
struct Sheet {
    float *rgb;
    const float *M;
    float radius, wash,lines,transmit;
    static int bound(float x,int end){
        return int(std::min(float(end),std::max(0.f,std::ceil(x))));
    }
    template<bool isline>
    void span(const Node &a,const Node &b,const Node &c,int y,int start,int stop,
              float inv,float gain)const{
        const float p1=(b.x-a.x)*(y-a.y), p2=(c.x-a.x)*(y-a.y);
        const float t0=1.f/a.z,t1=inv/b.z,t2=inv/c.z;
        const float *U=a.attr,*V=b.attr,*T=c.attr;
        const float dotY=((y+.5f-H*.5f)/F)*(-M[7])-M[11];
        const float lenY=1.f+sq((y+.5f-H*.5f)/F);
        float * __restrict__ px=rgb+3*W*y;
        const float rx=M[3];
        #if defined(__GNUC__) && !defined(__clang__)
        #pragma GCC ivdep
        #endif
        for(int x=start;x<stop;++x){
            const float beta=(x-a.x)*(c.y-a.y)-p2, gamma=p1-(x-a.x)*(b.y-a.y);
            const float u=(1-(beta+gamma)*inv)*t0,v=beta*t1,w=gamma*t2;
            float z=1.f/(u+v+w);
            float h=(U[0]*u+V[0]*v+T[0]*w)*z;
            float power;
            if(isline){
                float g=(U[1]*u+V[1]*v+T[1]*w)*z;
                int band=int(h+.5f);
                float d=std::abs(h-float(band));
                bool major=(band%4)==0;
                float width=(major?1.65f:1.f)*g;
                float sx=(x+.5f-W*.5f)/F;
                float l=lenY+sx*sx, ray=std::sqrt(l);
                float adjacent=std::max(.035f*radius*ray,dotY+sx*rx-l*z);
                float pixel=g*std::max(.63f,(.53f/(1200.f*.000138f))*l*z/adjacent);
                float coverage=std::max(0.f,std::min(width+pixel-d,2.f*std::min(width,pixel)))/(2.f*pixel);
                power=coverage*(major?.71f:.42f)*(U[2]*u+V[2]*v+T[2]*w)*z;
            }else{
                int f=std::abs((int(h)%6)-3);
                power=.027f+.009f*float(f+(f>1));
            }
            float k=power*gain*z;
            float* dst=px+3*x;
            for(int channel=3;channel<6;++channel)
                dst[channel-3]+=k*(U[channel]*u+V[channel]*v+T[channel]*w);
        }
    }
    template<bool isline>
    void triangle(Node a,Node b,Node c) const {
        if((a.x<0&&b.x<0&&c.x<0)||(a.x>=W&&b.x>=W&&c.x>=W)||
           (a.y<0&&b.y<0&&c.y<0)||(a.y>=H&&b.y>=H&&c.y>=H))return;
        const float det=(b.x-a.x)*(c.y-a.y)-(c.x-a.x)*(b.y-a.y);
        if(std::abs(det)<1.e-8f)return;
        float gain=(isline?lines:wash)*(det<0?1.f:transmit);
        const Node *top=&a,*mid=&b,*bot=&c;
        if(top->y>mid->y)std::swap(top,mid);
        if(mid->y>bot->y)std::swap(mid,bot);
        if(top->y>mid->y)std::swap(top,mid);
        int start=bound(top->y,H), end=bound(bot->y,H);
        if(end<=start)return;
        float inv=1.f/det;
        float longSlope=(bot->x-top->x)/(bot->y-top->y);
        for(int j=start;j<end;++j) {
            const Node *p=j<mid->y?top:mid, *q=j<mid->y?mid:bot;
            float x=top->x+(j-top->y)*longSlope;
            float z=p->x+(j-p->y)*(q->x-p->x)/(q->y-p->y);
            int lo=bound(std::min(x,z),W),hi=bound(std::max(x,z),W);
            if(hi>lo)span<isline>(a,b,c,j,lo,hi,inv,gain);
        }
    }
    template<bool isline> void layer(const float* chart) {
        static const Print paperChart;
        const float scale=isline?1.00044f:1.00020f;
        Node rows[2][177];
        for(int j=0;j<117;++j){
            Node *n=rows[j&1],*m=rows[1-(j&1)];
            for(int i=0;i<177;++i){
                int idx=j*177+i;
                V3 b=paperChart.v[idx];
                float x=(b.x*M[0]+b.y*M[1]+b.z*M[2])*scale+M[3];
                float y=(b.x*M[4]+b.y*M[5]+b.z*M[6])*scale+M[7];
                float z=-(b.x*M[8]+b.y*M[9]+b.z*M[10])*scale-M[11];
                float f=F/std::max(.0008f,z);
                n[i]={x*f+W*.5f-.5f,-y*f+H*.5f-.5f,z,chart+idx*6};
            }
            if(j)for(int i=0;i<176;++i){
                if(m[i].z<=.0008f||n[i+1].z<=.0008f)continue;
                if(m[i+1].z>.0008f)triangle<isline>(m[i],m[i+1],n[i+1]);
                if(n[i].z>.0008f)triangle<isline>(m[i],n[i+1],n[i]);
            }
        }
    }
};
} // namespace direction_sky

inline void sky(float *rgb, float *depth, const float *atlas, float alpha,
                const float *chart, float wash, float lines, float horizon, float noiseW){
    using namespace direction_sky;
    static const World world;
    world.render(rgb,horizon,noiseW);
    std::fill_n(depth,direction_sky::N,1e9f);
    if(!atlas || (alpha<=0.f && wash<=0.f && lines<=0.f))return;
    const float R=std::sqrt(sq(atlas[0])+sq(atlas[4])+sq(atlas[8]));
    if(R<=0)return;
    if(alpha>0)paper(rgb,depth,atlas,alpha,R);
    if(chart){
        Sheet sheet{rgb,atlas,R,wash,lines,sq(1-alpha)};
        if(wash>0.f){sheet.radius=R*1.00020f;sheet.layer<false>(chart);}
        if(lines>0.f){sheet.radius=R*1.00044f;sheet.layer<true>(chart);}
    }
}
