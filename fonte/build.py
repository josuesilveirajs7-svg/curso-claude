import json, re, html, sys, pathlib

BASE = pathlib.Path(__file__).parent
BOX = {
    'conceito': ('◆', 'Conceito-chave'), 'exemplo': ('▶', 'Exemplo'),
    'cuidado': ('⚠', 'Cuidado'), 'status': ('ⓘ', 'Status do recurso'),
    'dica': ('✔', 'Na prática'), 'analogia': ('≈', 'Analogia'),
}
TAGS = {'oficial': ('oficial', 'documentação oficial'),
        'prática da comunidade': ('com', 'prática da comunidade'),
        'opinião': ('op', 'opinião')}

def slug(s):
    s = s.lower()
    for a, b in zip('áàâãéêíóôõúç', 'aaaaeeiooouc'):
        s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', t)
    def g(m):
        key, _, label = m.group(1).partition('|')
        return f'<button type="button" class="g" data-g="{html.escape(key.lower())}">{label or key}</button>'
    t = re.sub(r'\{([^{}]+)\}', g, t)
    def tag(m):
        k = m.group(1)
        if k in TAGS:
            c, lab = TAGS[k]
            return f'<span class="tag {c}">{lab}</span>'
        return m.group(0)
    return re.sub(r'\[([^\]]+)\]', tag, t)

def render(lines, prompts, where):
    out, ul, i = [], [], 0
    def flush():
        if ul:
            out.append('<ul>' + ''.join(f'<li>{x}</li>' for x in ul) + '</ul>')
            ul.clear()
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('```'):
            flush(); j = i + 1; buf = []
            while not lines[j].startswith('```'):
                buf.append(lines[j]); j += 1
            out.append('<div class="code"><button type="button" class="copy">Copiar</button><pre><code>'
                       + html.escape('\n'.join(buf), quote=False) + '</code></pre></div>')
            i = j + 1; continue
        if ln.startswith('>>>'):
            flush(); title = ln[3:].strip() or 'Prompt'; j = i + 1; buf = []
            while not lines[j].startswith('<<<'):
                buf.append(lines[j]); j += 1
            txt = '\n'.join(buf)
            prompts.append({'t': title, 'p': txt, 'w': where})
            out.append(f'<div class="box prompt"><div class="bh"><span>✎ Prompt pronto · {html.escape(title)}</span>'
                       f'<button type="button" class="copy">Copiar</button></div><pre>{html.escape(txt, quote=False)}</pre></div>')
            i = j + 1; continue
        if ln.startswith('## '):
            flush(); out.append(f'<h3>{inline(ln[3:])}</h3>')
        elif ln.startswith(':'):
            flush(); k, _, rest = ln[1:].partition(' ')
            ic, lab = BOX[k]
            out.append(f'<div class="box {k}"><div class="bh"><span>{ic} {lab}</span></div><p>{inline(rest)}</p></div>')
        elif ln.startswith('- '):
            ul.append(inline(ln[2:]))
        elif ln.startswith('!v '):
            flush(); t, u = ln[3:].split('|')
            item = f'<a href="{html.escape(u)}" target="_blank" rel="noopener">▶ {html.escape(t, quote=False)}</a>'
            if out and out[-1].startswith('<div class="links">'):
                out[-1] = out[-1][:-6] + item + '</div>'
            else:
                out.append(f'<div class="links">{item}</div>')
        elif ln.strip():
            flush(); out.append(f'<p>{inline(ln)}</p>')
        i += 1
    flush()
    return ''.join(out)

def parse(path, prompts):
    tr = None; nv = None; md = None; aula = None; body = []
    def close_aula():
        nonlocal aula, body
        if aula is not None:
            gab = [l[5:] for l in body if l.startswith('gab: ')]
            body = [l for l in body if not l.startswith('gab: ')]
            aula['html'] = render(body, prompts, aula['id'])
            aula['gab'] = ''.join(f'<p>{inline(g)}</p>' for g in gab)
            aula['txt'] = re.sub(r'<[^>]+>', ' ', aula['html'])
            md['aulas'].append(aula)
        aula = None; body = []
    lines = path.read_text(encoding='utf-8').split('\n')
    mode = None
    for ln in lines:
        if ln.startswith('@trilha'):
            i, t, d, c = ln[8:].split('|')
            tr = {'id': i, 't': t, 'd': d, 'c': c, 'niveis': []}
        elif ln.startswith('@nivel'):
            close_aula(); i, t, p = ln[7:].split('|')
            nv = {'id': f"{tr['id']}-{i}", 't': t, 'proj': p, 'mods': []}; tr['niveis'].append(nv)
        elif ln.startswith('@modulo'):
            close_aula(); t, intro = ln[8:].split('|')
            md = {'id': f"{nv['id']}-m{len(nv['mods'])+1}", 't': t, 'intro': intro, 'aulas': [], 'links': []}
            nv['mods'].append(md); mode = None
        elif ln.startswith('@aula'):
            close_aula(); mode = 'aula'
            aula = {'id': f"{md['id']}-a{len(md['aulas'])+1}", 't': ln[6:].strip(), 'obj': '', 'ex': ''}
        elif ln.startswith('@links'):
            close_aula(); mode = 'links'
        elif mode == 'links' and ln.strip():
            k, _, v = ln.partition(': ')
            if k == 'v':
                t, u = v.split('|'); md['links'].append({'k': 'v', 't': t, 'u': u})
            elif k == 'yt':
                md['links'].append({'k': 'yt', 't': v, 'u': 'https://www.youtube.com/results?search_query=' + v.replace(' ', '+')})
            else:
                t, u = v.split('|'); md['links'].append({'k': 'doc', 't': t, 'u': u})
        elif mode == 'aula':
            if ln.startswith('obj: '): aula['obj'] = inline(ln[5:])
            elif ln.startswith('ex: '): aula['ex'] = inline(ln[4:])
            else: body.append(ln)
    close_aula()
    return tr

def parse_proj(path):
    P = {}; cur = None; mode = None; buf = []
    for ln in path.read_text(encoding='utf-8').split('\n'):
        if mode in ('pr', 'code'):
            if (mode == 'pr' and ln.startswith('<<<')) or (mode == 'code' and ln.startswith('```')):
                cur['items'][-1]['p'] = '\n'.join(buf); mode = None; buf = []
            else: buf.append(ln)
            continue
        if ln.startswith('@proj '):
            pid = ln[6:].strip(); P[pid] = []; steps = P[pid]
        elif ln.startswith('# '):
            cur = {'t': ln[2:].strip(), 'items': []}; steps.append(cur)
        elif ln.startswith('? '):
            fid, lab, ph = ln[2:].split('|'); cur['items'].append({'k': 'f', 'id': fid, 'l': lab, 'ph': ph})
        elif ln.startswith('>>>'):
            cur['items'].append({'k': 'pr', 't': ln[3:].strip()}); mode = 'pr'
        elif ln.startswith('```'):
            cur['items'].append({'k': 'code'}); mode = 'code'
        elif ln.startswith('[ ] '):
            cur['items'].append({'k': 'ck', 'h': inline(ln[4:])})
        elif ln.strip():
            cur['items'].append({'k': 'p', 'h': inline(ln)})
    return P

prompts = []
data = [parse(BASE / f't{n}.txt', prompts) for n in (1, 2, 3, 4)]
glos = {}
for ln in (BASE / 'glossario.txt').read_text(encoding='utf-8').strip().split('\n'):
    k, d = ln.split('|', 1); glos[k] = d
# checar termos sem definição
used = set(re.findall(r'data-g="([^"]+)"', json.dumps(data, ensure_ascii=False)))
missing = used - set(glos)
if missing: sys.exit(f'Glossário sem: {missing}')
n = sum(len(m['aulas']) for t in data for v in t['niveis'] for m in v['mods'])
print('aulas', n, 'prompts', len(prompts), 'termos', len(glos))

proj = parse_proj(BASE / 'projetos.txt')
levels = {v['id'] for t in data for v in t['niveis']}
if set(proj) != levels: sys.exit(f'Projetos faltando: {levels - set(proj)}')
print('projetos', len(proj), 'passos', sum(len(v) for v in proj.values()))
payload = json.dumps({'trilhas': data, 'glos': glos, 'prompts': prompts, 'proj': proj}, ensure_ascii=False).replace('</', '<\\/')
tpl = (BASE / 'template.html').read_text(encoding='utf-8')
for variant, head, out in (
    ('pwa', '<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="icon-192.png">', BASE.parent / 'index.html'),):
    out.write_text(tpl.replace('<!--HEAD-->', head).replace('/*DATA*/null', payload).replace('/*PWA*/false', 'true' if variant == 'pwa' else 'false'), encoding='utf-8')
