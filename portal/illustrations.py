"""Original research direction schematics.
Coordinates of schematic illustrations are illustrative, not atomic configurations.
"""
from math import sin, cos, pi, hypot
from random import Random

DEFS = '''<defs>
<linearGradient id="ground" x2=".94" y2="1"><stop stop-color="#102f4c"/><stop offset="1" stop-color="#071427"/></linearGradient>
<radialGradient id="blue" cx=".32" cy=".24" r=".8"><stop stop-color="#f9ffff"/><stop offset=".28" stop-color="#b7dffd"/><stop offset=".6" stop-color="#5286bf"/><stop offset=".94" stop-color="#173e69"/><stop offset="1" stop-color="#729dc9"/></radialGradient>
<radialGradient id="amber" cx=".29" cy=".25" r=".8"><stop stop-color="#fffbdd"/><stop offset=".45" stop-color="#ffbe63"/><stop offset=".93" stop-color="#bb5019"/><stop offset="1" stop-color="#ffb95c"/></radialGradient>
<radialGradient id="glass" cx=".37" cy=".27" r=".8"><stop stop-color="#ade7ff" stop-opacity=".16"/><stop offset=".71" stop-color="#428bbd" stop-opacity=".1"/><stop offset="1" stop-color="#61d6ff" stop-opacity=".4"/></radialGradient>
<pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="10" cy="10" r=".8" fill="#aad6ff" opacity=".18"/></pattern>
<marker id="arrow" markerWidth="6" markerHeight="6" orient="auto" refX="5" refY="3"><path d="M0 0 6 3 0 6Z" fill="#ffbb60"/></marker>
</defs>'''
def point(p):
    return f'{p[0]:.1f},{p[1]:.1f}'
def lines(ps, color='#92cfff', w=1, opacity=1, extra=''):
    return f'<polyline points="{" ".join(map(point,ps))}" fill="none" stroke="{color}" stroke-width="{w}" opacity="{opacity}" {extra}/>'
def dot(p,r,fill='url(#blue)',extra=''):
    return f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{fill}" {extra}/>'
def label(x,y,s,sz=17,c='#c9e5ff',anchor='middle'):
    return f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}" text-anchor="{anchor}">{s}</text>'
def atoms(zh):
    # A sketch of square network segments viewed along an oblique projection.
    def xy(i,j):
        return 260+31*i-21*j,166+10*i+16*j
    grid=range(-6,7)
    picture=[]
    for i in grid:
        for j in grid:
            for a,b in ((i+1,j),(i,j+1)):
                if a>6 or b>6: continue
                hot=(j if b==j else i)%4==0
                picture.append(lines([xy(i,j),xy(a,b)],'#ffb159' if hot else '#93c5f3',2 if hot else 1,.9 if hot else .3))
    for i in grid:
        for j in grid:
            hot=i%4==0 or j%4==0
            picture.append(dot(xy(i,j),11 if i%4==j%4==0 else 8,'url(#amber)' if hot else 'url(#blue)'))
    return ''.join(picture)
def methods(zh):
    # A bowed dislocation segment between two fixed obstacles on a slip plane.
    def xy(i,j):return (260+14*i+7.4*j,169-2.6*i+7.6*j)
    p=[]
    for i in range(-13,14):
        p.append(lines([xy(i,-11),xy(i,11)],opacity=.3))
    for j in range(-11,12):
        p.append(lines([xy(-13,j),xy(13,j)],opacity=.3))
    for j in range(-10,11,2):
        for i in range(-12,13,2):
            p.append(dot(xy(i,j),2.7,'#7eb1db'))
    def bend(t,h):return xy(t,4-h*(1-(t/9)**2))
    for h in (0,5,10):
        p.append(lines([bend(i/4,h) for i in range(-36,37)],'#d5edff',1.6,.74,'stroke-dasharray="5 5"'))
    p.append(lines([bend(i/4,14) for i in range(-36,37)],'#ffb65a',3.6))
    for t in (-9,9):
        p.append(dot(bend(t,0),24,'url(#glass)','stroke="#8edcff"'))
        p.append(dot(bend(t,0),14,'url(#amber)'))
    for t in (-4,0,4):
        p.append(lines([bend(t,2),bend(t,11)],'#ffbb60',2.1,1,'marker-end="url(#arrow)"'))
    return ''.join(p)
def potentials(zh):
    p=[dot((260,166),134,'url(#glass)','stroke="#97d9ff" stroke-dasharray="4 5"'),
       '<ellipse cx="260" cy="166" rx="134" ry="45" fill="none" stroke="#7ebae2" stroke-dasharray="4 4" transform="rotate(-22 260 166)"/>']
    for x,y,r in [(65,115,7),(90,240,9),(436,48,6),(476,190,9),(482,298,7),(124,49,6)]:
        p.append(dot((x,y),r,'url(#blue)','opacity=".5"'))
    center=(260,166)
    pts=[(181,109,10),(279,81,14),(311,222,14),(172,199,14),(236,260,11),(348,123,10),(364,187,9),(228,117,8)]
    for x,y,r in pts:
        p.append(lines([center,(x,y)],w=2,opacity=.66))
    for x,y,r in pts:
        p.append(dot((x,y),r))
    p.append(dot(center,20,'url(#amber)'))
    p.append(lines([(268,157),(310,111)],'#ffbb60',2.6,1,'marker-end="url(#arrow)"'))
    p.append(label(309,94,'F',18,'#ffbb60'))
    p.append(lines([(360,256),(391,277),(452,277)],'#97d9ff',1.2))
    p.append(label(427,266,'截断半径' if zh else 'Cutoff',19))
    return ''.join(p)
def experiments(zh):
    # Voronoi grains clipped by the bisectors to their neighbors.
    rng=Random(23)
    seeds=[(i*90+rng.uniform(7,86),j*78+rng.uniform(7,75)) for i in range(6) for j in range(5)]
    fills=['#12385c','#12324d','#235579','#1d476a','#346589','#173f67']
    p=[]
    for k,(x,y) in enumerate(seeds):
        poly=[(0,0),(520,0),(520,332),(0,332)]
        for a,b in seeds:
            if (a,b)==(x,y):continue
            def side(pt):return (pt[0]-(x+a)/2)*(a-x)+(pt[1]-(y+b)/2)*(b-y)
            new=[]
            for u,v in zip(poly,poly[1:]+poly[:1]):
                m,n=side(u),side(v)
                if m<=0:new.append(u)
                if (m<=0)!=(n<=0):
                    t=m/(m-n)
                    new.append((u[0]+t*(v[0]-u[0]),u[1]+t*(v[1]-u[1])))
            poly=new
        selected=k in (6,8,11,12,17,21,23)
        pts=' '.join(map(point,poly))
        p.append(f'<polygon points="{pts}" fill="{rng.choice(fills)}" stroke="#8fbfdf" stroke-width="1.1"/>')
        if selected:
            angle=rng.choice([-55,-40,30,44])
            p.append(f'<clipPath id="g{k}"><polygon points="{pts}"/></clipPath><g clip-path="url(#g{k})"><g transform="translate({x:.1f} {y:.1f}) rotate({angle})">')
            for h in range(-38,47,12):
                p.append(f'<path d="M-85 {h}l88 -4 80 6 -84 3Z" fill="#ffb65a" opacity=".92"/>')
            p.append('</g></g>')
    return ''.join(p)
def ai(zh):
    # Hypothetical feature space. No measured or fitted material data.
    rng=Random(614)
    p=[]
    peaks=[(160,107,112,61,-23),(342,209,144,87,-22),(429,53,59,36,16)]
    for x,y,w,h,angle in peaks:
        for i in range(8):
            f=1-i*.115
            pts=[]
            for j in range(101):
                t=pi*j/50
                k=1+.16*sin(3*t+.4)+.07*cos(2*t)
                pts.append((k*w*cos(t)*f,k*h*sin(t)*f))
            p.append(f'<polygon points="{" ".join(map(point,pts))}" transform="translate({x} {y}) rotate({angle})" fill="#298bc9" fill-opacity=".1" stroke="#80cbff" stroke-opacity=".5" stroke-width=".85"/>')
    for _ in range(68):
        a,b=rng.randint(26,496),rng.randint(32,307)
        if hypot(a-335,b-199)>38 and not (a>378 and 95<b<140):
            p.append(dot((a,b),3.7,'#b7e2ff' if rng.random()<.35 else '#102442','stroke="#b7e2ff" stroke-width="1.2"'))
    p+=[dot((335,199),r,'none','stroke="#ffb65a" stroke-dasharray="4 3"') for r in (20,32)]
    p.append(dot((335,199),9,'url(#amber)'))
    p.append(lines([(352,183),(405,130),(481,130)],'#ffbc69',1.6))
    p.append(label(438,119,'下一候选' if zh else 'Next test',19,'#ffcc8e'))
    return ''.join(p)
figures={'atoms':atoms,'methods':methods,'potentials':potentials,'experiments':experiments,'ai':ai}
def draw_figure(key,zh):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 332" font-family="Segoe UI, Arial, Microsoft YaHei, sans-serif">'
            + DEFS + '<path fill="url(#ground)" d="M0 0H520V332H0Z"/><path fill="url(#grid)" d="M0 0H520V332H0Z"/>'
            + figures[key](zh) + '</svg>')
