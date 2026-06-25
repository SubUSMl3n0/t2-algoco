#include <algorithm>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

using namespace std;
namespace fs = filesystem;

struct Capitulo {
    int t;
    long long c;
    long long v;
};

struct Anime {
    string titulo;
    int q;
    long long b;
    vector<Capitulo> caps;
};

struct Instancia {
    int n;
    int M;
    int E;
    vector<Anime> animes;
};

Instancia leerInstancia(istream& entrada) {
    Instancia instancia;
    int q_i;
    long long b_i;
    int t_ij;
    long long c_ij, v_ij;
    string titulo_i;

    entrada >> instancia.n >> instancia.M >> instancia.E;

    for (int i = 0; i < instancia.n; i++) {
        entrada >> titulo_i >> q_i >> b_i;

        Anime anime;
        anime.titulo = titulo_i;
        anime.q = q_i;
        anime.b = b_i;
        anime.caps.resize(q_i);

        for (int j = 0; j < q_i; j++) {
            entrada >> t_ij >> c_ij >> v_ij;
            anime.caps[j] = {t_ij, c_ij, v_ij};
        }

        instancia.animes.push_back(std::move(anime));
    }

    return instancia;
}

#include "algorithms/brute-force.cpp"
#include "algorithms/dynamic-programming.cpp"
#include "algorithms/greedy1.cpp"
#include "algorithms/greedy2.cpp"

long obtenerKB() {
    ifstream status("/proc/self/status");
    string line;

    while (getline(status, line)) {
        if (line.rfind("VmRSS:", 0) == 0) {
            istringstream iss(line);
            string key, unit;
            long valueKB;
            iss >> key >> valueKB >> unit;
            return valueKB;
        }
    }

    return 0;
}

void escribirMediciones(const string& outPath, double seconds, long memoryKB) {
    ofstream out(outPath);
    out << fixed << setprecision(6) << seconds << "\n";
    out << memoryKB << "\n";
}

void escribirSalida(const string& outPath, long long resultado) {
    ofstream out(outPath);
    out << resultado << "\n";
}

string nombreBase(const string& ruta) {
    string nombreFile = fs::path(ruta).filename().string();
    if (nombreFile.size() >= 4 && nombreFile.substr(nombreFile.size() - 4) == ".txt") {
        nombreFile = nombreFile.substr(0, nombreFile.size() - 4);
    }
    const string prefijo = "testcases_";
    if (nombreFile.rfind(prefijo, 0) == 0) {
        nombreFile = nombreFile.substr(prefijo.size());
    }
    return nombreFile;
}

template <typename Funcion>
void ejecutarAlgoritmo(
    const string& nombre,
    Funcion funcion,
    const Instancia& instancia,
    const string& base
) {
    auto t0 = chrono::high_resolution_clock::now();
    long m0 = obtenerKB();

    long long resultado = funcion(instancia.animes, instancia.M, instancia.E);

    long m1 = obtenerKB();
    auto t1 = chrono::high_resolution_clock::now();
    double tiempo = chrono::duration<double>(t1 - t0).count();
    long memoria = (m1 >= m0) ? (m1 - m0) : 0;

    string salida = "data/outputs/output_" + base + "_" + nombre + ".txt";
    string medicion = "data/measurements/measurements_" + base + "_" + nombre + ".txt";

    escribirSalida(salida, resultado);
    escribirMediciones(medicion, tiempo, memoria);
}

int main(int argc, char const *argv[])
{
    if (argc < 2) {
        return 1;
    }

    string ruta = argv[1];
    ifstream input(ruta);

    if (!input) {
        return 1;
    }

    fs::create_directories("data/outputs");
    fs::create_directories("data/measurements");

    Instancia instancia = leerInstancia(input);
    string base = nombreBase(ruta);

    //ejecutarAlgoritmo("brute-force", resuelveBruta, instancia, base);
    ejecutarAlgoritmo("dynamic-programming", resuelveDP, instancia, base);
    ejecutarAlgoritmo("greedy1", resolverGreedy1, instancia, base);
    ejecutarAlgoritmo("greedy2", resolverGreedy2, instancia, base);

    return 0;
}
