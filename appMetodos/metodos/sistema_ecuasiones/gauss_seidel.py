import numpy as np


def gauss_seidel(A, b, tol=1e-6, max_iter=100):
    """
    Método de Gauss-Seidel para resolver sistemas Ax = b

    Parámetros:
        A       : matriz de coeficientes (lista de listas o np.array)
        b       : vector de términos independientes
        tol     : tolerancia de convergencia
        max_iter: máximo de iteraciones

    Retorna:
        x      : solución aproximada
        tabla  : lista de dicts con iteraciones
    """
    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)
    n = len(b)

    # Verificar diagonal dominante (advertencia)
    for i in range(n):
        diag = abs(A[i][i])
        suma = sum(abs(A[i][j]) for j in range(n) if j != i)
        if diag < suma:
            raise ValueError(
                f"La matriz no es diagonal dominante en la fila {i+1}. "
                "El método puede no converger."
            )

    x = np.zeros(n)
    tabla = []

    for k in range(max_iter):
        x_old = x.copy()

        for i in range(n):
            suma = sum(A[i][j] * x[j] for j in range(n) if j != i)
            x[i] = (b[i] - suma) / A[i][i]

        error = np.max(np.abs(x - x_old))

        tabla.append({
            "i":     k,
            "x":     x.copy(),
            "error": error,
        })

        if error < tol:
            return x, tabla

    return x, tabla