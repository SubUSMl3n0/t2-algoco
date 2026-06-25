//Minutos Limite M, Energía max E
//para ver un capitulo j se deben ver todos los anteriores
//se dispone de M minutos
//cada anime i tiene qi caps, bono de completación bi
/*cada cap j de un anime i tiene:
    ti,j es duración en minutos
    ci,j es el costo de enería
    vi,j es el puntaje de satisfacción
*/

/*Para cada anime i, se debe elegir valor ki <qi, ki cantidad de caps consecutivos desde el inicio
Satisfaccion del anime i se obtiene con la sumatoria de todos los vi,j de 0 a ki. Si ki = qi, se agrega el bono bi*/

/*Objetivo: maximizar satisfaccion: sumat de 1 a n de (sumatoria de 1 a ki de (vi,j + Bi)), con Bi suma solo si qi=ki*/



#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

/*Greedy 2 - Filtro + torneo: conserva la mitad superior por puntaje inicial y luego aplica el greedy secuencial de greedy 1 sobre esos animes, de mayor a menor puntaje.*/

long long valor(const Anime& anime, int k) {
    long long total = 0;
    for (int j = 0; j < k; j++) {
        total += anime.caps[j].v;
    }
    if (k == anime.q) {
        total += anime.b;
    }
    return total;
}


long long puntajeFiltro(const Anime& anime) {
    if (anime.q <= 3) {
        return valor(anime, anime.q);
    }

    long long total = 0;
    for (int j = 0; j < 3; j++) {
        total += anime.caps[j].v;
    }
    return total;
}

pair<pair<int, int>, long long> eligeCaps2(const Anime& anime, int M, int E) {
    pair<pair<int, int>, long long> mejor = {{0, 0}, 0};
    int tiempoParcial = 0;
    int energiaParcial = 0;
    long long satisfaccionParcial = 0;

    for (int k = 1; k <= anime.q; k++) {
        tiempoParcial += anime.caps[k - 1].t;
        energiaParcial += anime.caps[k - 1].c;
        satisfaccionParcial += anime.caps[k - 1].v;

        if (tiempoParcial > M || energiaParcial > E) break;
        

        long long total = satisfaccionParcial;
        if (k == anime.q) total += anime.b;

        if (total > mejor.second) mejor = {{tiempoParcial, energiaParcial}, total};
        
    }

    return mejor;
}

long long greedySecuencial2(const vector<Anime>& animes, const vector<int>& orden, int M, int E) {
    long long total = 0;

    for (int idx : orden) {
        pair<pair<int, int>, long long> eleccion = eligeCaps2(animes[idx], M, E);
        total += eleccion.second;
        M -= eleccion.first.first;
        E -= eleccion.first.second;
    }

    return total;
}

//pasa por todos los animes, calcula el puntaje de filtro y conserva la mitad superior, después aplica greedy secuencial sobre esos animes
long long resolverGreedy2(const vector<Anime>& animes, int M, int E) {
    int n = (int)animes.size();
    vector<int> indices(n);
    for (int i = 0; i < n; i++) {
        indices[i] = i;
    }

    sort(indices.begin(), indices.end(), [&](int a, int b) {
        return puntajeFiltro(animes[a]) > puntajeFiltro(animes[b]);
    });

    int mitad = n / 2;
    vector<int> filtrados(indices.begin(), indices.begin() + mitad);
    return greedySecuencial2(animes, filtrados, M, E);
}

