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

// explora todas las combinaciones de ki (prefijos) por anime y guarda la maxima satisfaccion valida
static void bruta(const vector<Anime>& animes, int indice, int n, int tiempo, int energia, long long satisfaccion, int M, int E, long long& maxSatisfaccion) {
    if (indice == n) {
        if (satisfaccion > maxSatisfaccion) {
            maxSatisfaccion = satisfaccion;
        }
        return;
    }

    const Anime& anime = animes[indice];

    // ki = 0 es que no se ven capítulos del anime
    bruta(animes, indice + 1, n, tiempo, energia, satisfaccion, M, E, maxSatisfaccion);

    int tiempoParcial = 0;
    int energiaParcial = 0;
    long long satisfaccionParcial = 0;

    for (int k = 0; k < anime.q; k++) {
        tiempoParcial += anime.caps[k].t;
        energiaParcial += anime.caps[k].c;
        satisfaccionParcial += anime.caps[k].v;

        int newTime = tiempo + tiempoParcial;
        int newEnergia = energia + energiaParcial;

        if (newTime > M || newEnergia > E) break;
        

        long long newSatisfaccion = satisfaccion + satisfaccionParcial;
        if (k == anime.q - 1)  newSatisfaccion += anime.b;
        

        bruta(animes, indice + 1, n, newTime, newEnergia, newSatisfaccion, M, E, maxSatisfaccion);
    }
}

long long resuelveBruta(const vector<Anime>& animes, int M, int E) {
    long long maxSatisfaccion = 0;
    bruta(animes, 0, (int)animes.size(), 0, 0, 0, M, E, maxSatisfaccion);
    return maxSatisfaccion;
}

/*
int main(int argc, char const *argv[])
{
    int n,M,E; //n animes, M minutos max, E energia max
    int q_i, k_i; //q capitulos, b el bono de satisf por terminar, k cantidad de caps seguidos desde inicio de i
    long long b_i;
    int t_ij; // duracion de cap j de anime i
    long long c_ij,v_ij; // costo de energia y puntaje de satisfaccion del capitulo j del anime i
    string titulo_i;

    vector<Anime> animes;

    cin >> n >> M >> E;
    for(int i = 0; i < n; i++){
        cin >> titulo_i >> q_i >> b_i; //agarra el titulo, cantidad y bono de cada anime

        Anime anime;
        anime.titulo = titulo_i;
        anime.q = q_i;
        anime.b = b_i;
        anime.caps.resize(q_i);

        for (int j = 0; j < q_i; j++) {
            cin >> t_ij >> c_ij >> v_ij;
            anime.caps[j] = {t_ij, c_ij, v_ij};
        }

        animes.push_back(std::move(anime));
    }

    cout << resolverBruteForce(animes, M, E) << endl;

    return 0;
}
*/