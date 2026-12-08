# -*- coding: utf-8 -*-
"""Radar de ruído: duplicação, material morto e redundância entre módulos."""
import os, re, hashlib, ast, collections

IGNORAR = {'_historico', '__pycache__', '.git', 'node_modules', 'tmp'}


def arquivos(ext='.py'):
    saida = []
    for raiz, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in IGNORAR]
        for f in files:
            if f.endswith(ext):
                saida.append(os.path.join(raiz, f))
    return sorted(saida)


def linhas_uteis(path):
    try:
        t = open(path, encoding='utf-8').read()
    except Exception:
        return []
    out = []
    for l in t.split('\n'):
        s = l.strip()
        if not s or s.startswith('#'):
            continue
        out.append(s)
    return out


def main():
    print('=' * 74)
    print('RADAR DE RUÍDO')
    print('=' * 74)

    py = arquivos('.py')
    print('\n[1] TAMANHO DOS MÓDULOS')
    tot = 0
    for f in sorted(py, key=lambda x: -os.path.getsize(x))[:14]:
        n = len(open(f, encoding='utf-8').read().split('\n'))
        b = os.path.getsize(f)
        tot += b
        print('   %-34s %5d linhas  %6d KB' % (f[2:], n, b // 1024))
    print('   %-34s %s arquivos  %6d KB' % ('TOTAL .py', len(py), tot // 1024))

    print('\n[2] FUNÇÕES DEFINIDAS MAIS DE UMA VEZ')
    defs = collections.defaultdict(list)
    for f in py:
        try:
            arv = ast.parse(open(f, encoding='utf-8').read())
        except Exception:
            continue
        for n in ast.walk(arv):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                defs[n.name].append((f, n.lineno))
    dup = {k: v for k, v in defs.items() if len(v) > 1 and not k.startswith('_')}
    if not dup:
        print('   nenhuma')
    for k in sorted(dup, key=lambda x: -len(dup[x]))[:14]:
        locais = ', '.join('%s:%d' % (f.replace('./', ''), l) for f, l in dup[k][:4])
        print('   %-34s %d× (%s)' % (k, len(dup[k]), locais))

    print('\n[3] BIBLIOTECAS IMPORTADAS E NUNCA USADAS')
    for f in py:
        try:
            src = open(f, encoding='utf-8').read()
            arv = ast.parse(src)
        except Exception:
            continue
        nomes = set()
        for n in ast.walk(arv):
            if isinstance(n, ast.Import):
                for a in n.names:
                    nomes.add((a.asname or a.name.split('.')[0], n.lineno))
            elif isinstance(n, ast.ImportFrom):
                for a in n.names:
                    if a.name != '*':
                        nomes.add((a.asname or a.name, n.lineno))
        corpo = src
        mortos = []
        for nome, ln in nomes:
            if nome in ('annotations',):
                continue
            # conta ocorrencias fora da linha do import
            usos = len(re.findall(r'\b%s\b' % re.escape(nome), corpo))
            if usos <= 1:
                mortos.append((nome, ln))
        if mortos:
            print('   %-28s %s' % (f[2:], ', '.join('%s(L%d)' % m for m in mortos[:6])))

    print('\n[4] LINHAS DUPLICADAS ENTRE ARQUIVOS (blocos idênticos)')
    blocos = collections.defaultdict(list)
    for f in py:
        ls = linhas_uteis(f)
        for i in range(0, max(0, len(ls) - 4)):
            chave = hashlib.md5('\n'.join(ls[i:i + 5]).encode()).hexdigest()
            if len('\n'.join(ls[i:i + 5])) > 90:
                blocos[chave].append((f, ls[i][:60]))
    repetidos = [(k, v) for k, v in blocos.items() if len(set(x[0] for x in v)) > 1]
    if not repetidos:
        print('   nenhum bloco de 5 linhas idêntico entre arquivos distintos')
    for k, v in repetidos[:8]:
        origens = sorted(set(x[0].replace('./', '') for x in v))
        print('   %d arquivos: %s' % (len(origens), ', '.join(origens[:4])))
        print('      "%s..."' % v[0][1])

    print('\n[5] ARQUIVOS QUE NINGUÉM IMPORTA')
    # CORRIGIDO 08/12: a versao anterior procurava so "import <nome>" e dava
    # falso positivo em arquivo usado por "from <nome> import x" — foi assim
    # que eu quase removi calc_service.py e numerologia_core.py, que o
    # pdf_service e o gerador_pdf usam na primeira linha.
    importados = set()
    for f in py:
        try:
            src = open(f, encoding='utf-8').read()
        except Exception:
            continue
        for m in re.finditer(r'^\s*(?:from\s+([a-zA-Z0-9_.]+)\s+import|import\s+([a-zA-Z0-9_.]+))',
                             src, re.M):
            alvo = m.group(1) or m.group(2) or ''
            if alvo:
                importados.add(alvo.split('.')[0])
                importados.add(alvo.split('.')[-1])
    # tambem conta referencia por string (importlib, __import__)
    for f in py:
        try:
            src = open(f, encoding='utf-8').read()
        except Exception:
            continue
        for m in re.finditer(r"(?:importlib\.import_module|__import__)\(\s*['\"]([a-zA-Z0-9_.]+)", src):
            importados.add(m.group(1).split('.')[0])
    candidatos = []
    for f in py:
        nome = os.path.basename(f)[:-3]
        if nome in ('main', '__init__', 'conftest'):
            continue
        if nome not in importados:
            candidatos.append(f)
    for f in candidatos:
        print('   %-40s %5d linhas' % (f[2:], len(open(f, encoding='utf-8').read().split('\n'))))

    print('\n[6] ARQUIVOS NÃO-PYTHON SUSPEITOS (.bak, .old, backups)')
    for raiz, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in IGNORAR]
        for f in files:
            if re.search(r'\.(bak|old|orig|save|swp|tmp)$|~$|copia|backup', f, re.I):
                p = os.path.join(raiz, f)
                print('   %-46s %6d KB' % (p[2:], os.path.getsize(p) // 1024))


if __name__ == '__main__':
    main()
