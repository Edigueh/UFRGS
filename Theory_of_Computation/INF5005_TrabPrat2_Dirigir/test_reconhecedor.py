"""Confere o reconhecedor contra o AP e uma simulação independente por busca.

Execute com: python3 -m unittest -v test_reconhecedor.py
"""
import io
import random
import re
import runpy
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import reconhecedor

AP = ET.parse(Path(__file__).with_name('AP.jff')).getroot()
ESTADOS = AP.findall('automaton/state')
INICIAL = next(int(s.attrib['id']) for s in ESTADOS if s.find('initial') is not None)
FINAIS = {int(s.attrib['id']) for s in ESTADOS if s.find('final') is not None}
TRANSICOES = [
    (int(t.findtext('from') or ''), int(t.findtext('to') or ''),
     *(t.findtext('read') or '').split(','))
    for t in AP.findall('automaton/transition')
]


def referencia(palavra):
    """Simula configurações (estado, posição, pilha) por busca, com topo à esquerda."""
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


def executa(palavra):
    """Captura as mensagens do reconhecedor para conferir o percurso."""
    saida = io.StringIO()
    with redirect_stdout(saida):
        aceita = reconhecedor.reconhece(palavra)
    return aceita, saida.getvalue()


class TestReconhecedor(unittest.TestCase):
    def test_grafo_corresponde_ao_ap(self):
        transicoes = [
            (origem, destino, simbolo, topo, escreve)
            for origem, arestas in reconhecedor.GRAFO.items()
            for simbolo, topo, escreve, destino in arestas
        ]
        self.assertCountEqual(transicoes, TRANSICOES)
        self.assertEqual(set(reconhecedor.GRAFO), {int(s.attrib['id']) for s in ESTADOS})
        self.assertEqual(reconhecedor.INICIAL, INICIAL)
        self.assertEqual(reconhecedor.FINAIS, FINAIS)

    def test_ap_deterministico(self):
        for estado, arestas in reconhecedor.GRAFO.items():
            for simbolo in 'ieafmsd?':
                for topo in ('?', 'F', 'R'):
                    with self.subTest(estado=estado, simbolo=simbolo, topo=topo):
                        habilitadas = [
                            aresta for aresta in arestas
                            if aresta[0] in (simbolo, 'ε') and aresta[1] in (topo, 'ε')
                        ]
                        self.assertLessEqual(len(habilitadas), 1)

    def test_exemplos_do_relatorio_e_re(self):
        for palavra in ('', 'ee', 'eismaeaeseaafeddmfei',
                        'eismaeafedmfei', 'eidsei', 'eidmaeafesmfei',
                        'eismaeafeddsmfei', 'eismaeafedmmsdmfei'):
            with self.subTest(palavra=palavra):
                aceita, _ = executa(palavra)
                self.assertTrue(aceita)
        for palavra in ('eismaeafenmfei', 'eismaeaeseaafedmfei',
                        'eismaeaeseaafedddmfei', 'eiddsei', 'e', 'ei',
                        'eismaeafed', 'e?', 'e i', 'E', 'r'):
            with self.subTest(palavra=palavra):
                aceita, _ = executa(palavra)
                self.assertFalse(aceita)

    def test_resultado_impresso_pelo_programa(self):
        for palavra, resultado in (('', 'aceita'), ('eismaeafedmfei', 'aceita'),
                                   ('eiddsei', 'rejeitada'), ('e', 'rejeitada')):
            with self.subTest(palavra=palavra):
                saida = io.StringIO()
                with patch('builtins.input', return_value=palavra), redirect_stdout(saida):
                    runpy.run_path(reconhecedor.__file__, run_name='__main__')
                texto = saida.getvalue()
                self.assertTrue(texto.endswith(f'Palavra {resultado}.\n'))
                self.assertEqual(texto.count('Palavra aceita.') + texto.count('Palavra rejeitada.'), 1)

    def test_mensagens_e_contadores(self):
        palavra = 'eismaeafeddsmfei'
        aceita, saida = executa(palavra)
        self.assertTrue(aceita)
        linhas = saida.splitlines()
        self.assertEqual(len(linhas), len(palavra))
        lidos = re.findall(r"^\d+\. '?([ieafmsd])'?:", saida, re.MULTILINE)
        self.assertEqual(''.join(lidos), palavra)
        contadores = re.findall(
            r'Marcha atual: (-?\d+)\. Pilha: (\d+) marcadores F e (\d+) marcador R\. '
            r'Subidas \(s\): (\d+); descidas \(d\): (\d+)\.', saida)
        self.assertEqual([tuple(map(int, valores)) for valores in contadores],
                         [(1, 1, 0, 1, 0), (0, 0, 0, 1, 1),
                          (-1, 0, 1, 1, 2), (0, 0, 0, 2, 2)])
        self.assertIn('Engatou a ré', saida)
        self.assertIn('Saiu da ré e voltou ao neutro', saida)

    def test_marchas_sem_limite_de_recursao(self):
        n = 1500
        prefixo = 'eismaeae' + 's' * n + 'eaafe'
        for descidas in (n, n + 1, n + 2):
            with self.subTest(descidas=descidas):
                aceita, saida = executa(prefixo + 'd' * descidas + 'mfei')
                self.assertEqual(aceita, descidas == n + 1)
                self.assertIn(f'Marcha atual: {n + 1}', saida)

    def test_interrompe_no_comando_invalido(self):
        aceita, saida = executa('eiddsei')
        self.assertFalse(aceita)
        self.assertIn('4. \'d\': Descer marcha não permitido em q3', saida)
        self.assertNotIn('5.', saida)

    def test_comparacao_com_simulacao_independente(self):
        sorteio = random.Random(42)
        exemplos = ('', 'ee', 'eismaeaeseaafeddmfei', 'eidmaeafesmfei',
                    'eismaeafeddsmfei', 'eismaeafedmmsdmfei')
        for _ in range(500):
            palavra = sorteio.choice(exemplos)
            posicao = sorteio.randrange(len(palavra) + 1)
            simbolo = sorteio.choice('ieafmsdnr? ')
            operacao = sorteio.randrange(3)
            if operacao == 0:
                palavra = palavra[:posicao] + simbolo + palavra[posicao:]
            elif operacao == 1:
                palavra = palavra[:posicao] + palavra[posicao+1:]
            else:
                palavra = palavra[:posicao] + simbolo + palavra[posicao+1:]
            with self.subTest(palavra=palavra):
                self.assertEqual(executa(palavra)[0], referencia(palavra))


if __name__ == '__main__':
    unittest.main()
