import numpy as np

def interpolacion_lagrange(x_pts, y_pts, x):
    x_pts = np.array(x_pts, dtype=float)
    y_pts = np.array(y_pts, dtype=float)

    x_eval = np.atleast_1d(x).astype(float)
    y_eval = np.zeros_like(x_eval)

    n = len(x_pts)

    for i in range(n):
        L = np.ones_like(x_eval)

        for j in range(n):
            if i != j:
                L *= (x_eval - x_pts[j]) / (x_pts[i] - x_pts[j])

        y_eval += y_pts[i] * L

    return y_eval, None


# ✅ esta es solo para mostrar el polinomio simple
def formula_polinomio(x_pts, y_pts):
    import numpy as np
    from fractions import Fraction

    n = len(x_pts)
    P = np.poly1d([0.0])

    for i in range(n):
        Li = np.poly1d([1.0])
        for j in range(n):
            if i != j:
                Li *= np.poly1d([1.0, -x_pts[j]]) / (x_pts[i] - x_pts[j])

        P += y_pts[i] * Li

    coef = P.c
    grado = len(coef) - 1
    partes = []

    for i, c in enumerate(coef):
        if abs(c) < 1e-10:
            continue

        exp = grado - i
        frac = Fraction(c).limit_denominator(1000)

        signo = "-" if frac < 0 else "+"
        valor = abs(frac)

        if exp == 0:
            termino = f"{valor}"
        elif exp == 1:
            termino = f"{'' if valor == 1 else valor}x"
        else:
            termino = f"{'' if valor == 1 else valor}x^{exp}"

        partes.append((signo, termino))

    if not partes:
        return "0"

    signo0, term0 = partes[0]
    resultado = f"-{term0}" if signo0 == "-" else term0

    for signo, term in partes[1:]:
        resultado += f" {signo} {term}"

    return resultado