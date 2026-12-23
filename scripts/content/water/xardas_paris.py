"""Install the Xardas boundary and cell recorder in a private paris-stable source copy."""
import re
import sys
from pathlib import Path


def edit(file,old,new):
    path = Path(file)
    text = path.read_text()
    if text.count(old)!=1:
        raise ValueError(f'Unexpected PARIS source in {file}: {old}')
    path.write_text(text.replace(old,new))


def prepare():
    # A quiescent reservoir on the lateral openings of the impact case.
    # Otherwise zero pressure throughout the full depth drains the pool.
    for wall,component in [('js',3),('je',4)]:
        line = f'        P_bc({component}) = 1d0'
        edit('modules.f90',line,f"""        if (lake) A(:,{wall},:,8)=A(:,{wall},:,8)+(2.d0/3.d0)*9810.d0* &
             spread(max(0.d0,x(is:ie)-2.7d0),2,ke-ks+1)
{line}""")
    # Keep one resolved inlet layer. A ghost-only jet with staggered
    # momentum left less than one cell of water in the whole domain.
    edit('paris.f90','              if (DoMOMCONS) then',"""
              do k=ks,ke
                do j=js,je
                  if (feed(j,k,3)>0.d0) then
                    cvof(is,j,k)=1.d0
                    vof_flag(is,j,k)=1
                    u(is,j,k)=feed(j,k,3)
                    v(is,j,k)=feed(j,k,4)
                    w(is,j,k)=feed(j,k,5)
                  end if
                end do
              end do
              if (DoMOMCONS) then""")
    edit('modules.f90','contains\n!\n  function test_point_in', """
  real(8) :: waterfall(5,8,174)
  integer :: sample_id=1
  logical :: lake=.false.
contains
  function feed(j,k,component)
    integer, intent(in) :: j,k,component
    integer a
    real(8) feed
    a = floor((y(j)-1.2d0)/0.3d0)+1
    feed=0.d0
    if(a<1.or.a>8) return
    if(z(k)<waterfall(1,a,sample_id).or.z(k)>=waterfall(2,a,sample_id)) return
    feed=waterfall(component,a,sample_id)
  end function
!
  function test_point_in""")
    edit('modules.f90','uinject=0d0\n\n      if(radius_gap',"""uinject=feed(j,k,3)
      return

      if(radius_gap""")
    edit('modules.f90','v(is-1,j,k)=0d0\n                w(is-1,j,k)=0d0',
         'v(is-1,j,k)=feed(j,k,4)\n                w(is-1,j,k)=feed(j,k,5)')
    edit('vofmodules.f90','      inject=0\n      if ( inject_type',"""      inject=merge(1,0,feed(j,k,3)>0.d0)
      return
      if ( inject_type""")
    edit('vofmodules.f90','    if (test_jet ) then',"""    if (lake) then
      do i=is,ie
        if(x(i)>2.7d0) then
          cvof(i,js:je,ks:ke)=1.d0
          vof_flag(i,js:je,ks:ke)=1
        end if
      end do
    end if
    if (test_jet ) then""")
    edit('paris.f90','  call MPI_INIT(ierr)',"""  waterfall=0.d0
  inquire(file='lake',exist=lake)
  open(91,file='inlet.bin',access='stream',form='unformatted',status='old')
  read(91) waterfall
  close(91)
  call MPI_INIT(ierr)""")
    edit('paris.f90','        if (test_capwave.and.mod(itimestep,nstats)==0) call interface_max_min',"""        sample_id=min(174,1+int(30.d0*time+1.d-7))
        if (test_capwave.and.mod(itimestep,nstats)==0) call interface_max_min
""")
    edit('paris.f90','        if(mod(itimestep,nstats)==0) then\n           call calcStats',"""
        if(mod(itimestep,nstats)==0) then
           block
             integer ix,iy,iz
             character(32) filename
             write(filename,'("cells-",i3.3,".bin")') itimestep/nstats
             open(91,file=filename,access='stream',form='unformatted',status='replace')
             do iz=ks,ke
               do iy=js,je
                 do ix=is,ie
                   if(cvof(ix,iy,iz)>0.d0) write(91) real([x(ix),y(iy),z(iz),dx(ix),cvof(ix,iy,iz), &
                     (u(ix,iy,iz)+u(ix-1,iy,iz))/2,(v(ix,iy,iz)+v(ix,iy-1,iz))/2,(w(ix,iy,iz)+w(ix,iy,iz-1))/2],4)
                 end do
               end do
             end do
             close(91)
           end block
           call calcStats""")


def case(root,out,scene,size,steps,frames,convert,scheme='momentum'):
    if scheme not in ('momentum','upwind') or convert not in ('T','F'):
        raise ValueError('Unknown PARIS transport or conversion setting')
    out.mkdir()
    jet = (root/'feed'/(scene+'.bin')).read_bytes()
    (out/'inlet.bin').write_bytes(jet.ljust(174*320,b'\0'))
    lake = scene=='impact'
    if lake:
        (out/'lake').touch()
    template = root.parent/'detail'/'swap32'
    text = (template/'input').read_text()
    params = dict(Nx=size,Ny=size,Nz=size,XLENGTH=4.8,YLENGTH=4.8,ZLENGTH=4.8,
                  nstats=steps,NSTEP=steps*frames,NOUT=99999,nBackup=99999,dtFlag=1,
                  dt=1/(30*steps),GX=9.81,ZeroReynolds='F',sigma=.072,U_init=0.,
                  NumBubble=0,rho1=1.,rho2=1000.,mu1=1.5e-5,mu2=.001,hypre='T',
                  BDRY_COND='3 5 2 2 5 2' if lake else '3 2 2 5 2 2',
                  MAXIT=150,MAXERROR=1e-5,termout=steps)
    for k,value in params.items():
        text,n = re.subn(r'^'+k+r'\s*=.*',f'{k} = {value}',text,flags=re.I|re.M)
        if not n:
            raise ValueError(k)
    extra = "\nAdvectionScheme='UpWind'" if scheme=='upwind' else ''
    (out/'input').write_text(text.replace('&PARAMETERS','&PARAMETERS\nWallVel(1,1)=1.d0\ninject_type=1'+extra))
    side,base = ('outflow','90deg') if lake else ('90deg','outflow')
    (out/'inputvof').write_text(f"""&VOFPARAMETERS
VOFBDRY_COND = 'jet' '{side}' '90deg' '{base}' '{side}' '90deg'
TEST_TYPE = 'jet'
VOF_ADVECT = 'Dick_Yue'
DoMOMCONS = {'T' if scheme=='momentum' else 'F'}
nfilter = {int(scheme=='upwind')}
DoLPP = {convert}
&end
""")
    opt = (template/'inputlpp').read_text()
    # Match the atomizationFoam upper diameter limit of 1.25 cells.
    for k,value in dict(XLPP_MAX=4.2,YLPP_MAX=4.8,ZLPP_MAX=4.8,
                        VOL_CUT=3.141592653589793/6*(1.25*4.8/size)**3).items():
        opt,n = re.subn(r'^'+k+r'\s*=.*',f'{k} = {value}',opt,flags=re.I|re.M)
        if n!=1:
            raise ValueError(k)
    opt = opt.replace('= 10000','= 60000').replace('= 30 ','= 4000 ')
    (out/'inputlpp').write_text(opt)


if __name__ == '__main__':
    if sys.argv[1]=='prepare':
        prepare()
    else:
        _,out,scene,size,steps,frames,convert,*args = sys.argv
        case(Path('bulk').resolve(),Path(out),scene,int(size),int(steps),int(frames),convert,*args)
