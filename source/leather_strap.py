"""Builds the Leather strap node group: a Metal sheet without its hammer marks, laid along a curve, with stitches. Imported by the other scripts."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi = g, 0, None; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = v
        else: self.L(v, s)
    def m(self, op, *a):
        n = self.N('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): self.put(v, n.inputs[i])
        return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        n = self.N('ShaderNodeCombineXYZ'); [self.put(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def sep(self, v): n = self.N('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs[:3]
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


def build(sheet):
    g, I, S = group('Leather strap')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .6, .02, 50, 'DISTANCE', 'Not used when the object is a curve: the strap then follows the curve from end to end'); S(p, 'Width', 'Float', .028, .004, 1, 'DISTANCE'); S(p, 'Thickness', 'Float', .0035, .0006, .03, 'DISTANCE'); S(p, 'Edge radius', 'Float', .0011, .0001, .01, 'DISTANCE', 'How rounded the edges are'); S(p, 'Across', 'Vector', (0., 1., 0.), tip='The direction the width lies in, when it follows a curve'); S(p, 'Face the surface', 'Bool', False, tip='For a curve laid down with Lay on surface: the strap turns to lie flat on what is under it. Across is still used where the curve was left as drawn')
    p = I.new_panel('Ends'); menus = [S(p, f'End {k}', 'Menu') for k in '12']; S(p, 'Tip length', 'Float', .03, .002, 1, 'DISTANCE', 'For pointed ends')
    p = I.new_panel('Holes'); S(p, 'Holes', 'Int', 0, 0, 200, tip='In a row near End 2. None at Background'); S(p, 'Hole size', 'Float', .0055, .001, .05, 'DISTANCE'); S(p, 'First hole', 'Float', .055, .004, 5, 'DISTANCE', 'From End 2'); S(p, 'Hole spacing', 'Float', .025, .003, 1, 'DISTANCE')
    p = I.new_panel('Sewing'); S(p, 'Stitched', 'Bool', False, tip='A row of stitches along each edge'); S(p, 'Stitch', 'Float', .006, .002, .05, 'DISTANCE', 'From one stitch to the next'); S(p, 'Stitch inset', 'Float', .0042, .001, .1, 'DISTANCE', 'From the edge'); S(p, 'Crease', 'Float', .5, 0, 1, 'FACTOR', 'The line pressed in along each edge')
    p = I.new_panel('Wear'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different strap for each number'); S(p, 'Unevenness', 'Float', .5, 0, 1, 'FACTOR', 'Stretched and slightly wavy'); S(p, 'Edge wear', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Dirt', 'Float', .4, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Leather', 'Material'); S(p, 'Thread', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, add, mul, sub, div, mn, mx, cl = q.gi, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); close = q.lt(lvl, 1.5)
    ends = [q.choose(f'End {k}', ('Square', 'Rounded', 'Pointed')) for k in '12']; pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0])
    size = q.N('GeometryNodeAttributeDomainSize', component='CURVE'); q.L(gi['Geometry'], size.inputs[0]); curved = q.gt(size.outputs['Point Count'], 1.); cl_ = q.N('GeometryNodeCurveLength'); q.L(gi['Geometry'], cl_.inputs[0]); L_ = q.sw(curved, gi['Length'], mx(cl_.outputs[0], .01)); W, T = gi['Width'], gi['Thickness']
    # the flat strap is a Metal sheet without its hammer marks
    n = q.N('GeometryNodeGroup', node_tree=sheet); holes = gi['Holes']; row = add(mul(gi['First hole'], 2.), mul(mx(sub(holes, 1.), 0.), gi['Hole spacing']))
    for name, v in {'Length': L_, 'Width': W, 'Thickness': T, 'Edge radius': gi['Edge radius'], 'Tip length': gi['Tip length'], 'Hole size': gi['Hole size'], 'Hole margin': gi['First hole'], 'Holes per flap': holes, 'Flap 2': mul(mn(row, mul(L_, .95)), q.gt(holes, .5)), 'Seed': gi['Seed'], 'Unevenness': mul(gi['Unevenness'], .6), 'Hammer marks': 0., 'Pitting': 0., 'Edge wear': gi['Edge wear'], 'Metal': gi['Leather']}.items(): q.put(v, n.inputs[name])
    for i, e in enumerate(ends):
        s = q.N('GeometryNodeIndexSwitch', data_type='MENU'); s.index_switch_items.new(); q.L(e, s.inputs[0]); q.L(s.outputs[0], n.inputs[f'End {i + 1}'])
        for j, name in enumerate(('Square', 'Rounded', 'Pointed')): s.inputs[j + 1].default_value = name
    s = q.N('GeometryNodeIndexSwitch', data_type='MENU'); q.L(q.gt(lvl, .5), s.inputs[0]); q.L(s.outputs[0], n.inputs['Detail']); s.inputs[1].default_value, s.inputs[2].default_value = 'Hero', 'Standard'
    # the lightest version is a plain bar with enough steps to bend
    c = q.N('GeometryNodeMeshCube'); q.L(q.xyz(L_, W, T), c.inputs[0]); q.L(add(2., q.m('ROUND', div(L_, .022))), c.inputs[1]); c.inputs[2].default_value = 2; c.inputs[3].default_value = 2; plain = q.move(c.outputs[0], q.xyz(pos[0], pos[1], add(pos[2], mul(T, .5))))
    plain = q.store(plain, 'UVMap', q.xyz(pos[0], pos[1], 0.), 'FLOAT2', 'CORNER'); body = swap(q, close, plain, n.outputs[0])
    inset = gi['Stitch inset']; edge = sub(mul(W, .5), q.ab(pos[1])); line = mul(gi['Crease'], close, q.gauss(div(sub(edge, mn(mul(inset, .55), mul(W, .2))), .0008))); face = sub(mul(q.gt(pos[2], mul(T, .5)), 2.), 1.); ends_ = q.ease(sub(mul(L_, .5), q.ab(pos[0])), .001, .006)
    body, C = q.keep(body, dict(line=mul(line, ends_), edge=sub(1., q.ease(edge, .0004, .0035)))); body = q.move(body, q.xyz(pos[0], pos[1], sub(pos[2], mul(C['line'], ends_, face, mn(.0005, mul(T, .12))))))
    # stitches, right through
    long = sub(L_, mul(2., add(gi['Tip length'], .006))); lines = []
    for k in (-1., 1.):
        ln = q.N('GeometryNodeMeshLine', mode='OFFSET'); count = mul(mx(q.m('ROUND', div(long, gi['Stitch'])), 0.), gi['Stitched'], close); q.L(count, ln.inputs['Count']); q.L(q.xyz(mul(long, -.5), mul(sub(mul(W, .5), inset), k), mul(T, .5)), ln.inputs['Start Location']); q.L(q.xyz(gi['Stitch'], 0., 0.), ln.inputs['Offset']); lines.append(ln.outputs[0])
    c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(q.pick(lvl, 7., 3., 2.), c.inputs[1]); q.L(q.pick(lvl, 5., 2., 2.), c.inputs[2]); q.L(q.pick(lvl, 4., 2., 2.), c.inputs[3]); rx = sub(1., mul(pos[0], pos[0], 3.)); shape = q.move(c.outputs[0], q.xyz(pos[0], mul(pos[1], add(.4, mul(rx, .6))), mul(pos[2], add(.7, mul(rx, .3)), q.m('SQRT', mx(sub(1., mul(pos[1], pos[1], 2.4)), .1)))))
    i = q.N('GeometryNodeInstanceOnPoints'); q.L(join(q, *lines), i.inputs['Points']); q.L(shape, i.inputs['Instance']); i.inputs['Rotation'].default_value = (0, 0, .12); q.L(q.xyz(mul(gi['Stitch'], .72), .0011, add(T, .0011)), i.inputs['Scale']); r = q.N('GeometryNodeRealizeInstances'); q.L(i.outputs[0], r.inputs[0])
    thread = q.paint(q.store(r.outputs[0], 'UVMap', q.xyz(pos[0], pos[1], 0.), 'FLOAT2', 'CORNER'), 'Thread'); flat = (pos[0], pos[1], 0.)
    blot = add(.5, mul(q.noise(flat, 7., 5., 61.), .5)); hem = sub(1., q.ease(edge, 0., mul(W, .35))); body = q.paint(body, 'Leather')
    body = q.store(body, 'cavity', cl(add(mul(C['line'], .8), 0.))); body = q.store(body, 'edge', C['edge']); geo = join(q, body, thread); geo = q.store(geo, 'grime', mul(gi['Dirt'], cl(add(mul(q.ease(blot, .3, .85), .7), mul(hem, .4))))); geo = q.store(geo, 'tone', q.rnd(41))
    # lay it along the curve
    sway = mul(gi['Unevenness'], close, q.noise((pos[0], 0., 0.), 4., 1., 71.), mn(mul(W, .05), .003), curved); lift = mul(gi['Unevenness'], close, q.noise(flat, 16., 2., 73.), .0005)
    def v(op, a, b, out=0): n = q.N('ShaderNodeVectorMath', operation=op); q.put(a, n.inputs[0]); q.put(b, n.inputs[1]) if b is not None else None; return n.outputs[out]
    def scale(a, k): n = q.N('ShaderNodeVectorMath', operation='SCALE'); q.L(a, n.inputs[0]); q.put(k, n.inputs['Scale']); return n.outputs[0]
    def choose(f, a, b): n = q.N('GeometryNodeSwitch', input_type='VECTOR'); q.L(f, n.inputs[0]); q.put(a, n.inputs[1]); q.put(b, n.inputs[2]); return n.outputs[0]
    square = lambda a, t: v('NORMALIZE', v('SUBTRACT', a, scale(t, v('DOT_PRODUCT', a, t, 1))), None)
    # for a curve laid on a surface, the way across at each point: square to 'surface up' where it touches, and Across where it was left as drawn
    def named(name, t): n = q.N('GeometryNodeInputNamedAttribute', data_type=t); n.inputs['Name'].default_value = name; return next(o for o in n.outputs if o.name == 'Attribute' and o.enabled), n.outputs['Exists']
    out_, laid = named('surface up', 'FLOAT_VECTOR'); touch = named('contact', 'FLOAT')[0]; tp = v('NORMALIZE', q.N('GeometryNodeInputTangent').outputs[0], None); a = square(gi['Across'], tp); b = v('NORMALIZE', v('CROSS_PRODUCT', out_, tp), None); sign = lambda d: sub(mul(q.m('GREATER_THAN', d, -1e-6), 2.), 1.)
    b = scale(b, sign(v('DOT_PRODUCT', a, b, 1))); b = v('NORMALIZE', v('ADD', scale(a, sub(1., touch)), scale(b, touch)), None); b = choose(laid, a, b)
    st = q.N('GeometryNodeStoreNamedAttribute', data_type='FLOAT_VECTOR', domain='POINT'); st.inputs['Name'].default_value = 'strap across'; q.L(gi['Geometry'], st.inputs['Geometry']); q.L(b, next(i for i in st.inputs if i.name == 'Value' and i.enabled)); b = named('strap across', 'FLOAT_VECTOR')[0]
    ix = q.N('GeometryNodeInputIndex').outputs[0]; back = q.N('GeometryNodeFieldAtIndex', data_type='FLOAT_VECTOR', domain='POINT'); q.L(mx(sub(ix, 1.), 0.), back.inputs['Index']); q.L(b, next(i for i in back.inputs if i.name == 'Value' and i.enabled)); flip = q.lt(v('DOT_PRODUCT', b, next(o for o in back.outputs if o.enabled), 1), 0.)
    ac = q.N('GeometryNodeAccumulateField', data_type='FLOAT', domain='POINT'); q.L(flip, next(i for i in ac.inputs if i.name == 'Value' and i.enabled)); turns = next(o for o in ac.outputs if o.name == 'Leading' and o.enabled); b = scale(b, sub(1., mul(q.m('MODULO', q.m('ROUND', turns), 2.), 2.)))   # it never turns over halfway along
    sc = q.N('GeometryNodeSampleCurve', mode='LENGTH', data_type='FLOAT_VECTOR'); q.L(st.outputs[0], sc.inputs['Curves']); q.L(b, next(i for i in sc.inputs if i.name == 'Value' and i.enabled)); q.L(cl(add(pos[0], mul(L_, .5)), 0., L_), sc.inputs['Length'])
    tan = v('NORMALIZE', sc.outputs['Tangent'], None); a = choose(gi['Face the surface'], gi['Across'], next(o for o in sc.outputs if o.name == 'Value' and o.enabled)); side = square(a, tan); up = v('CROSS_PRODUCT', tan, side)
    on = v('ADD', v('ADD', sc.outputs['Position'], scale(side, add(pos[1], sway))), scale(up, add(sub(pos[2], mul(T, .5)), lift))); mix = q.N('ShaderNodeMix', data_type='VECTOR'); q.L(curved, mix.inputs[0]); q.L(q.xyz(pos[0], pos[1], add(pos[2], lift)), mix.inputs[4]); q.L(on, mix.inputs[5])
    q.finish(q.move(geo, mix.outputs[1]), q.gt(T, 0.), .9); menu.default_value = 'Hero'; menus[0].default_value, menus[1].default_value = 'Square', 'Pointed'; return g
