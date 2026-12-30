#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
static uint32_t seed=359;
static inline float noise(void){
 seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;
 return (int32_t)seed*(1.f/2147483648.f);
}
static unsigned char in[480*1280],out[480*1280];
static inline unsigned char clip(float a){return (unsigned char)fminf(240,fmaxf(16,a+.5f));}
int main(void){
#ifdef _WIN32
 _setmode(_fileno(stdin),_O_BINARY);
 _setmode(_fileno(stdout),_O_BINARY);
#endif
 float drift=0;
 for(int n=0;fread(in,1,sizeof in,stdin)==sizeof in;n++){
  drift=.88f*drift+.15f*noise();
  float phase=n*.11f, wander=0, tint=0;
  int splice=474+(int)(2*sin(phase)), drop=noise()>.94?10+((seed>>10)%450):-1;
  for(int y=0;y<480;y++){
   wander=.89f*wander+.18f*noise();
   tint=.92f*tint+.65f*noise();
   float shift=drift+wander+.27f*sinf(.025f*y+phase)+.1f*noise();
   float line=.88f*noise()+.45f*sinf(y*.14f-phase);
   if(y>=splice)shift+= (8+3*noise())*expf(-.44f*(y-splice));
   int start=30+(seed%500);
   for(int c=0;c<3;c++){
    int w=c?320:640,off=(c?307200+(c-1)*153600:0)+y*w;
    float buf[704],*p=buf+32;
    for(int x=0;x<w;x++)p[x]=in[off+x];
    for(int x=1;x<=32;x++)p[-x]=p[0],p[w-1+x]=p[w-1];
    float pos=c?(-shift*.5f-1.6f+.28f*tint):-shift;
    int k=floorf(pos); float f=pos-k;
    float grain=0;
    for(int x=0;x<w;x++){
     float *a=p+x+k;
     float v=a[0]+f*(a[1]-a[0]);
     float r=noise();
     grain=.68f*grain+r;
     if(!c){
      float glow=(a[-9]+a[-5]+a[5]+a[9])*.25f;
      v=.91f*v+.065f*a[-5]+.025f*a[-12]+.085f*fmaxf(0,glow-162);
      v=19+(v-16)*.968f+line+1.85f*r+1.15f*grain;
      if(y==splice||y==splice+1)v+=12*grain;
      if(y==drop&&x>=start&&x<start+42)v+=(42+26*r)*(start+42-x)/42;
      v=fminf(v,235);
     }else{
      v=128+.93f*(.85f*v+.15f*a[-4]-128)+.95f*grain+(c==1?-1.35f:1.1f)+tint;
     }
     out[off+x]=clip(v);
    }
   }
  }
  if(fwrite(out,1,sizeof out,stdout)!=sizeof out)return 1;
 }
 return ferror(stdin);
}
