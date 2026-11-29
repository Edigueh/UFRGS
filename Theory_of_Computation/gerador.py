"""Gerador de palavras aleatórias da operação de um veículo com câmbio manual.

Baseado no autômato com pilha de AP.jff e em relatorio_parte2.tex.
Alfabeto: {i, e, a, f, m, s, d}. A pilha registra F para marchas à frente
e R para a ré; a pilha vazia representa o neutro.

As funções correspondem a percursos a partir dos estados do autômato
e retornam sua contribuição para a palavra. Recebem três argumentos:
    marcha: 0 para neutro, -1 para ré e n > 0 para n marcadores F na pilha.
    destino: estado após remover o marcador da chamada atual; 0 indica
        um percurso em neutro que deve encerrar a operação em q0.
    limite: profundidade restante, decrementada a cada chamada de estado.

Cada empilhamento gera um trecho que remove seu marcador antes de continuar.
Ao atingir o limite, as escolhas seguem um caminho de término, emitindo os
comandos obrigatórios para retornar ao neutro e encerrar a operação.

Estilo baseado no exemplo do professor:
https://github.com/agbecker/teoria-i-exemplos/blob/main/gerador.py
Execute com: python3 gerador.py (Python 3.10 ou superior).
"""
from random import randint


def anunciaTroca(simbolo: str, marcha: int) -> int:
    """Atualiza e anuncia a marcha e a quantidade de marcadores na pilha."""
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


def empilha(simbolo: str, marcha: int, destino: int, limite: int, inicio: int) -> str:
    """Empilha um marcador e sorteia o estado em que ele será removido."""
    nova = anunciaTroca(simbolo, marcha)
    retornos = (2, 9, 11) if inicio == 3 else (9, 11)
    retorno = retornos[randint(0, len(retornos)-1)] if limite > 0 else retornos[-1]
    trecho = variaveis[inicio](nova, retorno, limite-1)
    return simbolo + trecho + variaveis[retorno](marcha, destino, limite-1)


def carroDesligado(marcha: int, destino: int, limite: int) -> str:
    """q0: inicia uma nova operação ou encerra a geração em neutro."""
    if limite <= 0 or randint(1, 2) == 1:  # ε
        return ''
    print('e: Pressionou a embreagem para iniciar a operação.')
    return 'e' + preparaPartida(marcha, destino, limite-1)


def preparaPartida(marcha: int, destino: int, limite: int) -> str:
    """q1: liga o motor ou solta a embreagem com o motor desligado."""
    if limite <= 0 or randint(1, 2) == 1:
        print('e: Soltou a embreagem com o motor desligado.')
        return 'e' + carroDesligado(marcha, destino, limite-1)
    print('i: Ligou o motor em neutro.')
    return 'i' + motorLigado(marcha, destino, limite-1)


def motorLigado(marcha: int, destino: int, limite: int) -> str:
    """q2: escolhe entre desligar, soltar a embreagem ou engatar uma marcha."""
    escolha = randint(1, 4) if limite > 0 else 2
    match escolha:
        case 1:
            print('i: Desligou o motor com a embreagem pressionada.')
            return 'i' + preparaPartida(marcha, destino, limite-1)
        case 2:
            print('e: Soltou a embreagem em neutro.')
            return 'e' + embreagemSolta(marcha, destino, limite-1)
        case 3:
            return empilha('s', marcha, destino, limite, 3)
        case _:  # escolha 4
            return empilha('d', marcha, destino, limite, 3)


def marchaEngatada(marcha: int, destino: int, limite: int) -> str:
    """q3: retorna ao neutro ou solta o freio de mão com a marcha engatada."""
    if destino == 2 and (limite <= 0 or randint(1, 2) == 1):
        simbolo = 'd' if marcha > 0 else 's'
        anunciaTroca(simbolo, marcha)
        return simbolo
    print('m: Soltou o freio de mão.')
    return 'm' + freioDeMaoSolto(marcha, destino, limite-1)


def freioDeMaoSolto(marcha: int, destino: int, limite: int) -> str:
    """q4: puxa o freio de mão ou pressiona o acelerador."""
    if (limite <= 0 and destino == 2) or (limite > 0 and randint(1, 2) == 1):
        print('m: Puxou o freio de mão.')
        return 'm' + marchaEngatada(marcha, destino, limite-1)
    print('a: Pressionou o acelerador.')
    return 'a' + acelerando(marcha, destino, limite-1)


def acelerando(marcha: int, destino: int, limite: int) -> str:
    """q5: solta o acelerador ou a embreagem para iniciar o movimento."""
    if destino == 2 or (limite > 0 and randint(1, 2) == 1):
        print('a: Soltou o acelerador.')
        return 'a' + freioDeMaoSolto(marcha, destino, limite-1)
    print('e: Soltou a embreagem e iniciou o movimento.')
    return 'e' + emMovimento(marcha, destino, limite-1)


def emMovimento(marcha: int, destino: int, limite: int) -> str:
    """q6: tira o pé do acelerador."""
    print('a: Tirou o pé do acelerador.')
    return 'a' + conduzindo(marcha, destino, limite-1)


def conduzindo(marcha: int, destino: int, limite: int) -> str:
    """q7: volta a acelerar, pressiona a embreagem ou freia."""
    escolha = randint(1, 3) if limite > 0 else (2 if destino == 9 else 3)
    match escolha:
        case 1:
            print('a: Voltou a acelerar.')
            return 'a' + emMovimento(marcha, destino, limite-1)
        case 2:
            print('e: Pressionou a embreagem para trocar de marcha.')
            return 'e' + embreagemParaTroca(marcha, destino, limite-1)
        case _:  # escolha 3
            print('f: Pressionou o freio de pé.')
            return 'f' + freando(marcha, destino, limite-1)


def embreagemParaTroca(marcha: int, destino: int, limite: int) -> str:
    """q8 e q9: troca de marcha ou solta a embreagem; cada troca leva a q9."""
    if limite <= 0:
        if marcha == 0:
            return empilha('s', marcha, destino, limite, 9)
        if destino == 9:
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
        case 'e':
            print('e: Soltou a embreagem para continuar a condução.')
            return 'e' + conduzindo(marcha, destino, limite-1)
        case 's' if marcha == -1:
            anunciaTroca('s', marcha)
            return 's'
        case 'd' if marcha > 0:
            anunciaTroca('d', marcha)
            return 'd'
        case _:
            return empilha(simbolo, marcha, destino, limite, 9)


def freando(marcha: int, destino: int, limite: int) -> str:
    """q10: solta o freio ou pressiona a embreagem durante a frenagem."""
    if (limite <= 0 and destino == 9) or (limite > 0 and randint(1, 2) == 1):
        print('f: Soltou o freio de pé.')
        return 'f' + conduzindo(marcha, destino, limite-1)
    print('e: Pressionou a embreagem durante a frenagem.')
    return 'e' + embreagemFreando(marcha, destino, limite-1)


def embreagemFreando(marcha: int, destino: int, limite: int) -> str:
    """q11: troca de marcha, retoma a condução ou segue ao estacionamento."""
    if limite <= 0:
        if marcha == 0:  # Compartilha as escolhas em neutro com q12.
            return neutro(marcha, destino, limite-1)
        if destino == 11:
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
        case '':
            return neutro(marcha, destino, limite-1)
        case 'e':
            print('e: Soltou a embreagem durante a frenagem.')
            return 'e' + freando(marcha, destino, limite-1)
        case 'f':
            print('f: Soltou o freio de pé com a embreagem pressionada.')
            return 'f' + embreagemParaTroca(marcha, destino, limite-1)
        case 's' if marcha == -1:
            anunciaTroca('s', marcha)
            return 's'
        case 'd':
            anunciaTroca('d', marcha)
            return 'd'
        case _:
            return empilha('s', marcha, destino, limite, 11)


def neutro(marcha: int, destino: int, limite: int) -> str:
    """Opções m, s e d em neutro, compartilhadas por q11 e q12."""
    escolha = randint(1, 3) if limite > 0 else 1
    match escolha:
        case 1:
            print('m: Puxou o freio de mão em neutro.')
            return 'm' + estacionado(marcha, destino, limite-1)
        case 2:
            return empilha('s', marcha, destino, limite, 11)
        case _:  # escolha 3
            return empilha('d', marcha, destino, limite, 11)


def estacionado(marcha: int, destino: int, limite: int) -> str:
    """q13: solta o freio de mão ou o freio de pé após estacionar."""
    if limite > 0 and randint(1, 2) == 1:
        print('m: Soltou o freio de mão em neutro.')
        return 'm' + neutro(marcha, destino, limite-1)
    print('f: Soltou o freio de pé após estacionar.')
    return 'f' + motorLigado(marcha, destino, limite-1)


def embreagemSolta(marcha: int, destino: int, limite: int) -> str:
    """q14: pressiona a embreagem novamente ou desliga o motor em neutro."""
    if limite > 0 and randint(1, 2) == 1:
        print('e: Pressionou a embreagem novamente em neutro.')
        return 'e' + motorLigado(marcha, destino, limite-1)
    print('i: Desligou o motor em neutro.')
    return 'i' + carroDesligado(marcha, destino, limite-1)


# Estados de entrada e retorno dos trechos que empilham um marcador.
variaveis = {2: motorLigado, 3: marchaEngatada,
             9: embreagemParaTroca, 11: embreagemFreando}


if __name__ == '__main__':
    palavra = carroDesligado(0, 0, 12)
    print()
    print(f"Palavra: {palavra}")
