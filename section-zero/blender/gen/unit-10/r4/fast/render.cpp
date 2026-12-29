// FAST emission pass for the linked Direction GEN scene. Input = Blender bake.py.
// Analytic projected tubes with subpixel coverage. Depth compositing in linear light.
#include "background.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <cassert>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
using namespace std;
constexpr int W=1280,H=720,N=W*H;
constexpr float F=W*35.f/36;
struct V {
 float x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float t)const{return {x*t,y*t,z*t};}
 float norm()const{return sqrtf(x*x+y*y+z*z);}
};
V get(const float* p){return {p[0],p[1],p[2]};}
float sat(float v){return min(1.f,max(0.f,v));}
float mix(float a,float b,float t){return a+t*(b-a);}
V mix(V a,V b,float t){return a+(b-a)*t;}
struct T {
 float m[12];V c;float a,r,t;
 V at(float x=0,float y=0,float z=0)const{
  return {m[0]*x+m[1]*y+m[2]*z+m[3],m[4]*x+m[5]*y+m[6]*z+m[7],-m[8]*x-m[9]*y-m[10]*z-m[11]};
 }
 V at(const float*p)const{return at(p[0],p[1],p[2]);}
 float sx()const{return V{m[0],m[4],m[8]}.norm();}
};
struct Obj {int id,k,first,last,n;const float *p;const T* keys;};
struct Frag {V c;float z,a;int id,next;};
struct Foot {float x,y,z,r;};
Foot project(V p,float r){float a=F/p.z;return {640+a*p.x,360-a*p.y,p.z,r*a};}
const float *grid,*chart,*air;int ng;
vector<Obj> objects;
unsigned char lut[65537];
void readall(string root){
 auto load=[&](string f,int& bytes){
 int fd=open((root+"/"+f+".bin").c_str(),O_RDONLY);assert(fd>=0);struct stat st;fstat(fd,&st);bytes=st.st_size;
 auto out=(const float*)mmap(0,bytes,PROT_READ,MAP_SHARED,fd,0);close(fd);return out;};
 int b;air=load("sky",b);assert(b==7654*19*4);chart=load("chart",b);grid=load("grid",ng);ng/=4;
 const float*p=load("scene",b);const float*end=p+b/4;
 while(p<end){Obj o;memcpy(&o,p,20);p+=5;o.p=p;p+=o.n;o.keys=(const T*)p;p+=18*(1+o.last-o.first);objects.push_back(o);}
 assert(p==end && sizeof(T)==72);
 for(int i=0;i<=65536;i++){float x=i/65536.f;lut[i]=roundf(255*min(1.f,x<.0031308f?x*12.92f:1.055f*powf(x,1.f/2.4f)-.055f));}
}
struct Frame{
 vector<V> rgb=vector<V>(N);
 vector<float> depth=vector<float>(N);
 vector<int> indices=vector<int>(N,-1),touched;
 vector<Frag> fr;
 vector<unsigned short> ink=vector<unsigned short>(N);
 vector<int> named;
 float shell,pearl,bend;
 int id;
 void put(int i,float z,V c,float a){
  if(a<.0004f||z<.0008f||z>210.f)return;
  int j=indices[i];
  if(j<0)touched.push_back(i);
  else if(fr[j].id==id){if(fr[j].a<a){fr[j].a=a;fr[j].c=c;fr[j].z=z;}return;}
  indices[i]=fr.size();fr.push_back({c,z,a,id,j});
 }
 void resolve(){
  for(int i:touched){
   int chain[48],n=0;
   for(int k=indices[i];k>=0&&n<48;k=fr[k].next){
    int j=n++;while(j&&fr[chain[j-1]].z<fr[k].z){chain[j]=chain[j-1];j--;}chain[j]=k;
   }
   V c=rgb[i];for(int j=0;j<n;j++){const auto &f=fr[chain[j]];c=mix(c,f.c,f.a*(f.z>depth[i]?1-shell:1));}
   rgb[i]=c;indices[i]=-1;
  }
  touched.clear();fr.clear();
 }
 void disc(Foot p,V c,float alpha){
  if(p.z<.001f||p.z>210)return;
  float r=p.r;if(r<.025f)return;
  int x0=max(0,int(p.x-r-1)),x1=min(W-1,int(p.x+r+1));
  int y0=max(0,int(p.y-r-1)),y1=min(H-1,int(p.y+r+1));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
   float dx=x+.5f-p.x,dy=y+.5f-p.y,d2=dx*dx+dy*dy;
   if(d2>(r+.65f)*(r+.65f))continue;
   float a=sat(r+.5f-sqrtf(d2))*min(1.f,1.65f*r);
   put(y*W+x,p.z*(1-sqrtf(max(0.f,r*r-d2))/F),c,alpha*a);
  }
 }
 void line(V a,V b,float ar,float br,V c,float alpha,int style=0){
  constexpr float near=.004f;
  if((a.z<near&&b.z<near)||alpha<.0005f)return;
  if(a.z<near){float t=(near-a.z)/(b.z-a.z);a=mix(a,b,t);ar=mix(ar,br,t);}
  if(b.z<near){float t=(near-b.z)/(a.z-b.z);b=mix(b,a,t);br=mix(br,ar,t);}
  auto u=project(a,ar),v=project(b,br);
  float dx=v.x-u.x,dy=v.y-u.y,l2=dx*dx+dy*dy;
  if(l2<1e-7f){disc(u,c,alpha);return;}
  float xmax=max(u.x+u.r,v.x+v.r),xmin=min(u.x-u.r,v.x-v.r),ymax=max(u.y+u.r,v.y+v.r),ymin=min(u.y-u.r,v.y-v.r);
  if(xmax<-1||xmin>W+1||ymax<-1||ymin>H+1)return;
  bool flip=abs(dy)>abs(dx);if(flip){swap(dx,dy);swap(u.x,u.y);swap(v.x,v.y);swap(xmax,ymax);swap(xmin,ymin);}
  float ln=sqrtf(l2),inv=1.f/l2,g=ln/abs(dx),m=dy/dx;
  int x0=max(0,int(xmin-1)),x1=min((flip?H:W)-1,int(xmax+1));
  float dz=1/v.z-1/u.z,iz=1/u.z;
  for(int x=x0;x<=x1;x++){
   float ex=x+.5f-u.x,ux=sat(ex/dx),r0=mix(u.r,v.r,ux);
   float y0=u.y+ex*m,span=g*(r0+.9f);
   if(abs(u.r-v.r)>.1f*ln||ux==0||ux==1)span=g*(max(u.r,v.r)+.9f);
   int low=max(0,int(max(ymin-1,y0-span))),hi=min((flip?W:H)-1,int(min(ymax+1,y0+span)));
   for(int y=low;y<=hi;y++){
    float ey=y+.5f-u.y,t=(ex*dx+ey*dy)*inv;
    float q=sat(t),rad=mix(u.r,v.r,q),rx=ex-dx*q,ry=ey-dy*q;
    float dist=sqrtf(rx*rx+ry*ry);
    if(style==1&&t<0&&bend<.00001f)continue;
    float coverage=sat(rad+.5f-dist)-sat(.5f-rad-dist);
    if(coverage<.001f)continue;
    float z=1.f/(iz+q*dz);
    V col=c;
    if(style==1&&pearl>.001f){
     float side=1-min(.76f,max(.14f,ln*z/F/(b-a).norm()))*sqrtf(max(0.f,1-(dist*dist)/(rad*rad+1e-7f)));
     V shade=side<.47f?mix({.12,.23,.29},{.74,.82,.8},side/.47f):side<.78f?mix({.74,.82,.8},{1.34,1.29,1.13},(side-.47f)/.31f):mix({1.34,1.29,1.13},{1,.98,.89},(side-.78f)/.22f);
     shade=shade*mix(1.f,.115f,sat((z-1.4f)/5.3f));
     col=mix(c,{c.x*shade.x,c.y*shade.y,c.z*shade.z},pearl);
    }
    if(style==2&&t<0){
     float run=ln/((b-a).norm()*F/u.z);
     float th=max(.05f,sqrtf(max(0.f,1-run*run)));
     float along=t*ln;
     coverage=sat(rad+.5f-sqrtf(max(0.f,rx*rx+ry*ry+along*along*(1.f/(th*th)-1.f))));
    }
    if(style==3&&fmod(q*ln,36.f)>20)continue;
    put(flip?x*W+y:y*W+x,z*(1-sqrtf(max(0.f,rad*rad-dist*dist))/F),col,alpha*coverage);
   }
  }
 }
 void glyph(const Obj&o,const T&m){
  V origin=m.at();if(origin.z<=0)return;
  auto v=project(origin,0);float sz=m.sx()*F/origin.z;
  if(sz<1||sz>160)return;
  for(int j=0;j<o.n;j+=6){
   float x[3],y[3];for(int k=0;k<3;k++){x[k]=4*(v.x+sz*o.p[j+k*2]);y[k]=4*(v.y-sz*o.p[j+k*2+1]);}
   int lo=max(0,int(ceilf(min({y[0],y[1],y[2]})-.5f))),hi=min(4*H,int(ceilf(max({y[0],y[1],y[2]})-.5f)));
   for(int row=lo;row<hi;row++){
    float u=1e8f,w=-1e8f,r=row+.5f;
    for(int k=0;k<3;k++){int l=(k+1)%3;if((y[k]>r)==(y[l]>r))continue;
      float z=mix(x[k],x[l],(r-y[k])/(y[l]-y[k]));u=min(u,z);w=max(w,z);}
    for(int a=max(0,int(ceilf(u-.5f))),b=min(4*W,int(ceilf(w-.5f)));a<b;a++){
     int px=(row>>2)*W+(a>>2);
     if(!ink[px])named.push_back(px);
     ink[px]|=1<<((row%4)*4+(a%4));
    }
   }
  }
  for(int i:named){float a=__builtin_popcount(ink[i])/16.f*m.a;rgb[i]=mix(rgb[i],m.c,a);ink[i]=0;}
  named.clear();
 }
 void lattice(const T&m){
  for(int j=0;j<ng;j+=26){auto p=grid+j;auto q=p+13;
   float alpha=m.a*(p[4]>.5f?.6f:.34f)*(.5f*(p[3]+q[3]))*sat(1+40*(m.r-.5f*(p[5]+q[5])));
   if(alpha<.001f)continue;
   float f=sat((m.r-.5f)*2);V c=mix(get(p+10),get(p+7),f*f*(3-2*f));
   V a=m.at(p),b=m.at(q);
   if(a.z<.01f&&b.z<.01f)continue;
   line(a,b,max(1.5f,p[6])*.5f*a.z/F,max(1.5f,q[6])*.5f*b.z/F,c,alpha);
  }
 }
 void draw(const Obj&o,const T&m){
  id=o.id;
  V c=m.c;float a=m.a*(2-m.a),r=m.sx();
  switch(o.k){
   case 1:case 2:line(m.at(),m.at(0,0,1),r,o.k==1?r:0,c,a,o.k==2?2:0);break;
   case 3:disc(project(m.at(),r),c,a);break;
   case 4:{
    int n=o.n/8;float limit=m.t*n;
    for(int i=0;i<n&&i<limit;i++){
     auto x=o.p+8*i,y=x+4;float f=min(1.f,limit-i);
     V start=m.at(x),end=m.at(y);
     line(start,mix(start,end,f),r*m.r*x[3],r*m.r*mix(x[3],y[3],f),c,a);
    }break;}
   case 5:{
    if(bend<.00001f){line(m.at(),m.at(0,0,1),r,r,c,a,1);break;}
    auto knot=[&](const float*p){return m.at(p[1]*bend,p[2]*bend,mix(p[0],p[3],bend));};
    r=mix(r,.164f,bend);
    for(int i=4;i<o.n;i+=4)line(knot(o.p+i-4),knot(o.p+i),r,r,c,a,1);
    break;}
   case 7:for(int i=0;i<o.n;i+=4){V p=m.at(o.p+i);if(p.z>0)disc(project(p,o.p[i+3]*r),c,m.a);}break;
   case 8:lattice(m);break;
   case 9:{
    V u=m.at(),v=m.at(0,0,(m.t>0?1.1f:-.95f)*sat(m.r*2));
    line(u,v,.9f*u.z/F,.9f*u.z/F,{1.f,.665f,.29f},m.a*(m.t>0?.76f:.456f),3);break;}
  }
 }
 void render(int f,unsigned char*out){
  const float*k=air+19*(f-1);shell=k[12];pearl=k[17];bend=k[18];
  sky((float*)rgb.data(),depth.data(),k,k[12],chart,k[13],k[14],k[15],k[16]);
  for(const auto&o:objects)if(o.first<=f&&f<=o.last&&o.k!=6){
   const T&m=o.keys[f-o.first];if(m.a>.0001f)draw(o,m);
  }
  resolve();
  for(const auto&o:objects)if(o.k==6&&o.first<=f&&f<=o.last){
   const T&m=o.keys[f-o.first];if(m.a>.0001f)glyph(o,m);
  }
  auto buf=(const float*)rgb.data();
  for(int i=0;i<N*3;i++)out[i]=lut[(int)min(65536.f,max(0.f,buf[i]*65536.f+.5f))];
 }
};
int main(int argc,char**argv){
 assert(argc>=4);readall(argv[1]);Frame frame;vector<unsigned char> buf(N*3);
 for(int j=3;j<argc;j++){
  int f=atoi(argv[j]);assert(f>=1&&f<=7654);
  frame.render(f,buf.data());
  if(argv[2][0]=='-'){if(fwrite(buf.data(),1,buf.size(),stdout)!=buf.size())return 2;}
  else{string path=string(argv[2])+"/"+to_string(f)+".ppm";FILE*file=fopen(path.c_str(),"wb");assert(file);fprintf(file,"P6\n1280 720\n255\n");fwrite(buf.data(),1,buf.size(),file);fclose(file);}
 }
}
