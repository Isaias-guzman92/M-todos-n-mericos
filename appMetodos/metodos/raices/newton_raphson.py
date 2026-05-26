import numpy as np


def procesar_funcion(func_str):
    # Eliminar "=0" o "= 0" al final
    func_str = func_str.strip()
    if "=" in func_str:
        func_str = func_str.split("=")[0].strip()

    func_str = func_str.lower().replace(" ", "")
    func_str = func_str.replace("^", "**")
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


def derivada(func_str, x, h=1e-5):
    return (f(func_str, x + h) - f(func_str, x - h)) / (2 * h)


def newton_raphson(func_str, x0, tol=1e-6, max_iter=50):
    iteraciones = []
    x = x0

    for i in range(max_iter):
        fx = f(func_str, x)
        dfx = derivada(func_str, x)

        if dfx == 0:
            raise ValueError("Derivada cero")

        x_new = x - fx / dfx
        error = abs(x_new - x)

        iteraciones.append({
            "i": i,
            "x": x,
            "fx": fx,
            "dfx": dfx,
            "error": error
        })

        if error < tol:
            return x_new, iteraciones

        x = x_new

    return x, iteraciones