from pathlib import Path
import yaml,cairosvg
base=Path(__file__).resolve().parent
p=yaml.safe_load((base.parents[1]/'design/params.yaml').read_text())['board']
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="500" font-family="DejaVu Sans" fill="#133042"><rect width="100%" height="100%" fill="#f2f6fa"/>']
def label(x,y,text,size=18,color='#133042'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{text}</text>')
def line(x,y,X,Y,c):
    svg.append(f'<path d="M{x} {y} L{X} {Y}" stroke="{c}" stroke-width="3"/>')
label(30,44,'SWITCHBACK   /   USB bench connections',26)
red,grey,blue,green='#b1372a','#546474','#1267ad','#05725d'
for x,name,button,led in [(30,'REMOTE','Hold','Report'),(600,'RECEIVER','Stop','Demand')]:
    svg.append(f'<rect x="{x}" y="80" width="450" height="300" rx="16" fill="white" stroke="#acc1d0"/>')
    label(x+20,115,name+'    •    ESP32 Feather V2',21)
    label(x+20,164,'USB-C')
    for y,c,net in [(148,red,'5 V'),(179,grey,'GND')]:
        line(x+100,y,x+172,y,c)
        label(x+185,y+6,net,17,c)
    label(x+20,226,'SW1  '+button)
    label(x+20,261,'GND',16,grey)
    line(x+120,220,x+205,220,blue)
    label(x+215,226,f"GPIO{p['button']}   /   R9 pull-up",16,blue)
    label(x+20,316,f"GPIO{p['indicator']}",17,blue)
    line(x+100,309,x+162,309,blue)
    label(x+172,316,'R10 → D3   '+led,17)
    label(x+172,348,'LED return to GND',15,grey)
line(480,230,600,230,green)
label(490,215,'ESP-NOW',17,green)
for x,t,c in [(30,'Power',red),(230,'Ground',grey),(450,'Digital',blue),(670,'Radio only',green)]:
    line(x,420,x+40,420,c)
    label(x+50,426,t,17)
label(30,470,'Independent USB supplies   /   All signals onboard   /   No external relay or mains wiring',18)
src=''.join(svg)+'</svg>'
(base/'bench.svg').write_text(src)
cairosvg.svg2png(bytestring=src.encode(),write_to=str(base/'bench.png'))
