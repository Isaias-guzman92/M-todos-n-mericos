import numpy as np
import sympy as sp

# ===============================
# 🔥 MOTOR SIMBÓLICO GLOBAL
# ===============================
X = sp.Symbol('x')


# ===============================
# 🔹 FUNCIÓN EVALUADORA (IGUAL QUE SIMPSON)
# ===============================
def f(func, x):

    # si ya es función Python
    if callable(func):
        return func(x)

    if not isinstance(func, str):
        raise ValueError("La función debe ser texto o función")

    # soporta ^
    func = func.replace("^", "**")

    try:
        expr = sp.sympify(func)
        f_lamb = sp.lambdify(X, expr, modules=["numpy"])

        y = f_lamb(x)

        return np.array(y, dtype=float)

    except Exception as e:
        raise ValueError(f"Función inválida: {func}") from e


# ===============================
# 🔷 MÉTODO DEL TRAPECIO COMPUESTO
# ===============================
def trapecio(func, a, b, n):

    if n <= 0:
        raise ValueError("n debe ser mayor que 0")

    h = (b - a) / n
    x = np.linspace(a, b, n + 1)

    y = f(func, x)

    y = np.array(y, dtype=float)

    # fórmula del trapecio
    suma = y[0] + y[-1]

    for i in range(1, n):
        suma += 2 * y[i]

    integral = (h / 2) * suma

    tabla = list(zip(x, y))

    return float(integral), tabla