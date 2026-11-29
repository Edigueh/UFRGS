### Gerador de palavras aleatórias ###

# Linguagem da operação de um veículo com câmbio manual, da Parte 2.
# Alfabeto: {i, e, a, f, m, s, d}. Pilha: F (marcha à frente), R (ré).
# Referências: relatorio_parte2.tex e AP.jff. Estilo baseado no exemplo:
# https://github.com/agbecker/teoria-i-exemplos/blob/main/gerador.py
# Execute com: python3 gerador.py (Python 3.10 ou superior).
#
# A GLC usa N_j para percursos de q_j a q0 com a pilha vazia e
# B_j(X,t) para percursos de q_j a q_t que removem um marcador X,
# sem tocar nos marcadores abaixo dele. X pertence a {F,R}; t a {2,9,11}.
# A variável inicial é N_0. C_j abrevia N_j ou B_j(X,t), conforme o caso.
# p(F) = d e p(R) = s são as produções que removem um marcador.
#
# N_0 -> e N_1 | ε
# N_1 -> e N_0 | i N_2
# N_2 -> i N_1 | e N_14 | s B_3(F,t) N_t | d B_3(R,t) N_t
# N_14 -> e N_2 | i N_0
# B_3(X,t) -> m B_4(X,t) | p(X) [somente se t = 2]
# B_4(X,t) -> m B_3(X,t) | a B_5(X,t)
# B_5(X,t) -> a B_4(X,t) | e B_6(X,t) [somente se t != 2]
# C_6 -> a C_7
# C_7 -> a C_6 | e C_8 | f C_10
# C_8 -> e C_7 [pilha não vazia] | p(X) [t = 9] | T_9
# C_9 -> e C_7 [pilha não vazia] | p(X) [t = 9] | T_9
# C_10 -> f C_7 | e C_11
# C_11 -> e C_10 | f C_8 [pilha não vazia] | p(X) [t = 11]
#         | T_11 | N_12 [pilha vazia]
# N_12 -> m N_13 | T_11
# N_13 -> m N_12 | f N_2
#
# T_r abrevia as produções de empilhamento, com u em {9,11}:
#   s B_r(F,u) C_u, quando X = F ou a pilha está vazia;
#   d B_r(R,u) N_u, somente com pilha vazia.
# N_11 usa somente a produção s de T_11; N_12 permite s e d.
# Em N_2, o empilhamento começa em q3 e permite t em {2,9,11}.
# Cada chamada B equilibra uma subida/descida antes da continuação C.
# Essas famílias têm um número finito de variáveis; o número de marchas
# não muda as produções e não impõe um máximo à linguagem.

# -----------------------------------------------------------
from random import randint

# As funções das variáveis recebem três argumentos:
# marcha - contador: 0 é neutro, -1 é ré e n > 0 representa F elevado a n.
#          Serve também para anunciar a marcha e a quantidade na pilha.
# destino - 0 para N_j; para B_j, é o estado após remover seu marcador.
# limite - profundidade restante, decrementada a cada chamada de variável.
# Todas retornam sua contribuição para a palavra, como no exemplo.
# No limite, seguem produções de término: ainda precisam emitir os
# terminais obrigatórios, remover os marcadores e retornar a q0.


def anunciaTroca(simbolo: str, marcha: int):
    anterior = marcha
    marcha += 1 if simbolo == 's' else -1
    if marcha == -1:
        acao = 'Engatou a ré'
    elif marcha == 0:
        acao = 'Saiu da ré e voltou ao neutro' if anterior == -1 else 'Desceu ao neutro'
    else:
        acao = 'Subiu uma marcha' if simbolo == 's' else 'Desceu uma marcha'
    print(f"{simbolo}: {acao}. Marcha atual: {marcha}. "
          f"Pilha: {max(marcha, 0)} marcadores F e {int(marcha == -1)} marcador R.")
    return marcha


# s B_r(F,u) C_u ou d B_r(R,u) N_u: escolhe onde o marcador será removido.
def empilha(simbolo: str, marcha: int, destino: int, limite: int, inicio: int):
    nova = anunciaTroca(simbolo, marcha)
    retornos = (2, 9, 11) if inicio == 3 else (9, 11)
    retorno = retornos[randint(0, len(retornos)-1)] if limite > 0 else retornos[-1]
    trecho = variaveis[inicio](nova, retorno, limite-1)
    return simbolo + trecho + variaveis[retorno](marcha, destino, limite-1)


# N_0 (variável inicial)
def carroDesligado(marcha: int, destino: int, limite: int):
    if limite <= 0 or randint(1, 2) == 1:  # ε
        return ''
    print('e: Pressionou a embreagem para iniciar a operação.')
    return 'e' + preparaPartida(marcha, destino, limite-1)


# N_1
def preparaPartida(marcha: int, destino: int, limite: int):
    if limite <= 0 or randint(1, 2) == 1:  # e N_0
        print('e: Soltou a embreagem com o motor desligado.')
        return 'e' + carroDesligado(marcha, destino, limite-1)
    print('i: Ligou o motor em neutro.')
    return 'i' + motorLigado(marcha, destino, limite-1)


# N_2
def motorLigado(marcha: int, destino: int, limite: int):
    escolha = randint(1, 4) if limite > 0 else 2
    match escolha:
        case 1:  # i N_1
            print('i: Desligou o motor com a embreagem pressionada.')
            return 'i' + preparaPartida(marcha, destino, limite-1)
        case 2:  # e N_14
            print('e: Soltou a embreagem em neutro.')
            return 'e' + embreagemSolta(marcha, destino, limite-1)
        case 3:  # s B_3(F,t) N_t
            return empilha('s', marcha, destino, limite, 3)
        case 4:  # d B_3(R,t) N_t
            return empilha('d', marcha, destino, limite, 3)


# B_3(X,t)
def marchaEngatada(marcha: int, destino: int, limite: int):
    if destino == 2 and (limite <= 0 or randint(1, 2) == 1):  # p(X)
        simbolo = 'd' if marcha > 0 else 's'
        anunciaTroca(simbolo, marcha)
        return simbolo
    print('m: Soltou o freio de mão.')
    return 'm' + freioDeMaoSolto(marcha, destino, limite-1)


# B_4(X,t)
def freioDeMaoSolto(marcha: int, destino: int, limite: int):
    if (limite <= 0 and destino == 2) or (limite > 0 and randint(1, 2) == 1):
        print('m: Puxou o freio de mão.')
        return 'm' + marchaEngatada(marcha, destino, limite-1)
    print('a: Pressionou o acelerador.')
    return 'a' + acelerando(marcha, destino, limite-1)


# B_5(X,t)
def acelerando(marcha: int, destino: int, limite: int):
    if destino == 2 or (limite > 0 and randint(1, 2) == 1):  # a B_4
        print('a: Soltou o acelerador.')
        return 'a' + freioDeMaoSolto(marcha, destino, limite-1)
    print('e: Soltou a embreagem e iniciou o movimento.')
    return 'e' + emMovimento(marcha, destino, limite-1)


# C_6
def emMovimento(marcha: int, destino: int, limite: int):
    print('a: Tirou o pé do acelerador.')
    return 'a' + conduzindo(marcha, destino, limite-1)


# C_7
def conduzindo(marcha: int, destino: int, limite: int):
    escolha = randint(1, 3) if limite > 0 else (2 if destino == 9 else 3)
    match escolha:
        case 1:  # a C_6
            print('a: Voltou a acelerar.')
            return 'a' + emMovimento(marcha, destino, limite-1)
        case 2:  # e C_8
            print('e: Pressionou a embreagem para trocar de marcha.')
            return 'e' + embreagemParaTroca(marcha, destino, limite-1)
        case 3:  # f C_10
            print('f: Pressionou o freio de pé.')
            return 'f' + freando(marcha, destino, limite-1)


# C_8 e C_9 têm as mesmas produções; em ambos, uma troca leva a q9.
def embreagemParaTroca(marcha: int, destino: int, limite: int):
    if limite <= 0:
        if marcha == 0:  # s B_9(F,11) N_11
            return empilha('s', marcha, destino, limite, 9)
        if destino == 9:  # p(X)
            simbolo = 'd' if marcha > 0 else 's'
            anunciaTroca(simbolo, marcha)
            return simbolo
        print('e: Soltou a embreagem para prosseguir até a frenagem.')
        return 'e' + conduzindo(marcha, destino, limite-1)

    producoes = ['s', 'd'] if marcha == 0 else ['e', 's']
    if marcha > 0 and destino == 9:
        producoes.append('d')
    if marcha == -1 and destino != 9:
        producoes.remove('s')
    simbolo = producoes[randint(0, len(producoes)-1)]
    match simbolo:
        case 'e':  # e C_7
            print('e: Soltou a embreagem para continuar a condução.')
            return 'e' + conduzindo(marcha, destino, limite-1)
        case 's' if marcha == -1:  # p(R)
            anunciaTroca('s', marcha)
            return 's'
        case 'd' if marcha > 0:  # p(F)
            anunciaTroca('d', marcha)
            return 'd'
        case _:  # T_9
            return empilha(simbolo, marcha, destino, limite, 9)


# C_10
def freando(marcha: int, destino: int, limite: int):
    if (limite <= 0 and destino == 9) or (limite > 0 and randint(1, 2) == 1):
        print('f: Soltou o freio de pé.')
        return 'f' + conduzindo(marcha, destino, limite-1)
    print('e: Pressionou a embreagem durante a frenagem.')
    return 'e' + embreagemFreando(marcha, destino, limite-1)


# C_11
def embreagemFreando(marcha: int, destino: int, limite: int):
    if limite <= 0:
        if marcha == 0:  # N_12 (transição ε, sem emissão de terminal)
            return neutro(marcha, destino, limite-1)
        if destino == 11:  # p(X)
            simbolo = 'd' if marcha > 0 else 's'
            anunciaTroca(simbolo, marcha)
            return simbolo
        print('f: Soltou o freio de pé com a embreagem pressionada.')
        return 'f' + embreagemParaTroca(marcha, destino, limite-1)

    producoes = ['e', 's', ''] if marcha == 0 else ['e', 'f', 's']
    if marcha > 0 and destino == 11:
        producoes.append('d')
    if marcha == -1 and destino != 11:
        producoes.remove('s')
    simbolo = producoes[randint(0, len(producoes)-1)]
    match simbolo:
        case '':  # N_12
            return neutro(marcha, destino, limite-1)
        case 'e':  # e C_10
            print('e: Soltou a embreagem durante a frenagem.')
            return 'e' + freando(marcha, destino, limite-1)
        case 'f':  # f C_8
            print('f: Soltou o freio de pé com a embreagem pressionada.')
            return 'f' + embreagemParaTroca(marcha, destino, limite-1)
        case 's' if marcha == -1:  # p(R)
            anunciaTroca('s', marcha)
            return 's'
        case 'd':  # p(F)
            anunciaTroca('d', marcha)
            return 'd'
        case _:  # T_11
            return empilha('s', marcha, destino, limite, 11)


# N_12
def neutro(marcha: int, destino: int, limite: int):
    escolha = randint(1, 3) if limite > 0 else 1
    match escolha:
        case 1:  # m N_13
            print('m: Puxou o freio de mão em neutro.')
            return 'm' + estacionado(marcha, destino, limite-1)
        case 2:  # s B_11(F,t) N_t
            return empilha('s', marcha, destino, limite, 11)
        case 3:  # d B_11(R,t) N_t
            return empilha('d', marcha, destino, limite, 11)


# N_13
def estacionado(marcha: int, destino: int, limite: int):
    if limite > 0 and randint(1, 2) == 1:  # m N_12
        print('m: Soltou o freio de mão em neutro.')
        return 'm' + neutro(marcha, destino, limite-1)
    print('f: Soltou o freio de pé após estacionar.')
    return 'f' + motorLigado(marcha, destino, limite-1)


# N_14
def embreagemSolta(marcha: int, destino: int, limite: int):
    if limite > 0 and randint(1, 2) == 1:  # e N_2
        print('e: Pressionou a embreagem novamente em neutro.')
        return 'e' + motorLigado(marcha, destino, limite-1)
    print('i: Desligou o motor em neutro.')
    return 'i' + carroDesligado(marcha, destino, limite-1)


# Estados de entrada e retorno das produções de empilhamento.
variaveis = {2: motorLigado, 3: marchaEngatada,
             9: embreagemParaTroca, 11: embreagemFreando}


if __name__ == '__main__':
    palavra = carroDesligado(0, 0, 12)
    print()
    print(f"Palavra: {palavra}")
