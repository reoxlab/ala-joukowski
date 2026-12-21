"""Tests del modelo ala-joukowski (cifras medidas, no copiadas)."""
import cmath
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import modelo  # noqa: E402


def test_circulo_pasa_por_borde_salida():
    """El círculo pasa por ζ=1: cúspide en z=2 (borde de salida)."""
    assert abs(abs(modelo.A - modelo.Z0) - modelo.R) < 1e-12
    borde = max(modelo.contorno(4000), key=lambda z: z.real)
    assert abs(borde - 2.0) < 0.01


def test_kutta_velocidad_finita_en_salida():
    """Con Γ de Kutta, dW/dζ=0 en ζ=1; con Γ=0 no."""
    alfa = math.radians(6.0)
    for gamma, esperado_cero in [(modelo.circulacion_kutta(6.0), True),
                                 (0.0, False)]:
        dw = (cmath.exp(-1j * alfa)
              - cmath.exp(1j * alfa) * modelo.R ** 2
              / (modelo.A - modelo.Z0) ** 2
              + 1j * gamma / (2 * math.pi * (modelo.A - modelo.Z0)))
        assert (abs(dw) < 1e-9) == esperado_cero


def test_cl_medidos():
    """Cl a 6° ≈ 1,34 y a 0° ≈ 0,62 (Kutta–Joukowski)."""
    assert abs(modelo.coeficiente_sustentacion(6.0) - 1.336) < 0.01
    assert abs(modelo.coeficiente_sustentacion(0.0) - 0.623) < 0.01


def test_parcela_arriba_llega_antes():
    """La parcela de arriba tarda menos que la de abajo (c/V∞)."""
    r = modelo.resumen()
    assert r["t_arriba"] < r["t_abajo"]
    assert abs(r["t_arriba"] - 0.77) < 0.03
    assert abs(r["t_abajo"] - 1.28) < 0.03


def test_extrados_acelera():
    """Sobre el ala el aire acelera: u_máx > V∞ y Cp_mín < 0."""
    u_max, cp_min = modelo.velocidad_maxima_extrados(6.0)
    assert u_max > 1.5
    assert cp_min < -1.0
