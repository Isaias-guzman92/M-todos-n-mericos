import numpy as np
import sympy as sp

X = sp.Symbol('x')
Y = sp.Symbol('y')


def f(func, x, y):
    """Evalúa f(x, y) desde string. Ejemplo: 'x + y', 'x*y - 1'"""
    if callable(func):
        return func(x, y)

    if not isinstance(func, str):
        raise ValueError("La función debe ser texto")

    func = func.replace("^", "**")

    try:
        expr = sp.sympify(func)
        f_lamb = sp.lambdify((X, Y), expr, modules=["numpy"])
        result = f_lamb(x, y)
        return float(np.array(result, dtype=float))
    except Exception as e:
        raise ValueError(f"Función inválida: {func}") from e


def euler(func, x0, y0, h, n):
    """
    Método de Euler para EDOs: y' = f(x, y)

    Parámetros:
        func : string con f(x, y)
        x0   : valor inicial de x
        y0   : valor inicial de y
        h    : tamaño de paso
        n    : número de pasos

    Retorna:
        tabla: lista de dicts {i, x, y, f(x,y)}
    """
    if h <= 0:
        raise ValueError("h debe ser mayor que 0")
    if n <= 0:
        raise ValueError("n debe ser mayor que 0")

    tabla = []
    x, y = float(x0), float(y0)

    for i in range(n + 1):
        fxy = f(func, x, y)
        tabla.append({
            "i":   i,
            "x":   x,
            "y":   y,
            "fxy": fxy,
        })
        if i < n:
            y = y + h * fxy
            x = x + h

    return tabla