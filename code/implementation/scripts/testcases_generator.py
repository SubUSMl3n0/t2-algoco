"""
Este codigo debe generar casos de prueba para los algoritmos implementados en C++, en la carpeta code/implementation/data/inputs/
"""
import os
import random

CARPETA = os.path.join(os.path.dirname(__file__), "../data/inputs")
PREFIJOS = ["shonen", "mecha", "romcom", "slice", "isekai", "sport", "fantasy", "horror", "mystery", "comedy", "drama", "sci_fi"]


def valor_10(exp, rng, maximo=10**9):
    exp = max(0, min(9, exp))
    return rng.randint(max(1, 10 ** exp), min(10 ** (exp + 1) - 1, maximo))


def generar_caso(n, perfil, tamano):
    rng = random.Random(hash((n, perfil, tamano)))

    if tamano == "pequeno":
        max_q = min(5, max(1, 24 // n))
        exp_min, exp_max = 1, 3
    elif tamano == "mediano":
        max_q = min(15, max(1, 400 // n))
        exp_min, exp_max = 3, 6
    else:
        max_q = min(30, max(1, 700 // n))
        exp_min, exp_max = (5, 8) if perfil == 2 else (4, 7)

    cantidades = [rng.randint(1, max_q) for _ in range(n)]
    while sum(cantidades) > 700:
        idx = rng.randint(0, n - 1)
        if cantidades[idx] > 1:
            cantidades[idx] -= 1

    lineas = []
    tiempo_total = 0
    energia_total = 0

    for i in range(n):
        q = cantidades[i]
        nombre = f"{rng.choice(PREFIJOS)}_{i}_{rng.randint(1, 9999)}"
        exp_b = rng.randint(exp_min, exp_max)

        if perfil == 3 and rng.random() < 0.10:
            b = 0
        else:
            b = valor_10(exp_b, rng)

        lineas.append(f"{nombre} {q} {b}")

        for _ in range(q):
            t = rng.randint(1, 300)
            c = rng.randint(1, 100)

            if b == 0:
                exp_v = rng.randint(max(1, exp_min), min(9, exp_min + 1))
            elif perfil == 2:
                exp_v = rng.choice([max(0, exp_b - 1), max(0, exp_b - 1), exp_b])
            else:
                exp_v = rng.choice([max(0, exp_b - 1), exp_b, min(9, exp_b + 1)])

            v = valor_10(exp_v, rng)
            lineas.append(f"{t} {c} {v}")
            tiempo_total += t
            energia_total += c

    tiempo_ref = min(tiempo_total, 3000)
    energia_ref = min(energia_total, 500)

    if perfil == 1:
        m_min = max(1, int(tiempo_ref * 0.30))
        m_max = max(m_min, min(3000, int(tiempo_ref * 0.60)))
        e_min = max(1, int(energia_ref * 0.30))
        e_max = max(e_min, min(500, int(energia_ref * 0.60)))
        m = rng.randint(m_min, m_max)
        e = rng.randint(e_min, e_max)
    elif perfil == 2:
        m_min = max(1, int(tiempo_ref * 0.85))
        m_max = max(m_min, min(3000, tiempo_ref))
        e_min = max(1, int(energia_ref * 0.85))
        e_max = max(e_min, min(500, energia_ref))
        m = rng.randint(m_min, m_max)
        e = rng.randint(e_min, e_max)
    else:
        m = rng.randint(1, 3000)
        e = rng.randint(1, 500)

    return f"{n} {m} {e}\n" + "\n".join(lineas) + "\n"


def guardar_caso(nombre_archivo, contenido):
    os.makedirs(CARPETA, exist_ok=True)
    with open(os.path.join(CARPETA, nombre_archivo), "w", encoding="utf-8") as f:
        f.write(contenido)


def generar_archivos():


    for n in [3, 5, 8]:
        for p in [1, 2, 3]:
            nombre = f"testcases_{n}_{p}.txt"
            guardar_caso(nombre, generar_caso(n, p, "pequeno"))
            print(f"Generado: {nombre}")

    for n in [20, 40, 80]:
        for p in [1, 2, 3]:
            nombre = f"testcases_{n}_{p}.txt"
            guardar_caso(nombre, generar_caso(n, p, "mediano"))
            print(f"Generado: {nombre}")

    for n in [100, 150, 200]:
        for p in [1, 2, 3]:
            nombre = f"testcases_{n}_{p}.txt"
            guardar_caso(nombre, generar_caso(n, p, "grande"))
            print(f"Generado: {nombre}")


if __name__ == "__main__":
    generar_archivos()
