# ala-joukowski — Reox Lab

Vídeo corto (45,0 s, 1080×1920) del ala de Joukowski con flujo
potencial exacto en Python (potencial complejo), sin OpenFOAM: la
transformación z = ζ + 1/ζ convierte el flujo analítico alrededor
de un círculo en flujo alrededor de un ala.

Cifras medidas con `modelo.py` (centro ζ₀ = −0,10 + 0,10i,
V∞ = 1, α = 6°): cuerda 4,0336, Γ de Kutta 2,6947,
Cl = 1,34 a 6° y 0,62 a 0°, velocidad máxima del extradós
1,84·V∞ (Cp mínimo −2,38), parcelas soltadas a la x del borde de
ataque ±0,05c: arriba 0,77 c/V∞ y abajo 1,28 c/V∞ hasta el borde
de salida. La de arriba llega antes: no hay «tiempo de tránsito
igual».

Publicación: vie 11 jun 2027 19:00 CST. Música: Air de Bach
techno, clásica de dominio público sintetizada en código.
Herramienta: Python/NumPy. Tests: `python3 -m pytest tests -q`.
Render: `python3 render.py`.
