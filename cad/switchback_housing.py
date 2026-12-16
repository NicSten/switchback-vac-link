"""One printable cradle used at both ends. Other solids are fit references."""
from pathlib import Path
import yaml,cadquery as cq
root=Path(__file__).resolve().parents[1]
m=yaml.safe_load((root/'design/params.yaml').read_text())['mechanical']
l,w,t=m['board']
g,b,r,h,z=(m[k] for k in ['clearance','wall','radius','rim','base'])
L,W,H=l+2*g+b,w+2*(g+b),z+h
assert all(abs(x-y)<1e-6 for x,y in zip([L,W,H],m['overall']))
def box(size,origin):
    return cq.Workplane('XY').box(*size,centered=False).translate(origin)
def cradle():
    blank=box((L,W,H),(-g,-g-b,0)).edges('|Z').fillet(r)
    pocket=box((l+2*g+b,w+2*g,h),(-g-b,-g,z))
    return blank.cut(pocket)
def pads():
    a,d,k=m['pad']
    return cq.Workplane('XY').pushPoints([(x,w/2) for x in m['pad_centers']]).box(a,d,k).translate((0,0,z+k/2))
def board():
    return box(m['board'],(0,0,z+m['pad'][2]))
def component(name):
    x,y,a,d,k=m[name]
    return box((a,d,k),(x-a/2,y-d/2,z+m['pad'][2]+t))
parts=dict(tray=cradle(),foam=pads(),pcb=board(),usb=component('usb'),button=component('button'),module=component('module'))
for name,part in parts.items():
    assert part.val().isValid()
    if name!='tray':
        assert parts['tray'].intersect(part).val().Volume()<1e-6
    for ext in ('step','stl'):
        cq.exporters.export(part,str(root/'cad/out'/f'{name}.{ext}'))
colors=dict(tray=[.12,.27,.39],foam=[.3,.3,.3],pcb=[.05,.52,.48],usb=[.8,.83,.85],module=[.45,.48,.53],button=[1,.48,.06])
views=[]
for name,title,elev,az in [('hero','Switchback   /   paired carriers',47,60),('front','USB entry',21,175),('rear','Antenna end',33,30),('detail','Open cradle',58,130)]:
    items=[]
    for offset in ([-m['offset'],m['offset']] if name=='hero' else [0]):
        for part,col in colors.items():
            if name=='detail' and part not in ('tray','foam'):continue
            if part=='tray' and offset>0:col=[.93,.38,.09]
            items.append(dict(stl='cad/out/'+part+'.stl',color=col,offset=[0,offset,0]))
    views.append(dict(out='assets/housing_'+name+'.png',title=title,subtitle='Deft Works Designs   /   simplified board envelopes',size=[1000,700],zoom=.81,azim=az,elev=elev,parts=items))
(root/'cad/render.yaml').write_text(yaml.safe_dump(dict(views=views)))
