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



#include <iostream>
#include <string>
#include <vector>
using namespace std;

//Greedy 1 es un torneo secuencial: recorre los animes en orden de entrada y en cada paso elige el valor factible con mayor satisfaccion, usando solo el M y E restantes.

//elige solo los capitulos que cumplan con el tiempo y energia restantes, y que maximicen la satisfaccions
pair<pair<int, int>, long long> eligeCaps1(const Anime& anime, int M, int E) {
    pair<pair<int, int>, long long> mejor = {{0, 0}, 0};
    int tiempoParcial = 0;
    int energiaParcial = 0;
    long long satisfaccionParcial = 0;

    for (int k = 1; k <= anime.q; k++) {
        tiempoParcial += anime.caps[k - 1].t;
        energiaParcial += anime.caps[k - 1].c;
        satisfaccionParcial += anime.caps[k - 1].v;

        if (tiempoParcial > M || energiaParcial > E)  break;

        long long total = satisfaccionParcial;
        if (k == anime.q) total += anime.b;
        
        if (total > mejor.second)  mejor = {{tiempoParcial, energiaParcial}, total};
        
    }

    return mejor;
}

//recorre los animes en orden de entrada y en cada paso elige el valor con mayor satisfaccion, usando los M y E que quedan.
long long greedySecuencial1(const vector<Anime>& animes, const vector<int>& orden, int M, int E) {
    long long total = 0;

    for (int indice : orden) {
        pair<pair<int, int>, long long> eleccion = eligeCaps1(animes[indice], M, E);
        total += eleccion.second;
        M -= eleccion.first.first;
        E -= eleccion.first.second;
    }

    return total;
}

long long resolverGreedy1(const vector<Anime>& animes, int M, int E) {
    vector<int> orden(animes.size());
    for (int i = 0; i < (int)animes.size(); i++) {
        orden[i] = i;
    }
    return greedySecuencial1(animes, orden, M, E);
}
