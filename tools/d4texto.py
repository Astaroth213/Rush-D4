"""Limpa os textos do jogo para a dica do mouse e calcula os números que forem constantes.

- {SF_n}, [ ... |fmt|]     -> fórmulas do poder (ptScriptFormulas). Constantes viram número;
                              as que dependem de nível, tabela ou modificador viram "#".
- Affix."Static Value n"   -> valores do afixo (arStaticValues), usados nos bônus de conjunto.
- {Cooldown Time}          -> tCooldownTime do poder.
- {payload:...}            -> dano (depende do nível e da arma): "#".
"""
import re

VIRGULA = {'deDE', 'esES', 'esMX', 'frFR', 'itIT', 'plPL', 'ptBR', 'ruRU', 'trTR'}
_DEC = ['.']
def _num(v):
    if v is None: return '#'
    if abs(v - round(v)) < 1e-6: return str(int(round(v)))
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return s.replace('.', _DEC[0])

def idioma(lang):
    _DEC[0] = ',' if lang in VIRGULA else '.'

class Ctx:
    def __init__(self, pow_json=None, static=None):
        self.f = {}
        if pow_json:
            for i, x in enumerate(pow_json.get('ptScriptFormulas') or []):
                self.f[i] = ((x.get('tFormula') or {}).get('value') or '').strip()
        self.static = static or []
        cd = ((pow_json or {}).get('tCooldownTime') or {}).get('value')
        self.cd = cd
        self.memo = {}

    def sf(self, n, depth=0):
        if n in self.memo: return self.memo[n]
        if depth > 12 or n not in self.f: return None
        self.memo[n] = None
        v = self.expr(self.f[n], depth + 1)
        self.memo[n] = v
        return v

    def expr(self, s, depth=0):
        if s is None: return None
        s = s.strip()
        if not s: return None
        s = re.sub(r'\{?SF_(\d+)\}?', lambda m: _py(self.sf(int(m.group(1)), depth)), s)
        s = re.sub(r'Affix\."Static Value (\d+)"', lambda m: _py(self.static[int(m.group(1))] if int(m.group(1)) < len(self.static) else None), s)
        if 'None' in s or '?' in s: return None
        if not re.fullmatch(r'[0-9.+\-*/() eE]+', s): return None
        try:
            v = eval(s, {'__builtins__': {}}, {})
            return float(v)
        except Exception:
            return None

def _py(v):
    return 'None' if v is None else repr(float(v))

def _fmt(v, f):
    if v is None: return '#'
    f = (f or '').strip()
    n = _num(v)
    if f == 'x%': return f'{n}%[x]'
    if f == '+%': return f'+{n}%'
    if f == '%': return f'{n}%'
    if f.startswith('+'): return f'+{n}'
    return n

def limpar(t, ctx=None):
    if not t: return ''
    ctx = ctx or Ctx()
    t = t.replace('\r', '')
    t = re.sub(r'\{if:[^}]*\}.*?\{/if\}', '', t, flags=re.S)
    t = re.sub(r'\{icon:[^}]*\}', '•', t)
    t = re.sub(r'\[[A-Za-z]{1,4}\]', '', t)            # marcas de gênero/plural, ex.: [m] [fp]
    # [expressão|formato|]
    def br(m):
        body = m.group(1)
        parts = body.split('|')
        return _fmt(ctx.expr(parts[0]), parts[1] if len(parts) > 1 else '')
    t = re.sub(r'\[([^\]]*)\]', br, t)
    t = re.sub(r'\{SF_(\d+)\}', lambda m: _num(ctx.sf(int(m.group(1)))), t)
    t = re.sub(r'\{Cooldown Time\}', lambda m: _num(ctx.expr(ctx.cd)) if ctx.cd else '#', t)
    t = re.sub(r'\{(payload|dot|Combat|Buff|Script|Mod|Power|Attribute)[^}]*\}', '#', t)
    t = re.sub(r'\|\d*([^:|;]+):([^;]+);', r'\2', t)      # |4second:seconds; -> seconds
    t = re.sub(r'\{/?(c|u|b|i)[^}]*\}', '', t)
    t = re.sub(r'\{[^}]*\}', '#', t)
    t = re.sub(r'#(\s*#)+', '#', t)
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r'\n\s*\n+', '\n', t).strip()
    return t[:900]
