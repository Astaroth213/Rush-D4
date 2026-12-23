"""Limpa os textos do jogo para a dica do mouse e calcula os números que forem constantes.

- {SF_n}, [ ... |fmt|]     -> fórmulas do poder (ptScriptFormulas). Constantes viram número;
                              as que dependem de nível, tabela ou modificador viram "#".
- Affix."Static Value n"   -> valores do afixo (arStaticValues), usados nos bônus de conjunto.
- {Cooldown Time}          -> tCooldownTime do poder.
- {payload:...}            -> dano (depende do nível e da arma): "#".
"""
import re

VIRGULA = {'ptBR'}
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
        self.base = True

    def sf(self, n, depth=0):
        if n in self.memo: return self.memo[n]
        if depth > 12 or n not in self.f: return None
        self.memo[n] = None
        v = self.expr(self.f[n], depth + 1)
        self.memo[n] = v
        return v

    def expr(self, s, depth=0):
        if s is None: return None
        s = re.sub(r'[{}]', '', s).strip()
        if not s: return None
        try:
            return _Avalia(self, s, depth).run()
        except Exception:
            return None

# Avalia as fórmulas do jogo com a habilidade "pura": sem modificadores (Mod.*),
# sem itens/glifos equipados e sem bônus. O que depende de nível, tabela ou
# atributo do personagem continua desconhecido (None -> "#").
_PRE = [
    (r'PowerTag\.[\w]+\."[^"]*"', ' _U '),
    (r'Affix\.[\w]+\."[^"]*"', ' _U '),
    (r'SNO\.[\w.]+', ' 0 '),
]
_TOK = re.compile(r'\s*(\d+\.\d*|\.\d+|\d+|Affix\."Static Value \d+"|[A-Za-z_][\w.#]*|<=|>=|==|!=|&&|\|\||[?:(),+\-*/<>!])')
class _Avalia:
    def __init__(self, ctx, s, depth):
        self.ctx, self.depth = ctx, depth
        for a, b in _PRE: s = re.sub(a, b, s)
        self.t, p = [], 0
        while p < len(s):
            m = _TOK.match(s, p)
            if not m:
                if s[p:].strip() == '': break
                raise ValueError(s[p:])
            self.t.append(m.group(1)); p = m.end()
        self.i = 0
    def pk(self): return self.t[self.i] if self.i < len(self.t) else None
    def nx(self): v = self.pk(); self.i += 1; return v
    def run(self):
        self.padrao = False
        v = self.tern()
        if self.i != len(self.t): raise ValueError('sobra')
        if v == 0 and self.padrao: return None   # zero só porque supus item/bônus ausente
        return None if v is None else float(v)
    def tern(self):
        i0 = self.i
        c = self.orx()
        if self.pk() == '?':
            # "5 + Mod.X ? a : b": a ordem das operações no jogo é ambígua -> não arrisca
            nv, amb = 0, False
            for t in self.t[i0:self.i]:
                if t == '(': nv += 1
                elif t == ')': nv -= 1
                elif nv == 0 and t in ('+', '-', '*', '/'): amb = True
            if amb: c = None
            self.nx(); a = self.tern()
            if self.nx() != ':': raise ValueError(':')
            b = self.tern()
            if c is None: return a if a == b and not amb else None
            return a if c else b
        return c
    def orx(self):
        v = self.andx()
        while self.pk() == '||':
            self.nx(); w = self.andx()
            v = 1.0 if (v or w) else (None if v is None or w is None else 0.0)
        return v
    def andx(self):
        v = self.cmp()
        while self.pk() == '&&':
            self.nx(); w = self.cmp()
            v = 0.0 if (v == 0 or w == 0) else (None if v is None or w is None else 1.0)
        return v
    def cmp(self):
        v = self.add()
        while self.pk() in ('<', '>', '<=', '>=', '==', '!='):
            o = self.nx(); w = self.add()
            v = None if v is None or w is None else float({'<': v < w, '>': v > w, '<=': v <= w, '>=': v >= w, '==': v == w, '!=': v != w}[o])
        return v
    def add(self):
        v = self.mul()
        while self.pk() in ('+', '-'):
            o = self.nx(); w = self.mul()
            v = None if v is None or w is None else (v + w if o == '+' else v - w)
        return v
    def mul(self):
        v = self.un()
        while self.pk() in ('*', '/'):
            o = self.nx(); w = self.un()
            if o == '*': v = 0.0 if (v == 0 or w == 0) and None not in (v, w) else (None if v is None or w is None else v * w)
            else: v = None if v is None or w is None or w == 0 else v / w
        return v
    def un(self):
        t = self.pk()
        if t == '-': self.nx(); v = self.un(); return None if v is None else -v
        if t == '+': self.nx(); return self.un()
        if t == '!': self.nx(); v = self.un(); return None if v is None else float(not v)
        return self.at()
    def args(self):
        a = []
        if self.pk() == ')': self.nx(); return a
        while True:
            a.append(self.tern()); t = self.nx()
            if t == ')': return a
            if t != ',': raise ValueError(',')
    def at(self):
        t = self.nx()
        if t is None: raise ValueError('fim')
        if t == '(':
            v = self.tern()
            if self.nx() != ')': raise ValueError(')')
            return v
        if re.fullmatch(r'\d+\.\d*|\.\d+|\d+', t): return float(t)
        m = re.fullmatch(r'Affix\."Static Value (\d+)"', t)
        if m:
            k = int(m.group(1)); st = self.ctx.static
            return float(st[k]) if k < len(st) and st[k] is not None else None
        if self.pk() == '(':
            self.nx(); a = self.args(); f = t.lower()
            if f in ('min', 'max') and a and None not in a: return float(min(a) if f == 'min' else max(a))
            if f in ('affixisequipped', 'paragonglyphaffixisactive', 'hasbuff', 'powerisequipped', 'hastag'): return 0.0
            return None
        m = re.fullmatch(r'SF_(\d+)', t)
        if m: return self.ctx.sf(int(m.group(1)), self.depth)
        if t == '_U': return None
        if t.startswith('Mod.'): return 0.0 if self.ctx.base else None
        if t.startswith('Affix_Value') or 'Bonus' in t: self.padrao = True; return 0.0
        return None

def _py(v):
    return 'None' if v is None else repr(float(v))

def _fmt(v, f):
    if v is None: return '#'
    f = re.sub(r'^\d+', '', (f or '').strip())   # "1%" = 1 casa decimal + %
    n = _num(v)
    if f in ('x%', '%x'): return f'{n}%[x]'
    if f == '+%': return f'+{n}%'
    if f == '%': return f'{n}%'
    if f.startswith('+'): return f'+{n}'
    return n

def limpar(t, ctx=None, base=True):
    """base=True: texto da habilidade sem modificadores (Mod.* = 0).
    base=False: texto de um modificador; aí não dá para saber quais Mod.* valem, então ficam "#"."""
    if not t: return ''
    ctx = ctx or Ctx()
    if ctx.base != base: ctx.base = base; ctx.memo = {}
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
