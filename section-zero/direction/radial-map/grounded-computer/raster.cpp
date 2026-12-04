// Perspective-correct depth and vertex lighting for the evaluated Blender mesh.
#include <algorithm>
#include <cmath>
#include <cstdint>
extern "C" void draw(int width,int height,int count,const double* v,const int* idx,
                     const unsigned char* color,const double* light,const float* local,const unsigned char* glass,
                     unsigned char* img,unsigned char* aperture,float* depth) {
    for(int t=0;t<count;t++){
        int a=idx[3*t], b=idx[3*t+1], c=idx[3*t+2];
        const double *p=v+3*a,*q=v+3*b,*r=v+3*c;
        if(std::min({p[2],q[2],r[2]})<.002) continue;
        double den=(q[1]-r[1])*(p[0]-r[0])+(r[0]-q[0])*(p[1]-r[1]);
        if(fabs(den)<.00001)continue;
        int x0=std::max(0,(int)floor(std::min({p[0],q[0],r[0]}))),x1=std::min(width-1,(int)ceil(std::max({p[0],q[0],r[0]})));
        int y0=std::max(0,(int)floor(std::min({p[1],q[1],r[1]}))),y1=std::min(height-1,(int)ceil(std::max({p[1],q[1],r[1]})));
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
            double u=((q[1]-r[1])*(x+.5-r[0])+(r[0]-q[0])*(y+.5-r[1]))/den;
            double w=((r[1]-p[1])*(x+.5-r[0])+(p[0]-r[0])*(y+.5-r[1]))/den, h=1-u-w;
            if(std::min({u,w,h})<-.0000001)continue;
            u/=p[2];w/=q[2];h/=r[2];double z=1./(u+w+h);int i=y*width+x;
            if(z>=depth[i])continue;
            depth[i]=z;aperture[i]=glass[t];
            double lit=z*(u*light[a]+w*light[b]+h*light[c]);
            // Cabinet grain follows the solid walnut housing even when the eye moves.
            if(color[3*t]==145){
                const double px=z*(u*local[3*a]+w*local[3*b]+h*local[3*c]);
                const double py=z*(u*local[3*a+1]+w*local[3*b+1]+h*local[3*c+1]);
                const double pz=z*(u*local[3*a+2]+w*local[3*b+2]+h*local[3*c+2]);
                const double ring=py*170+pz*213+2.2*sin(px*7+py*11)+.5*sin(px*21+py*14);
                lit*=1+.026*sin(ring)+.015*sin(3*ring+.3*sin(px*33))+.025*sin(.23*ring);
            }
            for(int k=0;k<3;k++)img[i*3+k]=std::min(255.,lit*color[3*t+2-k]+.5);
        }
    }
}
