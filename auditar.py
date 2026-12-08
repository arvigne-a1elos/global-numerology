# -*- coding: utf-8 -*-
"""Auditoria: cada produto, no formato REAL que o front envia.

O front (static/app.js:_enviar) monta:
  nome    = primeiro nome
  dado    = nomes.join("|")
  detalhe = por pessoa "data;apelido"  (apelido omitido quando vazio)
           joined("|")
Uso: python3 auditar.py [--sem-apelido|--com-apelido]
"""
import sys, os, tempfile, io, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('STRIPE_SECRET_KEY', 'sk_test_x')
os.environ.setdefault('DATABASE_URL',
                      'sqlite:///' + os.path.join(tempfile.mkdtemp(), 't.db'))

import logging
logging.disable(logging.INFO)

import main
import pdfplumber

SEM = '--sem-apelido' in sys.argv

# (produto, nomes, datas, apelidos)
CASOS = [
    ('express',  ['Antonio Roberto Vigne'], ['1965-03-15'], ['']),
    ('completo', ['Antonio Roberto Vigne'], ['1965-03-15'], ['']),
    ('vida',     ['Antonio Roberto Vigne'], ['1965-03-15'], ['']),
    ('casal',    ['Antonio Roberto Vigne', 'Maria Silva'],
                 ['1965-03-15', '1970-07-20'], ['', '']),
    ('familia',  ['Antonio Roberto Vigne', 'Maria Silva', 'Joao Souza'],
                 ['1965-03-15', '1970-07-20', '1995-01-10'], ['', '', '']),
    ('compatibilidade_equipes',
                 ['Antonio Roberto Vigne', 'Maria Silva', 'Joao Souza'],
                 ['1965-03-15', '1970-07-20', '1995-01-10'], ['', '', '']),
    ('nome_pet', ['Rex'], ['1965-03-15'], ['']),
    ('nickname', ['Toni'], ['1965-03-15'], ['']),
    ('nome_dominio', ['a1elos.com'], ['1965-03-15'], ['']),
    ('nome_canal', ['Canal A1ELOS'], ['1965-03-15'], ['']),
    ('nome_equipe', ['Time Alfa'], ['1965-03-15'], ['']),
    ('nome_projeto', ['Projeto Aurora'], ['1965-03-15'], ['']),
    ('nome_evento', ['Encontro 2026'], ['1965-03-15'], ['']),
    ('artistico', ['Tonho'], ['1965-03-15'], ['']),
    ('bebe', ['Alice'], ['1965-03-15'], ['']),
    ('assinatura', ['A. R. Vigne'], ['1965-03-15'], ['']),
    ('negocio', ['Padaria Aurora'], ['1965-03-15'], ['']),
    ('imovel', ['Apto 72'], ['1965-03-15'], ['']),
    ('nome_ong', ['Instituto Aurora'], ['1965-03-15'], ['']),

    ('calendario', ['Antonio Roberto Vigne'], ['1965-03-15'], ['']),
    ('ia', ['Antonio Roberto Vigne'], ['1965-03-15'], ['']),
    ('diagnostico', ['Antonio Roberto Vigne'], ['1965-03-15'], ['']),
]

if not SEM:
    # com apelido, para provar que continua funcionando
    CASOS = [(p, ns, ds, [('Tonho' if i == 0 else '') for i in range(len(ns))])
             for p, ns, ds, _ in CASOS]


CASOS_PROPIOS = [
    # (produto, meta) — estes tem mascara e campos proprios
    ('urna', {'nome_completo': 'Antonio Roberto Vigne', 'cargo': 'vereador',
              'nome1': 'Tonho', 'nome2': 'Tonho Vigne', 'nome3': 'Antonio V'}),
    ('eleitoral', {'sigla': '12', 'cargo': 'vereador',
                   'numero_existente': '12345',
                   'nome_completo': 'Antonio Roberto Vigne'}),
]


def montar(produto, nomes, datas, apelidos):
    """Reproduz static/app.js:_enviar."""
    det = []
    for i, n in enumerate(nomes):
        a = apelidos[i] if i < len(apelidos) else ''
        det.append((datas[i] + ';' + a) if a else datas[i])
    meta = {
        'tipo': produto,
        'lang': 'pt',
        'nome': nomes[0],
        'dado': '|'.join(nomes),
        'detalhe': '|'.join(det),
        'birth': datas[0],
        'nascimento': datas[0],
    }
    return meta


def auditar():
    linhas = []
    for produto, nomes, datas, apelidos in CASOS:
        meta = montar(produto, nomes, datas, apelidos)
        res = {'produto': produto, 'nomes': nomes}
        try:
            pf = main.regenerar_pdf_por_meta(meta)
        except Exception as e:
            res['erro'] = 'EXC %s' % str(e)[:70]
            linhas.append(res)
            continue
        if not pf or not os.path.exists(pf):
            res['erro'] = 'sem PDF'
            linhas.append(res)
            continue
        try:
            with pdfplumber.open(pf) as d:
                t = '\n'.join((p.extract_text() or '') for p in d.pages)
                res['paginas'] = len(d.pages)
        except Exception as e:
            res['erro'] = 'PDF ilegivel: %s' % str(e)[:50]
            linhas.append(res)
            continue
        res['chars'] = len(t)
        low = t.lower()
        # nome que o cliente digitou aparece no PDF?
        res['nomes_ok'] = [n for n in nomes if n.split()[0].lower() in low]
        res['nomes_falta'] = [n for n in nomes if n.split()[0].lower() not in low]
        # o PDF tem CONTEUDO alem do cabecalho?
        res['generico'] = ('conteudo completo em atualizacao' in low)
        # VAZIO = sem resultado medido, NAO "curto". Os produtos de nome tem
        # 1 pagina por natureza (~450 chars) e sao legítimos. Vazio de verdade
        # e o PDF que nao traz energia/soma/numero nenhum.
        linhas = [l for l in t.split('\n') if l.strip()]
        tem_medida = any(k in low for k in ('energia', 'soma', 'número', 'numero',
                                            'compatibilidade', 'vibração'))
        res['vazio'] = (len(linhas) < 6) or not tem_medida
        linhas.append(res)
    for produto, extra in CASOS_PROPIOS:
        meta = {'tipo': produto, 'lang': 'pt', 'nome': extra.get('nome_completo', '')}
        meta.update(extra)
        try:
            pf = main.regenerar_pdf_por_meta(meta)
            with pdfplumber.open(pf) as d:
                t = '\n'.join((p.extract_text() or '') for p in d.pages)
                pg = len(d.pages)
            low = t.lower()
            r = {'produto': produto, 'nomes': [extra.get('nome_completo', '')],
                 'paginas': pg, 'chars': len(t),
                 'nomes_ok': [n for n in [extra.get('nome_completo', '')]
                              if n.split()[0].lower() in low],
                 'nomes_falta': [], 'generico': False,
                 'vazio': (not any(k in low for k in
                                   ('energia', 'soma', 'numero', 'cargo')))}
        except Exception as e:
            r = {'produto': produto, 'nomes': ['-'], 'erro': str(e)[:60]}
        linhas.append(r)
    return linhas


if __name__ == '__main__':
    modo = 'SEM apelido' if SEM else 'COM apelido'
    print('=' * 74)
    print('AUDITORIA — %s' % modo)
    print('=' * 74)
    print('%-26s %4s %6s %-22s %s' % ('produto', 'pg', 'chars', 'nomes no PDF', 'obs'))
    print('-' * 74)
    ruins = []
    for r in auditar():
        if not isinstance(r, dict):
            continue
        obs = ''
        if r.get('erro'):
            obs = r['erro']
        elif r.get('generico'):
            obs = 'FALLBACK GENERICO'
        elif r.get('vazio'):
            obs = 'PDF VAZIO'
        elif r.get('nomes_falta'):
            obs = 'FALTA NOME'
        okn = '%d/%d' % (len(r.get('nomes_ok', [])), len(r['nomes']))
        print('%-26s %4s %6s %-22s %s' % (r['produto'], r.get('paginas', '-'),
                                          r.get('chars', '-'), okn, obs))
        if obs:
            ruins.append((r['produto'], obs))
    print('-' * 74)
    if ruins:
        print('PROBLEMAS: %d' % len(ruins))
        for p, o in ruins:
            print('  - %-26s %s' % (p, o))
    else:
        print('todos os %d produtos entregaram conteudo e nome' % len(CASOS))
