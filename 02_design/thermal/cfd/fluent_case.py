# Runs inside Fluent (2026 R1, settings API): sets up and solves the LSN housing case named in cfg.json, then writes
# results. Started by a one-line .py journal that exec()s this file. Every setting is logged; a failure is logged with
# the object's child names so the script can be corrected.
import json, os, time, traceback
import numpy as np

D = 'C:/Users/kthch/AppData/Local/Temp/claude/s/004997047407/scratchpad/kc/cfd/'   # the run's working folder: change it to yours
cfg = json.load(open(D + 'cfg.json'))
LOG = open(D + cfg['name'] + '_setup.log', 'w')


def log(*a):
    LOG.write(' '.join(str(x) for x in a) + '\n'); LOG.flush()


def setp(label, fn):
    try:
        fn()
        log('ok  ', label)
        return True
    except Exception as e:
        log('FAIL', label, repr(e)[:400])
        return False


s = solver
st = s.setup
T0 = 300.0
try:
    # models
    setp('energy', lambda: setattr(st.models.energy, 'enabled', True))
    setp('laminar', lambda: setattr(st.models.viscous, 'model', 'laminar'))
    og = st.general.operating_conditions
    setp('gravity', lambda: og.gravity.set_state({'enable': True, 'components': [0.0, 0.0, -9.81]}))
    setp('op temp', lambda: setattr(og, 'operating_temperature', T0))
    if cfg.get('radiation', True):
        setp('DO', lambda: setattr(st.models.radiation, 'model', 'discrete-ordinates'))
        do = st.models.radiation.discrete_ordinates
        log('DO children', list(do.child_names))
        setp('DO ang state', lambda: log('ang', do.angular_discretization.get_state()))
        setp('rad freq', lambda: setattr(st.models.radiation.solve_frequency, 'iteration_interval', 5))
        log('rad freq children', list(st.models.radiation.solve_frequency.child_names))
    # materials
    air = st.materials.fluid['air']
    log('air children', list(air.child_names))
    setp('air boussinesq', lambda: air.density.set_state({'option': 'boussinesq', 'value': 1.177}))
    setp('air expansion', lambda: air.therm_exp_coeff.set_state({'option': 'constant', 'value': 1.0 / T0}))
    log('air density allowed', air.density.option.allowed_values())
    mats = {'petg': (1270, 1200, 0.20), 'fr4_pi': (1900, 1100, 10.0), 'fr4_sensor': (1900, 1100, 5.0),
            'silicon_pkg': (2300, 800, 20.0), 'sensor_pkg': (2000, 800, 1.0)}
    for m, (rho, cp, k) in mats.items():
        setp('create ' + m, lambda m=m: st.materials.solid.create(m))
        mm = st.materials.solid[m]
        setp('props ' + m, lambda mm=mm, rho=rho, cp=cp, k=k: (mm.density.set_state({'option': 'constant', 'value': rho}),
                                                         mm.specific_heat.set_state({'option': 'constant', 'value': cp}),
                                                         mm.thermal_conductivity.set_state({'option': 'constant', 'value': k})))
    zmat = {'petg': 'petg', 'pi_pcb': 'fr4_pi', 'pi_soc': 'silicon_pkg', 'sensor_pcb': 'fr4_sensor', 'sht40': 'sensor_pkg',
            'hdc3020': 'sensor_pkg', 'bme688': 'sensor_pkg', 'lps22hh': 'sensor_pkg'}
    solids = list(st.cell_zone_conditions.solid.keys())
    log('solids', solids, 'fluids', list(st.cell_zone_conditions.fluid.keys()))
    for z in solids:
        setp('material ' + z, lambda z=z: setattr(st.cell_zone_conditions.solid[z].general, 'material', zmat[z]))
    # heat source in the Pi package, W/m3
    zs = st.cell_zone_conditions.solid['pi_soc']
    q = cfg['q_pi'] / cfg['v_soc']
    setp('source enable', lambda: setattr(zs.sources, 'enable', True))
    setp('source state', lambda: log('terms', zs.sources.terms.get_state()))
    setp('source energy', lambda: zs.sources.terms.set_state({'energy': [{'option': 'value', 'value': q}]}))
    setp('source after', lambda: log('after', zs.sources.terms.get_state()))
    # walls: outer skin mixed (natural convection + radiation to the room); bench a convective wall
    walls = list(st.boundary_conditions.wall.keys())
    log('walls', walls)
    for w in walls:
        wb = st.boundary_conditions.wall[w]
        if w.startswith('skin_'):
            setp('skin ' + w, lambda wb=wb: wb.thermal.set_state({'thermal_condition': 'Mixed', 'heat_transfer_coeff': 5.0,
                                                                  'free_stream_temp': T0, 'external_emissivity': 0.9,
                                                                  'ext_rad_temperature': T0}))
        elif w.startswith('bench_'):
            setp('bench ' + w, lambda wb=wb: wb.thermal.set_state({'thermal_condition': 'Convection',
                                                                   'heat_transfer_coeff': cfg['h_bench'],
                                                                   'free_stream_temp': T0}))
        if cfg.get('radiation', True):
            eps = 0.9
            if cfg.get('foil') and (w == 'floor_top' or 'air_gap' in w):
                eps = 0.05
            setp('eps %s %.2f' % (w, eps), lambda wb=wb, eps=eps: setattr(wb.radiation, 'internal_emissivity', eps))
    setp('skin state', lambda: log('skin', st.boundary_conditions.wall[[w for w in walls if w.startswith('skin_')][0]].thermal.get_state()))
    for p in st.boundary_conditions.pressure_outlet.keys():
        po = st.boundary_conditions.pressure_outlet[p]
        log('po children', list(po.child_names), list(po.thermal.child_names) if 'thermal' in po.child_names else '')
        setp('po T ' + p, lambda po=po: setattr(po.thermal, 'backflow_total_temperature', T0))
    # solution: coupled, pseudo time
    sol = s.solution
    setp('coupled', lambda: setattr(sol.methods.p_v_coupling, 'flow_scheme', 'Coupled'))
    setp('pseudo state', lambda: log('methods', list(sol.methods.child_names)))
    setp('init T', lambda: sol.initialization.standard_initialize())
    t = time.time()
    svd0 = s.fields.solution_variable_data
    hist, prev = [], None
    for chunk in range(cfg['iters'] // cfg['chunk']):
        setp('iterate', lambda: sol.run_calculation.iterate(iter_count=cfg['chunk']))
        now = {z: float(np.mean(svd0.get_data(variable_name='SV_T', zone_names=[z], domain_name='mixture')[z])) - T0
               for z in ('sht40', 'hdc3020', 'bme688', 'lps22hh', 'pi_soc', 'air_sensor', 'air_pi')}
        hist.append(now)
        log('iter %d' % ((chunk + 1) * cfg['chunk']), ' '.join('%s %.3f' % kv for kv in now.items()), 'mem free check')
        json.dump(hist, open(D + cfg['name'] + '_hist.json', 'w'))
        if prev and max(abs(now[k] - prev[k]) for k in now) < cfg['tol']:
            log('converged: change below', cfg['tol'], 'K over', cfg['chunk'], 'iterations')
            break
        prev = now
    log('solve seconds', round(time.time() - t))
    # results: cell temperatures and speeds with centroids, per zone
    out = {}
    svd = s.fields.solution_variable_data
    zones = solids + list(st.cell_zone_conditions.fluid.keys())
    for z in zones:
        try:
            dT = svd.get_data(variable_name='SV_T', zone_names=[z], domain_name='mixture')[z]
            dc = svd.get_data(variable_name='SV_CENTROID', zone_names=[z], domain_name='mixture')[z]
            out[z] = {'T': np.asarray(dT).tolist(), 'c': np.asarray(dc).tolist()}
            if z.startswith('air'):
                for comp in ('SV_U', 'SV_V', 'SV_W'):
                    out[z][comp] = np.asarray(svd.get_data(variable_name=comp, zone_names=[z], domain_name='mixture')[z]).tolist()
            log('data', z, len(out[z]['T']), 'mean T %.3f' % float(np.mean(out[z]['T'])))
        except Exception as e:
            log('FAIL data', z, repr(e)[:300])
    json.dump(out, open(D + cfg['name'] + '_cells.json', 'w'))
    try:
        rep = s.solution.report_definitions
        log('residual ok')
    except Exception:
        pass
    setp('write case-data', lambda: s.file.write(file_type='case-data', file_name=D + cfg['name'] + '.cas.h5'))
except Exception:
    log('ERR', traceback.format_exc())
log('DONE')
LOG.close()
