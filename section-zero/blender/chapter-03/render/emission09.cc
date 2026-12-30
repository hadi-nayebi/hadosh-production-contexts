// CPU rasterization of the evaluated Blender emission layers in their shared camera.
// Each pixel stores eight independent depth-ordered lists of real triangle intersections.
#include <cmath>
#ifdef __AVX2__
#include <immintrin.h>
#endif
#include <vector>
#include <algorithm>
#include <cstring>
#include <cstdint>
#include <cassert>
using namespace std;
namespace {
constexpr int W=1280,H=720,Q=8;
struct Color {float r,g,b;};
struct Pixel {float r,g,b,a;};
struct Fragment {Pixel c; float depth; int next;};
struct Sample {int front[Q];};
struct Point{float x,y,w;Pixel c;};
struct Triangle{int a,b,c;};
constexpr float dx[Q]={.5625f,.4375f,.8125f,.3125f,.1875f,.0625f,.6875f,.9375f};
constexpr float dy[Q]={.3125f,.6875f,.5625f,.1875f,.8125f,.4375f,.9375f,.0625f};
static Color world[H*W];

static unsigned char srgb[65537];
static thread_local vector<int> touched;
static thread_local vector<Fragment> pieces;
static Sample samples[W*H];
static vector<Point> space;
constexpr int BINS=10;constexpr int ROWS=H/BINS;
struct Face{int a,b,c; bool front,shade;};
static vector<Face> bin[BINS];
static thread_local int cut=0;
inline void submit(const Point& a,const Point& b,const Point& c,bool front,bool shade){
  const auto low=min(a.y,min(b.y,c.y)),high=max(a.y,max(b.y,c.y));
  if(high<0||low>=H||min(a.x,min(b.x,c.x))>=W||max(a.x,max(b.x,c.x))<0)return;
  if(max(a.c.a,max(b.c.a,c.c.a))<.0001f)return;
  const int x=max(0,int(low/ROWS)),y=min(BINS-1,int(high/ROWS));
  Face f={int(&a-space.data()),int(&b-space.data()),int(&c-space.data()),front,shade};
  for(int row=x;row<=y;++row)bin[row].push_back(f);
}
static bool ready=false;
inline unsigned char encode(float v){return srgb[clamp((int)(v*65536+.5f),0,65536)];}
inline void record(int i,int j,Pixel p,float z) {
  if(p.a<=.0001f)return;
  Sample& a=samples[i];
  if(a.front[0]==-1){touched.push_back(i);a.front[0]=0;}
  int* slot=a.front+j;
  while(*slot){auto& k=pieces[*slot];if(k.depth<z)break;
    if(k.c.a>=.999999f)return;
    slot=&k.next;
  }
  int follow=*slot; *slot=pieces.size();
  pieces.push_back({p,z,(p.a>=.999999f?0:follow)});
}
inline void raster(Point a,Point b,Point c,bool oneSide,bool shaded){
  auto tmax=max(a.y,max(b.y,c.y)),tmin=min(a.y,min(b.y,c.y));
  if(tmax<0||tmin>H||min(a.x,min(b.x,c.x))>W||max(a.x,max(b.x,c.x))<0)return;
  if(a.w<=0||b.w<=0||c.w<=0)return;
  if(max(a.c.a,max(b.c.a,c.c.a))<.0001f)return;
  float area=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
  if(fabs(area)<1e-7f||(oneSide&&area>=0))return;
  if(b.y<a.y)swap(b,a);
  if(c.y<a.y)swap(c,a);
  if(c.y<b.y)swap(b,c);
  float ex=b.x-a.x,ey=b.y-a.y,fx=c.x-a.x,fy=c.y-a.y;
  float inv=1.f/(ex*fy-ey*fx);
  float ux=fy*inv,uy=-fx*inv,vx=-ey*inv,vy=ex*inv;
  float ma=ex/max(ey,.00000001f), mb=fx/max(fy,.00000001f),mc=(c.x-b.x)/max(c.y-b.y,.00000001f);
  auto edge=[&](float y){return y<b.y?a.x+(y-a.y)*ma:b.x+(y-b.y)*mc;};
  int y1=max(cut,int(floorf(a.y))),y2=min(cut+ROWS,int(ceilf(c.y)));
  for(int y=y1;y<y2;++y){
    float ya=max(a.y,float(y)),yb=min(c.y,float(y+1));
    float x1=a.x+(ya-a.y)*mb,x2=a.x+(yb-a.y)*mb,x3=edge(ya),x4=edge(yb);
    float lo=min(min(x1,x2),min(x3,x4)),hi=max(max(x1,x2),max(x3,x4));
    if(b.y>=ya&&b.y<=yb){lo=min(lo,b.x);hi=max(hi,b.x);}
    int xl=max(0,int(floorf(lo-.0004f))),xr=min(W,int(ceilf(hi+.0004f)));
    for(int x=xl;x<xr;++x){
      float uu=(x-a.x)*ux+(y-a.y)*uy,vv=(x-a.x)*vx+(y-a.y)*vy;
#ifdef __AVX2__
      const __m256 X=_mm256_loadu_ps(dx),Y=_mm256_loadu_ps(dy);
      auto offsets=[&] (float v,float vx,float vy){
        return _mm256_add_ps(_mm256_add_ps(_mm256_set1_ps(v),_mm256_mul_ps(X,_mm256_set1_ps(vx))),_mm256_mul_ps(Y,_mm256_set1_ps(vy)));
      };
      __m256 U=offsets(uu,ux,uy), V=offsets(vv,vx,vy);
      __m256 hit=_mm256_and_ps(_mm256_cmp_ps(_mm256_min_ps(U,V),_mm256_setzero_ps(),_CMP_GE_OQ),_mm256_cmp_ps(_mm256_add_ps(U,V),_mm256_set1_ps(1),_CMP_LT_OQ));
      unsigned mask=_mm256_movemask_ps(hit);
      while(mask){
        unsigned j=__builtin_ctz(mask);mask&=mask-1;
        float u=U[j],v=V[j];
#else
      for(int j=0;j<Q;++j){
        float u=uu+dx[j]*ux+dy[j]*uy,v=vv+dx[j]*vx+dy[j]*vy;
        if(u<0||v<0||u+v>=1.f)continue;
#endif
        Pixel p=a.c;
        float z=(1.f-u-v)*a.w+u*b.w+v*c.w;
        if(shaded){
          float s=(1.f-u-v)*a.w/z,t=u*b.w/z,q=v*c.w/z;
          p={s*a.c.r+t*b.c.r+q*c.c.r,s*a.c.g+t*b.c.g+q*c.c.g,s*a.c.b+t*b.c.b+q*c.c.b,s*a.c.a+t*b.c.a+q*c.c.a};
        }
        record(y*W+x,j,p,z);
      }
    }
  }
}
}
extern "C" void start_frame(){
  if(!ready){
    for(int i=0;i<=65536;i++){
      float v=i/65536.f;
      srgb[i]=(unsigned char)(.5f+255.f*(v<.0031308f?v*12.92f:1.055f*powf(v,1.f/2.4f)-.055f));
    }
    for(int y=0;y<H;++y)for(int x=0;x<W;++x){
      int i=y*W+x;
      float t=min(1.f,hypotf((x+.5f)/W-.5f,(y+.5f)/H-.48f)/.68f);
      Color c={.004f-.0028f*t,.024f-.020f*t,.036f-.027f*t};
      world[i]=c;
      samples[i].front[0]=-1;
    }
    ready=true;space.reserve(220000);
  }
  space.clear();for(auto& q:bin)q.clear();
}
extern "C" void mesh(int n, const float* pts, int nt, const Triangle* tris, const float* matrix, const Pixel* colors, int mode){
  const bool shaded=mode&1,oneSide=mode&2;
  int base=space.size();space.resize(base+n);Point *vertices=space.data()+base;
  for(int i=0;i<n;i++){
    auto p=pts+3*i;auto M=[&](int k){return matrix[k]*p[0]+matrix[k+1]*p[1]+matrix[k+2]*p[2]+matrix[k+3];};
    float d=M(12);float z=d>.0005f?1.f/d:-1;
    vertices[i]={.5f*W*(1+M(0)*z),.5f*H*(1-M(4)*z),z,colors[shaded?i:0]};

  }
  if(mode&4){
    int sz=mode>>8;
    if(sz>2 && n%(2*sz)==0){
      bool success=true;
      for(int i=0;i<n;i+=2*sz){
        Point* a=vertices+i;Point* b=a+sz;
        int first=-1,last=-1;
        auto face=[](const Point& x,const Point& y,const Point& z){return (y.x-x.x)*(z.y-x.y) - (y.y-x.y)*(z.x-x.x)>=0;};
        for(int j=0;j<sz;++j){
          int lo=(j+sz-1)%sz,hi=(j+1)%sz;
          if(a[j].w<=0||b[j].w<=0){success=false;break;}
          if(face(a[lo],a[j],b[j])!=face(a[j],a[hi],b[j])){
            if(first<0)first=j;else if(last<0)last=j;else{success=false;break;}
          }
        }
        if(!success)break;
        if(first>=0&&last>=0){
          submit(a[first],a[last],b[last],false,false);
          submit(b[last],b[first],a[first],false,false);
        }else if(first>=0){success=false;break;}
        for(int j=1;j<sz-1;++j){
          submit(a[0],a[j],a[j+1],false,false);
          submit(b[0],b[j],b[j+1],false,false);
        }
      }
      if(success)return;
    }
  }
  for(int i=0;i<nt;i++){
    auto t=tris[i];submit(vertices[t.a],vertices[t.b],vertices[t.c],oneSide,shaded);
  }
}
// Half-resolution, six-scale approximation to the compositor's medium-quality
// Fog Glow (size 7). Operate before the Standard view transform. Relative
// weights measured against the four full-resolution Cycles reference poses.
namespace {
inline Color mul(Color a,float b){return {a.r*b,a.g*b,a.b*b};}
inline Color add(Color a,Color b){return {a.r+b.r,a.g+b.g,a.b+b.b};}
static Color linear_image[H*W];
static float threshold=.85f,bloom_mix=.13f;
struct Level{
  int w,h;
  vector<Color> plane;
  void init(int a,int b){w=a;h=b;plane.resize(a*b);}
  inline Color& at(int x,int y){return plane[y*w+x];}
};
static Level levels[6];
inline Color gather(Color *a, int row){
  return mul(add(add(a[0],a[1]),add(a[row],a[row+1])),.25f);
}
inline Color blend(Color a,Color b){return add(mul(a,.75f),mul(b,.25f));}
static void bloom(){
  int w=W,h=H;
  const float weights[]={.680f,.046f,.029f,.056f,.026f,.050f};
  for(int k=0;k<6;++k){
    auto& small=levels[k];
    Color* src=k?levels[k-1].plane.data():linear_image;
    small.init(w/2,h/2);
    for(int j=0;j<small.h;++j)for(int i=0;i<small.w;++i){
      Color a=gather(src+2*(j*w+i),w);
      if(k==0){
        float v=max(a.r,max(a.g,a.b));a=v>threshold?mul(a,1.-threshold/v):Color{};
      }
      small.at(i,j)=a;
    }
    w=small.w;h=small.h;
  }
  for(int k=5;k>=0;--k){
    auto& src=levels[k];
    Color* dst=k?levels[k-1].plane.data():linear_image;
    int sw=src.w,sh=src.h;
    int dw=k?levels[k-1].w:W,dh=k?levels[k-1].h:H;
    float w0=k?weights[k-1]*bloom_mix:1.f;
    float w1=k==5?weights[k]*bloom_mix:1.f;
    for(int j=0;j<dh;++j){
      int y=min(j/2,sh-1),y2=clamp(j/2+(j%2?1:-1),0,sh-1);
      auto row=dst+j*dw;
      for(int i=0;i<dw;++i){
        int x=min(i/2,sw-1),x2=clamp(i/2+(i%2?1:-1),0,sw-1);
        Color v=blend(blend(src.at(x,y),src.at(x2,y)),blend(src.at(x,y2),src.at(x2,y2)));
        row[i]=add(mul(row[i],w0),mul(v,w1));
      }
    }
  }
}
}
extern "C" void set_glow(float t,float m){threshold=t;bloom_mix=m;}

extern "C" void finish_frame(unsigned char* pixels){
  memcpy(linear_image,world,sizeof(world));
  #pragma omp parallel for num_threads(2) schedule(dynamic,1)
  for(int k=0;k<BINS;++k){
  cut=k*ROWS;
  pieces.clear();pieces.reserve(240000);pieces.resize(1);
  touched.clear();touched.reserve(40000);
  for(const auto& q:bin[k])raster(space[q.a],space[q.b],space[q.c],q.front,q.shade);
  for(int i:touched){
    Color out={0,0,0},back=world[i];
    for(int j=0;j<Q;j++){
      float w=1;
      for(int k=samples[i].front[j];k>0;k=pieces[k].next){
        auto p=pieces[k].c;float a=w*p.a;
        out.r+=a*p.r;out.g+=a*p.g;out.b+=a*p.b;w-=a;
        if(w<.00001f)break;
      }
      out.r+=w*back.r;out.g+=w*back.g;out.b+=w*back.b;
    }
    linear_image[i]=mul(out,1.f/Q);
    memset(samples+i,0,sizeof(Sample));samples[i].front[0]=-1;
  }
  }
  if(bloom_mix>0)bloom();
  #pragma omp parallel for num_threads(2) schedule(static)
  for(int i=0;i<W*H;++i){
    pixels[3*i]=encode(linear_image[i].r);pixels[3*i+1]=encode(linear_image[i].g);pixels[3*i+2]=encode(linear_image[i].b);
  }
}
