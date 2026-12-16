from pathlib import Path
import yaml,math
# Unity receive gain and a lumped clutter loss. No fading distribution.
p=yaml.safe_load((Path(__file__).resolve().parents[1]/'design/params.yaml').read_text())
r=p['radio']
loss=r['fspl_constant']+20*math.log10(r['mhz']*p['requirements']['range_m']/1000)
print(f"Path loss {loss:.1f} dB, margin {r['tx_dbm']-loss-r['clutter_db']-r['threshold_dbm']:.1f} dB")
