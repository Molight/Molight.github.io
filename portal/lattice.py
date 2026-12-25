from math import sin,cos
def wave():
 # Decorative section through a smooth mesh, separate from the research figures.
 svg=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 360" preserveAspectRatio="none">
 <defs><linearGradient id="light">
 <stop stop-color="#417fbd"/><stop offset=".18" stop-color="#8aceff"/>
 <stop offset=".5" stop-color="#376dad"/><stop offset=".83" stop-color="#8aceff"/>
 <stop offset="1" stop-color="#4384c9"/></linearGradient></defs>''']
 def point(i,j):
  t=j/25
  x=50*i+96*t*sin(i*.2+.6)
  y=128+210*t+73*sin(.006*x-2.8*t+2.6)+33*sin(.009*x+1.4*t+.4)
  return f'{x:.1f},{y:.1f}'
 svg.append('<g fill="none" stroke="url(#light)">')
 for j in range(26):
  pts=' '.join(point(i/4,j) for i in range(-12,141))
  svg.append(f'<polyline opacity="{.44-.014*j:.3f}" points="{pts}"/>')
 svg.append('</g><g fill="none" stroke="#70b7fb" stroke-opacity=".13">')
 for i in range(-2,35):
  pts=' '.join(point(i,j) for j in range(26))
  svg.append(f'<polyline points="{pts}"/>')
 svg.append('</g><g fill="#a2d9ff">')
 for j in range(0,26,3):
  for i in range(-2,35,2):
   x,y=point(i,j).split(',')
   svg.append(f'<circle cx="{x}" cy="{y}" r="1.7" opacity="{.85-.028*j:.3f}"/>')
 return ''.join(svg)+'</g></svg>'

def draw():
 s=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 740 530"><defs>
 <radialGradient id="fog"><stop stop-color="#2564a4" stop-opacity=".52"/><stop offset="1" stop-color="#0a1a30" stop-opacity="0"/></radialGradient>
 <radialGradient id="b" cx=".28" cy=".24" r=".8"><stop stop-color="white"/><stop offset=".32" stop-color="#a6dbff"/><stop offset=".79" stop-color="#397fb7"/><stop offset="1" stop-color="#154574"/></radialGradient>
 <radialGradient id="g" cx=".3" cy=".25" r=".75"><stop stop-color="#fffad6"/><stop offset=".55" stop-color="#ffba66"/><stop offset="1" stop-color="#b55127"/></radialGradient></defs><ellipse cx="370" cy="270" rx="370" ry="265" fill="url(#fog)"/>''']
 def point(i,j,k):
  u=i-5+(.48 if k>1 else 0)
  v=j-3
  return 355+39*u+37*v,265-14*u+19*v-44*(k-1.5)+17*sin(u*.56+v*.28)
 for j in range(7):
  for i in range(10,-1,-1):
   for k in range(4):
    x,y=point(i,j,k)
    gold=k==2 and j==3
    alpha=round(.35+.08*j+.05*k,2)
    for a,b,c in [(i-1,j,k),(i,j+1,k),(i,j,k+1)]:
     if a<0 or b>6 or c>3:continue
     X,Y=point(a,b,c)
     color='#ffbf78' if gold and a<i else '#91cfff'
     s.append(f'<path d="M{x:.1f} {y:.1f}L{X:.1f} {Y:.1f}" stroke="{color}" stroke-opacity="{.82 if color=="#ffbf78" else alpha*.59}"/>')
    r=5.2+j*.61 if not gold else 10
    s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#{ "g" if gold else "b"})" opacity="{1 if gold else alpha}"/>')
 return ''.join(s)+'</svg>'
