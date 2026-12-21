"""Conservative APIC and liquid parcel diagnostics for the offline ST-FLIP 0.24 bake."""
import json
import math
import sys
from pathlib import Path

import numpy as np


def conservative_transfer(solver):
    """Match deposition to the solver's trilinear gather and use true face mass."""
    p = solver.p
    if p.transfer != 'apic' or p.two_phase or p.sparse:
        raise ValueError('Expected dense, single-phase APIC')
    # A complete interpolation stencil must fit at the container boundary.
    solver._clamp_lo[:] = p.dx*.5001
    solver._clamp_hi[:] = solver._domain_size_dev-p.dx*.5001
    solver.pos = solver._clamp_domain(solver.pos)
    p.st_enabled = False
    p.jitter_strength = 0.
    original = solver._p2g
    kernels = sys.modules[type(solver).__module__].kernels
    backend = solver.be
    scatter = backend.scatter_add

    def fixed_scatter(target, indices, values):
        # Concurrent float atomics change the pre-contact flow across GPU
        # bakes. Sum signed increments modulo 2**64 before rounding to float.
        # 32 fractional bits leave +/-2**31 marker units per face and pass.
        xp = backend.xp
        scale = 2**32
        delta = xp.zeros(target.shape, dtype=xp.uint64)
        ticks = xp.rint(values.astype('d')*scale).astype(xp.int64)
        scatter(delta, indices, ticks.view(xp.uint64))
        target += delta.view(xp.int64).astype('d')/scale

    def deposit(dt):
        # Blender runs one bake per process. Restore the add-on even on failure.
        spatial = kernels.w_spatial_1d
        try:
            if backend.is_gpu:
                backend.scatter_add = fixed_scatter
            kernels.w_spatial_1d = lambda x, r: x.maximum(0., 1.-x.abs(r))
            grids = original(dt)
        finally:
            backend.scatter_add = scatter
            kernels.w_spatial_1d = spatial
        for axis, key in enumerate('uvw'):
            mass = grids[key+'_m']/p.particles_per_cell
            grids[key+'_phi'] = mass
            # A pressure gradient on an unsupported face loses its opposite
            # impulse. Exclude such stencils at the edge of the free surface.
            m = mass.swapaxes(axis, 0)
            opening = solver._active_face_apertures()[axis].swapaxes(axis,0)
            valid = (m>.005)|(opening==0)
            grids['c_phi'] *= (valid[:-1]&valid[1:]).swapaxes(axis,0)
        return grids

    solver._p2g = deposit


class Parcels:
    """A parcel has the mass of one liquid marker and one representative diameter."""
    fields = ('pos', 'vel', 'age', 'source_id')

    def __init__(self, solver):
        self.s = solver
        self.xp = solver.be.xp
        self.mass = solver.p.rho * solver.p.dx**3 / solver.p.particles_per_cell
        self.free = {key: getattr(solver,key)[:0].copy() for key in self.fields}
        self.diameter = self.xp.empty(0,'f')
        self.events = []
        self.forces = self.xp.zeros((3,3),'d')

    def inventory(self):
        def measure(v):
            return [len(v), *self.s.be.to_numpy(v.sum(axis=0,dtype='d'))]
        return np.array([measure(self.s.vel),measure(self.free['vel'])])*self.mass

    def record(self, action, before, transfer):
        after = self.inventory()
        change = after-before
        expected = np.array([len(transfer), *self.s.be.to_numpy(transfer.sum(axis=0,dtype='d'))])
        expected *= self.mass * (1 if action=='return' else -1)
        if not np.allclose(change,[expected,-expected],rtol=1.e-8,atol=1.e-8):
            raise ArithmeticError(f'Parcel transfer mismatch: {change}, expected {expected}')
        self.events.append(dict(t=self.s.time, action=action, count=len(transfer),
                                before=before.tolist(), after=after.tolist()))

    def detach(self, mask):
        xp, s = self.xp, self.s
        vel = s.vel[mask]
        if not len(vel):
            return
        before = self.inventory()
        if bool(xp.any(s.dt_resid[mask])):
            raise ValueError('Parcel exchange requires synchronous particle clocks')
        keep = ~mask
        for name in (*self.fields, 'phase', 'dt_resid', 'C'):
            a = getattr(s,name)
            if name in self.fields:
                self.free[name] = xp.concatenate([self.free[name],a[mask]])
            setattr(s,name,a[keep])
        # Diameter at air Weber number 12 in still air, bounded by the
        # modelled spray range. Multiplicity follows from parcel volume.
        diameter = (12*.072/(1.2*xp.maximum((vel*vel).sum(1),1.))).clip(.0004,.005)
        self.diameter = xp.concatenate([self.diameter,diameter])
        self.record('detach',before,vel)

    def merge(self, mask):
        xp, s = self.xp, self.s
        vel = self.free['vel'][mask]
        if not len(vel):
            return
        before = self.inventory()
        for name,a in self.free.items():
            setattr(s,name,xp.concatenate([getattr(s,name),a[mask]]))
            self.free[name] = a[~mask]
        self.diameter = self.diameter[~mask]
        s.dt_resid = xp.concatenate([s.dt_resid,xp.zeros(len(vel),'f')])
        s._reconcile_particle_attrs()
        self.record('return',before,vel)

    def release_rims(self, origin, counts):
        s, xp = self.s, self.xp
        z = s.pos[:,2]+origin[2]
        candidates = xp.flatnonzero((z>1.) & (z<21.) & (s.vel[:,2]<-5.))
        if not len(candidates):
            return
        xyz = s.pos[candidates]
        ijk = (xyz/s.p.dx).astype('i')
        support = counts[tuple(ijk.T)]
        near = xp.zeros_like(support)
        for k in range(3):
            for sign in (-1,1):
                q = ijk.copy()
                q[:,k] = (q[:,k]+sign).clip(0,s.shape[k]-1)
                near += counts[tuple(q.T)]
        # Thin, stretching edges away from obstacles. Do not erode a resting pool.
        sparse = (support<=2)&(near<s.p.particles_per_cell*2)
        extension = s.C[candidates,2,2] > 0.
        clear = s._sample_cells(s.sdf,xyz) > 2*s.p.dx
        mask = xp.zeros(len(s.pos),bool)
        mask[candidates] = sparse & extension & clear
        self.detach(mask)

    def fly(self, dt, counts, drag=True):
        s, xp = self.s, self.xp
        f = self.free
        if not len(self.diameter):
            return
        speed = float(xp.linalg.norm(f['vel'],axis=1).max())
        n = max(1,math.ceil((speed+10*dt)*dt/(.35*s.p.dx)))
        h = dt/n
        for _ in range(n):
            if not len(self.diameter):
                break
            v = f['vel']
            gravity = h*xp.asarray(s.p.gravity,'f')
            self.forces[0] += gravity*(len(v)*self.mass)
            v += gravity
            if drag:
                factor = .75*.47*1.2*xp.linalg.norm(v,axis=1)/(s.p.rho*self.diameter)
                dv = v/(1+h*factor[:,None])-v
                self.forces[1] += self.mass*dv.sum(axis=0,dtype='d')
                v += dv
            pos = f['pos'] + h*v
            edge = ((pos<s._clamp_lo)|(pos>s._clamp_hi)).any(axis=1)
            pos = s._clamp_domain(pos)
            rock = edge | (s._sample_cells(s.sdf,pos) <= .5*s.p.dx)
            # Deposit on the last free point. The wall absorbs relative
            # momentum. The liquid solver then carries the film along it.
            if bool(rock.any()):
                wall = xp.zeros_like(v[rock])
                if s.solid_vel is not None:
                    wall = xp.stack([s._sample_cells(a,pos[rock])
                                     for a in s.solid_vel.transpose(3,0,1,2)],axis=1)
                self.forces[2] += self.mass*(wall-v[rock]).sum(axis=0,dtype='d')
                pos[rock] = f['pos'][rock]
                v[rock] = wall
            f['pos'] = pos
            f['age'] += h
            self.merge(rock | (s._sample_cells(counts,pos) >= .5*s.p.particles_per_cell))


class Budget:
    """Audit the dense APIC solver without applying a posteriori corrections."""
    def __init__(self, solver, origin, open_lake=False):
        s = self.s = solver
        xp = s.be.xp
        if s._has_pressure_outflow or s.p.viscosity:
            raise ValueError('Expected a volume drain and inviscid projection')
        conservative_transfer(s)
        self.drops = Parcels(s)
        self.origin = np.array(origin)
        self.initial = self.drops.inventory().sum(0)
        self.external = xp.zeros((5,4),'d')
        mass = self.drops.mass
        seed, remove = s._seed_inflows, s._apply_outflow_filter
        enforce, step, deposit = s._enforce_solid_velocity, s._step, s._p2g
        module = sys.modules[type(s).__module__]
        pressure = module.multigrid if s.p.pressure_solver=='multigrid' else module.pressure

        def flux(index, velocities, sign):
            self.external[index,0] += sign*mass*len(velocities)
            self.external[index,1:] += sign*mass*velocities.sum(0,dtype='d')

        def inject():
            n = len(s.vel)
            seed()
            flux(0,s.vel[n:],1)

        def drain(pos, volume, boundary, stats):
            flux(1,s.vel[volume|boundary],-1)
            return remove(pos,volume,boundary,stats)

        def move_wall():
            before = s.vel
            enforce()
            self.external[4,1:] += mass*(s.vel-before).sum(0,dtype='d')

        def boundary(dt_old):
            grids = deposit(dt_old)
            # Split the equilibrium head at the reference elevation.
            cutoff = round(-self.origin[2]/s.p.dx)
            dz = xp.arange(s.shape[2],dtype='f')
            if open_lake:
                grids['c_phi'][s._volume_outflow] = 0.
            water = grids['c_phi']>=.5
            if open_lake:
                # The exterior reservoir has the same hydrostatic head at rest.
                water = water | s._volume_outflow
            head = xp.maximum(cutoff-dz,0)*water
            for axis,key in enumerate('uvw'):
                live = s._active_face_apertures()[axis].swapaxes(axis,0)[1:-1]>0
                height = head.swapaxes(axis,0)
                lift = (s.p.gravity[2]*self.dt)*(height[1:]-height[:-1])*live
                grids[key].swapaxes(axis,0)[1:-1] += lift
                weights = grids[key+'_m'].swapaxes(axis,0)[1:-1]
                self.external[3,axis+1] += mass*(lift*weights).sum(dtype='d')
            speed = s._solid_face_vel()
            apertures = s._active_face_apertures()
            for axis,key in enumerate('uvw'):
                # MAC faces closed by the rock or moving mesh take wall velocity.
                m = grids[key+'_m']
                change = m*(speed[axis]-s.p.gravity[axis]*self.dt)-grids[key+'_p']
                self.external[4,1+axis] += mass*xp.where(apertures[axis]>0,0.,change).sum(dtype='d')
            return grids

        def advance(dt, stats):
            self.dt = dt
            self.external[2,1:] += xp.asarray(s.p.gravity)*len(s.vel)*dt*mass
            solve = pressure.solve
            def measured(x, rhs, kx, ky, kz, active, **kwargs):
                out = solve(x,rhs,kx,ky,kz,active,**kwargs)
                pr = out[0]*active
                for axis,k in enumerate((kx,ky,kz)):
                    pm = pr.swapaxes(axis,0)
                    open_face = k.swapaxes(axis,0)[1:-1]>0
                    gradient = xp.where(open_face,pm[1:]-pm[:-1],0.)
                    self.external[3,axis+1] -= dt*s.p.dx**2*gradient.sum(dtype='d')
                return out
            pressure.solve = measured
            try:
                step(dt,stats)
            finally:
                pressure.solve = solve
            counts = s._cell_counts()
            self.drops.fly(dt,counts)
            self.drops.release_rims(self.origin,counts)

        s._seed_inflows = inject
        s._apply_outflow_filter = drain
        s._enforce_solid_velocity = move_wall
        s._p2g = boundary
        s._step = advance

    def snapshot(self):
        external = self.s.be.to_numpy(self.external)
        flight = self.s.be.to_numpy(self.drops.forces)
        inventory = self.drops.inventory()
        error = inventory.sum(0)-self.initial-external.sum(0)
        error[1:] -= flight.sum(0)
        if abs(error[0])>1.e-6 or not np.isfinite(error).all():
            raise ArithmeticError(f'Liquid budget mismatch: {error}')
        return dict(t=self.s.time, initial=self.initial.tolist(), inventory=inventory.tolist(),
                    inlet=external[0].tolist(), outlet=external[1].tolist(),
                    gravity=external[2].tolist(), pressure=external[3].tolist(),
                    wall=external[4].tolist(), flight=flight.tolist(), error=error.tolist())

    def save(self, directory, frame):
        raw = {k:self.s.be.to_numpy(a) for k,a in self.drops.free.items()}
        raw['pos'] = raw['pos'] + self.origin.astype('f')
        np.savez(directory/f'parcels_{frame:06}.npz',**raw,
                 diameter=self.s.be.to_numpy(self.drops.diameter))
        record = self.snapshot()
        with (directory/'budget.jsonl').open('a') as log:
            print(json.dumps(dict(record,frame=frame,events=self.drops.events)),file=log)
        self.drops.events.clear()


def closed_test(api, dx, adapted, perturb):
    """Move a detached marker into an unforced block translating in three axes."""
    p = api.Params(resolution=(24,24,24),dx=dx,frame_dt=dx*.15,gravity=(0.,0.,0.),
                   jitter_strength=0.,transfer='apic')
    s = api.STFLIPSolver(p,backend='cpu')
    if adapted:
        conservative_transfer(s)
    cells = np.zeros(p.resolution,bool)
    cells[8:16,8:16,8:16] = True
    drift = np.array([.3,.1,-.15],'f')
    s.add_liquid_mask(cells,tuple(drift))
    parcels = Parcels(s)
    incoming = np.array([.6,.5,-2.],'f')
    if perturb:
        s.pos = np.vstack([s.pos,np.array([[11.5,11.5,17.2]],'f')*dx])
        s.vel = np.vstack([s.vel,incoming])
        s.dt_resid = np.append(s.dt_resid,np.float32(0))
        s._reconcile_particle_attrs()
    start = parcels.inventory().sum(0)
    if perturb:
        parcels.detach(np.arange(len(s.pos))==len(s.pos)-1)
    errors = []
    for _ in range(18):
        s.step_frame()
        parcels.fly(p.frame_dt,s._cell_counts(),drag=False)
        errors.append(parcels.inventory().sum(0)-start)
    if len(parcels.diameter) or (perturb and len(parcels.events)!=2):
        raise ArithmeticError('Incomplete round trip')
    pulse = np.linalg.norm(incoming-drift)*parcels.mass
    return dict(dx=dx, adapted=adapted, exchange=perturb, events=parcels.events,
                final_speed=s.vel.mean(0,dtype='d').tolist(),
                water_response=(s.vel[:4096].sum(0,dtype='d')-4096*drift.astype('d')).tolist(),
                mass_error=float(np.max(np.abs(np.array(errors)[:,0]))),
                peak_error=float(np.max(np.linalg.norm(np.array(errors)[:,1:],axis=1))/pulse),
                final_error=(errors[-1][1:]/pulse).tolist())


if __name__ == '__main__':
    sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
    import stflip
    if stflip.__version__ != '0.24.0':
        raise ValueError('Expected ST-FLIP 0.24.0')
    for cell in (.05,.025):
        for conservative in (False,True):
            for exchange in (False,True):
                result = closed_test(stflip,cell,conservative,exchange)
                print(json.dumps(result),flush=True)
                if conservative and (result['peak_error']>.01 or result['mass_error']>1.e-9):
                    raise ArithmeticError('Closed-system error exceeds tolerance')
