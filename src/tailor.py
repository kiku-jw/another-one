"""Textile details, shoulders and stitched pockets."""
from atelier import *
def cotton(name,c,weight=.125):
    return mat(name,c,.72,spec=.175,sheen=weight,noise=(138,.162,.0027))
def cloth_panel(name,points,normal,m,par,thick=.016,subdiv=1):
    pts=[V(t) for t in points];N=len(pts);mid=sum(pts,V())/N
    v=pts+[mid.lerp(x,.935) for x in pts]+[mid.lerp(x,.51) for x in pts]+[mid]
    f=grid(N,3,True)+[(2*N+i,2*N+(i+1)%N,3*N) for i in range(N)]
    if (pts[1]-pts[0]).cross(mid-pts[0]).dot(V(normal))<0:f=[p[::-1] for p in f]
    o=mesh(name,v,f,m,par,subs=subdiv)
    b=o.modifiers.new('Thick cotton','SOLIDIFY');b.thickness=thick
    return o
def stitch(name,pts,m,p,gap=.032,r=.0026):
    a=list(map(V,pts));d=[0]
    for x,y in zip(a,a[1:]):d.append(d[-1]+(x-y).length)
    n=max(2,round(d[-1]/gap));d=np.array(d)
    def at(k):
        x=k*d[-1]/n;i=max(0,min(len(a)-2,int(np.searchsorted(d,x)-1)))
        return a[i].lerp(a[i+1],(x-d[i])/(d[i+1]-d[i]))
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=r;data.bevel_resolution=1;data.use_fill_caps=True
    for i in range(n):
        q=data.splines.new('POLY');q.points.add(1)
        q.points[0].co=(*at(i+.14),1);q.points[1].co=(*at(i+.84),1)
    data.materials.append(m);return obj(name,data,p)
def outfit(r):
    collection(r.name+' | tailoring')
    g=r.g;s1=1.04 if g else 1.015
    r.shoulder=.925 if g else .655
    base=r.shirt=group('Chest',r.root,(0,.119,r.shoulder),scale=(s1*1.087,s1*1.03,s1))
    r.tee=tee=cotton('Hibiscus' if g else 'Goldenrod','e95443' if g else 'f8ac2f')
    r.trim=trim=cotton('Salmon piping' if g else 'Blue spruce','fe8764' if g else '267b81')
    r.cream=cream=cotton('Cream cotton','ffe5bd',.06)
    ink=cotton('Marine thread','175875')
    r.st=stit=cotton('Stitch','ffd380')
    # A shaped neck and soft rolled collar.
    lathe('Neck',[(-.16,.178,.182),(.02,.174,.162),(.192,.163,.159),(.367,.177,.181,-.061),(.581,.223,.206,-.14)],r.plain,base,n=36,subs=1)
    def fl(k,a,j):
        x,y,z=k;d=(.006*sin(8*a+3*z)+.0037*cos(18*a+4*z))*(.16+.84*ease(-z,.04,.55))
        return (x+sin(a)*d,y-cos(a)*d,z-max(0,cos(a))**2*.067*ease(z,-.12,.139)),lin('ffffff')
    profile=[(-1.43,.448,.34),(-1.24,.431,.332),(-.97,.401,.303),(-.79,.413,.331),(-.74,.439,.337),(-.68,.426,.317),(-.51,.415,.31),(-.32,.422,.306),(-.13,.441,.286),(-.006,.461,.251),(.063,.44,.238),(.12,.379,.21),(.143,.281,.195),(.171,.209,.187),(.163,.13,.133)]
    lathe('Pullover',profile,tee,base,n=54,subs=1,fac=fl)
    path=[(.215*sin(a),-.192*cos(a),.147-.067*max(0,cos(a))**2) for a in np.linspace(0,tau,53)[:-1]]
    curve('Ribbed collar',path,.037,cream if g else trim,base,cyclic=True,res=4)
    curve('Collar seam',[(x*1.081,y*1.09,z-.03) for x,y,z in path],.009,trim if g else cream,base,cyclic=True)
    if g:
        ocean=cotton('Duck egg denim','22868b',.18);seam=cotton('Washed edges','39a4a4',.13)
        brass=mat('Overall clips','ee982e',.336,metal=.62)
        lathe('Denim waist',[(-1.43,.463,.361),(-1.0,.461,.357),(-.89,.458,.354),(-.824,.447,.35),(-.796,.429,.331)],ocean,base,n=44,subs=1)
        def bib(t,u):
            w=.414-.102*ease(u,.12,.92)
            return (t*w,-.386+.103*t*t+.061*u-.016*(1-t*t)*sin(pi*u),-.892+.721*u-.018*(1-t*t)*u)
        n=23;h=12
        o=mesh('Overalls', [bib(i*2/(n-1)-1,j/(h-1)) for j in range(h) for i in range(n)],grid(n,h),ocean,base,subs=1)
        mod=o.modifiers.new('Bound edge','SOLIDIFY');mod.thickness=.019
        for side in [-1,1]:
            band=cat([(side*.251,-.337,-.257),(side*.269,-.313,-.08),(side*.291,-.234,.016),(side*.300,-.155,.103),(side*.305,-.038,.146),(side*.307,.107,.126),(side*.29,.216,.03),(side*.245,.269,-.19),(side*.215,.316,-.44)],5)
            tube,fr=sweep('Strap',band,.085,.018,ocean,base,hint=(1,0,0),n=14,subs=1)
            # The wide axis stays parallel to the seam.
            for i in range(len(fr)):
                pt,xx,yy=fr[i];ed=V((1,0,0));sideN=(band[min(i+1,len(fr)-1)]-band[max(i-1,0)]).normalized().cross(ed).normalized()
                for j in range(14):
                    a=tau*j/14;tube.data.vertices[i*14+j].co=pt+ed*(.088*cos(a))+sideN*(.022*sin(a))
            for sign in [-1,1]:
                stitch('Shoulder seam',[(q.x+sign*.06,q.y-.018,q.z+.011) for q in band[:21]],stit,base,gap=.036)
            x=side*.257
            ball('Brass button',(x,-.362,-.174),(.055,.018,.056),brass,base,n=26)
            torus('Button rim',(x,-.376,-.174),.047,.0062,brass,base,(pi/2,0,0))
            for i in [-1,1]:ball('Strap • eye',(x+i*.012,-.379,-.174),(.006,.003,.006),ink,base,n=10)
            strip=[bib(side*.955,t) for t in np.linspace(.09,.98,18)]
            stitch('Bib stitch',[(x,y-.017,z) for x,y,z in strip],stit,base)
        line=[bib(t,1) for t in np.linspace(-1,1,24)]
        curve('Top seam',line,.009, seam,base)
        stitch('Top seam stitches',[(x,y-.012,z-.023) for x,y,z in line],stit,base)
        pocket=[(-.214,-.337,-.366),(-.212,-.346,-.616),(-.185,-.346,-.688),(0,-.383,-.754),(.183,-.346,-.688),(.212,-.346,-.616),(.214,-.337,-.366),(0,-.377,-.366)]
        pocket=[(x,y-.051,z) for x,y,z in pocket]
        cloth_panel('Pocket',pocket,(0,-1,0),seam,base)
        stitch('Sewn patch',[(x*.92,y-.011,z+.009) for x,y,z in pocket[:7]],stit,base)
        curve('Hem',cat([pocket[0],pocket[-1],pocket[-2]],7),.012,ocean,base)
        for i in range(6):
            a=i*pi/3
            ball('Embroidered petal',(.11+sin(a)*.048,-.425,-.51+cos(a)*.048),(.026,.009,.044),cream,base,rot=(0,a,0),n=14)
        ball('Saffron',(.11,-.438,-.51),(.041,.012,.041),stit,base,n=16)
    else:
        # A stitched sailboat, repeated by the small painting on the wall.
        def flag(poly,material):
            # Flat cut-and-sew pieces conform to the barrel of the shirt.
            def vertex(x,z):
                ry=lerp(.283,.311,ease(-z,.115,.327))
                return (x,-ry*sqrt(1-(x/.433)**2)-.009,z)
            if len(poly)==3:poly=[poly[0],poly[1],poly[2],poly[2]]
            a,b,c,d=map(V,poly);n=9;v=[]
            for j in range(n):
                for i in range(n):
                    q=a.lerp(b,i/(n-1)).lerp(d.lerp(c,i/(n-1)),j/(n-1))
                    v.append(vertex(q.x,q.y))
            return mesh('Appliqué',v,grid(n,n),material,base)
        vermilion=cotton('Flag red','dd4938')
        flag([(-.202,-.368),(.18,-.368),(.12,-.44),(-.121,-.44)],trim)
        flag([(-.021,-.113),(-.021,-.346),(-.193,-.346)],cream)
        flag([(.008,-.075),(.175,-.346),(.008,-.346)],cream)
        flag([(.006,-.097),(-.102,-.116),(.006,-.143)],vermilion)
        curve('Sailing',[(x,-.321+.83*x*x,-.478+.013*sin(x*42)) for x in np.linspace(-.255,.255,35)],.008,cream,base)
    # Chairs with turned caps and slightly curved backs.
    c=group('Bentwood seat',r.root,(0,.67,0))
    wood=mat('Maple','b36e43',.37)
    for s in [-1,1]:
        rod('Rail',(s*.60,0,-2.8),(s*.60,0,.92 if g else .78),.058,.063,wood,c,bev=.019)
        ball('Finial',(s*.60,0,.92 if g else .78),.063,wood,c,n=18)
    box('Seat back',(0,.029,.668 if g else .481),(1.23,.10,.31),wood,c,r=.046)
    box('Seat',(0,-.45,-.888),(1.43,1.15,.13),wood,c,r=.063)
