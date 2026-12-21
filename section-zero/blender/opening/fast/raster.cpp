// Direction studio raster pass. Thin lens-free camera, linear material colors,
// a diffuse sun with planar projected shadow map, bounced fill and 4x AA.
#include <cstdio>
#include <cstdint>
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstring>
#include <zlib.h>
using namespace std;
using B=unsigned char;
struct V {
 float x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float s)const{return {x*s,y*s,z*s};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
};
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float mul(const float *m,V a){return m[0]*a.x+m[1]*a.y+m[2]*a.z+m[3];}
struct Face {int a,b,c,m;};
struct Mesh {vector<V> xyz;vector<Face> f;};
struct Material {V fill,direct;};
struct Pt {V p; float x,y,iz,w,shx,shy,chw,tu=0,tv=0;};
struct Pixel {V shade;};
static inline float fmin3(float x,float y,float z){return min(x,min(y,z));}
static inline float fmax3(float x,float y,float z){return max(x,max(y,z));}
struct Renderer {
 int W,H,w,h;
 float floorZ;
 vector<Mesh> m;
 vector<float> shadow,zbuf;
 vector<Pixel> colors;
 vector<Pt> pts;
 vector<B> out,original,dirty;
 int tiles;
 vector<V> bg,texture;
 int printed=-1,tw=0,th=0;
 void setprint(int mat,int sw,int sh,const B *p) {
   printed=mat;tw=sw;th=sh;texture.resize(tw*th);
   for(auto &v:texture){v={inv[p[0]],inv[p[1]],inv[p[2]]};p+=3;}
 }
 B lut[16385]; float inv[256];
 const float *vp;
 const Material *mats;
 const float sunX=.64f/.86f,sunY=.30f/.86f;
 V sun{-0.574927f,-0.269497f,0.772558f}, view;
 float nearZ;
 Renderer(int W,int H,float plane):W(W),H(H),w(W*2),h(H*2),floorZ(plane),shadow(w*h),zbuf(w*h),colors(w*h),out(W*H*3),bg(W*H) {
  tiles=(W+15)/16;dirty.resize(tiles*((H+7)/8));
  for(int i=0;i<=16384;i++){
   float x=float(i)/16384.f;lut[i]=lroundf(255*(x<=.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-.055f));
  }
  for(int i=0;i<256;i++){float x=float(i)/255.f;inv[i]=x<.04045f?x/12.92f:powf((x+.055f)/1.055f,2.4f);}
 }
 inline B srgb(float v){return lut[min(16384,max(0,int(v*16384.f+.5f)))];}
 void setbg(const B *p){
  original.assign(p,p+out.size());
  for(int i=0;i<W*H;i++,p+=3)bg[i]={inv[p[0]],inv[p[1]],inv[p[2]]};
 }
 Pt project(V p){
  float ww=mul(vp+12,p),u=1.f/max(nearZ,ww);
  V sh={p.x+(p.z-floorZ)*sunX,p.y+(p.z-floorZ)*sunY,floorZ};
  float sw=mul(vp+12,sh),t=1.f/max(.01f,sw);
  return {p,(1+mul(vp,p)*u)*W-.5f,(1-mul(vp+4,p)*u)*H-.5f,1-mul(vp+8,p)*u,ww,
    (1+mul(vp,sh)*t)*W-.5f,(1-mul(vp+4,sh)*t)*H-.5f,sw};
 }
 template<bool shade> inline void triangle(Pt a,Pt b,Pt c,int mat) {
   float ax=shade?a.x:a.shx,bx=shade?b.x:b.shx,cx=shade?c.x:c.shx;
   float ay=shade?a.y:a.shy,by=shade?b.y:b.shy,cy=shade?c.y:c.shy;
   int lo=max(0,(int)ceilf(fmin3(ax,bx,cx))),hi=min(w-1,(int)floorf(fmax3(ax,bx,cx)));
   if(lo>hi)return;
   int top=max(0,(int)ceilf(fmin3(ay,by,cy))),bot=min(h-1,(int)floorf(fmax3(ay,by,cy)));
   if(top>bot)return;
   float ux=bx-ax,vx=cx-ax,uy=by-ay,vy=cy-ay;
   float det=ux*vy-vx*uy;
   if(fabsf(det)<.00001f)return;
   float f=1.f/det;
   float dxu=vy*f,dyu=-vx*f,dxv=-uy*f,dyv=ux*f;
   float z0=shade?a.iz:a.p.z-floorZ,zu=(shade?b.iz:b.p.z-floorZ)-z0,zv=(shade?c.iz:c.p.z-floorZ)-z0;
   V fill={0,0,0},direct={0,0,0};
   float nc=0;
   if(shade){
     V n=cross(b.p-a.p,c.p-a.p);
     float q=dot(n,n);if(q<1.e-29f)return;
     if(dot(n,view-a.p)<0)n=n*(-1);
     nc=max(0.f,dot(n,sun)/sqrtf(q));
     fill=mats[mat].fill;direct=mats[mat].direct*nc;
   }
   float *target=shade?zbuf.data():shadow.data();
   float sx=b.shx-a.shx,tx=c.shx-a.shx,sy=b.shy-a.shy,ty=c.shy-a.shy;
   float hz=b.p.z-a.p.z,tz=c.p.z-a.p.z;
   for(int y=top;y<=bot;y++){
     float rel=y-ay;
     // Intersect the horizontal pixel row with each edge. This avoids long
     // scans of empty space around thin diagonal arrows or glyph outlines.
     int left=lo,right=hi;
     if(hi-lo>25){
       float l=lo,r=hi;
       auto trim=[&](float u,float d){
         if(fabsf(d)>1.e-10f){
           float end=ax-u/d;
           if(d>0)l=max(l,end-.002f);else r=min(r,end+.002f);
         }
       };
       trim(rel*dyu,dxu);trim(rel*dyv,dxv);trim(1-rel*(dyu+dyv),-dxu-dxv);
       if(l>r)continue;
       left=max(lo,int(ceilf(l)));right=min(hi,int(floorf(r)));
     }
     if(left>right)continue;
     int tile=(y>>4)*tiles;for(int j=left>>5;j<=right>>5;j++)dirty[tile+j]=1;
     for(int x=left,i=y*w+left;x<=right;x++,i++){
       float u=(x-ax)*dxu+rel*dyu,v=(x-ax)*dxv+rel*dyv;
       if(u<-.000001f||v<-.000001f||u+v>1.000001f)continue;
       float z=z0+u*zu+v*zv;
       if(z<=target[i])continue;
       target[i]=z;
       if(shade){
         float amount=1.f;
         if(nc>.001f){
           float zz=a.p.z+u*hz+v*tz-floorZ;
           int xx=(int)(a.shx+sx*u+tx*v+.5f),yy=(int)(a.shy+sy*u+ty*v+.5f);
           if(xx>=0&&xx<w&&yy>=0&&yy<h){
             float d=shadow[yy*w+xx]-zz;
             float bias=.0028f/max(.22f,nc);
             if(d>bias)amount=0.f;
           }
         }
         if(mat==printed){
           // Camera-parallel UV card. Its source is already downsampled
           // to the displayed size, so this sample preserves every texel.
           float tx=a.tu+u*(b.tu-a.tu)+v*(c.tu-a.tu);
           float ty=a.tv+u*(b.tv-a.tv)+v*(c.tv-a.tv);
           colors[i].shade=texture[clamp(int(ty*th),0,th-1)*tw+clamp(int(tx*tw),0,tw-1)];
         }else colors[i].shade=fill+direct*amount;
       }
     }
   }
 }
 void clip(Pt a,Pt b,Pt c,int mat){
  Pt t[3]={a,b,c},poly[5];int n=0;
  for(int i=0;i<3;i++){
    Pt j=t[i],k=t[(i+1)%3];
    if(j.w>=nearZ)poly[n++]=j;
    if((j.w>=nearZ)!=(k.w>=nearZ)){
      float u=(nearZ-j.w)/(k.w-j.w);
      poly[n++]=project(j.p+(k.p-j.p)*u);
    }
  }
  for(int i=2;i<n;i++)triangle<true>(poly[0],poly[i-1],poly[i],mat);
 }
 void process(const float *trans){
   fill(shadow.begin(),shadow.end(),0.f);fill(zbuf.begin(),zbuf.end(),0.f);fill(dirty.begin(),dirty.end(),0);
   size_t total=0;
   for(size_t j=0;j<m.size();j++)if(trans[j*16+15]>0)total+=m[j].xyz.size();
   if(total>pts.size())pts.resize(total);
   size_t count=0;
   for(auto &mesh:m){
     const float *a=trans;trans+=16;
     if(a[15]<=0)continue;
     Pt *base=pts.data()+count;
     count+=mesh.xyz.size();
     for(size_t k=0;k<mesh.xyz.size();k++){
       V p=mesh.xyz[k];base[k]=project({mul(a,p),mul(a+4,p),mul(a+8,p)});
     }
     if(printed>=0 && mesh.xyz.size()==4 && mesh.f.front().m==printed){
       base[1].tu=base[2].tu=1.f;
       base[0].tv=base[1].tv=1.f;
     }
     if(a[15]>1.5f)continue;
     for(auto &f:mesh.f)triangle<false>(base[f.a],base[f.b],base[f.c],f.m);
   }
   trans-=16*m.size();
   count=0;
   for(auto &mesh:m){
     const float *a=trans;trans+=16;if(a[15]<=0)continue;
     Pt *base=pts.data()+count;count+=mesh.xyz.size();
     for(auto &f:mesh.f){
       Pt p=base[f.a],q=base[f.b],r=base[f.c];
       if(fmin3(p.w,q.w,r.w)>=nearZ)triangle<true>(p,q,r,f.m);
       else if(fmax3(p.w,q.w,r.w)>=nearZ)clip(p,q,r,f.m);
     }
   }
 }
 void resolve() {
   memcpy(out.data(),original.data(),out.size());
   for(int by=0;by<H;by+=8)for(int bx=0;bx<W;bx+=16){
    if(!dirty[(by>>3)*tiles+(bx>>4)])continue;
    for(int y=by;y<min(by+8,H);y++)for(int x=bx;x<min(bx+16,W);x++){
     int i=y*W+x,k=2*y*w+2*x;
     if(zbuf[k]+zbuf[k+1]+zbuf[k+w]+zbuf[k+w+1] + shadow[k]+shadow[k+1]+shadow[k+w]+shadow[k+w+1] == 0.f)continue;
     V bc=bg[i],c={0,0,0};
     float f=0;
     for(int d:{k,k+1,k+w,k+w+1}){
       if(zbuf[d]>0)c=c+colors[d].shade;
       else {
         float zz=shadow[d];
         float dark=(zz>.0002f)?1.f:0.f;
         if(d>w*7&&d<w*(h-7)&&x>3&&x<W-4){
            int step=min(6,1+int(zz*2.8f)),dy=w*step;
            if(dark>0||shadow[d-w]>0||shadow[d+w]>0||shadow[d-1]>0||shadow[d+1]>0) {
             float e=dark*4;
             for(int q:{d+dy,d-dy,d-step,d+step})e+=2*(shadow[q]>.0002f);
             for(int q:{d+dy-step,d-dy-step,d+dy+step,d-dy+step})e+=(shadow[q]>.0002f);
             dark=e*.0625f;
            }
         }
         f+=dark;
         c=c+bc;
       }
     }
     c=(c-bc*(V{.62f,.605f,.574f}*f))*.25f;
     B *p=&out[3*i];p[0]=srgb(c.x);p[1]=srgb(c.y);p[2]=srgb(c.z);
    }
   }
 }
};
static void put32(FILE*f,uint32_t d){uint32_t v=__builtin_bswap32(d);fwrite(&v,4,1,f);}
static void chunk(FILE*f,const char*name,const B*data,size_t size){
 put32(f,size);fwrite(name,1,4,f);if(size)fwrite(data,1,size,f);
 uLong crc=crc32(0,(const B*)name,4);if(size)crc=crc32(crc,data,size);put32(f,crc);
}
extern "C" {
 Renderer *make(int W,int H,float ground){return new Renderer(W,H,ground);}
 void bgdata(Renderer*r,const B*p){r->setbg(p);}
 void geometry(Renderer*r,const V*v,int n,const Face*f,int k){r->m.push_back({vector<V>(v,v+n),vector<Face>(f,f+k)});}
 const B* draw(Renderer*r,const float *trans,const float *vp,const Material*mat,const V*eye,float nearZ){
  r->vp=vp;r->mats=mat;r->view=*eye;r->nearZ=nearZ;r->process(trans);r->resolve();return r->out.data();
 }
 int savepng(Renderer*r,const char *path){
   FILE *f=fopen(path,"wb");if(!f)return -1;
   int w=r->W,h=r->H;
   const B header[]={137,80,78,71,13,10,26,10};
   fwrite(header,8,1,f);
   B ih[13]={0,0,(B)(w>>8),(B)w,0,0,(B)(h>>8),(B)h,8,2,0,0,0};chunk(f,"IHDR",ih,13);
   vector<B> p((3*w+1)*h);for(int i=0;i<h;i++)memcpy(&p[i*(3*w+1)+1],&r->out[i*3*w],3*w);
   uLongf size=compressBound(p.size());vector<B> zipped(size);compress2(zipped.data(),&size,p.data(),p.size(),1);
   chunk(f,"IDAT",zipped.data(),size);chunk(f,"IEND",nullptr,0);return fclose(f);
 }
 void destroy(Renderer*r){delete r;}
}

// One coverage per assembly. Merge the clean and occupied passes in linear
// light, after resolving the individual shadow and surface contributions.
extern "C" const B* crossfade(Renderer*r,const float *other,float t) {
 vector<B> first(r->out);
 r->process(other);r->resolve();
 for(size_t j=0;j<first.size();j++)if(first[j]!=r->out[j])
  r->out[j]=r->srgb(r->inv[first[j]]*(1.f-t)+r->inv[r->out[j]]*t);
 return r->out.data();
}

extern "C" const B* dissolve(Renderer*r, const float *trans, const float*coverage) {
 vector<float> clean(trans,trans+16*r->m.size());
 float mix=1.f;
 for(size_t i=0;i<r->m.size();i++)if(coverage[i]<.999999f && clean[i*16+15]>0.f){
  clean[i*16+15]=0;mix=coverage[i];
 }
 return crossfade(r,clean.data(),1.f-mix);
}

extern "C" void setprint(Renderer*r,int mat,int w,int h,const B *p){r->setprint(mat,w,h,p);}
