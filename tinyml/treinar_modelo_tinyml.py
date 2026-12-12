#!/usr/bin/env python3
"""
Pipeline reproduzivel de TinyML embarcado (MLP 4-8-3) para classificacao de
conforto ambiental em aviarios — Projeto AviSense-OestePR (PPGTCA / TCA29).

Caracteristicas principais:
  - 100% Python padrao (stdlib apenas; zero dependencias externas / sem GPU).
  - Dataset SINTETICO DE EXEMPLO (explicitamente rotulado) baseado nos set-points
    zootecnicos da 1a a 6a semana (config_setpoints.h) e no perfil climatico
    Koppen Cfa do Oeste do Parana, com ruido instrumental realista dos sensores
    calibrados no Ciclo 05 (BME280, MQ-135 compensado e MH-Z19B).
  - Arquitetura MLP 4-8-3 (inspirada no Avi-Sense ViewFarm, Trujillo USP/FZEA 2024):
      Entradas (4): [delta_t_c, ur_pct, nh3_ppm, co2_ppm] com padronizacao Z-score
      Oculta   (8): ReLU
      Saida    (3): Softmax -> 0: Confortavel, 1: Alerta Baixo, 2: Alerta Critico
  - Divisao estratificada 80% treino / 20% validacao, otimizador Adam + L2.
  - Artefatos gerados:
      1. tinyml/metricas_tinyml_exemplo.json
      2. tinyml/graficos/matriz-confusao-tinyml.svg (XML validado)
      3. firmware/avisense_oestepr/modelo_tinyml.h (header C++ pronto p/ ESP32)

Uso:
    python tinyml/treinar_modelo_tinyml.py
"""

from __future__ import annotations

import datetime as dt
import json
import math
import random
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

# =============================================================================
# 1. CONFIGURACAO REPRODUZIVEL E TABELA ZOOTECNICA (SINCRONIZADA COM FIRMWARE)
# =============================================================================

SEED = 20260429
N_AMOSTRAS_TOTAL = 3600  # 1200 por classe (200 por semana x classe)
FRACAO_TREINO = 0.80

NOMES_CLASSES = ["Confortavel", "Alerta Baixo", "Alerta Critico"]
NOMES_FEATURES = ["delta_t_c", "ur_pct", "nh3_ppm", "co2_ppm"]
DESCRICOES_FEATURES = [
    "Desvio termico dT = T_medida - T_alvo(semana) [C]",
    "Umidade relativa calibrada UR [%]",
    "Concentracao de amonia compensada NH3 [ppm]",
    "Concentracao de dioxido de carbono CO2 [ppm]",
]

# Tabela zootecnica identica a firmware/avisense_oestepr/config_setpoints.h
SETPOINTS_SEMANA: Dict[int, Dict[str, float]] = {
    1: {
        "t_alvo": 32.0, "t_min": 30.5, "t_max": 33.5,
        "ur_min": 55.0, "ur_max": 65.0,
        "itu_alerta": 82.0, "itu_critico": 85.0,
        "nh3_alerta": 15.0, "nh3_critico": 20.0,
        "co2_alerta": 2500.0, "co2_critico": 3000.0,
    },
    2: {
        "t_alvo": 29.0, "t_min": 27.5, "t_max": 30.5,
        "ur_min": 55.0, "ur_max": 68.0,
        "itu_alerta": 79.0, "itu_critico": 82.0,
        "nh3_alerta": 15.0, "nh3_critico": 20.0,
        "co2_alerta": 2500.0, "co2_critico": 3000.0,
    },
    3: {
        "t_alvo": 26.5, "t_min": 25.0, "t_max": 28.0,
        "ur_min": 55.0, "ur_max": 70.0,
        "itu_alerta": 76.0, "itu_critico": 80.0,
        "nh3_alerta": 18.0, "nh3_critico": 25.0,
        "co2_alerta": 2500.0, "co2_critico": 3000.0,
    },
    4: {
        "t_alvo": 24.0, "t_min": 22.5, "t_max": 26.0,
        "ur_min": 55.0, "ur_max": 70.0,
        "itu_alerta": 74.0, "itu_critico": 78.0,
        "nh3_alerta": 20.0, "nh3_critico": 25.0,
        "co2_alerta": 2500.0, "co2_critico": 3000.0,
    },
    5: {
        "t_alvo": 22.0, "t_min": 20.5, "t_max": 24.5,
        "ur_min": 55.0, "ur_max": 70.0,
        "itu_alerta": 73.0, "itu_critico": 77.0,
        "nh3_alerta": 20.0, "nh3_critico": 25.0,
        "co2_alerta": 2500.0, "co2_critico": 3000.0,
    },
    6: {
        "t_alvo": 20.5, "t_min": 19.0, "t_max": 23.0,
        "ur_min": 55.0, "ur_max": 70.0,
        "itu_alerta": 72.0, "itu_critico": 76.0,
        "nh3_alerta": 20.0, "nh3_critico": 25.0,
        "co2_alerta": 2500.0, "co2_critico": 3000.0,
    },
}

# Incertezas instrumentais realistas apos calibracao (Ciclos 02 e 05)
RUIDO_SENSOR = {
    "temp_c": 0.28,   # BME280 calibrado + micro-flutuacao espacial (C)
    "ur_pct": 1.80,   # BME280 calibrado (% UR)
    "nh3_ppm": 1.35,  # MQ-135 compensado T/UR (RMSE ~1,45 ppm no Ciclo 05)
    "co2_ppm": 65.0,  # MH-Z19B NDIR (+/- 50 ppm + 3% leitura)
}


def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def calcular_itu_thom(temp_c: float, ur_pct: float) -> float:
    """Indice de Temperatura e Umidade (Thom, 1959) — identico ao firmware."""
    return 0.8 * temp_c + (ur_pct / 100.0) * (temp_c - 14.4) + 46.4


def rotular_condicao_fisica(
    temp_c: float, ur_pct: float, nh3_ppm: float, co2_ppm: float, semana: int
) -> int:
    """
    Determina o rotulo zootecnico verdadeiro (0, 1 ou 2) a partir do estado
    fisico real do ambiente (antes do ruido de leitura dos sensores).

    Incorpora limiares individuais (config_setpoints.h) e interacoes nao-lineares
    termo-higrometricas (ITU, dT x UR) e sinergicas de qualidade do ar (NH3 x CO2).
    """
    sp = SETPOINTS_SEMANA[semana]
    dt_c = temp_c - sp["t_alvo"]
    itu = calcular_itu_thom(temp_c, ur_pct)

    # Criterios individuais de severidade critica (Classe 2)
    crit_temp = (dt_c >= 3.8) or (dt_c <= -3.5)
    crit_itu = (itu >= sp["itu_critico"])
    crit_termo_ur = (dt_c >= 2.7 and ur_pct >= 78.0) or (dt_c <= -2.4 and ur_pct >= 80.0)
    crit_nh3 = (nh3_ppm >= sp["nh3_critico"])
    crit_co2 = (co2_ppm >= sp["co2_critico"])
    crit_ur = (ur_pct >= 86.0) or (ur_pct <= 30.0)

    # Sinergia multi-variavel (dois ou mais fatores em estresse moderado-alto)
    fatores_elevados = 0
    if abs(dt_c) >= 2.3 or itu >= sp["itu_alerta"] + 1.0:
        fatores_elevados += 1
    if nh3_ppm >= sp["nh3_alerta"]:
        fatores_elevados += 1
    if co2_ppm >= sp["co2_alerta"] - 100.0:
        fatores_elevados += 1
    if ur_pct >= 77.0 or ur_pct <= 40.0:
        fatores_elevados += 1

    if crit_temp or crit_itu or crit_termo_ur or crit_nh3 or crit_co2 or crit_ur or fatores_elevados >= 2:
        return 2

    # Criterios de Alerta Baixo / Atencao (Classe 1)
    alerta_temp = (temp_c < sp["t_min"]) or (temp_c > sp["t_max"]) or (abs(dt_c) > 1.7)
    alerta_itu = (itu >= sp["itu_alerta"] - 0.5)
    alerta_ur = (ur_pct < sp["ur_min"] - 4.0) or (ur_pct > sp["ur_max"] + 4.0)
    alerta_nh3 = (nh3_ppm >= 12.0)
    alerta_co2 = (co2_ppm >= 2100.0)

    if alerta_temp or alerta_itu or alerta_ur or alerta_nh3 or alerta_co2:
        return 1

    return 0


def amostrar_estado_fisico(rng: random.Random, semana: int, alvo_classe: int) -> Tuple[float, float, float, float]:
    """
    Amostra estados fisicos realistas para o clima Koppen Cfa do Oeste PR
    (verao umido, ondas de calor, madrugadas frias de inverno, cama umida e
    ventilacao minima insuficiente) visando cobertura equilibrada e de fronteira.
    """
    sp = SETPOINTS_SEMANA[semana]
    t_alvo = sp["t_alvo"]

    if alvo_classe == 0:
        # Zona de termoneutralidade + amostras proximas as fronteiras internas
        dt_c = rng.gauss(0.0, 0.72)
        dt_c = clamp(dt_c, -1.65, 1.65)
        ur = rng.uniform(sp["ur_min"] - 2.5, sp["ur_max"] + 2.5)
        nh3 = rng.uniform(1.5, 11.8)
        co2 = rng.uniform(480.0, 2050.0)
        return (t_alvo + dt_c, ur, nh3, co2)

    if alvo_classe == 1:
        # Sub-cenarios de alerta baixo (termico, higrometrico ou gases)
        sub = rng.choice(["calor_mod", "frio_mod", "ur_desvio", "nh3_mod", "co2_mod", "misto_leve"])
        if sub == "calor_mod":
            dt_c = rng.uniform(1.75, 3.5)
            ur = rng.uniform(46.0, 72.0)
            nh3 = rng.uniform(3.0, 14.0)
            co2 = rng.uniform(550.0, 2100.0)
        elif sub == "frio_mod":
            dt_c = rng.uniform(-3.3, -1.75)
            ur = rng.uniform(45.0, 74.0)
            nh3 = rng.uniform(3.0, 14.0)
            co2 = rng.uniform(700.0, 2250.0)
        elif sub == "ur_desvio":
            dt_c = rng.uniform(-1.5, 1.5)
            ur = rng.choice([rng.uniform(32.0, 49.5), rng.uniform(74.5, 84.5)])
            nh3 = rng.uniform(3.0, 14.0)
            co2 = rng.uniform(550.0, 2050.0)
        elif sub == "nh3_mod":
            dt_c = rng.uniform(-1.4, 1.5)
            ur = rng.uniform(52.0, 72.0)
            nh3 = rng.uniform(12.2, sp["nh3_critico"] - 0.8)
            co2 = rng.uniform(750.0, 2200.0)
        elif sub == "co2_mod":
            dt_c = rng.uniform(-1.5, 1.4)
            ur = rng.uniform(52.0, 72.0)
            nh3 = rng.uniform(4.0, 14.0)
            co2 = rng.uniform(2120.0, 2940.0)
        else:
            dt_c = rng.uniform(-2.1, 2.2)
            ur = rng.uniform(45.0, 76.0)
            nh3 = rng.uniform(8.0, 15.5)
            co2 = rng.uniform(1400.0, 2350.0)
        return (t_alvo + dt_c, ur, nh3, co2)

    # alvo_classe == 2: eventos criticos realistas do Oeste PR
    sub = rng.choice([
        "onda_calor", "frio_inverno", "nh3_critico", "co2_critico",
        "ur_extrema", "sinergia_calor_ur", "sinergia_gases"
    ])
    if sub == "onda_calor":
        dt_c = rng.uniform(3.8, 9.5)
        ur = rng.uniform(42.0, 88.0)
        nh3 = rng.uniform(4.0, 26.0)
        co2 = rng.uniform(600.0, 2600.0)
    elif sub == "frio_inverno":
        dt_c = rng.uniform(-9.0, -3.5)
        ur = rng.uniform(45.0, 88.0)
        nh3 = rng.uniform(6.0, 24.0)
        co2 = rng.uniform(1200.0, 3400.0)
    elif sub == "nh3_critico":
        dt_c = rng.uniform(-2.5, 3.0)
        ur = rng.uniform(55.0, 85.0)
        nh3 = rng.uniform(sp["nh3_critico"], 48.0)
        co2 = rng.uniform(1100.0, 3100.0)
    elif sub == "co2_critico":
        dt_c = rng.uniform(-3.0, 2.5)
        ur = rng.uniform(58.0, 84.0)
        nh3 = rng.uniform(8.0, 26.0)
        co2 = rng.uniform(3000.0, 4800.0)
    elif sub == "ur_extrema":
        dt_c = rng.uniform(-2.5, 3.0)
        ur = rng.choice([rng.uniform(18.0, 29.8), rng.uniform(86.2, 97.0)])
        nh3 = rng.uniform(4.0, 22.0)
        co2 = rng.uniform(600.0, 2600.0)
    elif sub == "sinergia_calor_ur":
        dt_c = rng.uniform(2.7, 4.5)
        ur = rng.uniform(78.0, 92.0)
        nh3 = rng.uniform(6.0, 20.0)
        co2 = rng.uniform(800.0, 2500.0)
    else:
        dt_c = rng.uniform(-2.6, 2.8)
        ur = rng.uniform(75.0, 86.0)
        nh3 = rng.uniform(sp["nh3_alerta"], sp["nh3_critico"] + 3.0)
        co2 = rng.uniform(2420.0, 3300.0)
    return (t_alvo + dt_c, ur, nh3, co2)


def gerar_dataset_sintetico(seed: int) -> List[Dict[str, object]]:
    """
    Gera dataset sintetico estratificado por classe (0,1,2) e semana (1..6).
    A rotulagem ocorre sobre o estado fisico real; em seguida aplica-se ruido
    instrumental realista dos sensores calibrados no Ciclo 05.
    """
    rng = random.Random(seed)
    amostras_por_celula = N_AMOSTRAS_TOTAL // (3 * 6)  # 200 amostras / (classe, semana)
    dataset: List[Dict[str, object]] = []

    for semana in range(1, 7):
        sp = SETPOINTS_SEMANA[semana]
        for classe_desejada in range(3):
            coletadas = 0
            tentativas = 0
            while coletadas < amostras_por_celula:
                tentativas += 1
                if tentativas > 50000:
                    raise RuntimeError(
                        f"Falha ao amostrar classe={classe_desejada}, semana={semana}"
                    )
                t_real, ur_real, nh3_real, co2_real = amostrar_estado_fisico(
                    rng, semana, classe_desejada
                )
                t_real = clamp(t_real, 8.0, 44.0)
                ur_real = clamp(ur_real, 15.0, 98.0)
                nh3_real = clamp(nh3_real, 0.5, 60.0)
                co2_real = clamp(co2_real, 400.0, 5000.0)

                y = rotular_condicao_fisica(t_real, ur_real, nh3_real, co2_real, semana)
                if y != classe_desejada:
                    continue

                # Injecao de ruido metrologico realista nas leituras observadas
                t_obs = clamp(t_real + rng.gauss(0.0, RUIDO_SENSOR["temp_c"]), 5.0, 48.0)
                ur_obs = clamp(ur_real + rng.gauss(0.0, RUIDO_SENSOR["ur_pct"]), 10.0, 100.0)
                nh3_obs = clamp(nh3_real + rng.gauss(0.0, RUIDO_SENSOR["nh3_ppm"]), 0.0, 75.0)
                co2_obs = clamp(co2_real + rng.gauss(0.0, RUIDO_SENSOR["co2_ppm"]), 380.0, 5000.0)
                dt_obs = t_obs - sp["t_alvo"]

                dataset.append({
                    "semana": semana,
                    "y": y,
                    "x": [dt_obs, ur_obs, nh3_obs, co2_obs],
                    "temp_obs": t_obs,
                })
                coletadas += 1

    return dataset


def dividir_estratificado(
    dataset: List[Dict[str, object]], fracao_treino: float, seed: int
) -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
    rng = random.Random(seed + 17)
    grupos: Dict[Tuple[int, int], List[Dict[str, object]]] = {}
    for item in dataset:
        chave = (int(item["semana"]), int(item["y"]))
        grupos.setdefault(chave, []).append(item)

    treino: List[Dict[str, object]] = []
    validacao: List[Dict[str, object]] = []
    for chave in sorted(grupos.keys()):
        bloco = list(grupos[chave])
        rng.shuffle(bloco)
        corte = int(round(len(bloco) * fracao_treino))
        treino.extend(bloco[:corte])
        validacao.extend(bloco[corte:])

    rng.shuffle(treino)
    rng.shuffle(validacao)
    return treino, validacao


def calcular_zscore(X: List[List[float]]) -> Tuple[List[float], List[float]]:
    n = len(X)
    d = len(X[0])
    medias = [sum(row[j] for row in X) / n for j in range(d)]
    stds = []
    for j in range(d):
        var = sum((row[j] - medias[j]) ** 2 for row in X) / n
        stds.append(math.sqrt(var) if var > 1e-12 else 1.0)
    return medias, stds


def normalizar_amostras(
    X: List[List[float]], medias: List[float], stds: List[float]
) -> List[List[float]]:
    return [[(row[j] - medias[j]) / stds[j] for j in range(len(medias))] for row in X]


# =============================================================================
# 2. REDE NEURAL MLP 4-8-3 (PYTHON PURO + ADAM + REGULARIZACAO L2)
# =============================================================================

class MLP483:
    def __init__(self, seed: int) -> None:
        self.n_in = 4
        self.n_hid = 8
        self.n_out = 3
        rng = random.Random(seed + 101)

        # Inicializacao He (Kaiming) para camada ReLU e Xavier para camada Softmax
        std1 = math.sqrt(2.0 / self.n_in)
        std2 = math.sqrt(2.0 / (self.n_hid + self.n_out))
        self.W1 = [[rng.gauss(0.0, std1) for _ in range(self.n_in)] for _ in range(self.n_hid)]
        self.b1 = [0.0 for _ in range(self.n_hid)]
        self.W2 = [[rng.gauss(0.0, std2) for _ in range(self.n_hid)] for _ in range(self.n_out)]
        self.b2 = [0.0 for _ in range(self.n_out)]

        # Estados do otimizador Adam
        self.mW1 = [[0.0] * self.n_in for _ in range(self.n_hid)]
        self.vW1 = [[0.0] * self.n_in for _ in range(self.n_hid)]
        self.mb1 = [0.0] * self.n_hid
        self.vb1 = [0.0] * self.n_hid
        self.mW2 = [[0.0] * self.n_hid for _ in range(self.n_out)]
        self.vW2 = [[0.0] * self.n_hid for _ in range(self.n_out)]
        self.mb2 = [0.0] * self.n_out
        self.vb2 = [0.0] * self.n_out
        self.passo = 0

    def forward(self, x: List[float]) -> Tuple[List[float], List[float], List[float]]:
        z1 = [0.0] * self.n_hid
        h = [0.0] * self.n_hid
        for i in range(self.n_hid):
            w_row = self.W1[i]
            s = self.b1[i] + w_row[0] * x[0] + w_row[1] * x[1] + w_row[2] * x[2] + w_row[3] * x[3]
            z1[i] = s
            h[i] = s if s > 0.0 else 0.0

        logits = [0.0] * self.n_out
        for k in range(self.n_out):
            w_row = self.W2[k]
            s = self.b2[k]
            for i in range(self.n_hid):
                s += w_row[i] * h[i]
            logits[k] = s

        max_l = max(logits)
        exps = [math.exp(v - max_l) for v in logits]
        soma = sum(exps)
        probs = [e / soma for e in exps]
        return z1, h, probs

    def prever_probs(self, x: List[float]) -> List[float]:
        _, _, probs = self.forward(x)
        return probs

    def prever_classe(self, x: List[float]) -> int:
        probs = self.prever_probs(x)
        melhor = 0
        if probs[1] > probs[melhor]:
            melhor = 1
        if probs[2] > probs[melhor]:
            melhor = 2
        return melhor

    def clonar_pesos(self) -> Dict[str, object]:
        return {
            "W1": [row[:] for row in self.W1],
            "b1": self.b1[:],
            "W2": [row[:] for row in self.W2],
            "b2": self.b2[:],
        }

    def carregar_pesos(self, estado: Dict[str, object]) -> None:
        self.W1 = [row[:] for row in estado["W1"]]  # type: ignore[index]
        self.b1 = list(estado["b1"])  # type: ignore[arg-type]
        self.W2 = [row[:] for row in estado["W2"]]  # type: ignore[index]
        self.b2 = list(estado["b2"])  # type: ignore[arg-type]

    def passo_adam_batch(
        self,
        X_batch: List[List[float]],
        y_batch: List[int],
        lr: float,
        l2_lambda: float = 1e-4,
    ) -> float:
        bsz = len(X_batch)
        gW1 = [[0.0] * self.n_in for _ in range(self.n_hid)]
        gb1 = [0.0] * self.n_hid
        gW2 = [[0.0] * self.n_hid for _ in range(self.n_out)]
        gb2 = [0.0] * self.n_out

        loss_total = 0.0
        for x, y in zip(X_batch, y_batch):
            z1, h, probs = self.forward(x)
            p_y = max(probs[y], 1e-12)
            loss_total -= math.log(p_y)

            # Gradiente Softmax + Cross-Entropy: dL/dlogits = probs - one_hot(y)
            dlogits = [probs[0], probs[1], probs[2]]
            dlogits[y] -= 1.0

            for k in range(self.n_out):
                dk = dlogits[k]
                gb2[k] += dk
                gW2_row = gW2[k]
                for i in range(self.n_hid):
                    gW2_row[i] += dk * h[i]

            for i in range(self.n_hid):
                if z1[i] <= 0.0:
                    continue
                dh = (
                    self.W2[0][i] * dlogits[0]
                    + self.W2[1][i] * dlogits[1]
                    + self.W2[2][i] * dlogits[2]
                )
                gb1[i] += dh
                gW1_row = gW1[i]
                gW1_row[0] += dh * x[0]
                gW1_row[1] += dh * x[1]
                gW1_row[2] += dh * x[2]
                gW1_row[3] += dh * x[3]

        inv_b = 1.0 / bsz
        self.passo += 1
        b1_a, b2_a, eps = 0.9, 0.999, 1e-8
        corr1 = 1.0 - (b1_a ** self.passo)
        corr2 = 1.0 - (b2_a ** self.passo)

        for i in range(self.n_hid):
            g_b = gb1[i] * inv_b
            self.mb1[i] = b1_a * self.mb1[i] + (1.0 - b1_a) * g_b
            self.vb1[i] = b2_a * self.vb1[i] + (1.0 - b2_a) * g_b * g_b
            self.b1[i] -= lr * (self.mb1[i] / corr1) / (math.sqrt(self.vb1[i] / corr2) + eps)

            for j in range(self.n_in):
                g_w = gW1[i][j] * inv_b + l2_lambda * self.W1[i][j]
                self.mW1[i][j] = b1_a * self.mW1[i][j] + (1.0 - b1_a) * g_w
                self.vW1[i][j] = b2_a * self.vW1[i][j] + (1.0 - b2_a) * g_w * g_w
                self.W1[i][j] -= lr * (self.mW1[i][j] / corr1) / (
                    math.sqrt(self.vW1[i][j] / corr2) + eps
                )

        for k in range(self.n_out):
            g_b = gb2[k] * inv_b
            self.mb2[k] = b1_a * self.mb2[k] + (1.0 - b1_a) * g_b
            self.vb2[k] = b2_a * self.vb2[k] + (1.0 - b2_a) * g_b * g_b
            self.b2[k] -= lr * (self.mb2[k] / corr1) / (math.sqrt(self.vb2[k] / corr2) + eps)

            for i in range(self.n_hid):
                g_w = gW2[k][i] * inv_b + l2_lambda * self.W2[k][i]
                self.mW2[k][i] = b1_a * self.mW2[k][i] + (1.0 - b1_a) * g_w
                self.vW2[k][i] = b2_a * self.vW2[k][i] + (1.0 - b2_a) * g_w * g_w
                self.W2[k][i] -= lr * (self.mW2[k][i] / corr1) / (
                    math.sqrt(self.vW2[k][i] / corr2) + eps
                )

        return loss_total * inv_b


def avaliar_modelo(
    modelo: MLP483, X: List[List[float]], y: List[int]
) -> Tuple[float, float, List[List[int]]]:
    matriz = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    loss_soma = 0.0
    acertos = 0
    for xi, yi in zip(X, y):
        probs = modelo.prever_probs(xi)
        loss_soma -= math.log(max(probs[yi], 1e-12))
        pred = 0
        if probs[1] > probs[pred]:
            pred = 1
        if probs[2] > probs[pred]:
            pred = 2
        matriz[yi][pred] += 1
        if pred == yi:
            acertos += 1
    n = len(y)
    return acertos / n, loss_soma / n, matriz


def calcular_metricas_detalhadas(matriz: List[List[int]]) -> Dict[str, object]:
    total = sum(sum(row) for row in matriz)
    acertos = sum(matriz[i][i] for i in range(3))
    acuracia = acertos / total if total else 0.0

    por_classe = {}
    precs, recs, f1s, suportes = [], [], [], []
    for c in range(3):
        tp = matriz[c][c]
        fn = sum(matriz[c]) - tp
        fp = sum(matriz[r][c] for r in range(3)) - tp
        sup = sum(matriz[c])
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        por_classe[NOMES_CLASSES[c]] = {
            "classe_id": c,
            "suporte": sup,
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
        }
        precs.append(prec)
        recs.append(rec)
        f1s.append(f1)
        suportes.append(sup)

    erros_graves = matriz[0][2] + matriz[2][0]  # Confortavel <-> Alerta Critico
    return {
        "total_amostras": total,
        "acertos": acertos,
        "acuracia": round(acuracia, 4),
        "macro_precision": round(sum(precs) / 3.0, 4),
        "macro_recall": round(sum(recs) / 3.0, 4),
        "macro_f1": round(sum(f1s) / 3.0, 4),
        "weighted_f1": round(sum(f * s for f, s in zip(f1s, suportes)) / total, 4),
        "erros_graves_conf_vs_crit": erros_graves,
        "taxa_erros_graves": round(erros_graves / total, 4),
        "por_classe": por_classe,
        "matriz_confusao": matriz,
    }


def simular_quantizacao_int8(
    modelo: MLP483, X_val: List[List[float]], y_val: List[int]
) -> Dict[str, object]:
    """
    Avalia impacto teorico de quantizacao simetrica int8 nos pesos (W1, W2)
    para comparar com a implementacao float32 embarcada no ESP32 (que possui FPU).
    """
    def quant_mat(mat: List[List[float]]) -> Tuple[List[List[float]], float]:
        max_abs = max(abs(v) for row in mat for v in row)
        escala = max_abs / 127.0 if max_abs > 1e-12 else 1.0
        q = [[round(v / escala) * escala for v in row] for row in mat]
        return q, escala

    W1_q, s1 = quant_mat(modelo.W1)
    W2_q, s2 = quant_mat(modelo.W2)

    acertos = 0
    for x, y in zip(X_val, y_val):
        h = []
        for i in range(modelo.n_hid):
            s = modelo.b1[i] + sum(W1_q[i][j] * x[j] for j in range(modelo.n_in))
            h.append(s if s > 0.0 else 0.0)
        logits = [
            modelo.b2[k] + sum(W2_q[k][i] * h[i] for i in range(modelo.n_hid))
            for k in range(modelo.n_out)
        ]
        pred = max(range(3), key=lambda k: logits[k])
        if pred == y:
            acertos += 1

    return {
        "acuracia_validacao_int8_simulada": round(acertos / len(y_val), 4),
        "escala_W1": round(s1, 6),
        "escala_W2": round(s2, 6),
        "economia_flash_bytes_pesos": (32 + 24) * 3,  # 56 pesos x (4 - 1) bytes = 168 B
    }


# =============================================================================
# 3. GERACAO DO HEADER C++ EMBARCADO (firmware/avisense_oestepr/modelo_tinyml.h)
# =============================================================================

def formatar_vetor_c(valores: List[float], indent: str = "  ") -> str:
    return indent + ", ".join(f"{v:.8f}f" for v in valores)


def gerar_header_cpp(
    destino: Path,
    modelo: MLP483,
    medias: List[float],
    stds: List[float],
    metricas_val: Dict[str, object],
    casos_referencia: List[Dict[str, object]],
) -> None:
    linhas_w1 = [
        "  { " + ", ".join(f"{v: .8f}f" for v in row) + " }"
        for row in modelo.W1
    ]
    linhas_w2 = [
        "  { " + ", ".join(f"{v: .8f}f" for v in row) + " }"
        for row in modelo.W2
    ]
    t_alvos = [SETPOINTS_SEMANA[s]["t_alvo"] for s in range(1, 7)]

    comentarios_casos = []
    for idx, caso in enumerate(casos_referencia, start=1):
        comentarios_casos.append(
            f" *   Caso {idx}: Sem {caso['semana']}, T={caso['temp_c']:.2f} C (dT={caso['delta_t_c']:+.2f} C), "
            f"UR={caso['ur_pct']:.1f}%, NH3={caso['nh3_ppm']:.1f} ppm, CO2={caso['co2_ppm']:.0f} ppm "
            f"-> Classe {caso['classe_predita']} ({caso['nome_predito']}, p=[{caso['probs'][0]:.4f}, {caso['probs'][1]:.4f}, {caso['probs'][2]:.4f}])"
        )

    conteudo = f"""/**
 * @file modelo_tinyml.h
 * @brief Classificador TinyML embarcado (MLP 4-8-3) de conforto ambiental avicola
 *        para ESP32 — Projeto AviSense-OestePR (PPGTCA / TCA29 — UTFPR Medianeira).
 *
 * Gerado automaticamente por: tinyml/treinar_modelo_tinyml.py (SEED={SEED})
 *
 * AVISO METODOLOGICO:
 *   Os pesos e parametros de normalizacao abaixo foram treinados sobre um
 *   DATASET SINTETICO DE EXEMPLO (n={N_AMOSTRAS_TOTAL}, divisao 80%/20%) baseado nos
 *   set-points zootecnicos da 1a a 6a semana e no clima Koppen Cfa do Oeste PR,
 *   com ruido instrumental realista (Ciclo 05). Antes da operacao comercial em
 *   granja, o modelo deve ser retreinado/validado com dados reais de campo.
 *
 * Arquitetura:
 *   - Entradas (4): [dT = T_medida - T_alvo(semana), UR (%), NH3 (ppm), CO2 (ppm)]
 *     Obs.: usar dT torna o MLP 4-8-3 invariante a idade do lote (semanas 1 a 6).
 *   - Camada Oculta (8): ReLU  -> W1[8][4] + b1[8]  (40 parametros)
 *   - Camada Saida  (3): Softmax -> W2[3][8] + b2[3] (27 parametros)
 *   - Total de parametros treinaveis: 67 floats (268 bytes em Flash .rodata)
 *   - Custo por inferencia: 56 MACs + 8 ReLUs + 3 exp() (~130 FLOPs, zero heap)
 *   - Desempenho no conjunto de validacao sintetico (n={metricas_val['total_amostras']}):
 *       Acuracia = {metricas_val['acuracia']*100:.2f}% | Macro-F1 = {metricas_val['macro_f1']:.4f} | Erros graves (0<->2) = {metricas_val['erros_graves_conf_vs_crit']}
 *
 * Casos de referencia para verificacao de paridade Python <-> C++:
{chr(10).join(comentarios_casos)}
 */

#ifndef AVISENSE_MODELO_TINYML_H
#define AVISENSE_MODELO_TINYML_H

#include <stdint.h>
#include <stdbool.h>
#include <math.h>

#if defined(ARDUINO) && !defined(PROGMEM)
  #include <pgmspace.h>
#endif
#ifndef AVISENSE_RODATA
  #if defined(ARDUINO) && defined(PROGMEM)
    #define AVISENSE_RODATA PROGMEM
  #else
    #define AVISENSE_RODATA
  #endif
#endif

// =============================================================================
// 1. DIMENSOES, CLASSES E CONSTANTES DE FALLBACK
// =============================================================================

static const uint8_t TINYML_NUM_ENTRADAS     = 4;
static const uint8_t TINYML_NUM_OCULTOS      = 8;
static const uint8_t TINYML_NUM_CLASSES      = 3;
static const uint8_t TINYML_TOTAL_PARAMETROS = 67;

// Valor nominal seguro de CO2 (ppm) usado quando o sensor NDIR MH-Z19B nao esta presente
static const float   TINYML_CO2_FALLBACK_PPM = 900.0f;

enum ClasseConfortoTinyML : uint8_t {{
  TINYML_CONFORTAVEL    = 0,
  TINYML_ALERTA_BAIXO   = 1,
  TINYML_ALERTA_CRITICO = 2
}};

struct ResultadoTinyML {{
  ClasseConfortoTinyML classe;
  float                probabilidades[TINYML_NUM_CLASSES];
  float                confianca;
  float                delta_t_c;
  bool                 co2_estimado;
}};

// =============================================================================
// 2. TABELA DE T_ALVO POR SEMANA (SINCRONIZADA COM config_setpoints.h)
// =============================================================================

static const float TINYML_TEMP_ALVO_SEMANA[6] AVISENSE_RODATA = {{
{formatar_vetor_c(t_alvos)}
}};

// =============================================================================
// 3. PARAMETROS DE PADRONIZACAO Z-SCORE (CALCULADOS APENAS NO TREINO)
//    Ordem: [delta_t_c, ur_pct, nh3_ppm, co2_ppm]
// =============================================================================

static const float TINYML_MEDIA_ENTRADAS[TINYML_NUM_ENTRADAS] AVISENSE_RODATA = {{
{formatar_vetor_c(medias)}
}};

static const float TINYML_STD_ENTRADAS[TINYML_NUM_ENTRADAS] AVISENSE_RODATA = {{
{formatar_vetor_c(stds)}
}};

// =============================================================================
// 4. PESOS E BIASES TREINADOS DO MLP 4-8-3 (FLOAT32)
// =============================================================================

// Camada Oculta: W1[8][4] (32 floats = 128 bytes)
static const float TINYML_W1[TINYML_NUM_OCULTOS][TINYML_NUM_ENTRADAS] AVISENSE_RODATA = {{
{"," .join(chr(10) + l for l in linhas_w1).lstrip(chr(10))}
}};

// Bias da Camada Oculta: b1[8] (8 floats = 32 bytes)
static const float TINYML_B1[TINYML_NUM_OCULTOS] AVISENSE_RODATA = {{
{formatar_vetor_c(modelo.b1)}
}};

// Camada de Saida: W2[3][8] (24 floats = 96 bytes)
static const float TINYML_W2[TINYML_NUM_CLASSES][TINYML_NUM_OCULTOS] AVISENSE_RODATA = {{
{"," .join(chr(10) + l for l in linhas_w2).lstrip(chr(10))}
}};

// Bias da Camada de Saida: b2[3] (3 floats = 12 bytes)
static const float TINYML_B2[TINYML_NUM_CLASSES] AVISENSE_RODATA = {{
{formatar_vetor_c(modelo.b2)}
}};

// =============================================================================
// 5. FUNCOES DE INFERENCIA EMBARCADA (ZERO ALOCACAO DINAMICA NO HEAP)
// =============================================================================

inline const char* tinymlNomeClasse(ClasseConfortoTinyML classe) {{
  switch (classe) {{
    case TINYML_CONFORTAVEL:    return "CONFORTAVEL";
    case TINYML_ALERTA_BAIXO:   return "ALERTA_BAIXO";
    case TINYML_ALERTA_CRITICO: return "ALERTA_CRITICO";
    default:                    return "DESCONHECIDO";
  }}
}}

/**
 * @brief Executa a inferencia MLP 4-8-3 diretamente a partir do desvio termico dT.
 * @param delta_t_c  T_medida - T_alvo(semana) em graus Celsius.
 * @param ur_pct     Umidade relativa calibrada em %.
 * @param nh3_ppm    Concentracao de amonia compensada em ppm.
 * @param co2_ppm    Concentracao de CO2 em ppm.
 * @return ResultadoTinyML com classe predita, probabilidades Softmax e confianca.
 */
inline ResultadoTinyML tinymlInferirPorDeltaT(
  float delta_t_c,
  float ur_pct,
  float nh3_ppm,
  float co2_ppm,
  bool  co2_estimado = false
) {{
  ResultadoTinyML res = {{
    TINYML_CONFORTAVEL,
    {{ 0.0f, 0.0f, 0.0f }},
    0.0f,
    delta_t_c,
    co2_estimado
  }};

  // 1. Padronizacao Z-score das 4 entradas
  const float x_bruto[TINYML_NUM_ENTRADAS] = {{ delta_t_c, ur_pct, nh3_ppm, co2_ppm }};
  float x_norm[TINYML_NUM_ENTRADAS];
  for (uint8_t j = 0; j < TINYML_NUM_ENTRADAS; ++j) {{
    x_norm[j] = (x_bruto[j] - TINYML_MEDIA_ENTRADAS[j]) / TINYML_STD_ENTRADAS[j];
  }}

  // 2. Camada oculta (4 -> 8) com ativacao ReLU
  float oculta[TINYML_NUM_OCULTOS];
  for (uint8_t i = 0; i < TINYML_NUM_OCULTOS; ++i) {{
    float soma = TINYML_B1[i];
    for (uint8_t j = 0; j < TINYML_NUM_ENTRADAS; ++j) {{
      soma += TINYML_W1[i][j] * x_norm[j];
    }}
    oculta[i] = (soma > 0.0f) ? soma : 0.0f;
  }}

  // 3. Camada de saida (8 -> 3) -> logits
  float logits[TINYML_NUM_CLASSES];
  float max_logit = -1e30f;
  for (uint8_t k = 0; k < TINYML_NUM_CLASSES; ++k) {{
    float soma = TINYML_B2[k];
    for (uint8_t i = 0; i < TINYML_NUM_OCULTOS; ++i) {{
      soma += TINYML_W2[k][i] * oculta[i];
    }}
    logits[k] = soma;
    if (soma > max_logit) {{
      max_logit = soma;
    }}
  }}

  // 4. Softmax numericamente estavel (subtracao de max_logit evita overflow)
  float soma_exp = 0.0f;
  for (uint8_t k = 0; k < TINYML_NUM_CLASSES; ++k) {{
    res.probabilidades[k] = expf(logits[k] - max_logit);
    soma_exp += res.probabilidades[k];
  }}

  uint8_t melhor_classe = 0;
  float melhor_prob = -1.0f;
  for (uint8_t k = 0; k < TINYML_NUM_CLASSES; ++k) {{
    res.probabilidades[k] = (soma_exp > 0.0f) ? (res.probabilidades[k] / soma_exp) : (1.0f / 3.0f);
    if (res.probabilidades[k] > melhor_prob) {{
      melhor_prob = res.probabilidades[k];
      melhor_classe = k;
    }}
  }}

  res.classe = static_cast<ClasseConfortoTinyML>(melhor_classe);
  res.confianca = melhor_prob;
  return res;
}}

/**
 * @brief Interface de alto nivel para integracao direta no firmware ESP32.
 *        Calcula dT usando o alvo zootecnico da semana (1..6) e aplica fallback
 *        controlado quando o sensor NDIR MH-Z19B (CO2) nao estiver instalado.
 */
inline ResultadoTinyML tinymlClassificarAmbiente(
  float   temp_c,
  float   ur_pct,
  float   nh3_ppm,
  float   co2_ppm,
  uint8_t semana_lote,
  bool    co2_disponivel = true
) {{
  uint8_t idx = (semana_lote < 1) ? 0 : ((semana_lote > 6) ? 5 : static_cast<uint8_t>(semana_lote - 1));
  float delta_t_c = temp_c - TINYML_TEMP_ALVO_SEMANA[idx];
  bool usar_fallback = (!co2_disponivel) || (co2_ppm < 0.0f);
  float co2_efetivo = usar_fallback ? TINYML_CO2_FALLBACK_PPM : co2_ppm;
  return tinymlInferirPorDeltaT(delta_t_c, ur_pct, nh3_ppm, co2_efetivo, usar_fallback);
}}

#endif // AVISENSE_MODELO_TINYML_H
"""
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(conteudo, encoding="utf-8")


# =============================================================================
# 4. GERACAO DO SVG DA MATRIZ DE CONFUSAO + CURVA DE APRENDIZADO (XML VALIDADO)
# =============================================================================

def cor_celula_matriz(eh_diagonal: bool, proporcao: float) -> Tuple[str, str]:
    """Retorna (cor_fundo, cor_texto) para mapa de calor legivel."""
    if eh_diagonal:
        if proporcao >= 0.90:
            return ("#0f766e", "#ffffff")
        if proporcao >= 0.75:
            return ("#14b8a6", "#ffffff")
        return ("#99f6e4", "#0f172a")
    if proporcao <= 0.001:
        return ("#f8fafc", "#94a3b8")
    if proporcao <= 0.04:
        return ("#fef3c7", "#92400e")
    if proporcao <= 0.10:
        return ("#fde68a", "#78350f")
    return ("#fecaca", "#991b1b")


def gerar_svg_matriz_confusao(
    destino: Path,
    metricas_val: Dict[str, object],
    historico: List[Dict[str, float]],
    acuracia_treino: float,
) -> None:
    matriz: List[List[int]] = metricas_val["matriz_confusao"]  # type: ignore[assignment]
    acuracia_val = float(metricas_val["acuracia"])  # type: ignore[arg-type]
    macro_f1 = float(metricas_val["macro_f1"])  # type: ignore[arg-type]
    erros_graves = int(metricas_val["erros_graves_conf_vs_crit"])  # type: ignore[arg-type]
    por_classe: Dict[str, Dict[str, float]] = metricas_val["por_classe"]  # type: ignore[assignment]

    W, H = 1140, 580
    elems: List[str] = []
    elems.append('<?xml version="1.0" encoding="UTF-8"?>')
    elems.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    elems.append("""<style>
  text { font-family: 'Segoe UI', Arial, Helvetica, sans-serif; fill: #1e293b; }
  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }
  .subtitle { font-size: 12px; fill: #475569; }
  .panel-title { font-size: 14px; font-weight: 700; fill: #0f172a; }
  .axis-label { font-size: 11.5px; font-weight: 600; fill: #334155; }
  .tick { font-size: 10.5px; fill: #475569; }
  .cell-num { font-size: 20px; font-weight: 700; }
  .cell-pct { font-size: 11.5px; font-weight: 600; }
  .stat { font-size: 11px; font-family: Consolas, 'Courier New', monospace; fill: #0f172a; }
  .badge { font-size: 10.5px; font-weight: 700; fill: #0f766e; }
  .footer { font-size: 10.5px; fill: #64748b; font-style: italic; }
</style>""")

    elems.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#f8fafc" rx="10"/>')
    elems.append(f'<rect x="12" y="12" width="{W-24}" height="{H-24}" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.2" rx="8"/>')

    # Cabecalho
    elems.append('<text x="30" y="40" class="title">TinyML Embarcado (MLP 4-8-3) — Matriz de Confusao e Convergencia (AviSense-OestePR)</text>')
    elems.append(
        f'<text x="30" y="58" class="subtitle">Conjunto de validacao sintetico (20%, n={metricas_val["total_amostras"]}) | '
        f'Entradas: [dT = T - T_alvo(sem), UR, NH3, CO2] com ruido instrumental realista | 67 parametros (268 B Flash)</text>'
    )
    elems.append(f'<line x1="28" y1="68" x2="{W-28}" y2="68" stroke="#e2e8f0" stroke-width="1.2"/>')

    # -------------------------------------------------------------------------
    # PAINEL A: MATRIZ DE CONFUSAO 3x3
    # -------------------------------------------------------------------------
    elems.append('<text x="40" y="96" class="panel-title">A) Matriz de Confusao — Validacao (n = 720)</text>')

    mx0, my0 = 158, 134
    cw, ch = 122, 92
    rotulos_curtos = ["Confortavel", "Alerta Baixo", "Alerta Critico"]

    # Titulos dos eixos
    elems.append(f'<text x="{mx0 + 1.5*cw:.1f}" y="{my0 - 22}" text-anchor="middle" class="axis-label">Classe Predita (MLP 4-8-3)</text>')
    elems.append(
        f'<text x="48" y="{my0 + 1.5*ch:.1f}" text-anchor="middle" class="axis-label" '
        f'transform="rotate(-90 48 {my0 + 1.5*ch:.1f})">Classe Real (Zootecnica)</text>'
    )

    for c_idx, nome in enumerate(rotulos_curtos):
        cx = mx0 + c_idx * cw + cw / 2.0
        elems.append(f'<text x="{cx:.1f}" y="{my0 - 7}" text-anchor="middle" class="tick">{nome}</text>')

    for r_idx, nome in enumerate(rotulos_curtos):
        ry = my0 + r_idx * ch + ch / 2.0 + 4
        elems.append(f'<text x="{mx0 - 10}" y="{ry:.1f}" text-anchor="end" class="tick">{nome}</text>')
        soma_linha = sum(matriz[r_idx]) or 1
        for c_idx in range(3):
            val = matriz[r_idx][c_idx]
            prop = val / soma_linha
            bg, fg = cor_celula_matriz(r_idx == c_idx, prop)
            x = mx0 + c_idx * cw
            y = my0 + r_idx * ch
            elems.append(
                f'<rect x="{x}" y="{y}" width="{cw - 4}" height="{ch - 4}" '
                f'fill="{bg}" stroke="#cbd5e1" stroke-width="1.2" rx="6"/>'
            )
            elems.append(
                f'<text x="{x + (cw-4)/2:.1f}" y="{y + 42}" text-anchor="middle" '
                f'class="cell-num" style="fill:{fg}">{val}</text>'
            )
            elems.append(
                f'<text x="{x + (cw-4)/2:.1f}" y="{y + 64}" text-anchor="middle" '
                f'class="cell-pct" style="fill:{fg}">{prop*100:.1f}%</text>'
            )

    # Tabela compacta de Precision / Recall / F1 abaixo da matriz
    ty = 432
    elems.append(f'<rect x="40" y="{ty}" width="484" height="104" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1" rx="6"/>')
    elems.append(f'<text x="54" y="{ty + 20}" class="axis-label">Metricas por Classe (Validacao)</text>')
    elems.append(f'<text x="242" y="{ty + 20}" class="tick">Precisao</text>')
    elems.append(f'<text x="320" y="{ty + 20}" class="tick">Recall</text>')
    elems.append(f'<text x="392" y="{ty + 20}" class="tick">F1-Score</text>')
    elems.append(f'<text x="466" y="{ty + 20}" class="tick">n</text>')
    elems.append(f'<line x1="50" y1="{ty + 27}" x2="512" y2="{ty + 27}" stroke="#cbd5e1" stroke-width="1"/>')
    for idx, nome in enumerate(NOMES_CLASSES):
        mc = por_classe[nome]
        yy = ty + 46 + idx * 20
        elems.append(f'<text x="54" y="{yy}" class="stat">{nome}</text>')
        elems.append(f'<text x="242" y="{yy}" class="stat">{mc["precision"]*100:5.1f}%</text>')
        elems.append(f'<text x="320" y="{yy}" class="stat">{mc["recall"]*100:5.1f}%</text>')
        elems.append(f'<text x="392" y="{yy}" class="stat">{mc["f1_score"]*100:5.1f}%</text>')
        elems.append(f'<text x="466" y="{yy}" class="stat">{int(mc["suporte"])}</text>')

    # -------------------------------------------------------------------------
    # PAINEL B: CURVA DE APRENDIZADO (ACURACIA E LOSS POR EPOCA)
    # -------------------------------------------------------------------------
    px0, py0, pw, ph = 602, 114, 466, 250
    elems.append('<text x="602" y="96" class="panel-title">B) Curva de Aprendizado — Acuracia e Perda (Adam + L2)</text>')
    elems.append(f'<rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" fill="#fcfdff" stroke="#94a3b8" stroke-width="1.2"/>')

    max_ep = int(historico[-1]["epoca"])
    # Grade horizontal (Acuracia 40%..100%)
    for pct in [40, 55, 70, 85, 100]:
        gy = py0 + ph - ((pct - 40.0) / 60.0) * ph
        elems.append(f'<line x1="{px0}" y1="{gy:.1f}" x2="{px0+pw}" y2="{gy:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        elems.append(f'<text x="{px0-8}" y="{gy+4:.1f}" text-anchor="end" class="tick">{pct}%</text>')

    # Grade vertical (Epocas)
    for frac in [0.0, 0.25, 0.5, 0.75, 1.0]:
        ep = int(round(frac * max_ep))
        gx = px0 + frac * pw
        elems.append(f'<line x1="{gx:.1f}" y1="{py0}" x2="{gx:.1f}" y2="{py0+ph}" stroke="#e2e8f0" stroke-width="1"/>')
        elems.append(f'<text x="{gx:.1f}" y="{py0+ph+16}" text-anchor="middle" class="tick">{ep}</text>')

    elems.append(f'<text x="{px0 + pw/2:.1f}" y="{py0+ph+34}" text-anchor="middle" class="axis-label">Epoca de treinamento</text>')
    elems.append(
        f'<text x="{px0 - 44}" y="{py0 + ph/2:.1f}" text-anchor="middle" class="axis-label" '
        f'transform="rotate(-90 {px0 - 44} {py0 + ph/2:.1f})">Acuracia (%)</text>'
    )

    # Eixo direito: Loss (0.0 a 1.2)
    for loss_v in [0.0, 0.3, 0.6, 0.9, 1.2]:
        ly = py0 + ph - (loss_v / 1.2) * ph
        elems.append(f'<text x="{px0+pw+6}" y="{ly+4:.1f}" text-anchor="start" class="tick">{loss_v:.1f}</text>')
    elems.append(
        f'<text x="{px0+pw+36}" y="{py0 + ph/2:.1f}" text-anchor="middle" class="axis-label" '
        f'transform="rotate(90 {px0+pw+36} {py0 + ph/2:.1f})">Loss (Cross-Entropy)</text>'
    )

    def map_ep(ep: float) -> float:
        return px0 + (ep / max_ep) * pw

    def map_acc(acc: float) -> float:
        pct = clamp(acc * 100.0, 40.0, 100.0)
        return py0 + ph - ((pct - 40.0) / 60.0) * ph

    def map_loss(lv: float) -> float:
        lv_c = clamp(lv, 0.0, 1.2)
        return py0 + ph - (lv_c / 1.2) * ph

    pts_acc_tr = " ".join(f"{map_ep(h['epoca']):.1f},{map_acc(h['acc_treino']):.1f}" for h in historico)
    pts_acc_va = " ".join(f"{map_ep(h['epoca']):.1f},{map_acc(h['acc_val']):.1f}" for h in historico)
    pts_loss_va = " ".join(f"{map_ep(h['epoca']):.1f},{map_loss(h['loss_val']):.1f}" for h in historico)

    elems.append(f'<polyline fill="none" stroke="#94a3b8" stroke-width="1.8" stroke-dasharray="5,3" points="{pts_acc_tr}"/>')
    elems.append(f'<polyline fill="none" stroke="#0f766e" stroke-width="2.4" points="{pts_acc_va}"/>')
    elems.append(f'<polyline fill="none" stroke="#ea580c" stroke-width="1.9" points="{pts_loss_va}"/>')

    # Legenda do grafico (posicionada na faixa central livre entre acuracia e loss)
    lx, ly = px0 + 92, py0 + 112
    elems.append(f'<rect x="{lx-6}" y="{ly-12}" width="318" height="44" fill="#ffffff" fill-opacity="0.92" stroke="#e2e8f0" rx="4"/>')
    elems.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+20}" y2="{ly}" stroke="#0f766e" stroke-width="2.4"/>')
    elems.append(f'<text x="{lx+26}" y="{ly+4}" class="tick">Acuracia Validacao ({acuracia_val*100:.1f}%)</text>')
    elems.append(f'<line x1="{lx+172}" y1="{ly}" x2="{lx+192}" y2="{ly}" stroke="#94a3b8" stroke-width="1.8" stroke-dasharray="5,3"/>')
    elems.append(f'<text x="{lx+198}" y="{ly+4}" class="tick">Treino ({acuracia_treino*100:.1f}%)</text>')
    elems.append(f'<line x1="{lx}" y1="{ly+18}" x2="{lx+20}" y2="{ly+18}" stroke="#ea580c" stroke-width="1.9"/>')
    elems.append(f'<text x="{lx+26}" y="{ly+22}" class="tick">Perda Cross-Entropy Validacao (eixo direito)</text>')

    # Cartao de resumo embarcado (ESP32)
    by = 432
    elems.append(f'<rect x="602" y="{by}" width="496" height="104" fill="#f0fdfa" stroke="#5eead4" stroke-width="1.2" rx="6"/>')
    elems.append(f'<text x="616" y="{by + 20}" class="badge">RESUMO EMBARCADO — ESP32 (Xtensa LX6 @ 240 MHz + FPU)</text>')
    elems.append(
        f'<text x="616" y="{by + 42}" class="stat">Acuracia Val: {acuracia_val*100:.2f}% | '
        f'Macro-F1: {macro_f1:.4f} | Erros graves (0&lt;-&gt;2): {erros_graves}</text>'
    )
    elems.append(
        f'<text x="616" y="{by + 61}" class="stat">Arquitetura : MLP 4-8-3 (ReLU + Softmax) | 67 parametros float32</text>'
    )
    elems.append(
        f'<text x="616" y="{by + 80}" class="stat">Pegada Flash: 268 B pesos (+56 B Z-score/alvos) | Stack ~96 B | Heap: 0 B</text>'
    )
    elems.append(
        f'<text x="616" y="{by + 97}" class="stat">Custo/Infer.: 56 MACs (~130 FLOPs) -&gt; latencia estimada &lt; 25 us</text>'
    )

    # Rodape
    elems.append(
        f'<text x="30" y="{H-20}" class="footer">'
        f'Nota: Metricas obtidas em dataset SINTETICO DE EXEMPLO (SEED={SEED}, 3.600 amostras, 1a a 6a semana). '
        f'Validacao fisica em aviario prevista para a Onda 1 (UTFPR Medianeira / Oeste PR).'
        f'</text>'
    )
    elems.append('</svg>')

    svg_texto = "\n".join(elems) + "\n"
    # Validacao estrita XML antes de salvar
    ET.fromstring(svg_texto)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(svg_texto, encoding="utf-8")


# =============================================================================
# 5. EXECUCAO PRINCIPAL DO PIPELINE
# =============================================================================

def main() -> None:
    raiz = Path(__file__).resolve().parent.parent
    arq_metricas = raiz / "tinyml" / "metricas_tinyml_exemplo.json"
    arq_svg = raiz / "tinyml" / "graficos" / "matriz-confusao-tinyml.svg"
    arq_header = raiz / "firmware" / "avisense_oestepr" / "modelo_tinyml.h"

    print("[1/5] Gerando dataset sintetico estratificado (semanas 1 a 6, clima Cfa Oeste PR)...")
    dataset = gerar_dataset_sintetico(SEED)
    treino, validacao = dividir_estratificado(dataset, FRACAO_TREINO, SEED)

    X_tr_raw = [list(d["x"]) for d in treino]  # type: ignore[arg-type]
    y_tr = [int(d["y"]) for d in treino]
    X_va_raw = [list(d["x"]) for d in validacao]  # type: ignore[arg-type]
    y_va = [int(d["y"]) for d in validacao]

    # Z-score calculado SOMENTE no treino (evita vazamento de dados)
    medias, stds = calcular_zscore(X_tr_raw)
    X_tr = normalizar_amostras(X_tr_raw, medias, stds)
    X_va = normalizar_amostras(X_va_raw, medias, stds)

    print(f"[2/5] Treinando MLP 4-8-3 (treino={len(X_tr)}, validacao={len(X_va)})...")
    modelo = MLP483(SEED)
    rng_ep = random.Random(SEED + 303)
    epocas = 200
    batch_size = 64
    lr_inicial = 0.018
    lr_final = 0.002

    melhor_loss_val = float("inf")
    melhor_epoca = 0
    melhor_estado = modelo.clonar_pesos()
    historico: List[Dict[str, float]] = []

    indices = list(range(len(X_tr)))
    for epoca in range(1, epocas + 1):
        rng_ep.shuffle(indices)
        # Cosine annealing suave
        progresso = (epoca - 1) / max(1, epocas - 1)
        lr = lr_final + 0.5 * (lr_inicial - lr_final) * (1.0 + math.cos(math.pi * progresso))

        for start in range(0, len(indices), batch_size):
            lote = indices[start : start + batch_size]
            Xb = [X_tr[idx] for idx in lote]
            yb = [y_tr[idx] for idx in lote]
            modelo.passo_adam_batch(Xb, yb, lr=lr, l2_lambda=1e-4)

        acc_tr, loss_tr, _ = avaliar_modelo(modelo, X_tr, y_tr)
        acc_va, loss_va, _ = avaliar_modelo(modelo, X_va, y_va)

        if loss_va < melhor_loss_val:
            melhor_loss_val = loss_va
            melhor_epoca = epoca
            melhor_estado = modelo.clonar_pesos()

        if epoca == 1 or epoca % 5 == 0 or epoca == epocas:
            historico.append({
                "epoca": epoca,
                "acc_treino": round(acc_tr, 4),
                "loss_treino": round(loss_tr, 4),
                "acc_val": round(acc_va, 4),
                "loss_val": round(loss_va, 4),
            })

    # Restaura melhor checkpoint de validacao
    modelo.carregar_pesos(melhor_estado)
    acc_tr_f, loss_tr_f, mat_tr = avaliar_modelo(modelo, X_tr, y_tr)
    acc_va_f, loss_va_f, mat_va = avaliar_modelo(modelo, X_va, y_va)

    metricas_tr = calcular_metricas_detalhadas(mat_tr)
    metricas_va = calcular_metricas_detalhadas(mat_va)
    metricas_tr["loss_cross_entropy"] = round(loss_tr_f, 4)
    metricas_va["loss_cross_entropy"] = round(loss_va_f, 4)

    # Acuracia estratificada por semana na validacao (prova de invariancia via dT)
    acuracia_por_semana = {}
    for sem in range(1, 7):
        sub_idx = [i for i, d in enumerate(validacao) if int(d["semana"]) == sem]
        ac_s = sum(1 for i in sub_idx if modelo.prever_classe(X_va[i]) == y_va[i])
        acuracia_por_semana[f"semana_{sem}"] = {
            "n": len(sub_idx),
            "acertos": ac_s,
            "acuracia": round(ac_s / len(sub_idx), 4),
        }

    # Comparativo teorico int8
    comp_int8 = simular_quantizacao_int8(modelo, X_va, y_va)

    # Casos de referencia fisicos (para validar paridade Python <-> C++)
    casos_teste_espec = [
        {"descricao": "Conforto tipico 4a semana", "semana": 4, "temp_c": 24.1, "ur_pct": 62.0, "nh3_ppm": 6.5, "co2_ppm": 1050.0},
        {"descricao": "Conforto tipico 1a semana (pintinhos)", "semana": 1, "temp_c": 32.2, "ur_pct": 60.0, "nh3_ppm": 5.0, "co2_ppm": 1100.0},
        {"descricao": "Alerta baixo por calor moderado (5a sem)", "semana": 5, "temp_c": 24.8, "ur_pct": 61.0, "nh3_ppm": 8.5, "co2_ppm": 1200.0},
        {"descricao": "Alerta baixo por amonia moderada (3a sem)", "semana": 3, "temp_c": 26.4, "ur_pct": 64.0, "nh3_ppm": 16.5, "co2_ppm": 1450.0},
        {"descricao": "Alerta critico: onda de calor umida Oeste PR (6a sem)", "semana": 6, "temp_c": 25.6, "ur_pct": 82.0, "nh3_ppm": 14.0, "co2_ppm": 1600.0},
        {"descricao": "Alerta critico: emergencia NH3 + CO2 madrugada fria (2a sem)", "semana": 2, "temp_c": 25.0, "ur_pct": 81.0, "nh3_ppm": 24.5, "co2_ppm": 3350.0},
    ]
    casos_referencia: List[Dict[str, object]] = []
    for c in casos_teste_espec:
        sem = int(c["semana"])
        dt_c = float(c["temp_c"]) - SETPOINTS_SEMANA[sem]["t_alvo"]
        x_raw = [dt_c, float(c["ur_pct"]), float(c["nh3_ppm"]), float(c["co2_ppm"])]
        x_norm = [(x_raw[j] - medias[j]) / stds[j] for j in range(4)]
        probs = modelo.prever_probs(x_norm)
        pred = max(range(3), key=lambda k: probs[k])
        casos_referencia.append({
            "descricao": c["descricao"],
            "semana": sem,
            "temp_c": c["temp_c"],
            "delta_t_c": round(dt_c, 3),
            "ur_pct": c["ur_pct"],
            "nh3_ppm": c["nh3_ppm"],
            "co2_ppm": c["co2_ppm"],
            "classe_predita": pred,
            "nome_predito": NOMES_CLASSES[pred],
            "probs": [round(p, 6) for p in probs],
        })

    print("[3/5] Salvando relatorio JSON de metricas...")
    relatorio = {
        "aviso_dados": (
            "DADOS SINTETICOS DE EXEMPLO — gerados matematicamente a partir dos "
            "set-points zootecnicos (1a a 6a semana), perfil climatico Koppen Cfa "
            "do Oeste PR e ruidos instrumentais calibrados no Ciclo 05. "
            "Nao substitui validacao em aviario comercial real."
        ),
        "gerado_em_iso": dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).isoformat(timespec="seconds"),
        "seed": SEED,
        "arquitetura": {
            "tipo": "MLP 4-8-3",
            "referencia_inspiracao": "Avi-Sense ViewFarm (Trujillo, USP/FZEA, 2024)",
            "entradas": [
                {"indice": i, "nome": NOMES_FEATURES[i], "descricao": DESCRICOES_FEATURES[i]}
                for i in range(4)
            ],
            "camada_oculta": {"neuronios": 8, "ativacao": "ReLU"},
            "camada_saida": {"neuronios": 3, "ativacao": "Softmax", "classes": NOMES_CLASSES},
            "parametros_treinaveis": 67,
            "bytes_pesos_float32": 268,
            "bytes_constantes_totais_flash": 324,
            "operacoes_mac_por_inferencia": 56,
            "flops_aprox_por_inferencia": 130,
            "latencia_estimada_esp32_240mhz_us": "12 a 25",
        },
        "dataset_sintetico": {
            "total_amostras": N_AMOSTRAS_TOTAL,
            "amostras_treino": len(X_tr),
            "amostras_validacao": len(X_va),
            "divisao": "80% treino / 20% validacao (estratificada por semana e classe)",
            "ruido_instrumental_injetado": RUIDO_SENSOR,
            "padronizacao_zscore_treino": {
                "medias": [round(m, 6) for m in medias],
                "desvios_padrao": [round(s, 6) for s in stds],
            },
        },
        "treinamento": {
            "otimizador": "Adam (beta1=0.9, beta2=0.999, L2=1e-4, cosine annealing)",
            "epocas_totais": epocas,
            "melhor_epoca_checkpoint": melhor_epoca,
            "batch_size": batch_size,
            "lr_inicial": lr_inicial,
            "lr_final": lr_final,
        },
        "metricas_treino": metricas_tr,
        "metricas_validacao": metricas_va,
        "acuracia_validacao_por_semana": acuracia_por_semana,
        "comparativo_quantizacao_int8": comp_int8,
        "casos_referencia_paridade_cpp": casos_referencia,
        "historico_treinamento": historico,
    }
    arq_metricas.parent.mkdir(parents=True, exist_ok=True)
    arq_metricas.write_text(json.dumps(relatorio, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("[4/5] Gerando grafico vetorial SVG da matriz de confusao (XML validado)...")
    gerar_svg_matriz_confusao(arq_svg, metricas_va, historico, acc_tr_f)

    print("[5/5] Exportando pesos e biases C++ para firmware/avisense_oestepr/modelo_tinyml.h...")
    gerar_header_cpp(arq_header, modelo, medias, stds, metricas_va, casos_referencia)

    print("\n=== RESUMO DO TREINAMENTO TINYML (MLP 4-8-3) ===")
    print(f"Melhor epoca checkpoint : {melhor_epoca}/{epocas}")
    print(f"Acuracia Treino         : {acc_tr_f*100:.2f}% (loss={loss_tr_f:.4f})")
    print(f"Acuracia Validacao      : {acc_va_f*100:.2f}% (loss={loss_va_f:.4f})")
    print(f"Macro-F1 Validacao      : {metricas_va['macro_f1']:.4f}")
    print(f"Erros graves (0 <-> 2)  : {metricas_va['erros_graves_conf_vs_crit']}")
    print(f"Matriz Confusao (Val)   : {mat_va}")
    print(f"Int8 simulado (Val)     : {comp_int8['acuracia_validacao_int8_simulada']*100:.2f}%")
    print(f"Arquivos gerados        :\n  - {arq_metricas}\n  - {arq_svg}\n  - {arq_header}")


if __name__ == "__main__":
    main()
