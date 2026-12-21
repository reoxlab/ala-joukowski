"""Render Reox Lab «ala-joukowski» (45,0 s, 1080×1920, 30 fps).

Esqueleto §2.3: gancho, referencia (círculo→ala), cambio α,
código breve, bucle (carrera de parcelas), contraste de tiempos,
veredicto, tarjeta final. Logo v2, español, coma decimal, Air de
Bach techno (slug MD5 módulo 38). Flujo potencial exacto en
movimiento: partículas coloreadas por velocidad.
"""
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import modelo

ANCHO, ALTO, FPS, DURACION = 1080, 1920, 30, 45.0
CARBON = (19, 19, 21); VINO = (128, 0, 30); DORADO = (204, 167, 87)
BLANCO = (245, 242, 238); GRIS = (175, 170, 162); PANEL = (30, 28, 34)
CIAN = (110, 210, 220); ROSA = (240, 140, 170); VERDE = (130, 220, 160)
RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "ala-joukowski-9x16-v100.mp4"
PORTADA = RAIZ / "ala-joukowski-portada.png"
MUSICA = Path.home() / "musica-clasica-sintetizada/techno/bach-air-techno-45s.mp3"
RES = modelo.resumen()
_cache = {}


def fuente(tam, peso="Bold"):
    """Montserrat del tamaño/peso pedidos, con caché.

    Parámetros: tam px y peso. Devuelve ImageFont reutilizable.
    """
    clave = (tam, peso)
    if clave not in _cache:
        ruta = Path.home() / ".fonts" / "Montserrat-Variable.ttf"
        if not ruta.exists():
            ruta = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        f = ImageFont.truetype(str(ruta), tam)
        try:
            f.set_variation_by_name(peso)
        except Exception:
            pass
        _cache[clave] = f
    return _cache[clave]


def coma(valor, decimales=2):
    """Formatea con coma decimal de marca.

    Parámetros: valor y decimales. Devuelve texto, p. ej. «1,34».
    """
    return f"{valor:.{decimales}f}".replace(".", ",")


def texto(d, xy, cadena, tam, color=BLANCO, peso="Bold", ancla="ma"):
    """Escribe una línea con fuente de marca.

    Parámetros: dibujo, posición, cadena, tamaño, color, peso y
    ancla PIL. Sin retorno. Griego/símbolos van en DejaVu.
    """
    if any(c in cadena for c in "Γζα∞′₂"):
        f = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", tam)
        d.text(xy, cadena, font=f, anchor=ancla, fill=color)
    else:
        d.text(xy, cadena, font=fuente(tam, peso), anchor=ancla, fill=color)


def cargar_logo(tam=112):
    """Logo v2 circuito dorado recortado en círculo.

    Parámetros: lado px. Devuelve RGBA; sin archivo, nodo dorado.
    """
    ruta = RAIZ / "assets" / "logo-v2.png"
    salida = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    if ruta.exists():
        logo = Image.open(ruta).convert("RGB").resize((tam, tam))
        mascara = Image.new("L", (tam, tam), 0)
        ImageDraw.Draw(mascara).ellipse([2, 2, tam - 2, tam - 2], fill=255)
        salida.paste(logo, (0, 0), mascara)
        return salida
    d = ImageDraw.Draw(salida)
    d.ellipse([4, 4, tam - 4, tam - 4], outline=DORADO, width=8)
    return salida


LOGO = cargar_logo()


def fondo():
    """Fondo carbón con resplandor vino alto. Devuelve RGB 9:16."""
    img = Image.new("RGB", (ANCHO, ALTO), CARBON)
    d = ImageDraw.Draw(img, "RGBA")
    for r in range(640, 0, -40):
        alfa = int(48 * (1 - r / 640))
        d.ellipse([ANCHO / 2 - r, -r * 0.72, ANCHO / 2 + r, r * 0.72],
                  fill=VINO + (alfa,))
    return img


FONDO = fondo()


def cabecera(img, d):
    """Logo v2, REOX LAB y pastilla de herramienta.

    Parámetros: imagen y dibujo. Sin retorno.
    """
    img.paste(LOGO, (52, 40), LOGO)
    texto(d, (188, 62), "REOX LAB", 58, BLANCO, "ExtraBold", "la")
    texto(d, (190, 128), "Ciencia y tecnología sin humo", 30, GRIS,
          "SemiBold", "la")
    d.rounded_rectangle([52, 178, 560, 236], 29, fill=VINO)
    texto(d, (306, 192), "Simulado con Python / NumPy", 31, BLANCO, "SemiBold")


def fase_en(t):
    """Fase del esqueleto §2.3 en el instante t (segundos).

    Devuelve gancho/referencia/cambio/codigo/bucle/contraste/
    veredicto/tarjeta.
    """
    for limite, nombre in [(3, "gancho"), (10, "referencia"), (20, "cambio"),
                           (24, "codigo"), (27, "bucle"), (36, "contraste"),
                           (42, "veredicto"), (45.1, "tarjeta")]:
        if t < limite:
            return nombre
    return "tarjeta"


# Panel principal: x en [-2,95, 2,75], y en [-1,75, 1,75] (mapa)
ESCALA = 160.0
CX, CY = 540.0, 980.0


def a_px(z):
    """Convierte un complejo z del plano del mapa a píxeles.

    Parámetros: z complejo. Devuelve (px, py) en el panel.
    """
    return (CX + (z.real + 0.1) * ESCALA, CY - z.imag * ESCALA)


def panel(d):
    """Panel grande del flujo. Parámetros: dibujo. Sin retorno."""
    d.rounded_rectangle([44, 500, 1036, 1460], 36, fill=PANEL,
                        outline=(70, 62, 58), width=3)


def ala(d, relleno=(58, 20, 32), borde=DORADO, ancho=6):
    """Dibuja el ala de Joukowski grande en el panel.

    Parámetros: dibujo, relleno, borde y ancho. Sin retorno.
    """
    puntos = [a_px(z) for z in modelo.contorno(360)]
    d.polygon(puntos, fill=relleno)
    d.line(puntos + [puntos[0]], fill=borde, width=ancho, joint="curve")


def trayectorias(alfa, gamma, n_semillas=44, pasos=460):
    """Trayectorias de partículas del flujo para un caso.

    Parámetros: alfa en grados, gamma (None = Kutta), semillas y
    pasos RK2 de dt=0,02. Devuelve lista de listas de (z, |u|);
    una trayectoria se corta si entra al ala o la velocidad se
    dispara (singularidad con Γ=0 en el borde de salida).
    """
    rng = np.random.default_rng(11)
    casos = []
    for i in range(n_semillas):
        y0 = -1.55 + 3.1 * i / (n_semillas - 1)
        z = complex(-2.9 - rng.uniform(0, 0.4), y0)
        camino = []
        for _ in range(pasos):
            v = modelo.velocidad(z, alfa, gamma)
            if abs(v) > 6 or abs(modelo._zeta_desde_z(z) - modelo.Z0) < modelo.R:
                break
            camino.append((z, abs(v)))
            v2 = modelo.velocidad(z + v * 0.02, alfa, gamma)
            z = z + (v + v2) / 2 * 0.02
            if z.real > 2.8:
                break
        if len(camino) > 40:
            casos.append(camino)
    return casos


FLUJO_6 = trayectorias(6.0, None)
FLUJO_0 = trayectorias(0.0, None)
FLUJO_SIN_GAMMA = trayectorias(6.0, 0.0)


def color_velocidad(u):
    """Color por velocidad: cian lento, dorado medio, rosa rápido.

    Parámetros: u = |velocidad|/V∞. Devuelve tupla RGB.
    """
    f = max(0.0, min(1.0, (u - 0.6) / 1.3))
    if f < 0.5:
        g = f * 2
        return tuple(int(CIAN[i] + (DORADO[i] - CIAN[i]) * g) for i in range(3))
    g = (f - 0.5) * 2
    return tuple(int(DORADO[i] + (ROSA[i] - DORADO[i]) * g) for i in range(3))


def flujo(d, casos, t, velocidad_anim=26.0):
    """Partículas en movimiento con estela, coloreadas por |u|.

    Parámetros: dibujo, trayectorias, t en s y ritmo de avance en
    pasos/s. Sin retorno. Cada semilla lleva su desfase propio.
    """
    for i, camino in enumerate(casos):
        avance = int(t * velocidad_anim + i * 37) % len(camino)
        for j in range(max(0, avance - 14), avance + 1):
            z, u = camino[j]
            px, py = a_px(z)
            if not (52 < px < 1028 and 508 < py < 1452):
                continue
            r = 7 if j == avance else 4
            d.ellipse([px - r, py - r, px + r, py + r],
                      fill=color_velocidad(u))


def camino_parcela(dy_signo):
    """Trayectoria de la parcela marcada (arriba +1, abajo −1).

    Parámetros: signo de ±0,05c desde la x del borde de ataque.
    Devuelve lista de (tiempo en c/V∞, z) hasta el borde de salida.
    """
    c = RES["cuerda"]
    ataque = min(modelo.contorno(4000), key=lambda z: z.real)
    z = ataque.real + (ataque.imag + dy_signo * 0.05 * c) * 1j
    puntos, t, dt = [(0.0, z)], 0.0, 0.004
    while z.real < 2.0 and t < 30:
        v1 = modelo.velocidad(z, 6.0)
        v2 = modelo.velocidad(z + v1 * dt, 6.0)
        z = z + (v1 + v2) / 2 * dt
        t += dt
        puntos.append((t / c, z))
    return puntos


PARCELA_ARRIBA = camino_parcela(+1)
PARCELA_ABAJO = camino_parcela(-1)


def parcelas(d, t_sim):
    """Dos parcelas marcadas corriendo con reloj común t_sim (c/V∞).

    Parámetros: dibujo y t_sim. Sin retorno. La que llega se queda
    en el borde de salida; así se ve quién gana.
    """
    for camino, color in [(PARCELA_ARRIBA, ROSA), (PARCELA_ABAJO, CIAN)]:
        visibles = [(tt, z) for tt, z in camino if tt <= t_sim]
        if len(visibles) > 1:
            d.line([a_px(z) for _, z in visibles], fill=color, width=5)
        z = visibles[-1][1] if visibles else camino[0][1]
        px, py = a_px(z)
        d.ellipse([px - 15, py - 15, px + 15, py + 15], fill=color,
                  outline=BLANCO, width=4)


def circulo_a_ala(d, fraccion):
    """Morfo círculo→ala: interpola el contorno ζ con su imagen z.

    Parámetros: dibujo y fracción 0 (círculo) a 1 (ala). Sin retorno.
    El círculo se escala ×1,6 para que se lea en el panel.
    """
    puntos = []
    for k in range(360):
        zeta = modelo.Z0 + modelo.R * complex(
            math.cos(2 * math.pi * k / 360), math.sin(2 * math.pi * k / 360))
        z = zeta + 1 / zeta
        mezcla = zeta * 1.6 * (1 - fraccion) + z * fraccion
        puntos.append(a_px(mezcla))
    d.polygon(puntos, fill=(58, 20, 32))
    d.line(puntos + [puntos[0]], fill=DORADO, width=6, joint="curve")


def codigo_breve(d):
    """Fragmento clave de código a mitad del vídeo.

    Parámetros: dibujo. Sin retorno. Cuatro líneas grandes.
    """
    d.rounded_rectangle([92, 1120, 988, 1396], 24, fill=(16, 15, 20),
                        outline=DORADO, width=3)
    lineas = ["z = zeta + 1/zeta        # Joukowski",
              "Gamma = kutta(alfa=6)    # salida suave",
              f"Cl = 2*Gamma/(V*c)       # {coma(RES['cl_6'])}",
              "parcelas: arriba llega antes"]
    for i, linea in enumerate(lineas):
        texto(d, (128, 1152 + i * 58), linea, 36,
              VERDE if i >= 2 else BLANCO, "SemiBold", "la")


def tarjeta(d):
    """Tarjeta final de suscripción, solo al final.

    Parámetros: dibujo. Sin retorno.
    """
    d.rounded_rectangle([110, 640, 970, 1240], 44, fill=VINO,
                        outline=DORADO, width=5)
    texto(d, (540, 760), "REOX LAB", 92, BLANCO, "ExtraBold")
    texto(d, (540, 900), "Ciencia y tecnología", 56, BLANCO)
    texto(d, (540, 972), "sin humo", 56, DORADO)
    texto(d, (540, 1100), "@reoxlab", 64, BLANCO, "ExtraBold")
    texto(d, (540, 1330), "Suscríbete para la siguiente simulación", 38,
          GRIS, "SemiBold")


def fotograma(t):
    """Compone el fotograma completo en el instante t.

    Parámetros: t en segundos. Devuelve imagen RGB 1080×1920.
    """
    img = FONDO.copy(); d = ImageDraw.Draw(img, "RGBA")
    cabecera(img, d)
    fase = fase_en(t)
    if fase == "gancho":
        texto(d, (540, 272), "¿El aire de arriba", 72, BLANCO, "ExtraBold")
        texto(d, (540, 356), "espera al de abajo?", 72, DORADO, "ExtraBold")
        panel(d); flujo(d, FLUJO_6, t); ala(d)
        texto(d, (540, 1520), "No. Y lo medimos con", 48, BLANCO)
        texto(d, (540, 1592), "matemática exacta", 48, CIAN)
    elif fase == "referencia":
        texto(d, (540, 272), "Un círculo se vuelve ala", 64, BLANCO, "ExtraBold")
        texto(d, (540, 352), "z = ζ + 1/ζ", 64, DORADO, "ExtraBold")
        panel(d)
        circulo_a_ala(d, min(1.0, max(0.0, (t - 3.5) / 5.5)))
        texto(d, (540, 1520), "Joukowski, 1906: el primer", 46, BLANCO)
        texto(d, (540, 1592), "perfil exacto de la historia", 46, CIAN)
    elif fase == "cambio":
        texto(d, (540, 272), "El ángulo manda", 72, BLANCO, "ExtraBold")
        if t < 15:
            texto(d, (540, 356), "α = 0°", 64, CIAN, "ExtraBold")
            panel(d); flujo(d, FLUJO_0, t); ala(d)
            texto(d, (540, 1520), f"Cl = {coma(RES['cl_0'])}", 72, DORADO,
                  "ExtraBold")
            texto(d, (540, 1610), "ya sustenta: el ala es curva", 40, GRIS,
                  "SemiBold")
        else:
            texto(d, (540, 356), "α = 6°", 64, ROSA, "ExtraBold")
            panel(d); flujo(d, FLUJO_6, t); ala(d)
            texto(d, (540, 1520), f"Cl = {coma(RES['cl_6'])}", 72, DORADO,
                  "ExtraBold")
            texto(d, (540, 1610), "más del doble de sustentación", 40, GRIS,
                  "SemiBold")
    elif fase == "codigo":
        texto(d, (540, 272), "Así se midió", 72, BLANCO, "ExtraBold")
        panel(d); flujo(d, FLUJO_6, t); ala(d); codigo_breve(d)
        texto(d, (540, 1520), "Código completo en el repo", 42, GRIS,
              "SemiBold")
    elif fase == "bucle":
        texto(d, (540, 272), "Soltamos dos parcelas", 68, BLANCO, "ExtraBold")
        texto(d, (540, 352), "a la vez, arriba y abajo", 52, DORADO)
        panel(d); flujo(d, FLUJO_6, t, 14.0); ala(d)
        parcelas(d, (t - 24) / 3 * 0.55)
        texto(d, (540, 1520), "¿Llegan juntas al borde", 48, BLANCO)
        texto(d, (540, 1592), "de salida?", 48, CIAN)
    elif fase == "contraste":
        texto(d, (540, 272), "Arriba llega antes", 72, BLANCO, "ExtraBold")
        panel(d); flujo(d, FLUJO_6, t, 14.0); ala(d)
        t_sim = 0.55 + (t - 27) / 9 * 0.95
        parcelas(d, t_sim)
        if t_sim >= RES["t_arriba"]:
            texto(d, (540, 1506), f"arriba {coma(RES['t_arriba'])} c/V∞", 58,
                  ROSA, "ExtraBold")
        if t_sim >= RES["t_abajo"]:
            texto(d, (540, 1586), f"abajo {coma(RES['t_abajo'])} c/V∞", 58,
                  CIAN, "ExtraBold")
        else:
            texto(d, (540, 1586), "abajo sigue en camino…", 44, GRIS,
                  "SemiBold")
    elif fase == "veredicto":
        texto(d, (540, 272), "Sin reencuentro: hay ala", 64, BLANCO, "ExtraBold")
        panel(d); flujo(d, FLUJO_6, t); ala(d)
        texto(d, (540, 1506), f"Cl = {coma(RES['cl_6'])} a α = 6°", 64,
              DORADO, "ExtraBold")
        texto(d, (540, 1596),
              f"arriba {coma(RES['t_arriba'])} · abajo {coma(RES['t_abajo'])} c/V∞",
              44, CIAN)
    else:
        tarjeta(d)
    if fase != "tarjeta":
        texto(d, (540, 1788),
              "Música clásica de dominio público, sintetizada en código",
              29, GRIS, "SemiBold")
    return img


def main():
    """Renderiza 45,0 s y la portada t=30 s con ffmpeg.

    Sin parámetros. Sin retorno; escribe MP4 y PNG junto al script.
    """
    total = int(DURACION * FPS)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS), "-i", "-",
           "-i", str(MUSICA), "-t", "45.0", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
           "-c:a", "aac", "-b:a", "192k", "-shortest", str(SALIDA)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(total):
        proc.stdin.write(fotograma(i / FPS).tobytes())
    proc.stdin.close(); proc.wait()
    fotograma(30.0).save(PORTADA)
    print(SALIDA, PORTADA)


if __name__ == "__main__":
    main()
