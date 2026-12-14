"""The summer dining room. Call build_room() in a Blender scene, with its own lighting.

All dimensions use the table top as z = 0.  The room has an open front and
sides.  Faraway scenery is visible to the lens only, like a painted backing.
"""
from math import pi, tau, sin, cos
from random import Random

import bmesh
import bpy
from mathutils import Vector as V, Euler


def _rgb(s):
    s = s.lstrip('#')
    values = [int(s[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple((v/12.92 if v < .04045 else ((v+.055)/1.055)**2.4)
                 for v in values) + (1,)


def _paint(name, color, rough=.55, tint=None, grain=(1, 1, 1), glow=0, backing=False):
    """World-scale variations in the painted walls, clay glaze and cut oak."""
    mat = bpy.data.materials.new("SET · " + name)
    mat.diffuse_color = _rgb(color)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    create = nt.nodes.new
    wire = nt.links.new
    sh = nt.nodes.get('Principled BSDF')
    sh.inputs['Base Color'].default_value = _rgb(color)
    sh.inputs['Roughness'].default_value = rough
    sh.inputs['Specular IOR Level'].default_value = .31
    if tint:
        tex = create('ShaderNodeTexCoord')
        size = create('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = grain
        noise = create('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 1.
        noise.inputs['Detail'].default_value = 2.4
        noise.inputs['Distortion'].default_value = .37
        ramp = create('ShaderNodeValToRGB')
        for elem, val, col in zip(ramp.color_ramp.elements, (.24, .79), (color, tint)):
            elem.position = val
            elem.color = _rgb(col)
        wire(tex.outputs['Object'], size.inputs[0])
        wire(size.outputs[0], noise.inputs[0])
        wire(noise.outputs['Fac'], ramp.inputs[0])
        wire(ramp.outputs[0], sh.inputs['Base Color'])
        tex.location, size.location = (-1200,0), (-1020,0)
        noise.location, ramp.location = (-820,0), (-550,0)
    if glow:
        sh.inputs['Emission Color'].default_value = _rgb(color)
        sh.inputs['Emission Strength'].default_value = glow
        if tint:
            wire(ramp.outputs[0], sh.inputs['Emission Color'])
    if backing:
        # Keep the outdoor colour independent of the stage lights.
        out = nt.nodes.get('Material Output')
        e = create('ShaderNodeEmission')
        e.inputs[0].default_value = _rgb(color)
        e.inputs[1].default_value = glow
        if tint:
            wire(ramp.outputs[0], e.inputs[0])
        nt.nodes.remove(sh)
        wire(e.outputs[0], out.inputs[0])
    return mat


class _Piece:
    """Batch primitive surfaces into one editable mesh per prop or assembly."""
    def __init__(self, collection, name):
        self.collection, self.name = collection, name
        self.mats = {}
        self.verts, self.faces, self.attrs = [], [], []

    def add(self, verts, faces, mat, smooth=False):
        start = len(self.verts)
        self.verts.extend(verts)
        idx = self.mats.setdefault(mat, len(self.mats))
        for face in faces:
            self.faces.append(tuple(i + start for i in face))
            self.attrs.append((idx, smooth))

    def finish(self, distant=False):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts, [], self.faces)
        for mat in self.mats:
            me.materials.append(mat)
        for p, (idx, smooth) in zip(me.polygons, self.attrs):
            p.material_index = idx
            p.use_smooth = smooth
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        self.collection.objects.link(obj)
        if distant:
            obj.visible_diffuse = obj.visible_glossy = obj.visible_shadow = False
            obj.visible_transmission = obj.visible_volume_scatter = False
            for m in self.mats:
                if hasattr(m.cycles, 'emission_sampling'):
                    m.cycles.emission_sampling = 'NONE'
        return obj

    def box(self, p, size, mat, bevel=.022, rot=None):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=V(size), verts=bm.verts[:])
        if bevel:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size)*.455),
                            segments=3 if bevel >= .044 else 2, profile=.5, affect='EDGES')
        bm.verts.index_update()
        verts = [vertex.co.copy() for vertex in bm.verts]
        if rot:
            r = Euler(rot).to_matrix()
            verts = [r @ v for v in verts]
        self.add([V(p) + v for v in verts], [[v.index for v in face.verts] for face in bm.faces], mat)
        bm.free()

    def lathe(self, p, rz, mat, n=24, scale=(1,1,1), rot=None):
        r = Euler(rot or (0,0,0)).to_matrix()
        verts = [V(p) + r @ V((rad*scale[0]*cos(i*tau/n), rad*scale[1]*sin(i*tau/n), z*scale[2]))
                 for rad, z in rz for i in range(n)]
        faces = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                 for j in range(len(rz)-1) for i in range(n)]
        faces += [tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))]
        self.add(verts, faces, mat, True)

    def oval(self, p, rad, mat, n=12, k=8, rot=None):
        self.lathe(p, [(sin(pi*i/k), -cos(pi*i/k)) for i in range(1,k)], mat, n, rad, rot)

    def curve(self, pts, radius, mat, sides=8):
        path = [V(p) for p in pts]
        verts = []
        last_axis = None
        for i, point in enumerate(path):
            tangent = (path[min(i+1, len(path)-1)] - path[max(i-1, 0)]).normalized()
            axis = last_axis or tangent.orthogonal().normalized()
            across = tangent.cross(axis).normalized()
            axis = last_axis = across.cross(tangent).normalized()
            verts.extend(point + radius * (cos(tau*j/sides)*axis + sin(tau*j/sides)*across)
                         for j in range(sides))
        faces = [(i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j)
                 for i in range(len(path)-1) for j in range(sides)]
        faces += [tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))]
        self.add(verts, faces, mat, True)

    def panel(self, xz, y, mat):
        self.add([(x, y, z) for x, z in xz], [tuple(range(len(xz)))], mat)


def _path(a, b, c, n=10):
    return [(1-i/n)**2*V(a)+2*(1-i/n)*(i/n)*V(b)+(i/n)**2*V(c) for i in range(n+1)]


def _garden(col, rng):
    # Staggered, camera-only layers behind the open window, with varying
    # scale and lighting for parallax on reverse close-ups.
    sky = _paint("Summer haze", "B7E9FB", .98, glow=2.72, backing=True)
    field = _paint("Meadow", "DDFCA0", .94, "BADD83", (.6,.5,.6), 1.72, backing=True)
    white = _paint("Light through leaves", "FFFFD0", .98, glow=5.1, backing=True)
    leaves = [_paint('Orchard %d' % i, a, .96, b, (2.3,2.3,2.3), e, backing=True)
              for i,(a,b,e) in enumerate([
                  ('B8ED94','E1FFB8',1.85),('85C781','B6E889',1.38),
                  ('77BA84','B3DC89',.91),('C1E583','FFFAAA',1.84),
                  ('7CBA98','AEDE89',1.13),('609D89','94D590',1.03)])]
    trunk = _paint("Apricot boughs", "BE9671", glow=.97, backing=True)
    g = _Piece(col, 'Apricot garden · distant')
    g.panel([(-22,-6),(13,-6),(13,14),(-22,14)], 15.8, sky)
    g.oval((-5,13.5,-3),(12,1.75,4.0), field, 32,16)
    for i in range(16):
        x, z = rng.uniform(-11,1), rng.uniform(-.3,1.6)
        g.oval((x,rng.uniform(11,12.4),z), (2,1,rng.uniform(.9,2.1)), rng.choice(leaves[:2]))
    g.finish(True)
    g = _Piece(col,'Apricot garden · canopy')
    g.curve(_path((-6.22,8.7,-1),(-6,8.54,3),(-4.48,8.65,5)), .14, trunk)
    g.curve(_path((-5.98,8.62,1.86),(-5.6,8.67,2.66),(-4.23,8.7,3.08)), .078, trunk)
    g.curve(_path((-5.47,8.52,2.46),(-6.45,8.5,3.27),(-7.21,8.8,3.28)), .08, trunk)
    sprigs = Random(443)
    for cx, cy, cz, rad in [(-6.5,8.43,3.94,1.62),(-4.18,8.63,3.75,.92),(-4.93,8.53,4.84,1.14),
                            (-2.6,9.4,4.93,1.27),(-1.08,8.5,2.67,.94),(-2.23,9.2,.55,1.38),
                            (-5.92,7.4,.24,1.31),(-3.4,8.64,.28,1.06),(-7,7.6,.43,1.25)]:
        g.oval((cx,cy,cz),(rad,rad*.5,rad*.71), rng.choice(leaves[1:]), 12,8)
        for j in range(16):
            phi, rr = rng.uniform(0,tau), rad*rng.uniform(.24,1)
            x, y, z = cx+rr*cos(phi), cy-rng.uniform(.22,.72), cz+rr*sin(phi)*.78
            s = rng.uniform(.17,.41)*rad
            g.oval((x,y,z),(s,s*.79,s*rng.uniform(.64,.97)),rng.choice(leaves),8,6)
            # A fringe of individual leaves breaks up the larger masses.
            for k in range(10):
                a = (k+sprigs.random())*tau/10
                d = sprigs.uniform(.41,1.06)*s
                u = sprigs.uniform(.07,.183)
                axis = V((cos(a),sprigs.uniform(-.45,.36),sin(a)))
                cross = V((-sin(a),0,cos(a)))
                mid = V((x+d*cos(a),y-s*.8,z+d*sin(a)))
                if sprigs.random() < .24:
                    mid.y += .25
                tint = sprigs.choice(leaves[:4] if sin(a)>.2 else leaves[1:])
                g.add([mid+u*(axis*t+cross*r) for t,r in [
                    (-1,0),(-.44,-.35),(.24,-.42),(1.18,0),(.24,.42),(-.44,.35)]],
                    [(0,1,2,3,4,5)],tint)
            for k in range(2):
                a = rng.uniform(0,tau)
                d = rng.uniform(.37,1.18)*s
                u = rng.uniform(.03,.097)
                g.oval((x+d*cos(a),y-s,z+d*sin(a)), (u,u*.6,u*.77),
                       white if rng.random() < .14 else rng.choice(leaves[0:4]), 6,4, (0,a,0))
    g.finish(True)


def _curtain(col, cloth, stripe, trim, wood):
    c = _Piece(col, "Saffron-striped linen · left curtain")
    c.curve([(-4.97,5.03,4.83),(-.38,5.03,4.83)],.041,wood,12)
    for x in (-5.01,-.34):
        c.oval((x,5.03,4.83),(.097,.082,.082),wood)
    # Gently irregular folds narrow under the tie.  The bottom is hemmed.
    nu, nv = 60, 30
    verts, panels = [], [[], [], []]
    for j in range(nv+1):
        t = j/nv
        if t < .33:
            ft = 1-t/.33
            x0, x1 = -4.35-.3*ft, -3.99+.40*ft
        else:
            ft = (t-.33)/.67
            x0, x1 = -4.35-.34*ft**.69, -3.99+1.02*sin(pi*ft/2)**.88
        for i in range(nu+1):
            u = i/nu
            wave = 5*tau*u + .19*sin(t*12+u*5)
            x = x0 + (x1-x0)*u + .013*cos(wave)*ft
            y = 4.954 - .12*sin(ft*pi) + (.039+.073*ft)*cos(wave) + .022*cos(2*wave)
            z = -.77 + t*5.56 + (.065*sin(wave*.45) + .06*cos(wave))*(1-t)**5
            verts.append((x,y,z))
            if i<nu and j<nv:
                k = len(c.verts) + j*(nu+1)+i
                mat = 2 if j in (0,29) else int(i%12 in (1,2,4))
                panels[mat].append((k,k+1,k+nu+2,k+nu+1))
    # Share all fold normals across the woven-in stripes.
    c.verts += verts
    for mat, faces in zip((cloth,stripe,trim),panels):
        c.add([], [], mat)
        for face in faces:
            c.faces.append(face)
            c.attrs.append((c.mats[mat],True))
    c.lathe((-4.17,4.95,1.08),[(.235,-.078),(.226,0),(.244,.084)],trim,20,(1,.66,1))
    c.finish()


def _room_shell(col, materials):
    m = materials
    shell = _Piece(col,'Dining room · plaster and joinery')
    # Walls meet the jambs, so that light can actually enter the set.
    for x0,x1,z0,z1 in [(-12,-4.32,-3.1,6.3),(-.83,12,-3.1,6.3),
                        (-4.32,-.83,-3.1,.29),(-4.32,-.83,4.51,6.3)]:
        shell.box(((x0+x1)/2,5.76,(z0+z1)/2),(x1-x0,.32,z1-z0),m['plaster'],0)
    shell.box((0,4.16,-3.16),(24,3.85,.12),m['oak'],0)
    shell.box((0,4.16,6.37),(24,3.85,.14),m['plaster'],0)
    shell.box((0,5.54,-1.48),(24,.14,3.22),m['panels'],0)
    for i in range(-15,16):
        shell.box((.8*i,5.439,-1.49),(.069,.069,3.1),m['rails'],.014)
    shell.box((0,5.41,.076),(24,.17,.191),m['rails'],.028)
    shell.box((0,5.357,.198),(24,.27,.076),m['pale'],.021)
    shell.box((0,5.35,-2.85),(24,.24,.46),m['rails'],.019)
    shell.finish()
    w = _Piece(col,'East window · open casement and sill')
    for x in (-4.35,-.8):
        w.box((x,5.561,2.45),(.24,.23,4.44),m['pale'],.042)
        w.box((x + (-.123 if x<-2 else .123),5.502,2.4),(.059,.115,4.23),m['ivory'],.023)
    w.box((-2.575,5.527,4.54),(3.94,.235,.23),m['pale'],.036)
    for x in [-4.22,-.93]:
        w.box((x,5.71,2.4),(.105,.218,4.12),m['ivory'],.023)
    w.box((-2.575,5.57,.36),(3.45,.28,.149),m['ivory'],.027)
    w.box((-2.575,5.257,.301),(3.998,.83,.139),m['pale'],.039)
    w.box((-2.575,5.409,.19),(3.76,.301,.122),m['ivory'],.02)
    # A fixed pane on the left and a second sash swung out into the garden.
    w.box((-2.69,5.654,2.411),(.108,.16,4.04),m['ivory'],.022)
    for z in (2.69,3.92):
        w.box((-3.467,5.68,z),(1.53,.094,.085),m['ivory'],.019)
    ang, span = -.93, 1.666
    anchor = V((-.998,5.733,0))
    d = V((cos(ang),sin(ang),0))
    for offset in (0, span):
        w.box(anchor - d*offset + V((0,0,2.412)),(.101,.14,4),m['ivory'],.019,(0,0,ang))
    for z in (.486, 2.69, 3.92, 4.36):
        w.box(anchor - d*(span/2) + V((0,0,z)),(span,.119,.098),m['ivory'],.018,(0,0,ang))
    w.finish()


def _leaf(piece, a, b, width, bend, roll, mat):
    """A cupped leaf, tapered along a curved midrib."""
    a,b = V(a),V(b)
    normal = V((sin(roll),-cos(roll),.36)).normalized()
    across = normal.cross(b-a).normalized()
    pts, faces = [], []
    for i in range(8):
        t = i/7
        weight = sin(pi * (.007+t*.986))**.78
        center = a.lerp(b,t) + V((0,0,bend*weight))
        for j in range(3):
            pts.append(center + across*((j-1)*width*weight) +
                       normal * (width*weight*(.18 if j==1 else -.16)))
        if i:
            for j in range(2):
                f = (i-1)*3+j
                faces.append((f,f+1,f+4,f+3))
    piece.add(pts,faces,mat,True)


def _flowers(col, m, rng):
    p = _Piece(col,'Marigolds at the window')
    origin = V((-3.315,5.149,.368))
    p.lathe(origin,[(.16,0),(.166,.03),(.168,.071),(.243,.365),(.23,.393),(.21,.364)],m['clay'],32)
    p.lathe(origin,[(.223,.296),(.256,.314),(.258,.375),(.25,.39),(.223,.39)],m['peach'],32)
    p.lathe(origin,[(.195,.18),(.2,.198),(.203,.21)],m['butter'],32)
    p.lathe(origin,[(.226,.363),(.226,.37)],m['umber'])
    base = origin + V((0,0,.368))
    for i in range(19):
        t = 2.39*i
        c, s = cos(t),sin(t)
        a = base + V((.055*c,.05*s,.025))
        b = a + V((rng.uniform(.21,.396)*c,rng.uniform(.14,.224)*s,rng.uniform(-.141,.403)))
        _leaf(p,a,b,rng.uniform(.062,.103),rng.uniform(.095,.26),t,m['leaf'+str(i%3)])
    for i, (x,y,z) in enumerate([(-.35,-.03,.665),(.02,.067,.918),(.275,-.05,.62),
                                (-.073,-.144,.53),(.197,.121,.794)]):
        a, b = base+V((.15*x,.15*y,0)),base+V((x,y,z))
        mid = a.lerp(b,.5) + V((-.33*x,.073,0))
        p.curve(_path(a,mid,b,8),.012,m['leaf2'],6)
        for j in range(2):
            q = _path(a,mid,b,8)[3+j]
            _leaf(p,q,q+V((.205*(-1)**(i+j),-.082,.14)),.055,.04,.26*i,m['leaf1'])
        size = .115 if i%2 else .123
        orientation = Euler((rng.uniform(-.62,-.14),0,rng.uniform(-.7,.6))).to_matrix()
        for j in range(9):
            t = j*tau/9
            offset = orientation @ V((cos(t)*size*.63,0,sin(t)*size*.63))
            rot = (orientation @ Euler((0,-t,0)).to_matrix()).to_euler()
            p.oval(b+offset,(size*.56,size*.168,size*.304),m['marigold' if i%3 else 'daisy'],8,5,rot)
        p.oval(b+orientation @ V((0,-.021,0)), (size*.422,size*.30,size*.433), m['honey'],10,6,orientation.to_euler())
    p.finish()


def _artwork(col, m):
    """A little hand-cut seascape in a deep, stepped oak frame."""
    p = _Piece(col,'Framed paper cutout · A day on the coast')
    xc, zc = .674, 3.003
    w,h = 1.712,1.312
    p.box((xc,5.51,zc),(w,.097,h),m['paper'],.012)
    for s in (-1,1):
        p.box((xc+s*(w/2-.044),5.44,zc),(.092,.166,h),m['oakV'],.022)
        p.box((xc,5.44,zc+s*(h/2-.044)),(w-.16,.166,.092),m['oak'],.022)
        p.box((xc+s*(w/2-.101),5.459,zc),(.026,.056,h-.18),m['butter'],.011)
        p.box((xc,5.459,zc+s*(h/2-.101)),(w-.18,.056,.026),m['butter'],.011)
    top, left = zc+.412, xc-.612
    depth = 5.448
    def cut(mat, coords):
        nonlocal depth
        p.panel([(left+1.224*x, top-.824*y) for x,y in coords],depth,m[mat])
        depth -= .002
    cut('sky',[(0,0),(0,1),(1,1),(1,0)])
    p.oval((xc+.232,depth,zc+.199),(.113,.002,.113),m['apricot'],24,12)
    depth -= .003
    cut('mist',[(0,.282),(.09,.32),(.18,.298),(.31,.412),(.45,.372),(.63,.525),(.85,.385),(1,.327),(1,.75),(0,.75)])
    cut('mint',[(0,.304),(.082,.351),(.201,.43),(.29,.51),(.44,.55),(.47,.63),(0,.651)])
    cut('lagoon',[(0,.566),(.21,.552),(.55,.577),(.78,.554),(1,.572),(1,1),(0,1)])
    cut('deep',[(0,.77),(.13,.81),(.29,.775),(.52,.75),(.65,.79),(.87,.711),(1,.7),(1,1),(0,1)])
    cut('sand',[(0,.602),(.137,.651),(.278,.894),(.45,.921),(.543,1),(0,1)])
    cut('paper',[(.426,.617),(.56,.605),(.559,.292)])
    cut('peach',[(.579,.619),(.694,.61),(.58,.36)])
    cut('umber',[(.399,.641),(.703,.63),(.666,.698),(.469,.702)])
    cut('mist',[(.329,.734),(.617,.755),(.742,.717)])
    cut('mint',[(.691,.887),(.984,.816),(.831,.866)])
    cut('daisy',[(.04,.181),(.191,.125),(.344,.175)])
    p.finish()


def _jug(p, xyz, s, ceramic, ring):
    origin = V(xyz)
    profile = [(.142,.0),(.167,.016),(.168,.041),(.198,.065),(.23,.139),(.25,.242),
               (.25,.316),(.218,.439),(.141,.528),(.121,.584),(.128,.695),(.149,.726),
               (.154,.752),(.14,.767),(.111,.747),(.105,.675),(.11,.586)]
    p.lathe(origin,profile,ceramic,32,(s,s,s))
    p.lathe(origin,[(.253,.252),(.253,.291),(.252,.301)],ring,32,(s,s,s))
    pts = [origin + s*V((.138+.229*sin(pi*j/14),0,.445+.218*cos(pi*j/14))) for j in range(15)]
    p.curve(pts,.029*s,ceramic,9)


def _plant(col, m, rng, x, y, z):
    p = _Piece(col,"Wild pear branches · speckled vase")
    _jug(p,(x,y,z),1.021,m['glaze'],m['seafoam'])
    base = V((x,y,z+.675))
    for i,(dx,dy,dz) in enumerate([(-.363,-.037,.526), (.072,.073,.701), (.34,-.068,.47)]):
        tip = base+V((dx,dy,dz))
        steps = _path(base,base+V((dx*.21,.04,dz*.65)),tip,10)
        p.curve(steps,.008,m['leaf2'],6)
        for j in range(2,11):
            a = V(steps[j])
            b = a + V(((-1)**(j+i)*rng.uniform(.074,.169),rng.uniform(-.087,.069),rng.uniform(.027,.162)))
            _leaf(p,a,b,rng.uniform(.038,.076),.029,.254*(j-4),m['leaf'+str((i+j)%3)])
    p.finish()


def _books(p, m, x0, y, z, rng):
    """Sewn bindings with cloth hinges and page blocks."""
    x = x0
    for i, (w,h,color) in enumerate([(.138,.895,'deep'),(.116,.94,'peach'),(.184,.841,'butter'),
                                      (.122,.907,'lagoon'),(.121,.735,'mint'),(.142,.812,'clay')]):
        x += w/2
        d = .58 + rng.uniform(-.062,.077)
        tilt = .253 if i==5 else 0
        base = V((x+.008,y,z+(.019 if tilt else .004)))
        rotation = Euler((0,tilt,0)).to_matrix()
        def part(local, size, mat, rad):
            p.box(base + rotation @ V(local),size,m[mat],rad,(0,tilt,0))
        part((0,0,h/2),(w-.02,d-.04,h-.055),'paper',.009)
        for side in (-1,1):
            part((side*(w-.016)/2,0,h/2),(.018,d,h),color,.007)
        part((0,-d/2+.009,h/2),(w,.076,h),color,.036)
        if i in (0,2,4,5):
            for f in ((.76,.823) if i%2 else (.18,.75)):
                part((0,-d/2-.028,h*f),(w-.014,.009,.024),'paper',.003)
        x += w/2 + .009


def _crockery(p, m, x, y, z, n=4):
    for j in range(n):
        p.lathe((x,y,z+.088*j), [(.166,0),(.18,.012),(.18,.04),(.277,.114),
                   (.312,.18),(.328,.248),(.321,.266),(.307,.259),(.281,.18),(.21,.116),
                   (.14,.089)],m[['paper','seafoam','paper','glaze'][j%4]],28)


def _duck(p, m, x, y, z):
    p.oval((x,y,z+.216),(.277,.148,.159),m['butter'],18,12)
    p.oval((x-.179,y,z+.371),(.154,.149,.169),m['butter'],18,12)
    p.oval((x-.329,y,z+.341),(.091,.105,.047),m['clay'])
    p.oval((x+.039,y-.124,z+.223),(.159,.042,.09),m['honey'],14,9,(0,-.226,0))
    p.oval((x-.229,y-.14,z+.395),(.019,.016,.019),m['umber'])
    p.oval((x+.248,y,z+.284),(.106,.078,.062),m['butter'],12,7,(0,-.52,0))
    for s in (-1,1):
        for d in (-1,1):
            p.lathe((x+.155*s,y+.093*d,z+.088),[(.081,-.028),(.088,-.018),(.088,.018),(.081,.028)],
                    m['peach'],18,rot=(pi/2,0,0))
            p.oval((x+.155*s,y+.121*d,z+.088),(.033,.018,.033),m['paper'])


def _hutch(col,m,rng):
    left,right=2.43,6.26
    w=right-left
    x=(left+right)/2
    h=_Piece(col,'Grandma’s dresser · crown, shelves and panelled doors')
    h.box((x,5.417,1.821),(w,.148,3.421),m['back'],.018)
    for j in range(1,12):
        h.box((left+w*j/12,5.337,1.825),(.017,.016,3.31),m['panels'],.005)
    for mid in (left,right):
        h.box((mid,5.013,1.911),(.15,.898,3.213),m['rails'],.032)
        h.box((mid,4.539,1.911),(.192,.092,3.211),m['panels'],.023)
    for mid in (1.782,3.373):
        h.box((x,4.961,mid),(w,.875,.132),m['oak'],.024)
        h.box((x,4.511,mid-.051),(w,.077,.076),m['oak'],.021)
    h.box((x,4.949,3.484),(w+.31,1.053,.121),m['panels'],.031)
    h.box((x,4.952,3.573),(w+.41,1.116,.124),m['pale'],.037)
    h.box((x,4.922,.267),(w+.357,1.111,.153),m['oak'],.043)
    h.box((x,4.946,-1.294),(w+.257,1.034,2.963),m['panels'],.034)
    h.box((x,4.923,-2.795),(w+.357,1.117,.169),m['rails'],.044)
    for j in range(4):
        xx = left + (j+.5)*w/4
        h.box((xx,4.371,-.124),(w/4-.029,.097,.485),m['rails'],.028)
        h.box((xx,4.369,-1.57),(w/4-.029,.094,2.319),m['rails'],.027)
        h.box((xx,4.308,-1.57),(w/4-.267,.061,2.089),m['panels'],.02)
        for dx,zz in [(0,-.124),((.332 if j%2==0 else -.332),-.627)]:
            h.lathe((xx+dx,4.253,zz),[(.041,-.09),(.029,-.04),(.066,-.013),(.066,.016),(.035,.041)],
                    m['honey'],16,rot=(pi/2,0,0))
    for side in (-1,1):
        h.box((x+side*(w/2-.18),4.62,-2.943),(.223,.226,.313),m['rails'],.035)
    h.finish()
    p = _Piece(col,'Dresser · bindings, bowls and a wooden pull toy')
    _books(p,m,2.657,4.979,1.848,rng)
    _duck(p,m,4.443,4.839,1.848)
    _crockery(p,m,4.089,4.929,.344,4)
    _jug(p,(5.148,4.954,.344),1.34,m['peach'],m['paper'])
    _jug(p,(5.461,4.719,.344),.829,m['butter'],m['paper'])
    _crockery(p,m,5.22,4.943,1.848,5)
    p.finish()
    _plant(col,m,rng,3.082,4.956,.344)


def build_room():
    """Return a dedicated collection. No reliance on selection or active object."""
    col = bpy.data.collections.new('Summer room')
    bpy.context.scene.collection.children.link(col)
    rng = Random(6107)
    mat = {
        'plaster':_paint('Lime plaster', 'F4CF9F', .85, 'FFECC4', (1.37,1.37,1.37)),
        'oak':_paint('Honey oak · quartersawn','AD6239',.49,'E5AC70',(1.2,17.,25.)),
        'oakV':_paint('Honey oak · upright','AD6239',.49,'E5AC70',(18.,21.,1.32)),
        'pale':_paint('Painted sill','FFEDCD',.51,'F3D0A2',(2,9,11)),
        'ivory':_paint('Chalk-white sash','FFF6DA',.49),
        'panels':_paint('Blue sage enamel','699F99',.46,'89B8A8',(12,11,1.24)),
        'rails':_paint('Blue sage trim','94C3B4',.47,'B6D4C1',(1.11,7.6,12)),
        'back':_paint('Pale celadon','A5C1AF',.57,'C0D6B6',(13,6,1.11)),
        'glaze':_paint('Porcelain','E9F8E8',.256,'C1DECC',(3.7,3.7,3.7)),
        'clay':_paint('Red earthenware','BC5039',.58,'E3784A',(5,5,19)),
        'peach':_paint('Persimmon','E87854',.47),
        'seafoam':_paint('Green glaze','4EAAA0',.22),
        'honey':_paint('Dark honey','D58A32',.36),
        'butter':_paint('Ochre yellow','F9BC54',.52),
        'umber':_paint('Burnt umber','623926',.68),
        'leaf0':_paint('Pear leaf · sun','B3C953',.61),
        'leaf1':_paint('Pear leaf · half shade','76A948',.63),
        'leaf2':_paint('Pear leaf · shade','397364',.59),
        'marigold':_paint('Marigold','FFAE27',.71,glow=.083),
        'daisy':_paint('Chamomile','FFF4C2',.72),
        'cloth':_paint('Honey muslin','FFDFAB',.9,'FFEFCE',(22,22,4),.17),
        'stripe':_paint('Apricot stripe','F49B50',.86,'FFBF6E',(18,17,3),.156),
        'trim':_paint('Cotton piping','EF9562',.79),
        'paper':_paint('Watercolour paper','FFF1CC',.82),
        'sky':_paint('Picture · sky','87D9DB',.86,'E2EFCD',(3,3,5)),
        'apricot':_paint('Picture · apricot','FF9B51',.82),
        'mist':_paint('Picture · far shore','77ACB4',.85,'ACCCB2',(3,2,5)),
        'mint':_paint('Picture · headland','529287',.83,'AFCA80',(4,4,7)),
        'lagoon':_paint('Picture · near water','499EB3',.8,'71D7CD',(4,8,11)),
        'deep':_paint('Picture · blue water','325E80',.79,'428B99',(5,5,8)),
        'sand':_paint('Picture · sand','F8CA74',.86),
    }
    _room_shell(col,mat)
    _curtain(col,mat['cloth'],mat['stripe'],mat['trim'],mat['oak'])
    _garden(col,rng)
    _flowers(col,mat,rng)
    _artwork(col,mat)
    _hutch(col,mat,rng)
    return col
