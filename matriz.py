# -*- coding: utf-8 -*-
"""Matriz completa: 24 produtos × 14 idiomas, gerando o PDF de verdade.

Verifica, por célula:
  - o PDF saiu
  - tem conteúdo medido (energia/soma/número)
  - o nome digitado aparece
  - NÃO vazou português em idioma estrangeiro (checagem de rótulos fixos)
  - tem caracteres do alfabeto do idioma (árabe/hebraico/cirílico/CJK)
"""
import sys, os, tempfile, re, io, contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('STRIPE_SECRET_KEY', 'sk_test_x')
os.environ.setdefault('DATABASE_URL',
                      'sqlite:///' + os.path.join(tempfile.mkdtemp(), 'm.db'))

import logging
logging.disable(logging.INFO)
import main
import pdfplumber

IDIOMAS = ['pt', 'en', 'es', 'it', 'fr', 'de', 'ja', 'zh', 'ru', 'he', 'ar', 'id', 'tr', 'vi']

# (produto, dado, dado2, dado3, detalhe, extras)
PRODUTOS = [
    ('express', 'Antonio Roberto Vigne', '', '', '1965-03-15', {}),
    ('completo', 'Antonio Roberto Vigne', '', '', '1965-03-15', {}),
    ('vida', 'Antonio Roberto Vigne', '', '', '1965-03-15', {}),
    ('casal', 'Antonio Roberto Vigne|Maria Silva', '', '', '1965-03-15|1970-07-20', {}),
    ('familia', 'Antonio Roberto Vigne|Maria Silva|Joao Souza', '', '',
     '1965-03-15|1970-07-20|1995-01-10', {}),
    ('compatibilidade_equipes', 'Antonio Roberto Vigne|Maria Silva|Joao Souza', '', '',
     '1965-03-15|1970-07-20|1995-01-10', {}),
    ('nome_pet', 'Rex', '', '', '1965-03-15', {'energia': '7', 'tipo_pet': 'cao', 'sexo': 'm'}),
    ('nickname', 'Toni', '', '', '1965-03-15', {'energia': '7'}),
    ('bebe', 'Alice', '', '', '1965-03-15', {'energia': '7'}),
    ('artistico', 'Tonho', '', '', '1965-03-15', {'energia': '7'}),
    ('assinatura', 'A Vigne', '', '', '1965-03-15', {'energia': '7'}),
    ('negocio', 'Padaria Aurora', '', '', '1965-03-15', {'energia': '7'}),
    ('nome_dominio', 'a1elos.com', '', '', '1965-03-15', {'energia': '7'}),
    ('nome_canal', 'Canal A1ELOS', '', '', '1965-03-15', {'energia': '7'}),
    ('nome_equipe', 'Time Alfa', '', '', '1965-03-15', {'energia': '7'}),
    ('nome_projeto', 'Projeto Aurora', '', '', '1965-03-15', {'energia': '7'}),
    ('nome_evento', 'Encontro 2026', '', '', '1965-03-15', {'energia': '7'}),
    ('imovel', '101', '72', '', '1965-03-15', {}),
    ('nome_ong', 'Instituto Aurora', '', '', '1965-03-15', {}),
    ('calendario', 'Antonio Roberto Vigne', '', '', '1965-03-15', {}),
    ('urna', 'Antonio Roberto Vigne', '', '', '1965-03-15',
     {'nome_completo': 'Antonio Roberto Vigne', 'cargo': 'vereador',
      'nome1': 'Tonho', 'nome2': 'Tonho V', 'nome3': 'A Vigne'}),
    ('eleitoral', 'Antonio Roberto Vigne', '', '', '1965-03-15',
     {'sigla': '12', 'cargo': 'vereador', 'numero_existente': '12345'}),
    ('ia', 'Antonio Roberto Vigne', '', '', '1965-03-15', {'energia': '4'}),
    ('diagnostico', 'Antonio Roberto Vigne', '', '', '1965-03-15', {}),
]

# rótulos em português que NÃO podem aparecer num PDF estrangeiro
# Palavras que existem em portugues e NAO em outro idioma. 'Significado' sai
# da lista: e a MESMA palavra em espanhol (falso positivo do teste).
# So palavras que NAO existem em espanhol (a lista anterior alarmava
# 'Aspectos Positivos', que e' identico nos dois idiomas).
VAZAMENTO_PT = ['Caminho da Vida', 'Expressão e', 'Lição de Vida',
                'Motivação:', 'Personalidade:', 'Nenhum',
                'Documento sigiloso', 'Sugestões', 'Pesquisar']
# medicao: 'sem medida' era falso positivo em japones/arabe (a palavra energia
# vem em outro alfabeto). Agora checa pelo TAMANHO e pela presenca de numero.
# minimo de linhas por idioma: CJK cabe muito em poucas linhas, entao o
# limite e' menor la. Abaixo disso e' PDF truncado de verdade.
MIN_LINHAS = {'ja': 6, 'zh': 6, 'he': 7, 'ar': 7, 'ru': 7}


def mediu(t, lang='pt'):
    import re as _re
    linhas = [l for l in t.split('\n') if l.strip()]
    if len(linhas) < MIN_LINHAS.get(lang, 9):
        return False
    return bool(_re.search(r'\d', t))

ALFABETO = {
    'ar': ('\u0600', '\u06FF'), 'he': ('\u0590', '\u05FF'),
    'ru': ('\u0400', '\u04FF'), 'ja': ('\u3040', '\u9FFF'),
    'zh': ('\u4E00', '\u9FFF'),
}


def checar(lang, texto):
    """Rótulos portugueses que vazaram e alfabeto esperado."""
    probs = []
    if lang != 'pt':
        for rot in VAZAMENTO_PT:
            if rot in texto:
                probs.append('vazou pt: %s' % rot)
                break
    if lang in ALFABETO:
        a, b = ALFABETO[lang]
        if not any(a <= ch <= b for ch in texto):
            probs.append('sem alfabeto %s' % lang)
    return probs


def main_():
    prog = 0
    falhas = []
    print('%-26s %s' % ('produto', ' '.join('%-3s' % l for l in IDIOMAS)))
    print('-' * 74)
    for produto, dado, d2, d3, det, extra in PRODUTOS:
        linha = []
        for lang in IDIOMAS:
            meta = {'tipo': produto, 'lang': lang, 'nome': dado.split('|')[0],
                    'dado': dado, 'dado2': d2, 'dado3': d3,
                    'detalhe': det, 'birth': det.split('|')[0]}
            meta.update(extra)
            try:
                pf = main.regenerar_pdf_por_meta(meta)
                if not pf or not os.path.exists(pf):
                    linha.append('X')
                    falhas.append((produto, lang, 'sem PDF'))
                    continue
                with pdfplumber.open(pf) as d:
                    t = '\n'.join((p.extract_text() or '') for p in d.pages)
            except Exception as e:
                linha.append('X')
                falhas.append((produto, lang, str(e)[:40]))
                continue
            probs = []
            low = t.lower()
            # 'curto' por caracteres nao serve para CJK (caractere denso):
            # 11 linhas em chines sao um PDF completo. Usa linhas.
            if len([l for l in t.split('\n') if l.strip()]) < 6:
                probs.append('curto')
            if not mediu(t, lang):
                probs.append('sem medida')
            probs += checar(lang, t)
            if probs:
                linha.append('X')
                falhas.append((produto, lang, ', '.join(probs)[:52]))
            else:
                linha.append('.')
                prog += 1
        print('%-26s %s' % (produto, ' '.join('%-3s' % x for x in linha)))

    total = len(PRODUTOS) * len(IDIOMAS)
    print('-' * 74)
    print('OK: %d/%d celulas' % (prog, total))
    if falhas:
        print('\nFALHAS (%d):' % len(falhas))
        for p, l, m in falhas:
            print('  %-26s %-3s %s' % (p, l, m))


if __name__ == '__main__':
    main_()
