"""Generate a presentation and machine-readable trace using the real receiver core."""
import subprocess as sp, sys, yaml, tempfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from matplotlib import font_manager
root=Path(__file__).resolve().parents[1]
a=root/'assets'
p=yaml.safe_load((root/'design/params.yaml').read_text())
s=p['simulation']
sp.run([sys.executable,root/'firmware/config.py'],check=True)
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'trace'
    sp.run(['g++','-std=c++17','-I'+str(root/'firmware/link/src'),root/'sim/trace.cpp','-o',exe],check=True)
    (a/'trace.csv').write_bytes(sp.check_output([exe]))
data=np.loadtxt(a/'trace.csv',delimiter=',',skiprows=1,dtype=int)
times=data[:,0]
edges=times[1:][np.diff(data[:,3])!=0]
print('Demand edges (ms)',edges)
q=p['requirements']
assert len(edges)==6 and edges[3]==s['loss_ms']-q['poll_ms']+q['timeout_ms']
assert not data[(times>=s['recover_ms'])&(times<s['third_ms']),3].any()
assert all(0<=t-s[k]<=q['response_ms'] for t,k in zip(np.delete(edges,3),['press_ms','release_ms','second_ms','third_ms','final_ms']))
def font(n):
    return ImageFont.truetype(font_manager.findfont('DejaVu Sans'),n)
navy='#102435'
mint='#64e2ba'
amber='#ffc462'
white='#eff9f7'
base=Image.new('RGB',(900,450),navy)
d=ImageDraw.Draw(base)
def label(x,y,v,n=17,c=white):
    d.text((x,y),v,font=font(n),fill=c)
label(36,25,'SWITCHBACK   /   ESP32',19,mint)
label(663,27,'SIMULATED   •   ms',16)
def px(t):return int(172+t*684/s['duration_ms'])
d.rectangle((px(s['loss_ms']),225,px(s['recover_ms']),401),'#523f36')
for i,title in enumerate(['Hold','Demand LED','Remote LED']):
    y=262+i*58
    label(34,y-25,title)
    d.line((172,y,856,y),'#456070')
    d.line([(px(t),y-26*row[[1,3,4][i]]) for t,row in zip(times,data)],mint if i!=1 else amber,3)
for t in range(0,s['duration_ms']+1,1000):label(px(t)-8,410,str(t),14)
label(px(s['loss_ms'])+8,203,'Radio loss',14,amber)
base.crop((0,198,900,450)).save(a/'performance.png')
frames=[]
for t,h,l,o,f in data[times%s['frame_ms']==0]:
    im=base.copy()
    d=ImageDraw.Draw(im)
    label(35,65,'Link interrupted' if l else 'Release to rearm' if s['recover_ms']<=t<s['rearm_ms'] else 'Control link active',32)
    for x,v,b in [(36,'HELD' if h else 'RELEASED',h),(317,'DEMAND ON' if o else 'DEMAND OFF',o),(602,'ON REPORTED' if f else 'NO ON REPORT',f)]:
        d.rounded_rectangle((x,131,x+247,183),10,fill=mint if b else '#254258')
        label(x+22,146,v,17,navy if b else white)
    label(750,71,f'{t:04d}',26,amber)
    d.line((px(t),225,px(t),399),white,2)
    frames.append(im)
frames[s['loss_ms']//s['frame_ms']].save(a/'frame.png')
frames[0].save(a/'demo.gif',save_all=True,append_images=frames[1:],duration=s['frame_ms'],loop=0)
if '--quick' not in sys.argv:
    sp.run(['ffmpeg','-loglevel','error','-y','-i',a/'demo.gif','-pix_fmt','yuv420p',a/'demo.mp4'],check=True)
