from pathlib import Path
import yaml
root=Path(__file__).resolve().parents[1]
p=yaml.safe_load((root/'design/params.yaml').read_text())
out=root/'firmware/link/src/settings.h'
out.write_text('#pragma once\n'+''.join(f'constexpr unsigned {k.upper() if k!="button" else "BUTTON_PIN"}={v};\n'
    for section in ('requirements','board','simulation','radio','protocol')
    for k,v in p[section].items() if type(v)==int))
