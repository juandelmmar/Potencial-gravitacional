"""
POTENCIAL GRAVITACIONAL TERRESTRE
Backend Flask — Geodesia Fisica | Miguel Avila
"""
import math, os
from flask import Flask, send_from_directory, request, jsonify

BASE = os.path.dirname(os.path.abspath(__file__))
app  = Flask(__name__)

# ── Constantes GRS-80 / WGS-84 ───────────────────────────────────────────
KM = 3.986004418e14
a  = 6_378_137.0
f  = 1.0 / 298.257222101
A2 = 1.62329e-3 * a**2
A3 = 2.29e-6    * a**3
A4 = 9.3e-6     * a**4
A5 = 2.3e-7     * a**5

# ── Calculo ───────────────────────────────────────────────────────────────
def calcular(phi_deg):
    phi  = math.radians(phi_deg)
    sp   = math.sin(phi);  sp2 = sp**2;  sp4 = sp**4
    s2p  = math.sin(2*phi); s2p2 = s2p**2
    r    = a * (1.0 - f * sp2)
    km_r = KM / r
    esf  = 1.0 + (A2/r**2)*(1/3 - sp2)
    ach  = (A3/r**3)*(2.5*sp2 - 1.5) + (A5/r**5)*(15/8 - 35/4*sp2 + 63/8*sp4)*sp
    asi  = (A4/r**4)*(3/35 + sp2/7 - 0.25*s2p2)
    ae   = km_r * esf
    aa   = km_r * ach
    aa2  = km_r * asi
    return dict(phi=phi_deg, r=r, km_r=km_r,
                ae=ae, aa=aa, aa2=aa2,
                o0=km_r, o2=km_r*(A2/r**2)*(1/3-sp2), o35=aa, o4=aa2,
                V=ae+aa+aa2)

# ── Rutas ─────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(os.path.join(BASE, "templates"), "index.html")

@app.route("/api/calcular", methods=["POST"])
def api_calcular():
    d   = request.get_json(force=True, silent=True) or {}
    phi = float(d.get("phi", 0))
    if d.get("hem","N").upper() == "S":
        phi = -abs(phi)
    return jsonify(calcular(phi))

@app.route("/api/tabla")
def api_tabla():
    return jsonify([calcular(float(p)) for p in range(91)])

if __name__ == "__main__":
    print("\n  POTENCIAL GRAVITACIONAL => http://127.0.0.1:5000\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
