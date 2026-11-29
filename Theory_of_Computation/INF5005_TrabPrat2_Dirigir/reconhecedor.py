"""Reconhecedor da operação de um veículo com câmbio manual.

Autores:
    André Schaidhauer Luckmann — 00601117
    Arthur Von Groll dos Santos — 00602432
    Gabriel Felipe Kellermann — 00591164
"""

GRAFO: dict[int, list[tuple[str, str, str, int]]] = {
#   Estado -> lista[(símbolo da fita, topo lido, topo escrito, estado de destino)]
    0: [('e', '?', 'ε', 1), ('?', '?', 'ε', 15)],
    1: [('e', '?', 'ε', 0), ('i', '?', 'ε', 2)],
    2: [('d', '?', 'R', 3), ('e', '?', 'ε', 14),
        ('i', '?', 'ε', 1), ('s', '?', 'F', 3)],
    3: [('d', 'F', 'ε', 2), ('m', 'F', 'F', 4),
        ('m', 'R', 'R', 4), ('s', 'R', 'ε', 2)],
    4: [('a', 'F', 'F', 5), ('a', 'R', 'R', 5),
        ('m', 'F', 'F', 3), ('m', 'R', 'R', 3)],
    5: [('a', 'F', 'F', 4), ('a', 'R', 'R', 4),
        ('e', 'F', 'F', 6), ('e', 'R', 'R', 6)],
    6: [('a', 'ε', 'ε', 7)],
    7: [('a', 'ε', 'ε', 6), ('e', 'ε', 'ε', 8), ('f', 'ε', 'ε', 10)],
    8: [('d', '?', 'R', 9), ('d', 'F', 'ε', 9),
        ('e', 'F', 'F', 7), ('e', 'R', 'R', 7),
        ('s', '?', 'F', 9), ('s', 'F', 'FF', 9), ('s', 'R', 'ε', 9)],
    9: [('d', '?', 'R', 9), ('d', 'F', 'ε', 9),
        ('e', 'F', 'F', 7), ('e', 'R', 'R', 7),
        ('s', '?', 'F', 9), ('s', 'F', 'FF', 9), ('s', 'R', 'ε', 9)],
    10: [('e', 'ε', 'ε', 11), ('f', 'ε', 'ε', 7)],
    11: [('d', '?', 'R', 11), ('d', 'F', 'ε', 11), ('e', 'ε', 'ε', 10),
         ('f', 'F', 'F', 8), ('f', 'R', 'R', 8), ('m', '?', 'ε', 13),
         ('s', '?', 'F', 11), ('s', 'F', 'FF', 11), ('s', 'R', 'ε', 11)],
    12: [('d', '?', 'R', 11), ('m', '?', 'ε', 13), ('s', '?', 'F', 11)],
    13: [('f', '?', 'ε', 2), ('m', '?', 'ε', 12)],
    14: [('e', '?', 'ε', 2), ('i', '?', 'ε', 0)],
    15: [],
}
"""
Grafo do AP determinístico descrito em relatorio_parte2.tex e AP.jff.
Cada estado tem uma lista de arestas no formato:
    (símbolo da fita, topo lido, topo escrito, estado de destino).
"""

INICIAL: int = 0
"""Estado q0, a partir do qual começa a leitura da palavra."""

FINAIS: set[int] = {15}
"""O estado 15 corresponde a qf, único estado final do AP."""

COMANDOS: dict[str, str] = {
    'i': 'Acionar a ignição',
    'e': 'Acionar a embreagem',
    'a': 'Acionar o acelerador',
    'f': 'Acionar o freio de pé',
    'm': 'Acionar o freio de mão',
    's': 'Subir marcha',
    'd': 'Descer marcha',
}
"""Alfabeto da linguagem e significado de cada comando."""

ACOES: dict[tuple[int, str], str] = {
#   (Estado, símbolo) -> Mensagem de ação.
    (0, 'e'): 'Pressionou a embreagem para iniciar a operação',
    (1, 'e'): 'Soltou a embreagem com o motor desligado',
    (1, 'i'): 'Ligou o motor em neutro',
    (2, 'i'): 'Desligou o motor com a embreagem pressionada',
    (2, 'e'): 'Soltou a embreagem em neutro',
    (3, 'm'): 'Soltou o freio de mão',
    (4, 'm'): 'Puxou o freio de mão',
    (4, 'a'): 'Pressionou o acelerador',
    (5, 'a'): 'Soltou o acelerador',
    (5, 'e'): 'Soltou a embreagem e iniciou o movimento',
    (6, 'a'): 'Tirou o pé do acelerador',
    (7, 'a'): 'Voltou a acelerar',
    (7, 'e'): 'Pressionou a embreagem para trocar de marcha',
    (7, 'f'): 'Pressionou o freio de pé',
    (8, 'e'): 'Soltou a embreagem para continuar a condução',
    (9, 'e'): 'Soltou a embreagem após a troca de marcha',
    (10, 'f'): 'Soltou o freio de pé',
    (10, 'e'): 'Pressionou a embreagem durante a frenagem',
    (11, 'e'): 'Soltou a embreagem durante a frenagem',
    (11, 'f'): 'Soltou o freio de pé com a embreagem pressionada',
    (11, 'm'): 'Puxou o freio de mão em neutro e estacionou',
    (12, 'm'): 'Puxou o freio de mão em neutro',
    (13, 'm'): 'Soltou o freio de mão em neutro',
    (13, 'f'): 'Soltou o freio de pé após estacionar',
    (14, 'e'): 'Pressionou a embreagem novamente em neutro',
    (14, 'i'): 'Desligou o motor em neutro',
}
"""Mensagens das ações por (estado, símbolo), as trocas de marcha são tratadas no percurso."""


def reconhece(palavra: str) -> bool:
    """Percorre a palavra no grafo do AP e imprime a ação de cada comando permitido.

    Retorna True se toda a entrada foi consumida, a pilha está vazia e o
    estado final foi alcançado. Rejeita ao encontrar um comando sem transição.
    """
    estado: int = INICIAL


    pilha: list[str] = []

    # Contagens de s e d consumidos, são impressas com a marcha e os marcadores.
    subidas = descidas = 0

    LE_FITA: int = 0
    LE_PILHA: int = 1

    # O ? acrescentado testa o fim da fita e não pertence ao alfabeto de entrada.
    for posicao, simbolo_fita in enumerate(palavra + '?', 1):
        if posicao <= len(palavra) and simbolo_fita not in COMANDOS:
            print(f"{posicao}. {simbolo_fita!r}: símbolo fora do alfabeto {{i,e,a,f,m,s,d}}.")
            return False

        topo_atual: str = pilha[-1] if len(pilha) > 0 else '?'
        transicao_possivel: list[tuple[str, str, str, int]] = [
            aresta for aresta in GRAFO[estado]
            if aresta[LE_FITA] == simbolo_fita and aresta[LE_PILHA] in ('ε', topo_atual)
        ]
        if not transicao_possivel:
            if simbolo_fita == '?':
                print(f'Fim da palavra: operação incompleta em q{estado}, topo da pilha: {topo_atual}.')
            else:
                print(f'{posicao}. {simbolo_fita!r}: {COMANDOS[simbolo_fita]} não permitido em q{estado}, '
                      f'topo da pilha: {topo_atual}.')
            return False

        _, topo_lido, topo_escrito, estado_destino = transicao_possivel[0]
        if topo_lido not in ('ε', '?'):
            pilha.pop()
        if topo_escrito != 'ε':
            pilha.extend(topo_escrito)

        if simbolo_fita == '?':
            estado = estado_destino
            break
        acao: str = ''
        if simbolo_fita in ('s', 'd'):
            if simbolo_fita == 's':
                subidas += 1
                match topo_lido:
                    case 'R':
                        acao = 'Saiu da ré e voltou ao neutro'
                    case '?':
                        acao = 'Engatou a primeira marcha'
                    case 'F':
                        acao = 'Subiu uma marcha'
            else:
                descidas += 1
                match topo_lido, len(pilha) == 0:
                    case 'F', True:
                        # Removeu o último 'F', a pilha ficou vazia.
                        acao = 'Desceu ao neutro'
                    case '?', False:
                        # A pilha estava vazia e recebeu 'R'.
                        acao = 'Engatou a ré'
                    case 'F', False:
                        # Desceu uma marcha sem esvaziar a pilha (sem ir pro neutro).
                        acao = 'Desceu uma marcha'
            marcha: int = -1 if len(pilha) > 0 and pilha[-1] == 'R' else len(pilha)
            print(f'{posicao}. {simbolo_fita!r}: {acao}. Marcha atual: {marcha}. '
                    f'Pilha: {max(marcha, 0)} marcadores F e {int(marcha == -1)} marcador R. '
                    f'Subidas (s): {subidas}; descidas (d): {descidas}.')
        else:
            acao = ACOES[estado, simbolo_fita]
            print(f'{posicao}. {simbolo_fita!r}: {acao}.')
        estado = estado_destino

    return estado in FINAIS and len(pilha) == 0


if __name__ == '__main__':
    palavra: str = input('Digite a palavra (Enter para ε): ')
    print('Palavra aceita.' if reconhece(palavra) else 'Palavra rejeitada.')
