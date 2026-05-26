import numpy as np
import sympy as sp

# ===============================
# 🔥 MOTOR SIMBÓLICO GLOBAL (OPTIMIZADO)
# ===============================
X = sp.Symbol('x')


# ===============================
# 🔹 FUNCIÓN PRO MEJORADA
# ===============================
def f(func, x):

    if callable(func):
        return func(x)

    if not isinstance(func, str):
        raise ValueError("La función debe ser texto o función")

    # 🔥 mejora clave: aceptar ^
    func = func.replace("^", "**")

    try:
        expr = sp.sympify(func)
        f_lamb = sp.lambdify(X, expr, modules=["numpy"])

        y = f_lamb(x)

        # 🔥 seguridad extra: si viene escalar raro
        return np.array(y, dtype=float)

    except Exception as e:
        raise ValueError(f"Función inválida: {func}") from e


# ===============================
# 🔹 SIMPSON PRO (ROBUSTO)
# ===============================
def simpson(func, a, b, n):

    if n % 2 != 0:
        raise ValueError("n debe ser par")

    if n <= 0:
        raise ValueError("n debe ser mayor que 0")

    h = (b - a) / n
    x = np.linspace(a, b, n + 1)

    y = f(func, x)

    # asegurar array limpio
    y = np.array(y, dtype=float)

    suma = y[0] + y[-1]

    # 🔥 vectorización parcial (más rápido que loop puro)
    for i in range(1, n):
        suma += (4 if i % 2 != 0 else 2) * y[i]

    integral = (h / 3) * suma

    tabla = list(zip(x, y))

    return float(integral), tabla