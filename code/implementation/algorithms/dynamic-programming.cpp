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

/*Programacion dinamica con memoizacion: memoizacion[m][e] guarda la maxima satisfaccion alcanzable
  con m minutos y e energia usados. -1 marca subproblemas aun no resueltos o inalcanzables.*/


#include <iostream>
#include <string>
#include <vector>
using namespace std;

void updateMemoizacion(vector<vector<long long>>& memoizacion, int m, int e, long long valor) {
    if (memoizacion[m][e] == -1 || valor > memoizacion[m][e]) {
        memoizacion[m][e] = valor;
    }
}

long long resuelveDP(const vector<Anime>& animes, int M, int E) {
    
    vector<vector<long long>> memoizacion(M + 1, vector<long long>(E + 1, -1));
    memoizacion[0][0] = 0;

    for (const Anime& anime : animes) {
        vector<pair<pair<int, int>, long long>> prefijos(anime.q + 1);
        int tiempoParcial = 0;
        int energiaParcial = 0;
        long long satisfaccionParcial = 0;

        for (int k_i = 1; k_i <= anime.q; k_i++) {
            tiempoParcial += anime.caps[k_i - 1].t;
            energiaParcial += anime.caps[k_i - 1].c;
            satisfaccionParcial += anime.caps[k_i - 1].v;

            long long sat = satisfaccionParcial;
            if (k_i == anime.q) {
                sat += anime.b;
            }
            prefijos[k_i] = {{tiempoParcial, energiaParcial}, sat};
        }

        vector<vector<long long>> siguiente = memoizacion;

        for (int m = 0; m <= M; m++) {
            for (int e = 0; e <= E; e++) {
                if (memoizacion[m][e] == -1) {
                    continue;
                }

                for (int k_i = 1; k_i <= anime.q; k_i++) {
                    int newM = m + prefijos[k_i].first.first;
                    int newE = e + prefijos[k_i].first.second;

                    if (newM <= M && newE <= E)     
                         updateMemoizacion(
                            siguiente, newM, newE, memoizacion[m][e] + prefijos[k_i].second
                        );
                    
                }
            }
        }

        memoizacion = move(siguiente);
    }

    long long mejor = 0;
    for (int m = 0; m <= M; m++) {
        for (int e = 0; e <= E; e++) {
            if (memoizacion[m][e] > mejor)  mejor = memoizacion[m][e];
            
        }
    }

    return mejor;
}

