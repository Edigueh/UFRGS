"""Confere o gerador contra o AP, incluindo a notação ?, ε usada na aula.

Execute com: python3 -m unittest -v test_gerador.py
"""
import io
import random
import re
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from pathlib import Path

import gerador


AP = ET.parse(Path(__file__).with_name('AP.jff')).getroot().find('automaton')
INICIAL = next(int(s.get('id')) for s in AP.findall('state') if s.find('initial') is not None)
FINAIS = {int(s.get('id')) for s in AP.findall('state') if s.find('final') is not None}
TRANSICOES = [
    (int(t.findtext('from')), int(t.findtext('to')), *t.findtext('read').split(','))
    for t in AP.findall('transition')
]


def reconhece(palavra):
    """Simula configurações (estado, posição, pilha) sem usar a GLC do gerador."""
    pendentes = [(INICIAL, 0, '')]
    visitados = set()
    while pendentes:
        estado, posicao, pilha = pendentes.pop()
        if (estado, posicao, pilha) in visitados:
            continue
        visitados.add((estado, posicao, pilha))
        if estado in FINAIS and posicao == len(palavra) and not pilha:
            return True
        for origem, destino, le, topo, escreve in TRANSICOES:
            if origem != estado:
                continue
            if le == '?' and posicao != len(palavra):
                continue
            if le not in ('?', 'ε') and palavra[posicao:posicao+1] != le:
                continue
            if topo == '?' and pilha:
                continue
            if topo not in ('?', 'ε') and not pilha.startswith(topo):
                continue
            restante = pilha[len(topo):] if topo not in ('?', 'ε') else pilha
            nova_pilha = ('' if escreve == 'ε' else escreve) + restante
            nova_posicao = posicao + (le not in ('?', 'ε'))
            pendentes.append((destino, nova_posicao, nova_pilha))
    return False


class TestGerador(unittest.TestCase):
    def test_ap_deterministico(self):
        for estado in {t[0] for t in TRANSICOES}:
            for simbolo in 'ieafmsd?':
                for topo in ('?', 'F', 'R'):
                    with self.subTest(estado=estado, simbolo=simbolo, topo=topo):
                        habilitadas = [
                            t for t in TRANSICOES
                            if t[0] == estado and t[2] in (simbolo, 'ε')
                            and t[3] in (topo, 'ε')
                        ]
                        self.assertLessEqual(len(habilitadas), 1)

    def test_exemplos_do_relatorio_e_re(self):
        for palavra in ('', 'ee', 'eismaeaeseaafeddmfei',
                        'eismaeafedmfei', 'eidsei', 'eidmaeafesmfei',
                        'eismaeafeddsmfei', 'eismaeafedmmsdmfei'):
            with self.subTest(palavra=palavra):
                self.assertTrue(reconhece(palavra))
        for palavra in ('eismaeafenmfei', 'eismaeaeseaafedmfei',
                        'eismaeaeseaafedddmfei', 'eiddsei'):
            with self.subTest(palavra=palavra):
                self.assertFalse(reconhece(palavra))

    def test_geracao_e_mensagens(self):
        estado_aleatorio = random.getstate()
        simbolos = set()
        marchas = set()
        try:
            for limite in (0, 1, 6, 12, 30):
                for semente in range(200):
                    with self.subTest(limite=limite, semente=semente):
                        random.seed(semente)
                        saida = io.StringIO()
                        with redirect_stdout(saida):
                            palavra = gerador.carroDesligado(0, 0, limite)
                        self.assertTrue(reconhece(palavra), palavra)
                        linhas = saida.getvalue().splitlines()
                        self.assertEqual(''.join(linha[0] for linha in linhas), palavra)
                        marcha = 0
                        for simbolo, linha in zip(palavra, linhas):
                            if simbolo in 'sd':
                                marcha += 1 if simbolo == 's' else -1
                                self.assertGreaterEqual(marcha, -1)
                                contadores = re.search(
                                    r'Marcha atual: (-?\d+)\. Pilha: (\d+) marcadores F e (\d+) marcador R',
                                    linha)
                                self.assertIsNotNone(contadores)
                                self.assertEqual(tuple(map(int, contadores.groups())),
                                                 (marcha, max(marcha, 0), int(marcha == -1)))
                                marchas.add(marcha)
                        self.assertEqual(marcha, 0)
                        simbolos.update(palavra)
        finally:
            random.setstate(estado_aleatorio)
        self.assertEqual(simbolos, set('ieafmsd'))
        self.assertIn(-1, marchas)
        self.assertGreater(max(marchas), 1)

    def test_termino_das_variaveis_no_limite(self):
        variaveis = (gerador.marchaEngatada, gerador.freioDeMaoSolto,
                     gerador.acelerando, gerador.emMovimento, gerador.conduzindo,
                     gerador.embreagemParaTroca,
                     gerador.freando, gerador.embreagemFreando)
        for variavel in variaveis:
            for marcha in (-1, 1, 5):
                for destino in ((2, 9, 11) if variavel in variaveis[:3] else (9, 11)):
                    with self.subTest(variavel=variavel.__name__, marcha=marcha, destino=destino):
                        saida = io.StringIO()
                        with redirect_stdout(saida):
                            palavra = variavel(marcha, destino, 0)
                        self.assertEqual(palavra.count('s') - palavra.count('d'),
                                         1 if marcha == -1 else -1)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(gerador.carroDesligado(0, 0, 0), '')


if __name__ == '__main__':
    unittest.main()
