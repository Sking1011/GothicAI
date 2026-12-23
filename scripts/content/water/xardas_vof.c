// Three-dimensional two-phase comparison in a local Xardas window.
// Build with Basilisk qcc. The binary inlet is written by cycles_inlets.py.
#include "grid/octree.h"
#include "navier-stokes/centered.h"
#include "two-phase.h"
#if CONSERVATIVE_JET
#include "navier-stokes/conserving.h"
#endif
#include "tension.h"

static double jets[174][8][5];
static int frames, depth, pool, frame;
static double wet (double y, double z, int component) {
  int j = (int)floor((y - 1.2)/0.3);
  if (j < 0 || j >= 8) return 0.;
  double * s = jets[min(frame,frames-1)][j];
  return (z >= s[0] && z < s[1]) ? (component ? s[component+1] : 1.) : 0.;
}
u.n[left] = dirichlet(wet(y,z,1));
u.t[left] = dirichlet(wet(y,z,2));
u.r[left] = dirichlet(wet(y,z,3));
f[left] = dirichlet(wet(y,z,0));
u.n[right] = neumann(0.);
p[right] = dirichlet(0.);
pf[right] = dirichlet(0.);
#if CONSERVATIVE_JET
// The open exit may entrain air. Do not copy departing liquid back
// into the computational domain when a boundary velocity reverses.
f[right] = u.x[] >= 0. ? f[] : 0.;
#endif

int main (int argc, char **argv) {
  if (argc != 5) return 2;
  FILE *fp = fopen(argv[1],"rb");
  if (!fp) return 3;
  frames = fread(jets,sizeof(jets[0]),174,fp);
  fclose(fp);
  pool = frames == 174;
  depth = atoi(argv[2]);
  if ((frames != 114 && !pool) || (depth != 4 && depth != 5)) return 4;
  frames = min(frames,atoi(argv[4]));
  if (pool) {
    u.n[right] = dirichlet(0.);
    p[right] = neumann(0.);
    pf[right] = neumann(0.);
    f[right] = neumann(0.);
    u.n[top] = x < 2.7 ? neumann(0.) : dirichlet(0.);
    p[top] = x < 2.7 ? dirichlet(0.) : neumann(0.);
    pf[top] = x < 2.7 ? dirichlet(0.) : neumann(0.);
    u.n[bottom] = x < 2.7 ? neumann(0.) : dirichlet(0.);
    p[bottom] = x < 2.7 ? dirichlet(0.) : neumann(0.);
    pf[bottom] = x < 2.7 ? dirichlet(0.) : neumann(0.);
  }
  size(4.8);
  init_grid(1 << depth);
  rho1 = 1000.; rho2 = 1.;
  mu1 = 0.001; mu2 = 0.000015;
  f.sigma = 0.072;
  const face vector down[] = {9.81,0.,0.};
  a = down;
  DT = 1./(30.*atoi(argv[3]));
  CFL = 0.4;
  run();
}

event init (t = 0) {
  foreach()
    f[] = pool && x > 2.7;
}

event adapt (i++) {
  adapt_wavelet ((scalar *){f,u}, (double[]){0.01,0.2,0.2,0.2},depth,3);
  refine (x < 0.62 && level < depth);
}

event sample (t = 1./30.; t <= 6.; t += 1./30.) {
  char name[64];
  sprintf(name,"cells-%03d.bin",++frame);
  FILE *fp = fopen(name,"wb");
  if (!fp) return 1;
  double volume = 0.;
  int count = 0;
  foreach(serial) {
    count++;
    if (f[] > 0.) {
      float row[8] = {x,y,z,Delta,f[],u.x[],u.y[],u.z[]};
      fwrite(row,sizeof(float),8,fp);
      volume += f[]*dv();
    }
  }
  fclose(fp);
  fprintf(stderr,"%d %g %d %d %g\n",frame,t,i,count,volume);
  if (frame >= frames) return 1;
}
