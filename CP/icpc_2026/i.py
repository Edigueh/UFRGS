from operator import contains
import sys

sys.setrecursionlimit(2000000)


input = sys.stdin.readline
def print(*args, sep=" ", end="\n"):
    sys.stdout.write(sep.join(map(str, args)) + end)

def IN_INT(): return int(input())
def IN_STR(): return input().rstrip()
def IN_ARR_INT(): return list(map(int, input().split()))
def IN_ARR_STR(): return input().split()
def IN_MAP_INT(): return map(int, input().split())

# amigo -> pessoas com ele
pessoas = {}

# amigo -> id dele
id_amigo = {}

# amigo -> horario de chegada
chegadas = {}

# amigo -> horario de saida
saidas = {}

amigos_confirmados = []

# amigos -> amigos que dependem dele para ir
dependencias = {i: [] for i in range(100100)}

def dfs(amigo):
    pessoas_com_amigo = pessoas[amigo]
    for dependentes in dependencias[amigo]:
        pessoas_com_amigo += dfs(dependentes)
    return pessoas_com_amigo

def solve():
    _, nro_convidados = IN_MAP_INT()
    for i in range(1, nro_convidados+1):
        amigo, pessoas[i] = IN_MAP_INT()
        id_amigo[amigo] = i

    for i in range(1, nro_convidados+1):
        linha = IN_ARR_STR()
        if linha[0] == 'A':
            chegada, permanencia = int(linha[1]), int(linha[2])
            chegadas[i] = chegada
            saidas[i] = chegada + permanencia
            amigos_confirmados.append(i)
        elif linha [0] == 'T':
            requer_amigo = int(linha[1])
            if requer_amigo in id_amigo:
                dependencias[id_amigo[requer_amigo]].append(i)

    eventos = []
    for amigo in amigos_confirmados:
        pessoas_confirmadas = dfs(amigo)
        eventos.append((chegadas[amigo], pessoas_confirmadas))
        eventos.append((saidas[amigo], -pessoas_confirmadas))

    max_cadeiras = 0
    pessoas_por_instante = 0
    for evento in sorted(eventos):
        pessoas_por_instante += evento[1]
        max_cadeiras = max(max_cadeiras, pessoas_por_instante)

    print(max_cadeiras)


if __name__ == '__main__':
    solve()
