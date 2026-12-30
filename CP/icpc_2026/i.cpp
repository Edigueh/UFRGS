
#include <bits/stdc++.h>
using namespace std;

#define int long long
#define ar array
#define pb push_back
#define mp make_pair
#define pii pair<int, int>
#define F first
#define S second
#define all(x) x.begin(), x.end()
#define loop(it, start, end) for(int it = start; it < end; it++)
#define MAXN 100100

int nro_amigos, nro_convidados;
int pessoas[MAXN];

// amigo -> i
map<int, int> id_amigo;

// amigos convidados
vector<int> confirmados, dependencias[MAXN];
int chegadas[MAXN], saidas[MAXN];

int dfs (int amigo_confirmado) {
    int pessoas_com_amigo = pessoas[amigo_confirmado];
    for (int dependentes: dependencias[amigo_confirmado])
        pessoas_com_amigo += dfs(dependentes);
    return pessoas_com_amigo;
}

void solve() {
    cin >> nro_amigos >> nro_convidados;

    for(int i = 1; i <= nro_convidados; i++) {
        int amigo;
        cin >> amigo >> pessoas[i];
        id_amigo[amigo] = i;
    }

    for(int i = 1; i <= nro_convidados; i++) {
        char resposta;
        cin >> resposta;
        int chegada, permanencia;
        if (resposta == 'A') {
            cin >> chegada >> permanencia;
            chegadas[i] = chegada;
            saidas[i] = chegada + permanencia;
            confirmados.push_back(i);
        } else if (resposta == 'T') {
            int requer_amigo;
            cin >> requer_amigo;
            if (id_amigo.count(requer_amigo))
                // bota o amigo i na lista de adjacencia do amigo que ele requer.
                dependencias[id_amigo[requer_amigo]].push_back(i);
        }
    }

    vector<pii> eventos; // {tempo, pessoas}
    // leva em conta pessoas que dependem daquela naquele instante.
    for(int confirmado: confirmados) {
        int pessoas_confirmadas = dfs(confirmado);
        eventos.push_back({chegadas[confirmado], pessoas_confirmadas});
        eventos.push_back({saidas[confirmado], -pessoas_confirmadas});
    }

    // ordena por quem chega mais cedo.
    sort(all(eventos));

    int max_cadeiras_ocupadas = 0, pessoas_por_instante = 0;
    for(pii evento: eventos) {
        pessoas_por_instante += evento.second;
        max_cadeiras_ocupadas = max(max_cadeiras_ocupadas, pessoas_por_instante);
    }

    cout << max_cadeiras_ocupadas << '\n';
}

int32_t main(void) {
    ios::sync_with_stdio(false);
    cin.tie(NULL);

    solve();
}
