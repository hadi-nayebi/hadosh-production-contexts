#include <math.h>
#include <stdint.h>
void render(int W,int H,unsigned char *im,float *depth,float *v,int *tri,float *col,int n){
 for(int f=0;f<n;f++){
 float *a=v+3*tri[3*f],*b=v+3*tri[3*f+1],*c=v+3*tri[3*f+2];
 float det=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);if(fabs(det)<.0001)continue;
 int x0=fmax(0,floor(fmin(a[0],fmin(b[0],c[0])))),x1=fmin(W-1,ceil(fmax(a[0],fmax(b[0],c[0]))));
 int y0=fmax(0,floor(fmin(a[1],fmin(b[1],c[1])))),y1=fmin(H-1,ceil(fmax(a[1],fmax(b[1],c[1]))));
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 float u=((b[1]-c[1])*(x+.5-c[0])+(c[0]-b[0])*(y+.5-c[1]))/det;
 float w=((c[1]-a[1])*(x+.5-c[0])+(a[0]-c[0])*(y+.5-c[1]))/det;
 if(u<0||w<0||u+w>1)continue;
 float z=u*a[2]+w*b[2]+(1-u-w)*c[2];int j=y*W+x;if(z<=depth[j])continue;depth[j]=z;
 for(int k=0;k<3;k++)im[3*j+k]=(unsigned char)col[f*3+k];
 }}}
