# -*- coding: utf-8 -*-
"""Compara os arquivos ORIGINAIS (uploads/) com os ATUAIS (repo)."""
import os, subprocess, difflib

PARES = [
    ('2332c67e-equipe.py', 'produtos/equipe.py'),
    ('7ae498d6-familia.py', 'produtos/familia.py'),
    ('183eb776-imovel.py', 'produtos/imovel.py'),
    ('54c90ac3-mapa.py', 'produtos/mapa.py'),
    ('2e34b329-nome.py', 'produtos/nome.py'),
    ('2621a552-ong.py', 'produtos/ong.py'),
    ('e1ff8dc6-urna.py', 'produtos/urna.py'),
    ('18af7100-calendario.py', 'produtos/calendario.py'),
    ('189f3a4f-casal.py', 'produtos/casal.py'),
    ('7da221b8-coletivo.py', 'produtos/coletivo.py'),
    ('82c7a776-eleitoral.py', 'produtos/eleitoral.py'),
    ('37f3030f-__init__.py', 'produtos/__init__.py'),
]
BASE_U = '/home/ethos/.assistant/workspace/uploads'
BASE_R = '/home/ethos/.assistant/workspace/tmp/gn/repo'

print('%-26s %7s %7s %9s %9s' % ('arquivo', 'orig', 'atual', 'linhas', '%'))
print('-' * 64)
for orig, atual in PARES:
    a = os.path.join(BASE_U, orig)
    b = os.path.join(BASE_R, atual)
    if not os.path.exists(b):
        print('%-26s  AUSENTE no repo' % atual)
        continue
    la = open(a, encoding='utf-8').read().split('\n')
    lb = open(b, encoding='utf-8').read().split('\n')
    sm = difflib.SequenceMatcher(None, la, lb)
    d = sum(1 for t in sm.get_opcodes() if t[0] != 'equal')
    print('%-26s %7d %7d %9d %8.0f%%' % (atual, len(la), len(lb), d,
                                        100.0 * d / max(1, len(la))))
