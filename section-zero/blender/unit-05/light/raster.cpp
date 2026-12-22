// Direction. CPU renderer for opaque and translucent emissive geometry.
// Adapted from the R4 tabletop pass. Four samples per pixel. The nearest
// surface of an object contributes once, independent of winding order.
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
 float x=0,y=0,z=0;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float s)const{return {x*s,y*s,z*s};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V& operator+=(V b){x+=b.x;y+=b.y;z+=b.z;return *this;}
};
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline V unit(V a){return a*(1.f/sqrtf(max(1.e-24f,dot(a,a))));}
inline float mul(const float *m,V a){return m[0]*a.x+m[1]*a.y+m[2]*a.z+m[3];}
inline V mix(V a,V b,float u){return a+(b-a)*u;}
struct Face {int a,b,c;};
struct Material {V col;float alpha,flat,bloom;};
struct Pt {V p; float x,y,iz,w,tu=0,tv=0;};
struct Tex {
 int w,h;
 vector<V> rgb;
 inline V sample(float u,float v)const {
   float tx=clamp(u*w-.5f,0.f,float(w-1)),ty=clamp(v*h-.5f,0.f,float(h-1));
   int x=int(tx),y=int(ty),dx=min(x+1,w-1),dy=min(y+1,h-1);
   float a=tx-x,b=ty-y;
   return mix(mix(rgb[y*w+x],rgb[y*w+dx],a),mix(rgb[dy*w+x],rgb[dy*w+dx],a),b);
 }
};
struct Mesh {vector<V> xyz;vector<Face> f;vector<Tex> mip;};
struct Hit {float depth; int obj;V col;int next;};
static inline float fmin3(float x,float y,float z){return min(x,min(y,z));}
static inline float fmax3(float x,float y,float z){return max(x,max(y,z));}

struct Renderer {
 int W,H,w,h,gw,gh;
 vector<Mesh> m;
 vector<int> top;vector<Hit> hits;
 vector<Pt> pts;
 vector<B> out;
 vector<V> rad0,rad1,halo,image,accent,soft,mist,buf;
 B lut[65537]; float inv[256];
 const float *vp;
 const Material *mats;
 V sun{-0.574927f,-0.269497f,0.772558f}, view;
 float nearZ;
 Renderer(int W,int H): W(W),H(H),w(W*2),h(H*2),gw((W+1)/2),gh((H+1)/2),top(w*h,-1),out(W*H*3),rad0(W*H),rad1(W*H),halo(W*H),image(W*H),accent(gw*gh),soft(gw*gh),mist(gw*gh),buf(gw*gh) {
  for(int i=0;i<=65536;i++){
   float x=float(i)/65536.f;lut[i]=lroundf(255*(x<=.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-.055f));
  }
  for(int i=0;i<256;i++){float x=float(i)/255.f;inv[i]=x<.04045f?x/12.92f:powf((x+.055)/1.055,2.4f);}
  // Continue the radial field with its middle light split off as an actor.
  struct Stop{float r;int R,G,B;};
  const Stop stops[]={{0,33,60,60},{64,30,59,60},{100,24,55,59},{125,21,54,57},{155,17,50,55},
  {203,12,47,54},{270,10,42,50},{330,8,39,45},{400,8,36,43},{480,7,33,41},{540,6,32,40},
  {600,6,30,39},{700,6,29,38},{820,5,25,34},{20000,4,18,27}};
  // Warm peripheral light, independent of the luminous core object.
  const Stop glow[]={{0,255,170,65},{13,241,144,50},{15,205,107,32},{17,181,91,30},
  {20,158,81,35},{22,142,77,38},{26,120,72,43},{32,99,66,47},{38,83,65,49},
  {46,68,64,53},{52,55,63,56},{68,44,61,59},{86,35,59,60},{106,23,55,58},{140,19,52,56}};
  auto color=[&](Stop s){return V{inv[s.R],inv[s.G],inv[s.B]};};
  for(int y=0,i=0;y<H;y++)for(int x=0;x<W;x++,i++){
   float a=(x+.5f-W*.5f)*1280/W,b=(y+.5f-H*.5f)*1280/W;
   float rr=sqrtf(a*a+b*b);int j=0;while(rr>stops[j+1].r && j<13)j++;
   rad0[i]=mix(color(stops[j]),color(stops[j+1]),(rr-stops[j].r)/(stops[j+1].r-stops[j].r));
   if(rr<=106){
      int h=0;while(rr>glow[h+1].r)h++;
      halo[i]=mix(color(glow[h]),color(glow[h+1]),(rr-glow[h].r)/(glow[h+1].r-glow[h].r));
   }else halo[i]=rad0[i];
   float x0=(a+36)*.00165f,y0=(b+58)*.0024f;
   float t=expf(-1.58f*(x0*x0+y0*y0));
   float u=expf(-2.5f*((x0-.72f)*(x0-.72f)+(y0-.64f)*(y0-.64f)));
   rad1[i]=mix(color({0,4,12,23}),color({0,11,37,48}),t)+V{.00027f,.00165f,.0038f}*u;
  }
 }
 inline B srgb(float v){return lut[min(65536,max(0,int(v*65536.f+.5f)))];}
 void setprint(int id,int sw,int sh,const B *p) {
   auto &mip=m[id].mip;
   Tex high{sw,sh,vector<V>(sw*sh)};
   for(V &v:high.rgb){v={inv[p[0]],inv[p[1]],inv[p[2]]};p+=3;}
   mip.push_back(move(high));
   while(sw>1 && sh>1){
     const auto &previous=mip.back();
     sw>>=1;sh>>=1;
     Tex next{sw,sh,vector<V>(sw*sh)};
     for(int y=0;y<sh;y++)for(int x=0;x<sw;x++)next.rgb[y*sw+x]=previous.sample((x+.5f)/sw,(y+.5f)/sh);
     mip.push_back(move(next));
   }
 }
 Pt project(V p,float tu=0.f,float tv=0.f){
  float ww=mul(vp+12,p),u=1.f/max(nearZ,ww);
  return {p,(1+mul(vp,p)*u)*W-.5f,(1-mul(vp+4,p)*u)*H-.5f,u,ww,tu,tv};
 }
 // Insert by depth. Keep one nearest face per object to avoid letter,
 // tube and cone backfaces shining through a partially faded front.
 inline void put(int i,float z,int obj,V color){
   int here=top[i],prev=-1;
   while(here!=-1){
     auto &h=hits[here];
     if(h.obj==obj){
        if(z>h.depth){h.depth=z;h.col=color;}
        return;
     }
     if(h.depth<z)break;
     if(mats[h.obj].alpha>=1.f)return;
     prev=here;here=h.next;
   }
   if(here!=-1 && mats[obj].alpha>=1.f){hits[here]={z,obj,color,-1};return;}
   if(here!=-1){
     // A different triangle of this same object may sit behind another
     // transparent surface. Exclude its duplicate from the composite.
     int before=prev,it=here;
     while(it!=-1){
       if(hits[it].obj==obj){
          hits[before].next=hits[it].next;
          hits[it]={z,obj,color,here};
          if(prev==-1)top[i]=it;else hits[prev].next=it;
          return;
       }
       before=it;it=hits[it].next;
     }
   }
   int idx=int(hits.size());
   if(prev==-1)top[i]=idx;else hits[prev].next=idx;
   hits.push_back({z,obj,color,here});
 }
 inline void triangle(Pt a,Pt b,Pt c,int id,const Tex* tex,const Tex* small,float mipmix) {
   float ax=a.x,bx=b.x,cx=c.x,ay=a.y,by=b.y,cy=c.y;
   int lo=max(0,(int)ceilf(fmin3(ax,bx,cx))),hi=min(w-1,(int)floorf(fmax3(ax,bx,cx)));
   if(lo>hi)return;
   int top=max(0,(int)ceilf(fmin3(ay,by,cy))),bot=min(h-1,(int)floorf(fmax3(ay,by,cy)));
   if(top>bot)return;
   float ux=bx-ax,vx=cx-ax,uy=by-ay,vy=cy-ay;
   float det=ux*vy-vx*uy;
   if(fabsf(det)<.00001f)return;
   float f=1.f/det;
   float dxu=vy*f,dyu=-vx*f,dxv=-uy*f,dyv=ux*f;
   float z0=a.iz,zu=b.iz-z0,zv=c.iz-z0;
   V shade=mats[id].col;
   if(!tex && mats[id].flat<.5f) {
     V n=unit(cross(b.p-a.p,c.p-a.p));
     V look=unit(view-(a.p+b.p+c.p)*(1.f/3));
     if(dot(n,look)<0)n=n*(-1);
     float facing=clamp(dot(n,look),0.f,1.f);
     float diffuse=max(0.f,dot(n,sun));
     float spec=powf(max(0.f,dot(n,unit(sun+look))),18.f);
     float rim=1.f-facing;
     shade=shade*(.58f+.44f*diffuse+.055f*facing+.22f*rim*rim+.09f*spec)+V{.18f,.19f,.20f}*spec;
   }
   for(int y=top;y<=bot;y++){
     float rel=y-ay;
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
     for(int x=left,i=y*w+left;x<=right;x++,i++){
       float u=(x-ax)*dxu+rel*dyu,v=(x-ax)*dxv+rel*dyv;
       if(u<-.000001f||v<-.000001f||u+v>1.000001f)continue;
       float z=z0+u*zu+v*zv;
       V pixel=shade;
       if(tex){
           float wb=u*b.iz/z,wc=v*c.iz/z;
           float tx=a.tu+wb*(b.tu-a.tu)+wc*(c.tu-a.tu);
           float ty=a.tv+wb*(b.tv-a.tv)+wc*(c.tv-a.tv);
           V p=tex->sample(tx,ty);
           if(small)p=mix(p,small->sample(tx,ty),mipmix);
           pixel=p*shade;
       }
       put(i,z,id,pixel);
     }
   }
 }
 void clip(Pt a,Pt b,Pt c,int id,const Tex *t0,const Tex *t1,float f){
  Pt t[3]={a,b,c},poly[5];int n=0;
  for(int i=0;i<3;i++){
    Pt j=t[i],k=t[(i+1)%3];
    if(j.w>=nearZ)poly[n++]=j;
    if((j.w>=nearZ)!=(k.w>=nearZ)){
      float u=(nearZ-j.w)/(k.w-j.w);
      poly[n++]=project(mix(j.p,k.p,u),j.tu+(k.tu-j.tu)*u,j.tv+(k.tv-j.tv)*u);
    }
  }
  for(int i=2;i<n;i++)triangle(poly[0],poly[i-1],poly[i],id,t0,t1,f);
 }
 struct Back {
    int id;float left,top,width,height,depth;
 };
 vector<Back> plates;
 // An axis-aligned photograph entirely behind the geometry needs only
 // one filtered texture sample per output pixel. The one-to-one case
 // uses the image texel exactly, restoring an original full exposure.
 void backdrop(const Back &p){
   const auto &mm=m[p.id].mip;
   const auto &mat=mats[p.id];
   float level=clamp(log2f(mm[0].w/max(1.f,p.width)),0.f,float(mm.size()-1));
   int l=int(level);float blend=level-l;
   int x0=max(0,int(floorf(p.left))),x1=min(W,int(ceilf(p.left+p.width)));
   int y0=max(0,int(floorf(p.top))),y1=min(H,int(ceilf(p.top+p.height)));
   if(fabsf(p.left)<.005f && fabsf(p.top)<.005f && fabsf(p.width-W)<.005f && fabsf(p.height-H)<.005f && W==mm[0].w && H==mm[0].h){
     for(int i=0;i<W*H;i++)image[i]=mix(image[i],mm[0].rgb[i]*mat.col,mat.alpha);
     return;
   }
   float iw=1.f/p.width,ih=1.f/p.height;
   for(int y=y0;y<y1;y++){
     float ty=(y+.5f-p.top)*ih;
     float w=mat.alpha*(min(y+1.f,p.top+p.height)-max(float(y),p.top));
     for(int x=x0;x<x1;x++){
       int i=y*W+x;
       float tx=(x+.5f-p.left)*iw;
       float alpha=w*(min(x+1.f,p.left+p.width)-max(float(x),p.left));
       V c=mm[l].sample(tx,ty);
       if(blend>.001f && l+1<int(mm.size()))c=mix(c,mm[l+1].sample(tx,ty),blend);
       image[i]=mix(image[i],c*mat.col,alpha);
     }
   }
 }
 void process(const float *trans){
   fill(top.begin(),top.end(),-1);hits.clear();plates.clear();
   float farthest=-1.f;
   
   for(int pass=0;pass<2;pass++)
   for(int id=0;id<(int)m.size();id++){
     const auto &mesh=m[id];
     if((pass==0)!=mesh.mip.empty())continue;
     const float *a=trans+16*id;
     if(a[15]<=0 || mats[id].alpha<=0)continue;
     int n=(int)mesh.xyz.size();
     if(n>(int)pts.size())pts.resize(n);
     Pt *base=pts.data();
     for(int k=0;k<n;k++){
       V p=mesh.xyz[k];base[k]=project({mul(a,p),mul(a+4,p),mul(a+8,p)});
       if(!pass)farthest=max(farthest,base[k].w);
     }
     const Tex *t0=nullptr,*t1=nullptr;
     float blend=0;
     if(!mesh.mip.empty()){
       if(base[0].w>=max(nearZ,farthest) && fabsf(base[1].y-base[0].y)<.05f && fabsf(base[0].x-base[3].x)<.05f && base[1].x>base[0].x && base[0].y>base[3].y && mats[id].bloom==0){
          plates.push_back({id,(base[0].x+.5f)*.5f,(base[3].y+.5f)*.5f,(base[1].x-base[0].x)*.5f,(base[0].y-base[3].y)*.5f,base[0].w});
          continue;
       }
       base[1].tu=base[2].tu=1.f;
       base[0].tv=base[1].tv=1.f;
       auto &mm=mesh.mip;
       float width=hypotf(base[1].x-base[0].x,base[1].y-base[0].y);
       float level=clamp(log2f(mm[0].w/max(1.f,width)),0.f,float(mm.size()-1));
       int k=int(level);blend=level-k;t0=&mm[k];
       if(blend>.001f && k+1<(int)mm.size())t1=&mm[k+1];
     }
     for(auto &f:mesh.f){
       Pt p=base[f.a],q=base[f.b],r=base[f.c];
       if(fmin3(p.w,q.w,r.w)>=nearZ)triangle(p,q,r,id,t0,t1,blend);
       else if(fmax3(p.w,q.w,r.w)>=nearZ)clip(p,q,r,id,t0,t1,blend);
     }
   }
 }
 // Sliding, separable box filters at half resolution. Three small passes
 // build a near-Gaussian core. Wider lobes soften around the brightest edges.
 void blur(vector<V> &data,int r){
   float s=1.f/(2*r+1);
   for(int y=0;y<gh;y++){
     V *src=data.data()+y*gw,*dst=buf.data()+y*gw;
     V accum=src[0]*(r+1);
     for(int x=1;x<=r;x++)accum+=src[min(gw-1,x)];
     for(int x=0;x<gw;x++){
        dst[x]=accum*s;accum+=src[min(gw-1,x+r+1)]-src[max(0,x-r)];
     }
   }
   vector<V> row(gw);
   for(int y=-r;y<=r;y++){
     V *p=buf.data()+clamp(y,0,gh-1)*gw;
     for(int x=0;x<gw;x++)row[x]+=p[x];
   }
   for(int y=0;y<gh;y++){
      V *dst=data.data()+y*gw,*p=buf.data()+min(gh-1,y+r+1)*gw,*q=buf.data()+max(0,y-r)*gw;
      for(int x=0;x<gw;x++){dst[x]=row[x]*s;row[x]+=p[x]-q[x];}
   }
 }
 void resolve(float interior,float amount) {
   fill(accent.begin(),accent.end(),V{});
   bool any=false;
   if(interior==1.f)image=rad1;
   else if(interior==0.f)image=rad0;
   else for(int i=0;i<W*H;i++)image[i]=mix(rad0[i],rad1[i],interior);
   if(amount>0)for(int i=0;i<W*H;i++)image[i]+= (halo[i]-rad0[i])*amount;
   sort(plates.begin(),plates.end(),[](const Back &a,const Back &b){return a.depth>b.depth;});
   for(auto &p:plates)backdrop(p);
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){
     int i=y*W+x,k=2*y*w+2*x;
     V bc=image[i];
     if((top[k]&top[k+1]&top[k+w]&top[k+w+1])==-1)continue;
     V c{},g{};
     for(int d:{k,k+1,k+w,k+w+1}){
       int j=top[d];float left=1.f;
       while(j!=-1){
         const Hit &h=hits[j];
         const auto &mat=mats[h.obj];
         float a=clamp(mat.alpha,0.f,1.f)*left;
         V p=h.col*a;c+=p;g+=p*mat.bloom;
         left-=a;if(left<.0001f)break;
         j=h.next;
       }
       c+=bc*left;
     }
     image[i]=c*.25f;
     accent[(y>>1)*gw+(x>>1)]+=g*.0625f;
     if(g.x+g.y+g.z>1.e-5f)any=true;
   }
   if(any){
      blur(accent,1);blur(accent,1);blur(accent,1);
      soft=accent;
      int middle=max(2,int(W/310.f+.5f));
      int far=max(4,int(W/100.f+.5f));
      blur(soft,middle);blur(soft,middle);
      mist=soft;
      blur(mist,far);blur(mist,far);blur(mist,far);
      for(int i=0;i<gw*gh;i++)accent[i]=accent[i]*.18f+soft[i]*.115f+mist[i]*.080f;
   }
   for(int y=0,i=0;y<H;y++){
      float gy=y*.5f-.25f;int iy=max(0,int(gy)),jy=min(iy+1,gh-1);
      float ty=max(0.f,gy-iy);
      for(int x=0;x<W;x++,i++){
        V p=image[i];
        if(any){
           float gx=x*.5f-.25f;int ix=max(0,int(gx)),jx=min(ix+1,gw-1);
           float tx=max(0.f,gx-ix);
           V g=mix(mix(accent[iy*gw+ix],accent[iy*gw+jx],tx),
                   mix(accent[jy*gw+ix],accent[jy*gw+jx],tx),ty);
           p+=g;
        }
        out[3*i]=srgb(p.x);out[3*i+1]=srgb(p.y);out[3*i+2]=srgb(p.z);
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
 Renderer *make(int W,int H){return new Renderer(W,H);}
 void geometry(Renderer*r,const V*v,int n,const Face*f,int k){r->m.push_back({vector<V>(v,v+n),vector<Face>(f,f+k),{}});}
 const B* draw(Renderer*r,const float *trans,const float *vp,const Material*mat,const V*eye,float nearZ,float interior,float halo){
  r->vp=vp;r->mats=mat;r->view=*eye;r->nearZ=nearZ;r->process(trans);r->resolve(clamp(interior,0.f,1.f),clamp(halo,0.f,1.f));return r->out.data();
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

extern "C" void setprint(Renderer*r,int mat,int w,int h,const B *p){r->setprint(mat,w,h,p);}
