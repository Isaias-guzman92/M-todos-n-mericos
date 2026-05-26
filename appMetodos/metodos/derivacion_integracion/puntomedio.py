import numpy as np
import sympy as sp

X = sp.Symbol('x')


def f(func, x):
    if callable(func):
        return func(x)

    if not isinstance(func, str):
        raise ValueError("La función debe ser texto o función")

    func = func.replace("^", "**")

    try:
        expr = sp.sympify(func)
        f_lamb = sp.lambdify(X, expr, modules=["numpy"])
        y = f_lamb(x)
        return np.array(y, dtype=float)
    except Exception as e:
        raise ValueError(f"Función inválida: {func}") from e


def punto_medio(func, a, b, n):
    if n <= 0:
        raise ValueError("n debe ser mayor que 0")

    h = (b - a) / n
    tabla = []

    suma = 0.0
    for i in range(n):
        xi     = a + i * h
        xi_1   = a + (i + 1) * h
        xm     = (xi + xi_1) / 2
        fxm    = float(f(func, xm))
        suma  += fxm
        tabla.append((xm, fxm))

    integral = h * suma
    return float(integral), tabla