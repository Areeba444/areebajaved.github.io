# The project scenes and the ones after them: wide pictures, and upright ones (name + p) for phones.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from shop import *
TALL.update({f's{k}': (1000, -640, 900, 1953) for k in range(2, 10)})
if __name__ == '__main__':
    for n in sys.argv[2:]:
        q, p, b = sys.argv[1], n.endswith('p'), n[:2]; reset(); globals()[b](p); her(); rig(); (view(*TALL[b]) if p else None); size = (1920, 1080) if not p else (1080, round(1080*1953/900)); print(n, 'built', flush=True)
        if q != 'map': render(f'{HERE}/out/{n}{"-d" if q == "draft" else ""}.png', *((size[0]//2, size[1]//2, 10) if q == 'draft' else (*size, 26)), exposure=EXPO[b])
        if q != 'draft': maps(n, p)
