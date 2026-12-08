# -*- coding: utf-8 -*-
"""Quem importa quem: mapa de dependências real (procura por texto, sem grep)."""
import os, re, glob

IGN = ('_historico', '__pycache__', '.git', 'node_modules')


def mods_py():
    out = []
    for f in glob.glob('**/*.py', recursive=True):
        if any(i in f for i in IGN):
            continue
        out.append(f)
    return sorted(out)


def main():
    arquivos = mods_py()
    print('arquivos .py analisados:', len(arquivos))
    print()
    # nomes de módulo disponíveis
    nomes = {}
    for f in arquivos:
        base = os.path.basename(f)[:-3]
        nomes[base] = f

    # para cada módulo, quem cita
    print('%-32s %-6s %s' % ('modulo', 'usos', 'quem usa'))
    print('-' * 78)
    mortos = []
    for base, path in sorted(nomes.items()):
        if base in ('main', '__init__'):
            continue
        usuarios = []
        for f in arquivos:
            if f == path:
                continue
            t = open(f, encoding='utf-8', errors='ignore').read()
            # padrões reais de import
            if (re.search(r'^\s*from\s+[\w.]*\b%s\b\s+import' % re.escape(base), t, re.M)
                    or re.search(r'^\s*import\s+[\w.]*\b%s\b' % re.escape(base), t, re.M)
                    or re.search(r'from\s+referencia\s+import\s+%s\b' % re.escape(base), t)
                    or re.search(r'importlib\.import_module\(\s*[\'"]%s' % re.escape(base), t)):
                usuarios.append(f)
        if not usuarios:
            mortos.append((base, path))
        else:
            print('%-32s %-6d %s' % (base, len(usuarios), ', '.join(usuarios[:3])))
    print()
    print('SEM NENHUM IMPORTADOR (%d):' % len(mortos))
    for base, path in mortos:
        n = len(open(path, encoding='utf-8').read().split('\n'))
        print('   %-34s %5d linhas' % (path, n))


if __name__ == '__main__':
    main()
