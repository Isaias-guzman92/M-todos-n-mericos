import numpy as np
from fractions import Fraction


def interpolacion_newton(x_pts, y_pts, x_eval):
    x = np.array(x_pts, dtype=float)
    y = np.array(y_pts, dtype=float)
    n = len(x)

    # Diferencias divididas
    coef = y.copy()
    for j in range(1, n):
        coef[j:n] = (coef[j:n] - coef[j-1:n-1]) / (x[j:n] - x[0:n-j])

    # Evaluación tipo Horner
    x_eval_arr = np.atleast_1d(x_eval).astype(float)
    y_eval = np.zeros_like(x_eval_arr) + coef[-1]

    for k in range(n-2, -1, -1):
        y_eval = y_eval * (x_eval_arr - x[k]) + coef[k]

    return y_eval, coef


def polinomio_newton(x_pts, coef):
    n = len(x_pts)
    partes = []

    for i in range(n):
        if abs(coef[i]) < 1e-12:
            continue

        c = Fraction(coef[i]).limit_denominator(1000)
        if c.denominator == 1:
            c_str = str(abs(c.numerator))
        else:
            c_str = f"{abs(c.numerator)}/{c.denominator}"

        signo = "-" if coef[i] < 0 else "+"

        if i == 0:
            termino = c_str
        elif i == 1:
            termino = f"{c_str}(x - {x_pts[0]:.4g})"
        else:
            factores = " * ".join([f"(x - {x_pts[k]:.4g})" for k in range(i)])
            termino = f"{c_str}{factores}"

        partes.append((signo, termino))

    if not partes:
        return "0"

    signo0, term0 = partes[0]
    resultado = f"-{term0}" if signo0 == "-" else term0

    for signo, term in partes[1:]:
        resultado += f" {signo} {term}"

    return resultado


# Alias
formula_newton = polinomio_newton