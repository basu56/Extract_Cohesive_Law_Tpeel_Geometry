"""o1_odb_extract.py -- measurable notch-tip quantities from an existing ABAQUS T-peel ODB (O1 Part A, A3).

    abaqus python o1_odb_extract.py <job>.odb <out.csv> [a0]

Units: mm, N, rad.  Dependency-free except odbAccess and numpy (abaqus python).  One row per field frame:
    time, delta (U2 RP1 - U2 RP2), P (RF2 at RP1, N),
    UR3 (RP1 history output, at the frame time),
    th_face (rotation of the loaded face from its two end slave nodes, rad; independent of UR3),
    jx, jy (displacement jump u_top - u_bot of the bond-face node pair at x = a0, global axes, mm),
    e<k>_ip<i> (cohesive strain components (E, or LE under NLGEOM) of the first COH2D4 element (smallest x), integration point i,
                component k as ABAQUS labels them; separations, constitutive thickness 1),
    s<k>_ip<i> (cohesive stress components, MPa)
and <out.csv>.labels with the component labels and integration-point coordinates when available.
"""
import sys

import numpy as np
from odbAccess import openOdb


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


def main():
    odb_path, out = sys.argv[1], sys.argv[2]
    a0 = float(sys.argv[3]) if len(sys.argv) > 3 else 18.0
    odb = openOdb(odb_path, readOnly=True)
    step = odb.steps.values()[-1]
    inst = odb.rootAssembly.instances.values()[0]
    coords = dict((n.label, n.coordinates) for n in inst.nodes)
    top, bot = find_set(odb, 'IFACE_U', 'nodeSets'), find_set(odb, 'IFACE_L', 'nodeSets')
    rp1, rp2 = find_set(odb, 'RP1', 'nodeSets'), find_set(odb, 'RP2', 'nodeSets')
    leg = find_set(odb, 'LEGTOP_U', 'nodeSets')
    tip = find_set(odb, 'COH_TIP', 'elementSets')
    nt = min((abs(coords[n.label][0] - a0), n.label) for n in members(top.nodes))
    nb = min((abs(coords[n.label][0] - a0), n.label) for n in members(bot.nodes))
    if nt[0] > 1e-6 or nb[0] > 1e-6:
        raise SystemExit('no bond-face node pair at x = a0')
    nt, nb = nt[1], nb[1]
    legn = sorted((coords[n.label][0], n.label) for n in members(leg.nodes))
    la, lb = legn[0][1], legn[-1][1]
    els = members(tip.elements)
    e0 = min((np.mean([coords[c][0] for c in e.connectivity]), e.label) for e in els)[1]
    el0 = [e for e in els if e.label == e0][0]
    ur3 = None
    for rname, reg in step.historyRegions.items():
        if 'UR3' in reg.historyOutputs.keys():
            lab = [n.label for n in members(rp1.nodes)][0]
            if rname.endswith('.%d' % lab):
                ur3 = np.array(reg.historyOutputs['UR3'].data)
    if ur3 is None:
        raise SystemExit('no UR3 history at RP1')
    rows, labels = [], None
    EV = None                                       # cohesive separation output: E, or LE under NLGEOM
    for fr in step.frames:                          # component labels from the first frame that has it and S
        keys = fr.fieldOutputs.keys()
        ev = 'E' if 'E' in keys else ('LE' if 'LE' in keys else None)
        if ev is not None and 'S' in keys:
            EV = ev
            se = fr.fieldOutputs[ev].getSubset(region=el0).values
            labels = dict(E=list(fr.fieldOutputs[ev].componentLabels), S=list(fr.fieldOutputs['S'].componentLabels),
                          ip=sorted(v.integrationPoint for v in se))
            break
    if labels is None:
        raise SystemExit('no frame with cohesive E/LE and S')
    r1 = [n.label for n in members(rp1.nodes)][0]
    r2 = [n.label for n in members(rp2.nodes)][0]
    n_coh = len(labels['ip']) * (len(labels['E']) + len(labels['S']))
    for fr in step.frames:
        U = fr.fieldOutputs['U']
        RF = fr.fieldOutputs['RF']

        def nodal(field, lab):
            return field.getSubset(region=inst.getNodeFromLabel(lab)).values[0].data
        u1, u2 = nodal(U, r1), nodal(U, r2)
        ut, ub = nodal(U, nt), nodal(U, nb)
        ua, ub_ = nodal(U, la), nodal(U, lb)
        dx0 = np.array(coords[lb][:2]) - np.array(coords[la][:2])
        dx = dx0 + np.array(ub_[:2]) - np.array(ua[:2])
        th = np.arctan2(dx[1], dx[0]) - np.arctan2(dx0[1], dx0[0])
        row = [fr.frameValue, u1[1] - u2[1], nodal(RF, r1)[1],
               float(np.interp(fr.frameValue, ur3[:, 0], ur3[:, 1])), th, ut[0] - ub[0], ut[1] - ub[1]]
        if EV in fr.fieldOutputs.keys() and 'S' in fr.fieldOutputs.keys():
            for var in (EV, 'S'):
                for v in sorted(fr.fieldOutputs[var].getSubset(region=el0).values, key=lambda v: v.integrationPoint):
                    row += list(v.data)
        else:                                       # frame 0: no element output; kept as NaN, not dropped
            row += [float('nan')] * n_coh
        rows.append(row)
    ne, ns = len(labels['E']), len(labels['S'])
    hdr = ['time', 'delta', 'P', 'UR3', 'th_face', 'jx', 'jy']
    for ip in sorted(labels['ip']):
        hdr += ['e%s_ip%d' % (c, ip) for c in labels['E']]
    for ip in sorted(labels['ip']):
        hdr += ['s%s_ip%d' % (c, ip) for c in labels['S']]
    with open(out, 'w') as fh:
        fh.write(','.join(hdr) + '\n')
        for r in rows:
            fh.write(','.join('%.12g' % v for v in r) + '\n')
    with open(out + '.labels', 'w') as fh:
        fh.write('strain variable %s\n' % EV)
        fh.write('E %s\nS %s\nip %s\nelement %d nodes %s\na0 pair top %d bot %d\nleg face nodes %d %d\n'
                 % (labels['E'], labels['S'], labels['ip'], e0, list(el0.connectivity), nt, nb, la, lb))
    odb.close()


if __name__ == '__main__':
    main()
