from pathlib import Path as P
import json
s=P('template.html').read_text().replace('WEIGHTS',P('weights.json').read_text()).replace('EVALDATA',P('evaluation.json').read_text()).replace('FRAGDATA',json.dumps(P('material.frag').read_text()))
P('Open.html').write_text(s)
