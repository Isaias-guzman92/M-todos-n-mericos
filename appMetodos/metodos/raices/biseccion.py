import numpy as np

# ─────────────────────────────────────────────
# Evaluar función desde string
# ─────────────────────────────────────────────
def f(func_str, x):
    """
    Evalúa una función escrita como string.
    Ejemplo: "x^3 - x - 2"
    """
    try:
        # Reemplazar ^ por ** para potencia
        func_str = func_str.replace("^", "**")

        # Variables permitidas
        allowed = {
            "x": x,
            "np": np,
            "sin": np.sin,
            "cos": np.cos,
            "tan": np.tan,
            "exp": np.exp,
            "log": np.log,
            "sqrt": np.sqrt,
            "pi": np.pi,
            "e": np.e
        }

        return eval(func_str, {"__builtins__": {}}, allowed)

    except Exception as e:
        raise ValueError(f"Error en la función: {e}")


# ─────────────────────────────────────────────
# Método de Bisección
# ─────────────────────────────────────────────
def biseccion(func_str, a, b, tol=1e-6, max_iter=100):
    """
    Método de bisección compatible con UI.

    Retorna:
    - raíz
    - lista de iteraciones (diccionarios)
    """

    fa = f(func_str, a)
    fb = f(func_str, b)

    if fa * fb >= 0:
        raise ValueError("El intervalo no cumple f(a)*f(b) < 0")

    iteraciones = []
    c_anterior = None

    for i in range(max_iter):
        c = (a + b) / 2
        fc = f(func_str, c)

        # Calcular error
        if c_anterior is None:
            error = abs(b - a)
        else:
            error = abs(c - c_anterior)

        # Guardar iteración (formato que tu UI espera)
        iteraciones.append({
            "i": i,
            "a": a,
            "b": b,
            "c": c,
            "fc": fc,
            "error": error
        })

        # Criterio de paro
        if abs(fc) < tol or error < tol:
            return c, iteraciones

        # Actualizar intervalo
        if fa * fc < 0:
            b = c
            fb = fc
        else:
            a = c
            fa = fc

        c_anterior = c

    return c, iteraciones