// Direction · Concept Space. Tile-based software rendering of evaluated Blender triangles.
// Adapted from the project's emission56.cc. Internal RGB stays scene-linear through compositing.
// A transparent additive stroke carries a negative alpha flag until the sorted sample resolve.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
#include <omp.h>
using namespace std;

namespace {
constexpr int Q=8, TILE=24;
int W=1280,H=720;
struct Color {float r,g,b;};
struct Pixel {float r,g,b,a;};
struct V {float x,y,z;};
struct Style {float u,v,w;};
struct Point {float x,y,w;Pixel c;Style attr;};
struct Face {int a,b,c,mode;};
struct Fragment {Pixel c;float depth;int next;};
struct Sample {int first[Q];};
struct Triangle {int a,b,c;};
constexpr float dx[Q]={.5625f,.4375f,.8125f,.3125f,.1875f,.0625f,.6875f,.9375f};
constexpr float dy[Q]={.3125f,.6875f,.5625f,.1875f,.8125f,.4375f,.9375f,.0625f};
enum {SHADED=1,CULL=2,BACKGROUND=4,PRINT=8,INK=16,WASH=32,CONTOUR=64,ENAMEL=128};
static vector<Color> world,linear;
static const Pixel *film[5];
static float memory[5],atmosphere=-1,nearClip,farClip;
static unsigned char srgb[65537];
static thread_local vector<Sample> samples;
static thread_local vector<int> touched;
static vector<Point> vertices;
static int renderThreads=1;
static vector<Face> rows[1440/TILE];
static thread_local vector<Fragment> pieces;
inline unsigned char encode(float v){return srgb[clamp(int(v*65536+.5f),0,65536)];}
inline float lerp(float a,float b,float t){return a+t*(b-a);}
inline Color mix(Color a,Color b,float t){return {lerp(a.r,b.r,t),lerp(a.g,b.g,t),lerp(a.b,b.b,t)};}
inline float sat(float x){return clamp(x,0.f,1.f);}
inline Color rgb(Pixel p){return {p.r,p.g,p.b};}
inline float sq(float x){return x*x;}
inline float smooth(float x){x=sat(x);return x*x*(3.f-2.f*x);}
inline Color tex(const Pixel* pic,float x,float y,bool cubic=false){
  x=clamp(x-.5f,0.f,1278.999f);y=clamp(y-.5f,0.f,718.999f);
  int i=int(x),j=int(y);float a=x-i,b=y-j;
  if(!cubic){
    auto A=pic+j*1280+i,B=A+1280;
    return mix(mix(rgb(A[0]),rgb(A[1]),a),mix(rgb(B[0]),rgb(B[1]),a),b);
  }
  auto weights=[](float t){return array<float,4>{(1-t)*(1-t)*(1-t)/6,(3*t*t*t-6*t*t+4)/6,
                                          (-3*t*t*t+3*t*t+3*t+1)/6,t*t*t/6};};
  auto U=weights(a),V=weights(b);Color c={};
  for(int m=0;m<4;m++)for(int n=0;n<4;n++){
    auto p=pic[1280*clamp(j+m-1,0,719)+clamp(i+n-1,0,1279)];float f=U[n]*V[m];
    c.r+=f*p.r;c.g+=f*p.g;c.b+=f*p.b;
  }
  return c;
}
// The enamel's generated-coordinate, 3D four-octave noise is static in local space.
inline float noise2d(float x,float y){
  auto rot=[](uint32_t a,int k){return (a<<k)|(a>>(32-k));};
  auto grad=[&](int i,int j,float a,float b){
    uint32_t h=0xdeadbeef+12+13,l=h+i,m=h+j;
    h^=m;h-=rot(m,14);l^=h;l-=rot(h,11);m^=l;m-=rot(l,25);
    h^=m;h-=rot(m,16);l^=h;l-=rot(h,4);m^=l;m-=rot(l,14);h^=m;h-=rot(m,24);
    h&=15;float u=h<8?a:b,v=h<4?b:h==12||h==14?a:0;
    return (h&1?-u:u)+(h&2?-v:v);
  };
  auto fade=[](float v){return v*v*v*(v*(v*6-15)+10);};
  int i=int(floorf(x)),j=int(floorf(y));float a=x-i,b=y-j;
  return .982f*lerp(lerp(grad(i,j,a,b),grad(i+1,j,a-1,b),fade(a)),
             lerp(grad(i,j+1,a,b-1),grad(i+1,j+1,a-1,b-1),fade(a)),fade(b));
}
inline float fbm(float x,float y){
  float sum=0,t=1;
  for(int i=0;i<4;i++,t*=.5f,x*=2,y*=2)sum+=noise2d(x,y)*t;
  return sum/3.75f;
}
inline Pixel enamel(float X,float Y,float amp,Color backdrop){
  float x=(X-.5f)*600,y=(.5f-Y)*452;
  float h=memory[0]*.5f,s=memory[1]*.5f,q=memory[2],k=memory[3],l=memory[4];
  float A=y+43-106*q;
  float a=powf(fabs(x/275),2.25f)+sq(A/185);
  float b=powf(fabs(x/205),8)+powf(fabs(A/177),3)+sat((y-53)*.019f)*powf(fabs(x/165),5);
  float z=lerp(a,b,q)+sq(sq(x/213))*.005f*memory[0];
  if(z<.997f)z+=fbm(X*3.6f,Y*3.6f)*.113f;
  float mask=0;
  constexpr float edges[5]={.12f,.465f,.71f,.84f,.94f},val[5]={1,.23f,.009f,.0002f,0};
  for(int i=1;i<5;i++)if(z<edges[i]){
    mask=lerp(val[i-1],val[i],smooth((z-edges[i-1])/(edges[i]-edges[i-1])));break;
  }
  if(mask*amp>0){
    auto adjust=[](float x,float cut,float half,float intensity){
      return x+(x>cut-half?half:-half)*sat((120-half-fabs(x))*.03f)*intensity;
    };
    float U=831+adjust(x/1.85f,42,h,sat((59-fabs(y))*.085f)),V=159-y/1.85f;
    Color photo=tex(film[2],U,V,true);
    if(k>0)photo=mix(photo,tex(film[3],U,V,true),k*sat((y+56)*.09f)*sat((181-fabs(x))*.032f));
    if(l>0)photo=mix(photo,tex(film[4],813+adjust(x/1.94f,67,s,fabs(y)<46),652-y/1.94f,true),l);
    backdrop=mix(backdrop,photo,mask*amp);
  }
  return {backdrop.r,backdrop.g,backdrop.b,1};
}
inline void record(int i,int j,Pixel c,float d){
  if(c.a>=0&&c.a<.0001f)return;
  auto &a=samples[i];
  if(a.first[0]<0){a.first[0]=0;touched.push_back(i);}
  int* slot=a.first+j;
  while(*slot){
    auto& k=pieces[*slot];if(k.depth<d)break;
    if(k.c.a>=.999999f)return;
    slot=&k.next;
  }
  int tail=*slot;*slot=int(pieces.size());
  pieces.push_back({c,d,c.a>=.999999f?0:tail});
}
inline void raster(const Face &face,int top){
  Point a=vertices[face.a], b=vertices[face.b], c=vertices[face.c];int mode=face.mode;
  if(b.y<a.y)swap(b,a);
  if(c.y<a.y)swap(c,a);
  if(c.y<b.y)swap(b,c);
  float ex=b.x-a.x,ey=b.y-a.y,fx=c.x-a.x,fy=c.y-a.y;
  float inv=1.f/(ex*fy-ey*fx);
  float ux=fy*inv,uy=-fx*inv,vx=-ey*inv,vy=ex*inv;
  float ma=ex/max(ey,.00000001f),mb=fx/max(fy,.00000001f),mc=(c.x-b.x)/max(c.y-b.y,.00000001f);
  auto edge=[&](float y){return y<b.y?a.x+(y-a.y)*ma:b.x+(y-b.y)*mc;};
  int y1=max(float(top),floorf(a.y)),y2=min(float(top+TILE),ceilf(c.y));
  for(int y=y1;y<y2;++y){
    float ya=max(a.y,float(y)),yb=min(c.y,float(y+1));
    float x1=a.x+(ya-a.y)*mb,x2=a.x+(yb-a.y)*mb,x3=edge(ya),x4=edge(yb);
    float lo=min(min(x1,x2),min(x3,x4)),hi=max(max(x1,x2),max(x3,x4));
    if(b.y>=ya&&b.y<=yb){lo=min(lo,b.x);hi=max(hi,b.x);}
    int xl=clamp(floorf(lo-.0004f),0.f,float(W)),xr=clamp(ceilf(hi+.0004f),0.f,float(W));
    for(int x=xl;x<xr;++x){
      float uu=(x-a.x)*ux+(y-a.y)*uy,vv=(x-a.x)*vx+(y-a.y)*vy;
      for(int j=0;j<Q;++j){
        float u=uu+dx[j]*ux+dy[j]*uy,v=vv+dx[j]*vx+dy[j]*vy;
        if(u<0||v<0||u+v>=1.f)continue;
        Pixel p=a.c;
        float z=(1.f-u-v)*a.w+u*b.w+v*c.w;
        if(mode&(CONTOUR|WASH|PRINT|ENAMEL)){
          const Sample& sample=samples[(y-top)*W+x];
          if(sample.first[0]>=0&&sample.first[j]){
            auto &front=pieces[sample.first[j]];
            if(front.c.a>=.999999f&&front.depth>=z)continue;
          }
        }
        if(mode&SHADED){
          float s=(1.f-u-v)*a.w/z,t=u*b.w/z,q=v*c.w/z;
          auto interp=[&](float x,float y,float z){return s*x+t*y+q*z;};
          p={interp(a.c.r,b.c.r,c.c.r),interp(a.c.g,b.c.g,c.c.g),interp(a.c.b,b.c.b,c.c.b),interp(a.c.a,b.c.a,c.c.a)};
          if(mode&(CONTOUR|WASH)){
            auto A=a.attr,B=b.attr,C=c.attr;
            float h=interp(A.u,B.u,C.u),f;
            if(mode&WASH)f=.045f+.018f*cosf(floorf(h)*1.0471976f);
            else {
              float k=floorf(h+.5f),r=fabs(h-k),l=interp(A.v,B.v,C.v);
              bool index=fmodf(k,4)<.5f;
              float b=(index?1.65f:1)*l,w=interp(A.w,B.w,C.w)*l;
              if(r>b+w||w<=0)continue;
              f=min(b+w-r,2*min(b,w))/(2*w)*(index?.71f:.42f)*p.a;
            }
            p={p.r*f,p.g*f,p.b*f,-1};
          }
          if(mode&PRINT){
            Color d=tex(film[(mode>>8)&1],p.r*1280,p.g*720);
            p={d.r,d.g,d.b,p.a};
          }
          if(mode&ENAMEL)p=enamel(p.r,p.g,p.a,world[y*W+x]);
        }
        if(mode&INK)p.a=-1;
        record((y-top)*W+x,j,p,z+((mode&BACKGROUND)?-2500.f:0.f));
      }
    }
  }
}
void queue(int i,int j,int k,int mode){
  const auto &a=vertices[i],&b=vertices[j],&c=vertices[k];
  if(a.w<=0||b.w<=0||c.w<=0)return;
  float hi=max(a.y,max(b.y,c.y)),lo=min(a.y,min(b.y,c.y));
  if(hi<=0||lo>=H||min(a.x,min(b.x,c.x))>=W||max(a.x,max(b.x,c.x))<=0)return;
  float area=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
  if(fabs(area)<1e-7f||((mode&CULL)&&area>=0))return;
  int first=int(max(lo,0.f))/TILE,last=(int(ceilf(min(float(H),hi)))-1)/TILE;
  for(int r=first;r<=last;++r)rows[r].push_back({i,j,k,mode});
}
}
extern "C" void start_frame(int scale,float gain,float front,float back){
  nearClip=front;farClip=back;
  if(world.empty()){
    for(int i=0;i<=65536;i++){
      float v=i/65536.f;
      srgb[i]=(unsigned char)(.5f+255.f*(v<.0031308f?v*12.92f:1.055f*powf(v,1.f/2.4f)-.055f));
    }
    vertices.reserve(900000);
  }
  if(W!=1280*scale||atmosphere!=gain){
    W=1280*scale;H=720*scale;world.resize(W*H);linear.resize(W*H);
    atmosphere=gain;
    static const float stop[]={0,.015f,.034f,.07f,.13f,.24f};
    static const Color knot[]={{1,.3f,.02f},{.8f,.13f,.01f},{.18f,.04f,.005f},{.04f,.012f,.0005f},{.006f,.002f,0},{0,0,0}};
    for(int y=0;y<H;++y)for(int x=0;x<W;++x){
      float t=min(1.f,hypotf((x+.5f)/W-.5f,(y+.5f)/H-.48f)/.68f);
      Color c={.004f-.0028f*t,.024f-.020f*t,.036f-.027f*t};
      if(gain>0){
        float radius=hypotf((x+.5f-W*.5f)/H,(y+.5f-H*.5f)/H);
        if(radius<.24f){
          int k=0;while(stop[k+1]<radius)++k;
          float g=gain*(radius-stop[k])/(stop[k+1]-stop[k]);
          auto p=knot[k],q=knot[k+1];c.r+=p.r*(gain-g)+q.r*g;c.g+=p.g*(gain-g)+q.g*g;c.b+=p.b*(gain-g)+q.b*g;
        }
      }
      world[y*W+x]=c;
    }
  }
  vertices.clear();
  for(auto &row:rows)row.clear();
}
extern "C" void plate(int id,const Pixel* data){film[id]=data;}
extern "C" void recall(float *control){memcpy(memory,control,sizeof(memory));}
extern "C" void mesh(int n,const V* pts,int nt,const Triangle* tris,const float* matrix,const Pixel* colors,int mode,const Style* attr){
  int base=int(vertices.size());
  vertices.resize(base+n);
  auto transform=[&](int i){
    auto p=pts[i];auto M=[&](int k){return matrix[k]*p.x+matrix[k+1]*p.y+matrix[k+2]*p.z+matrix[k+3];};
    float d=M(12);
    Pixel c=colors[(mode&SHADED)?i:0];
    return Point{M(0),M(4),d,c,attr?attr[i]:Style{}};
  };
  auto project=[](Point p){
    p.w=1.f/p.w;
    p.x=.5f*W*(1+p.x*p.w);
    p.y=.5f*H*(1-p.y*p.w);
    return p;
  };
  for(int i=0;i<n;i++){
    auto p=transform(i);
    if(p.w>=nearClip&&p.w<=farClip)p=project(p);
    else p.w=p.w<nearClip?-1.f:-2.f;
    vertices[base+i]=p;
  }
  for(int i=0;i<nt;i++){
    auto t=tris[i];
    int a=base+t.a,b=base+t.b,c=base+t.c;
    float da=vertices[a].w, db=vertices[b].w, dc=vertices[c].w;
    if(min(da,min(db,dc))>0){queue(a,b,c,mode);continue;}
    if(da==db&&db==dc)continue;
    // Clip in camera space before the perspective divide. Retain partially
    // visible triangles with their UV, colour and atlas coordinates.
    Point poly[8]={transform(t.a),transform(t.b),transform(t.c)},out[8];
    int count=3;
    for(float plane:{nearClip,farClip}){
      bool near=plane==nearClip;
      int next=0;
      for(int j=0;j<count;j++){
        auto u=poly[j],v=poly[(j+1)%count];
        auto inside=[&](float z){return near?z>=plane:z<=plane;};
        if(inside(u.w))out[next++]=u;
        if(inside(u.w)==inside(v.w))continue;
        float q=(plane-u.w)/(v.w-u.w);
        auto blend=[&](float a,float b){return lerp(a,b,q);};
        out[next++]={blend(u.x,v.x),blend(u.y,v.y),plane,
                     {blend(u.c.r,v.c.r),blend(u.c.g,v.c.g),blend(u.c.b,v.c.b),blend(u.c.a,v.c.a)},
                     {blend(u.attr.u,v.attr.u),blend(u.attr.v,v.attr.v),blend(u.attr.w,v.attr.w)}};
      }
      count=next;
      for(int j=0;j<count;j++)poly[j]=out[j];
    }
    int start=int(vertices.size());
    for(int j=0;j<count;j++)vertices.push_back(project(poly[j]));
    for(int j=2;j<count;j++)queue(start,start+j-1,start+j,mode);
  }
}
extern "C" void workers(int count){renderThreads=count;}
extern "C" float* resolve(){
  memcpy(linear.data(),world.data(),sizeof(Color)*W*H);
  #pragma omp parallel for num_threads(renderThreads) schedule(dynamic,1) if(renderThreads>1)
  for(int r=0;r<H/TILE;r++){
    if(rows[r].empty())continue;
    if(samples.size()!=size_t(W*TILE)){
      samples.resize(W*TILE);
      for(auto &s:samples){s={};s.first[0]=-1;}
      pieces.reserve(310000);
      touched.reserve(2560*TILE);
    }
    pieces.clear();pieces.resize(1);touched.clear();
    for(auto& face:rows[r])raster(face,r*TILE);
    for(int s:touched){
      int i=r*TILE*W+s;
      Color out={},back=world[i];
      for(int j=0;j<Q;++j){
        float w=1;
        for(int k=samples[s].first[j];k>0;k=pieces[k].next){
          auto p=pieces[k].c;float a=p.a<0?w:w*p.a;
          out.r+=a*p.r;out.g+=a*p.g;out.b+=a*p.b;
          if(p.a>=0)w-=a;
          if(w<.00001f)break;
        }
        out.r+=w*back.r;out.g+=w*back.g;out.b+=w*back.b;
      }
      linear[i]={out.r/Q,out.g/Q,out.b/Q};
      samples[s]={};samples[s].first[0]=-1;
    }
  }
  return &linear[0].r;
}
extern "C" void convert(unsigned char* pixels){
  #pragma omp parallel for num_threads(renderThreads) if(renderThreads>1) schedule(static)
  for(int i=0;i<W*H;++i){
    auto p=linear[i];
    pixels[3*i]=encode(p.r);pixels[3*i+1]=encode(p.g);pixels[3*i+2]=encode(p.b);
  }
}
