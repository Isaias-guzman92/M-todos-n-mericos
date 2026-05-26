import numpy as np
import re


def procesar_funcion(func_str):
    func_str = func_str.strip()
    if "=" in func_str:
        func_str = func_str.split("=")[0].strip()

    func_str = func_str.lower().replace(" ", "")
    func_str = func_str.replace("^", "**")

    func_str = re.sub(r'([a-z0-9_]+)\*\*\(1/2\)', r'np.sqrt(\1)', func_str)
    func_str = re.sub(r'([a-z0-9_]+)\*\*0\.5', r'np.sqrt(\1)', func_str)

    func_str = func_str.replace("pi", "np.pi")
    func_str = func_str.replace("e**", "np.exp")
    func_str = func_str.replace("exp", "np.exp")
    func_str = func_str.replace("sin", "np.sin")
    func_str = func_str.replace("cos", "np.cos")
    func_str = func_str.replace("tan", "np.tan")
    func_str = func_str.replace("log", "np.log")
    func_str = func_str.replace("sqrt", "np.sqrt")

    return func_str


def f(func_str, x):
    func_str = procesar_funcion(func_str)
    return eval(func_str, {"np": np, "x": x})


def secante(func_str, x0, x1, tol=1e-6, max_iter=50):
    iteraciones = []

    for i in range(max_iter):
        fx0 = f(func_str, x0)
        fx1 = f(func_str, x1)

        if abs(fx1 - fx0) < 1e-12:
            raise ValueError("División por cero en el método de la secante")

        x_new = x1 - fx1 * (x1 - x0) / (fx1 - fx0)
        error = abs(x_new - x1)

        iteraciones.append({
            "i": i,
            "x0": x0,
            "x1": x1,
            "fx1": fx1,
            "x_new": x_new,
            "error": error
        })

        if error < tol:
            return x_new, iteraciones

        x0 = x1
        x1 = x_new

    return x1, iteraciones