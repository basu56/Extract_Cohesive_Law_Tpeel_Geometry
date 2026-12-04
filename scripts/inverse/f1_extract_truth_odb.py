"""f1_extract_truth_odb.py -- F1.0: per-increment record of an ABAQUS T-peel truth run, for data/abaqus_truth/.

Runs under `abaqus python` (numpy from the ABAQUS distribution; no other dependency).  Read-only on the ODB.

    abaqus python scripts/inverse/f1_extract_truth_odb.py <rundir>/<job>.odb <outdir>

Units: mm, N, N mm (energies), rad, s (step time).
Writes
  <outdir>/<job>_f1x.csv   one row per field frame (field output frequency 1 = one frame per increment):
      time        frame value (step time)
      u_odb       RP1 U2 - RP2 U2 (RP2 is clamped, so = RP1 U2), field output, float32 printed with %.9g
      P_odb       RP1 RF2 (field output)
      U1_rp1      RP1 U1 (field output)
      UR3_rp1     RP1 UR3 (field 'UR' if present, else history output at the frame time)
      ALLSE, ALLDMD, ALLVD, ALLCD, ALLWK   whole-model energies (history output, at the frame time)
      x_tip       x of the bond-face node pair nearest to the notch tip x = a0
      U1_top_tip, U2_top_tip, U1_bot_tip, U2_bot_tip   displacements of that node pair (upper / lower face)
      dn_tip, dt_tip   opening across the bond line at x_tip, global components: dn = U2_top - U2_bot
                   (normal), dt = U1_top - U1_bot (tangential).  This is the separation of the first cohesive
                   element at its notch-tip quadrature point (COH2D4 uses nodal quadrature, S2), expressed in
                   the global frame (not rotated into the element's deformed mid-surface frame).
  <outdir>/<job>_f1x.json  ODB sha256, ABAQUS version (odb.jobData), node labels, history/frame time match,
                           frame count.
"""
import hashlib
import json
import os
import sys

import numpy as np
from odbAccess import openOdb


def sha256(path, chunk=1 << 24):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def find_set(odb, name, kind):
    asm = odb.rootAssembly
    pools = [getattr(asm, kind)] + [getattr(i, kind) for i in asm.instances.values()]
    for pool in pools:
        for k in pool.keys():
            if k.upper() == name.upper():
                return pool[k]
    return None


def members(seq):
    first = seq[0]
    return first if hasattr(first, '__len__') and not hasattr(first, 'label') else seq


def history_series(step, key_part, var):
    for rname, reg in step.historyRegions.items():
        if key_part in rname and var in reg.historyOutputs.keys():
            d = np.array(reg.historyOutputs[var].data, dtype=float)
            return rname, d[:, 0], d[:, 1]
    return None, None, None


def one_node(frame, var, nset, comp):
    v = frame.fieldOutputs[var].getSubset(region=nset).values
    if len(v) != 1:
        raise RuntimeError('%s on a set with %d values' % (var, len(v)))
    return float(v[0].data[comp]), v[0].nodeLabel


def node_u(frame, nset, label):
    """(U1, U2) of one node of a node set (the set's field subset, picked by label)."""
    for v in frame.fieldOutputs['U'].getSubset(region=nset).values:
        if v.nodeLabel == label:
            return float(v.data[0]), float(v.data[1])
    raise RuntimeError('node %d not in the U subset' % label)


def main():
    odb_path, outdir = sys.argv[1], sys.argv[2]
    job = os.path.splitext(os.path.basename(odb_path))[0]
    rundir = os.path.dirname(os.path.abspath(odb_path))
    meta = json.load(open(os.path.join(rundir, job + '.json')))
    a0 = float(meta['params']['a0'])
    digest = sha256(odb_path)

    odb = openOdb(odb_path, readOnly=True)
    step = odb.steps.values()[-1]
    inst = odb.rootAssembly.instances.values()[0]
    coords = dict((n.label, n.coordinates) for n in inst.nodes)
    top, bot = find_set(odb, 'IFACE_U', 'nodeSets'), find_set(odb, 'IFACE_L', 'nodeSets')
    rp1, rp2 = find_set(odb, 'RP1', 'nodeSets'), find_set(odb, 'RP2', 'nodeSets')
    top_ids = sorted((coords[n.label][0], n.label) for n in members(top.nodes))
    bot_ids = sorted((coords[n.label][0], n.label) for n in members(bot.nodes))
    it = int(np.argmin([abs(x - a0) for x, _ in top_ids]))
    ib = int(np.argmin([abs(x - a0) for x, _ in bot_ids]))
    x_top, n_top = top_ids[it]
    x_bot, n_bot = bot_ids[ib]
    if abs(x_top - x_bot) > 1e-6:
        raise RuntimeError('tip node pair not aligned: %g vs %g' % (x_top, x_bot))

    rows = []
    ur_field = None
    for fr in step.frames:
        keys = fr.fieldOutputs.keys()
        u1, lab1 = one_node(fr, 'U', rp1, 0)
        u2, _ = one_node(fr, 'U', rp1, 1)
        u2b, _ = one_node(fr, 'U', rp2, 1)
        P, _ = one_node(fr, 'RF', rp1, 1)
        if ur_field is None:
            ur_field = 'UR' in keys and len(fr.fieldOutputs['UR'].getSubset(region=rp1).values) == 1
        ur3 = one_node(fr, 'UR', rp1, 0)[0] if ur_field else np.nan
        t1, t2 = node_u(fr, top, n_top)
        b1, b2 = node_u(fr, bot, n_bot)
        rows.append([float(fr.frameValue), u2 - u2b, P, u1, ur3, t1, t2, b1, b2])
    A = np.array(rows, dtype=float)
    t = A[:, 0]
    info = dict(job=job, odb=os.path.abspath(odb_path), odb_sha256=digest, abaqus_version=str(odb.jobData.version),
                frames=len(rows), a0=a0, x_tip=float(x_top), node_top=int(n_top), node_bot=int(n_bot), ur3_source='field UR')
    hist = {}
    for var in ('ALLSE', 'ALLDMD', 'ALLVD', 'ALLCD', 'ALLWK'):
        rname, ht, hv = history_series(step, 'Assembly', var)
        if ht is None:
            raise RuntimeError('history %s missing' % var)
        hist[var] = np.interp(t, ht, hv)
        info['hist_%s_region' % var] = rname
        info['hist_%s_n' % var] = int(len(ht))
        info['hist_%s_time_match' % var] = bool(len(ht) == len(t) and np.array_equal(ht, t))
    if not ur_field:
        rname, ht, hv = history_series(step, '2000001', 'UR3')
        A[:, 4] = np.interp(t, ht, hv)
        info['ur3_source'] = 'history %s' % rname
        info['ur3_time_match'] = bool(len(ht) == len(t) and np.array_equal(ht, t))
    cols = ['time', 'u_odb', 'P_odb', 'U1_rp1', 'UR3_rp1', 'ALLSE', 'ALLDMD', 'ALLVD', 'ALLCD', 'ALLWK', 'x_tip',
            'U1_top_tip', 'U2_top_tip', 'U1_bot_tip', 'U2_bot_tip', 'dn_tip', 'dt_tip']
    out = os.path.join(outdir, job + '_f1x.csv')
    with open(out, 'w') as f:
        f.write(','.join(cols) + '\n')
        for k in range(len(t)):
            v = [A[k, 0], A[k, 1], A[k, 2], A[k, 3], A[k, 4]] + [hist[n][k] for n in
                                                                  ('ALLSE', 'ALLDMD', 'ALLVD', 'ALLCD', 'ALLWK')]
            v += [float(x_top), A[k, 5], A[k, 6], A[k, 7], A[k, 8], A[k, 6] - A[k, 8], A[k, 5] - A[k, 7]]
            f.write(','.join('%.9g' % x for x in v) + '\n')
    json.dump(info, open(os.path.join(outdir, job + '_f1x.json'), 'w'), indent=1)
    odb.close()
    print('wrote %s (%d frames) sha256 %s' % (out, len(t), digest))


if __name__ == '__main__':
    main()
