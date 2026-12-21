"""Modelo ala-joukowski: flujo potencial exacto con potencial complejo.

Transformación de Joukowski z = ζ + 1/ζ sobre el flujo alrededor
de un círculo de centro ζ₀ = −0,10 + 0,10i y radio R = |1 − ζ₀|
(el círculo pasa por ζ = 1: el borde de salida sale en cúspide).
La circulación Γ la fija la condición de Kutta (velocidad finita
en el borde de salida) y la sustentación sale de Kutta–Joukowski.
Unidades: V∞ = 1 y longitudes en unidades del mapa (cuerda ≈ 4,03);
los tiempos se reportan en c/V∞. Sin OpenFOAM: solución analítica.
"""
import cmath
import math

A = 1.0                      # parámetro del mapa z = ζ + A²/ζ
Z0 = -0.10 + 0.10j           # centro del círculo en el plano ζ
R = abs(A - Z0)              # radio: el círculo pasa por ζ = A
V_INF = 1.0                  # velocidad de la corriente libre


def contorno(n=720):
    """Puntos del ala en el plano z, en orden angular.

    Parámetros: n puntos del círculo. Devuelve lista de complejos z.
    """
    puntos = []
    for k in range(n):
        zeta = Z0 + R * cmath.exp(2j * math.pi * k / n)
        puntos.append(zeta + A * A / zeta)
    return puntos


def cuerda():
    """Cuerda del ala medida del contorno transformado.

    Sin parámetros. Devuelve máx(x) − mín(x) en unidades del mapa.
    """
    xs = [z.real for z in contorno(4000)]
    return max(xs) - min(xs)


def circulacion_kutta(alfa_grados):
    """Circulación Γ que impone la condición de Kutta.

    Parámetros: alfa_grados, ángulo de ataque en grados. Devuelve Γ
    real tal que dW/dζ = 0 en ζ = A (sin eso la velocidad en el
    borde de salida sería infinita). Se despeja de la derivada del
    potencial complejo alrededor del círculo.
    """
    alfa = math.radians(alfa_grados)
    base = (V_INF * cmath.exp(-1j * alfa)
            - V_INF * cmath.exp(1j * alfa) * R * R / (A - Z0) ** 2)
    gamma = -base * 2 * math.pi * (A - Z0) / 1j
    return gamma.real  # la parte imaginaria es ~1e-15 (comprobado)


def coeficiente_sustentacion(alfa_grados):
    """Cl por Kutta–Joukowski: L′ = ρV∞Γ, Cl = 2Γ/(V∞c).

    Parámetros: alfa_grados. Devuelve Cl adimensional.
    """
    return 2 * circulacion_kutta(alfa_grados) / (V_INF * cuerda())


def _zeta_desde_z(z):
    """Inversa del mapa: ζ de un punto z exterior al ala.

    Parámetros: z complejo. Devuelve la raíz de mayor módulo
    (la exterior al círculo); la otra cae dentro del ala.
    """
    raiz = cmath.sqrt(z * z - 4 * A * A)
    z1, z2 = (z + raiz) / 2, (z - raiz) / 2
    return z1 if abs(z1) >= abs(z2) else z2


def velocidad(z, alfa_grados=6.0, gamma=None):
    """Velocidad (u + iv) del flujo potencial en el punto z.

    Parámetros: z complejo, alfa_grados y gamma (None = Kutta).
    Devuelve complejo u + iv. Es (dW/dζ)/(dz/dζ) conjugado, con
    W el potencial alrededor del círculo. Cerca del borde de
    salida con Γ = 0 la velocidad crece sin cota (singularidad).
    """
    if gamma is None:
        gamma = circulacion_kutta(alfa_grados)
    alfa = math.radians(alfa_grados)
    zeta = _zeta_desde_z(z)
    dw = (V_INF * cmath.exp(-1j * alfa)
          - V_INF * cmath.exp(1j * alfa) * R * R / (zeta - Z0) ** 2
          + 1j * gamma / (2 * math.pi * (zeta - Z0)))
    dz = 1 - A * A / zeta ** 2
    return (dw / dz).conjugate()


def velocidad_maxima_extrados(alfa_grados=6.0):
    """Velocidad máxima sobre el extradós y su Cp mínimo.

    Parámetros: alfa_grados. Devuelve (u_máx/V∞, Cp_mín) medidos
    muestreando justo fuera de la superficie (desplazamiento
    radial 0,001 en ζ) y excluyendo la cúspide del borde de salida.
    """
    mejor = 0.0
    for k in range(4000):
        theta = 2 * math.pi * k / 4000
        zeta = Z0 + (R + 0.001) * cmath.exp(1j * theta)
        if abs(zeta - A) < 0.02:
            continue
        z = zeta + A * A / zeta
        if z.imag > 0:
            mejor = max(mejor, abs(velocidad(z, alfa_grados)))
    return mejor / V_INF, 1 - (mejor / V_INF) ** 2


def tiempo_parcela(z_inicial, alfa_grados=6.0, x_final=2.0):
    """Tiempo de una parcela hasta la x del borde de salida.

    Parámetros: z_inicial complejo, alfa_grados, x_final.
    Devuelve el tiempo en c/V∞ integrando la trayectoria con RK2
    (dt = 0,001 en unidades del mapa). Sin retorno si no llega:
    devuelve None tras 30 unidades de tiempo.
    """
    z, t, dt = z_inicial, 0.0, 0.001
    while z.real < x_final and t < 30:
        v1 = velocidad(z, alfa_grados)
        v2 = velocidad(z + v1 * dt, alfa_grados)
        z += (v1 + v2) / 2 * dt
        t += dt
    return t * V_INF / cuerda() if z.real >= x_final else None


def resumen():
    """Todas las cifras del vídeo, medidas con este modelo.

    Sin parámetros. Devuelve dict: cuerda, gamma y Cl a 6° y 0°,
    velocidad máxima/Cp mínimo del extradós y tiempos de las dos
    parcelas soltadas a la x del borde de ataque, ±0,05c en
    vertical (arriba y abajo), en c/V∞.
    """
    c = cuerda()
    borde_ataque = min(contorno(4000), key=lambda z: z.real)
    dy = 0.05 * c
    u_max, cp_min = velocidad_maxima_extrados(6.0)
    return {
        "cuerda": c,
        "gamma_6": circulacion_kutta(6.0),
        "cl_6": coeficiente_sustentacion(6.0),
        "cl_0": coeficiente_sustentacion(0.0),
        "u_max": u_max,
        "cp_min": cp_min,
        "t_arriba": tiempo_parcela(
            borde_ataque.real + (borde_ataque.imag + dy) * 1j),
        "t_abajo": tiempo_parcela(
            borde_ataque.real + (borde_ataque.imag - dy) * 1j),
    }


if __name__ == "__main__":
    for clave, valor in resumen().items():
        print(clave, round(valor, 4))
