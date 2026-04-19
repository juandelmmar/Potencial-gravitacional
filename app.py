"""
POTENCIAL GRAVITACIONAL TERRESTRE
Backend Flask — Geodesia Fisica | Miguel Avila
Constantes GRS-80 / WGS-84 corregidas
"""
import math, os
from flask import Flask, send_from_directory, request, jsonify

BASE = os.path.dirname(os.path.abspath(__file__))
app  = Flask(__name__, template_folder=os.path.join(BASE, "templates"))

# ── Constantes GRS-80 / WGS-84 ───────────────────────────────────────────
GM  = 3.986004418e14       # m³/s²  — producto gravitacional geocéntrico
a   = 6_378_137.0          # m      — semieje mayor
f   = 1.0 / 298.257222101  # —       aplanamiento

# Coeficientes zonales GRS-80 (adimensionales)
J2  =  1.08263e-3
J3  = -2.53215e-6
J4  = -1.61099e-6
J5  = -2.27596e-7

# ── Calculo ───────────────────────────────────────────────────────────────
def calcular(phi_deg):
    phi  = math.radians(phi_deg)
    sp   = math.sin(phi)
    sp2  = sp ** 2
    sp4  = sp ** 4

    # Radio parametrizado
    r    = a * (1.0 - f * sp2)

    # Razón a/r
    ar   = a / r
    ar2  = ar ** 2
    ar3  = ar ** 3
    ar4  = ar ** 4
    ar5  = ar ** 5

    # KM/r — esfera pura (Orden 0)
    o0   = GM / r

    # Orden 2 — J2 · P2(sin φ)   P2(x) = (3x²-1)/2  → con signo correcto
    # Convención: V += -J2*(a/r)²*(3sin²φ-1)/2 * GM/r
    P2   = (3.0 * sp2 - 1.0) / 2.0
    o2   = o0 * (-J2) * ar2 * P2

    # Orden 3+5 — términos impares (asimétricos N-S)
    # J3·P3  P3(x)= (5x³-3x)/2
    P3   = sp * (5.0 * sp2 - 3.0) / 2.0
    # J5·P5  P5(x)= (63x⁵-70x³+15x)/8
    P5   = sp * (63.0 * sp4 - 70.0 * sp2 + 15.0) / 8.0
    o35  = o0 * ((-J3) * ar3 * P3 + (-J5) * ar5 * P5)

    # Orden 4 — J4·P4  P4(x)= (35x⁴-30x²+3)/8
    P4   = (35.0 * sp4 - 30.0 * sp2 + 3.0) / 8.0
    o4   = o0 * (-J4) * ar4 * P4

    # Aportes agrupados (como los muestra la UI)
    ae   = o0 + o2          # Esfera + Ord 2
    aa   = o35              # Achatamiento Ord 3+5
    aa2  = o4               # Asimetría ecuatorial Ord 4

    V    = ae + aa + aa2

    # Aportes "reales" = cada término × (KM/r)  [para la nueva fila]
    # NOTA: los aportes ya están en J/kg; los "reales" son los mismos valores
    # adimensionalizados multiplicados por KM/r base, es decir:
    #   coef_adim = aporte / o0
    #   aporte_real = coef_adim * o0 = aporte  (ya son el valor real)
    # Lo que se muestra en la nueva fila es el coeficiente adimensional × KM/r_base
    # es decir cada término dividido por o0 y luego × o0 = el mismo valor.
    # Interpretación correcta: "aporte real" = el valor dimensional ya calculado.
    # Se expone también el coeficiente adimensional de cada orden para mostrar en tabla.
    c2   = (-J2) * ar2 * P2
    c35  = (-J3) * ar3 * P3 + (-J5) * ar5 * P5
    c4   = (-J4) * ar4 * P4

    return dict(
        phi   = phi_deg,
        r     = r,
        km_r  = o0,
        # aportes agrupados (J/kg)
        ae    = ae,
        aa    = aa,
        aa2   = aa2,
        V     = V,
        # desglose por orden (J/kg)
        o0    = o0,
        o2    = o2,
        o35   = o35,
        o4    = o4,
        # coeficientes adimensionales × KM/r (para fila "real" = o0 × coef)
        r0    = o0,          # real ord 0  = KM/r
        r2    = o2,          # real ord 2
        r35   = o35,         # real ord 3+5
        r4    = o4,          # real ord 4
        rV    = V,           # potencial total real
    )

# ── Rutas ─────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(os.path.join(BASE, "templates"), "index.html")

@app.route("/api/calcular", methods=["POST"])
def api_calcular():
    d   = request.get_json(force=True, silent=True) or {}
    phi = float(d.get("phi", 0))
    if d.get("hem", "N").upper() == "S":
        phi = -abs(phi)
    return jsonify(calcular(phi))

@app.route("/api/tabla")
def api_tabla():
    return jsonify([calcular(float(p)) for p in range(91)])

if __name__ == "__main__":
    print("\n  POTENCIAL GRAVITACIONAL => http://127.0.0.1:5000\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
