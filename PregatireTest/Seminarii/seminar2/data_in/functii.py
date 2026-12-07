import numpy as np
import pandas as pd
from scipy.spatial import distance


def nan_replace(x: np.ndarray):
    is_nan = np.isnan(x)
    # print(is_nan)
    k = np.where(is_nan)
    # print(k)
    x[k] = np.nanmean(x[:, k[1]], axis=0)


def salvare_matrice(
    x: np.ndarray, index_linie=None, index_coloana=None, fisier="data_out/out.csv"
):
    t = pd.DataFrame(x, index_linie, index_coloana)
    t.to_csv(fisier)


def calcul_inertii(x: np.ndarray, y: np.ndarray):
    centru = np.mean(x, axis=0)
    distante = distance.cdist(x, centru.reshape(1, -1), metric="euclidean")
    # print(distante)
    inertia = np.sum(distante**2)
    # print(inertia)
    inertii = {}
    inertii["Totala"] = inertia
    grupe = np.unique(y)
    q = len(grupe)
    for k in range(q):
        x_ = x[y == grupe[k], :]
        centru_k = np.mean(x_, axis=0)
        distante_k = distance.cdist(x, centru_k.reshape(1, -1), metric="euclidean")
        inertia_k = np.sum(distante_k**2)
        inertii[grupe[k]] = inertia_k
    return inertii
