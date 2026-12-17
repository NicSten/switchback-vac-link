"""One printable cradle used at both ends. Other solids are fit references.

Also measures every `fits` space in design/params.yaml from these solids, writes
cad/out/fits.json and stops if params.yaml disagrees with the model (standard v2)."""
import json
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
def blank():
    return box((L,W,H),(-g,-g-b,0)).edges('|Z').fillet(r)
def cradle():
    pocket=box((l+2*g+b,w+2*g,h),(-g-b,-g,z))
    return blank().cut(pocket)
def pads():
    a,d,k=m['pad']
    return cq.Workplane('XY').pushPoints([(x,w/2) for x in m['pad_centers']]).box(a,d,k).translate((0,0,z+k/2))
def board():
    return box(m['board'],(0,0,z+m['pad'][2]))
def component(name):
    x,y,a,d,k=m[name]
    return box((a,d,k),(x-a/2,y-d/2,z+m['pad'][2]+t))
parts=dict(tray=cradle(),foam=pads(),pcb=board(),usb=component('usb'),button=component('button'),module=component('module'))
def bb(part):
    return part.val().BoundingBox()
def measure_fits():
    """Each space in params.yaml fits, measured from the solids above (mm, 3 decimals)."""
    void=bb(blank().cut(parts['tray']))  # the open pocket: open USB edge to closed wall, floor to rim
    pcb,btn=bb(parts['pcb']),bb(parts['button'])
    pads=sorted(s.Center().x for s in parts['foam'].solids().vals())
    cy=(btn.ymin+btn.ymax)/2
    spaces={
        'PCB length to open end':void.xlen,             # tray open edge x=-g to closed wall
        'PCB width':void.ylen,                          # pocket side wall to side wall
        'PCB and foam under rim':void.zlen,             # floor top to rim top
        'USB overmold at open end':void.ylen,           # pocket mouth width at x=-g
        'Pad width on board':pcb.ylen,                  # board outline width
        'Pad length between centers':pads[-1]-pads[0],  # pad centre to centre
        'Antenna module width':pcb.ylen,                # board outline width under the module
        'Button width from nearest side':2*min(cy-pcb.ymin,pcb.ymax-cy),  # window centred on SW1
    }
    return {k:round(v,3) for k,v in spaces.items()}
for name,part in parts.items():
    assert part.val().isValid()
    if name!='tray':
        assert parts['tray'].intersect(part).val().Volume()<1e-6
    for ext in ('step','stl'):
        cq.exporters.export(part,str(root/'cad/out'/f'{name}.{ext}'))
measured=measure_fits()
(root/'cad/out/fits.json').write_text(json.dumps(measured,indent=1,sort_keys=True)+'\n')
fits={f['name']:f for f in yaml.safe_load((root/'design/params.yaml').read_text())['fits']}
assert set(fits)==set(measured),f'fits in params.yaml and the CAD measurement differ: {set(fits)^set(measured)}'
for k,v in measured.items():
    assert abs(fits[k]['space_mm']-v)<0.005,f'{k}: params.yaml says {fits[k]["space_mm"]} mm, CAD measures {v} mm'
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
