#!/usr/bin/env python3
"""
AviSense-OestePR — Pipeline de Calibração Instrumental, Compensação T/UR e Validação
Disciplina: TCA29 — Métodos Analíticos Instrumentais e Sensores (PPGTCA / UTFPR Medianeira)

Funcionalidades:
  - Lê planilha CSV de ensaios de bancada em triplicata (padrão: dados_bancada_exemplo.csv);
  - Ajusta curvas de calibração por Mínimos Quadrados Ordinários (MQO) linear e multivariado;
  - Calcula R², RMSE, MAE, erro máximo absoluto/relativo e desvio-padrão em triplicata (barra de erro);
  - Executa compensação físico-química T/UR para o sensor MOX MQ-135 (NH3) com hardware do Ciclo 03
    (divisor resistivo R1=10 kOhm / R2=15 kOhm -> k_div=0.60, Vc=5.0 V, RL=20 kOhm, R0=76.5 kOhm);
  - Executa compensação térmica da velocidade do som v(T) = 331.3 + 0.606*T para o ultrassom HC-SR04;
  - Executa calibração gravimétrica do YF-S201 (fator K real) e linear do HX711 + célula de carga 5 kg;
  - Gera 4 gráficos vetoriais SVG em calibracao/graficos/ e relatório JSON com coeficientes calibrados;
  - Sem dependências externas (100% biblioteca padrão do Python 3).

Uso:
  python calibracao/calibracao_sensores.py
  python calibracao/calibracao_sensores.py --csv calibracao/dados_bancada_exemplo.csv
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import math
import pathlib
import statistics
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Sequence, Tuple

# Constantes de hardware padronizadas no Ciclo 03 (docs/03-circuitos-e-implementacao.md)
MQ135_VC_V = 5.0
MQ135_RL_KOHM = 20.0
MQ135_K_DIV = 15.0 / (10.0 + 15.0)  # 0.60 (R1=10 kOhm, R2=15 kOhm)
MQ135_R0_KOHM = 76.5  # Resistencia em ar limpo a 20 C / 65% UR apos burn-in de 48h
MQ135_T_REF_C = 20.0
MQ135_UR_REF_PCT = 65.0

HCSR04_V_FIXA_MS = 343.0  # Velocidade fixa assumida sem compensacao (20 C)
YFS201_K_NOMINAL = 7.5  # Hz / (L/min) conforme datasheet
T_STUDENT_N3_95 = 4.3027  # t(gl=2, alfa=0.05 bilateral) para triplicata


# =============================================================================
# 1. FUNCOES ESTATISTICAS E METROLÓGICAS (PYTHON STDLIB)
# =============================================================================

def stats_triplicata(valores: Sequence[float]) -> Tuple[float, float, float]:
    """Retorna (media, desvio_padrao_amostral, meia_largura_ic95) para triplicata."""
    n = len(valores)
    media = sum(valores) / n
    sd = statistics.stdev(valores) if n > 1 else 0.0
    ic95 = T_STUDENT_N3_95 * sd / math.sqrt(n) if n == 3 else 1.96 * sd / math.sqrt(max(n, 1))
    return media, sd, ic95


def calcular_itu(temp_c: float, ur_pct: float) -> float:
    """Indice de Temperatura e Umidade (Thom, 1959) usado em ambiencia avicola."""
    return 0.8 * temp_c + (ur_pct / 100.0) * (temp_c - 14.4) + 46.4


def metricas_erro(y_ref: Sequence[float], y_pred: Sequence[float]) -> Dict[str, float]:
    """Calcula R², RMSE, MAE, erro absoluto maximo e MAPE (%)."""
    n = len(y_ref)
    if n == 0:
        raise ValueError("Lista vazia para calculo de metricas.")
    residuos = [yp - yr for yr, yp in zip(y_ref, y_pred)]
    ss_res = sum(r * r for r in residuos)
    y_mean = sum(y_ref) / n
    ss_tot = sum((yr - y_mean) ** 2 for yr in y_ref)
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 1.0
    rmse = math.sqrt(ss_res / n)
    mae = sum(abs(r) for r in residuos) / n
    max_abs = max(abs(r) for r in residuos)
    rel_errs = [abs(r) / abs(yr) * 100.0 for r, yr in zip(residuos, y_ref) if abs(yr) > 1e-9]
    mape = sum(rel_errs) / len(rel_errs) if rel_errs else 0.0
    return {
        "n": n,
        "r2": round(r2, 6),
        "rmse": round(rmse, 4),
        "mae": round(mae, 4),
        "erro_max_abs": round(max_abs, 4),
        "mape_pct": round(mape, 3),
    }


def ols_linear(xs: Sequence[float], ys: Sequence[float]) -> Dict[str, Any]:
    """Regressao linear simples por Minimos Quadrados Ordinarios: y = a*x + b."""
    n = len(xs)
    if n < 3:
        raise ValueError("Sao necessarios pelo menos 3 pontos para regressao linear.")
    xm = sum(xs) / n
    ym = sum(ys) / n
    sxx = sum((x - xm) ** 2 for x in xs)
    sxy = sum((x - xm) * (y - ym) for x, y in zip(xs, ys))
    a = sxy / sxx
    b = ym - a * xm
    y_pred = [a * x + b for x in xs]
    residuos = [y - yp for y, yp in zip(ys, y_pred)]
    ss_res = sum(r * r for r in residuos)
    s2 = ss_res / (n - 2)
    se_a = math.sqrt(s2 / sxx)
    se_b = math.sqrt(s2 * (1.0 / n + (xm * xm) / sxx))
    m = metricas_erro(ys, y_pred)
    return {
        "a": round(a, 6),
        "b": round(b, 6),
        "se_a": round(se_a, 6),
        "se_b": round(se_b, 6),
        **m,
        "y_pred": y_pred,
    }


def resolver_sistema_linear(A: List[List[float]], b: List[float]) -> List[float]:
    """Resolve A*x = b por eliminacao gaussiana com pivoteamento parcial."""
    n = len(b)
    M = [row[:] + [rhs] for row, rhs in zip(A, b)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[pivot] = M[pivot], M[col]
        if abs(M[col][col]) < 1e-14:
            raise ValueError("Matriz singular na regressao multivariada.")
        for r in range(col + 1, n):
            fator = M[r][col] / M[col][col]
            for c in range(col, n + 1):
                M[r][c] -= fator * M[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        soma = sum(M[r][c] * x[c] for c in range(r + 1, n))
        x[r] = (M[r][n] - soma) / M[r][r]
    return x


def ols_multiple(X: Sequence[Sequence[float]], y: Sequence[float]) -> List[float]:
    """Regressao linear multipla (X^T X) beta = X^T y."""
    p = len(X[0])
    xtx = [[0.0] * p for _ in range(p)]
    xty = [0.0] * p
    for row, yi in zip(X, y):
        for i in range(p):
            xty[i] += row[i] * yi
            for j in range(p):
                xtx[i][j] += row[i] * row[j]
    return resolver_sistema_linear(xtx, xty)


# =============================================================================
# 2. LEITURA DO CSV E PROCESSAMENTO POR SENSOR
# =============================================================================

def carregar_dados_csv(caminho_csv: pathlib.Path) -> Dict[str, List[Dict[str, Any]]]:
    """Carrega dados de bancada e agrupa por sensor."""
    grupos: Dict[str, List[Dict[str, Any]]] = {}
    with caminho_csv.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            reps = [float(row["rep1"]), float(row["rep2"]), float(row["rep3"])]
            media, sd, ic95 = stats_triplicata(reps)
            item = {
                "sensor": row["sensor"].strip(),
                "grandeza": row["grandeza"].strip(),
                "unidade_ref": row["unidade_ref"].strip(),
                "valor_ref": float(row["valor_ref"]),
                "unidade_medida": row["unidade_medida"].strip(),
                "reps": reps,
                "media": media,
                "sd": sd,
                "ic95": ic95,
                "temp_amb_c": float(row["temp_amb_c"]) if row["temp_amb_c"] else None,
                "ur_amb_pct": float(row["ur_amb_pct"]) if row["ur_amb_pct"] else None,
                "condicao": row["condicao_ensaio"].strip(),
                "origem_dados": row["origem_dados"].strip(),
                "observacao": row["observacao"].strip(),
            }
            grupos.setdefault(item["sensor"], []).append(item)
    return grupos


def calibrar_bme280(grupos: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    """Calibra temperatura e umidade relativa do BME280 e avalia impacto no ITU."""
    t_rows = grupos["BME280_T"]
    ur_rows = grupos["BME280_UR"]

    # Ajuste: valor_ref = a * leitura_sensor + b (equacao de correcao direta para o firmware)
    t_med = [r["media"] for r in t_rows]
    t_ref = [r["valor_ref"] for r in t_rows]
    t_antes = metricas_erro(t_ref, t_med)
    t_reg = ols_linear(t_med, t_ref)

    ur_med = [r["media"] for r in ur_rows]
    ur_ref = [r["valor_ref"] for r in ur_rows]
    ur_antes = metricas_erro(ur_ref, ur_med)
    ur_reg = ols_linear(ur_med, ur_ref)

    # Impacto pratico no ITU em cenario critico de verao no Oeste PR (32 C / 75.3% UR)
    t_ex_bruto = next(r["media"] for r in t_rows if abs(r["valor_ref"] - 32.0) < 0.1)
    ur_ex_bruto = next(r["media"] for r in ur_rows if abs(r["valor_ref"] - 75.3) < 0.1)
    itu_ref = calcular_itu(32.0, 75.3)
    itu_bruto = calcular_itu(t_ex_bruto, ur_ex_bruto)
    itu_cal = calcular_itu(t_reg["a"] * t_ex_bruto + t_reg["b"], ur_reg["a"] * ur_ex_bruto + ur_reg["b"])

    return {
        "temperatura": {
            "pontos": t_rows,
            "antes_calibracao": t_antes,
            "apos_calibracao": {k: v for k, v in t_reg.items() if k != "y_pred"},
            "y_pred": t_reg["y_pred"],
            "equacao_firmware": f"T_cal = {t_reg['a']:.5f} * T_bme + ({t_reg['b']:+.4f})",
        },
        "umidade_relativa": {
            "pontos": ur_rows,
            "antes_calibracao": ur_antes,
            "apos_calibracao": {k: v for k, v in ur_reg.items() if k != "y_pred"},
            "y_pred": ur_reg["y_pred"],
            "equacao_firmware": f"UR_cal = {ur_reg['a']:.5f} * UR_bme + ({ur_reg['b']:+.4f})",
        },
        "impacto_itu_verao_32c_75ur": {
            "itu_referencia": round(itu_ref, 2),
            "itu_sem_calibracao": round(itu_bruto, 2),
            "erro_itu_sem_calibracao": round(itu_bruto - itu_ref, 2),
            "itu_com_calibracao": round(itu_cal, 2),
            "erro_itu_com_calibracao": round(itu_cal - itu_ref, 2),
        },
    }


def v_adc_para_rs_r0(v_adc: float) -> float:
    """Converte tensao no ADC do ESP32 em razao Rs/R0 usando parametros do Ciclo 03."""
    v_rl = v_adc / MQ135_K_DIV
    rs_kohm = MQ135_RL_KOHM * (MQ135_VC_V - v_rl) / v_rl
    return rs_kohm / MQ135_R0_KOHM


def calibrar_mq135(grupos: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    """Calibra MQ-135 (NH3) comparando modelo bruto log-log vs modelo com compensacao T/UR."""
    rows = grupos["MQ135_NH3"]
    pontos_proc = []

    for r in rows:
        ratios_rep = [v_adc_para_rs_r0(v) for v in r["reps"]]
        ratio_med, ratio_sd, ratio_ic95 = stats_triplicata(ratios_rep)
        pontos_proc.append(
            {
                **r,
                "rs_r0_reps": ratios_rep,
                "rs_r0_med": ratio_med,
                "rs_r0_sd": ratio_sd,
                "rs_r0_ic95": ratio_ic95,
            }
        )

    c_ref = [p["valor_ref"] for p in pontos_proc]
    log_c = [math.log10(c) for c in c_ref]
    log_ratio_bruto = [math.log10(p["rs_r0_med"]) for p in pontos_proc]

    # 1) Modelo SEM compensacao T/UR: log10(C) = b0 + b1 * log10(Rs/R0)
    reg_bruta = ols_linear(log_ratio_bruto, log_c)
    a_bruto = 10.0 ** reg_bruta["b"]
    b_bruto = reg_bruta["a"]
    c_pred_bruto = [a_bruto * (p["rs_r0_med"] ** b_bruto) for p in pontos_proc]
    met_bruto_ppm = metricas_erro(c_ref, c_pred_bruto)

    # 2) Estimativa dos coeficientes fisicos de compensacao T/UR via MQO multivariado:
    #    ln(Rs/R0) = theta0 + theta1*ln(C_ref) + theta2*(T - 20) + theta3*(UR - 65)
    X_multi = [
        [1.0, math.log(p["valor_ref"]), p["temp_amb_c"] - MQ135_T_REF_C, p["ur_amb_pct"] - MQ135_UR_REF_PCT]
        for p in pontos_proc
    ]
    y_multi = [math.log(p["rs_r0_med"]) for p in pontos_proc]
    theta0, theta1, k_temp, k_ur = ols_multiple(X_multi, y_multi)

    # Aplica fator de compensacao T/UR em cada replicata e media
    for p in pontos_proc:
        fator_tur = math.exp(
            k_temp * (p["temp_amb_c"] - MQ135_T_REF_C)
            + k_ur * (p["ur_amb_pct"] - MQ135_UR_REF_PCT)
        )
        comp_reps = [rr / fator_tur for rr in p["rs_r0_reps"]]
        comp_med, comp_sd, _ = stats_triplicata(comp_reps)
        p["fator_tur"] = fator_tur
        p["rs_r0_comp_med"] = comp_med
        p["rs_r0_comp_sd"] = comp_sd
        p["rs_r0_comp_reps"] = comp_reps

    log_ratio_comp = [math.log10(p["rs_r0_comp_med"]) for p in pontos_proc]
    reg_comp = ols_linear(log_ratio_comp, log_c)
    a_comp = 10.0 ** reg_comp["b"]
    b_comp = reg_comp["a"]

    c_pred_comp = []
    for p in pontos_proc:
        pred_reps = [a_comp * (rr ** b_comp) for rr in p["rs_r0_comp_reps"]]
        pred_med, pred_sd, _ = stats_triplicata(pred_reps)
        p["c_pred_bruto"] = a_bruto * (p["rs_r0_med"] ** b_bruto)
        p["c_pred_comp"] = a_comp * (p["rs_r0_comp_med"] ** b_comp)
        p["c_pred_comp_sd"] = pred_sd
        c_pred_comp.append(p["c_pred_comp"])

    met_comp_ppm = metricas_erro(c_ref, c_pred_comp)

    return {
        "hardware": {
            "vc_v": MQ135_VC_V,
            "rl_kohm": MQ135_RL_KOHM,
            "k_divisor": MQ135_K_DIV,
            "r0_kohm": MQ135_R0_KOHM,
            "t_ref_c": MQ135_T_REF_C,
            "ur_ref_pct": MQ135_UR_REF_PCT,
        },
        "pontos": pontos_proc,
        "sem_compensacao": {
            "a": round(a_bruto, 4),
            "b": round(b_bruto, 4),
            "r2_loglog": reg_bruta["r2"],
            "metricas_ppm": met_bruto_ppm,
        },
        "com_compensacao_tur": {
            "k_temp_por_c": round(k_temp, 6),
            "k_ur_por_pct": round(k_ur, 6),
            "a": round(a_comp, 4),
            "b": round(b_comp, 4),
            "r2_loglog": reg_comp["r2"],
            "metricas_ppm": met_comp_ppm,
            "equacao_firmware": (
                f"k_tur = exp({k_temp:.5f}*(T-20) + ({k_ur:.5f})*(UR-65)); "
                f"NH3_ppm = {a_comp:.3f} * pow((Rs/R0)/k_tur, {b_comp:.4f})"
            ),
        },
    }


def calibrar_hcsr04(grupos: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    """Calibra HC-SR04 comparando velocidade fixa (343 m/s) vs v(T)=331.3+0.606*T + offset."""
    rows = grupos["HCSR04_DIST"]
    pontos_proc = []

    for r in rows:
        t_c = r["temp_amb_c"]
        v_t = 331.3 + 0.606 * t_c
        d_fixa_reps = [(HCSR04_V_FIXA_MS * dt * 1e-6 / 2.0) * 100.0 for dt in r["reps"]]
        d_comp_reps = [(v_t * dt * 1e-6 / 2.0) * 100.0 for dt in r["reps"]]
        d_fixa_med, d_fixa_sd, _ = stats_triplicata(d_fixa_reps)
        d_comp_med, d_comp_sd, _ = stats_triplicata(d_comp_reps)
        pontos_proc.append(
            {
                **r,
                "v_som_ms": round(v_t, 2),
                "d_fixa_cm": d_fixa_med,
                "d_fixa_sd": d_fixa_sd,
                "d_comp_cm": d_comp_med,
                "d_comp_sd": d_comp_sd,
                "erro_fixa_cm": d_fixa_med - r["valor_ref"],
                "erro_comp_sem_offset_cm": d_comp_med - r["valor_ref"],
            }
        )

    d_ref = [p["valor_ref"] for p in pontos_proc]
    d_fixa = [p["d_fixa_cm"] for p in pontos_proc]
    d_comp = [p["d_comp_cm"] for p in pontos_proc]

    met_fixa = metricas_erro(d_ref, d_fixa)
    met_comp_fisica = metricas_erro(d_ref, d_comp)
    reg_final = ols_linear(d_comp, d_ref)

    for p, yp in zip(pontos_proc, reg_final["y_pred"]):
        p["d_cal_cm"] = yp
        p["erro_cal_cm"] = yp - p["valor_ref"]

    return {
        "pontos": pontos_proc,
        "sem_compensacao_343ms": met_fixa,
        "com_compensacao_termica_pura": met_comp_fisica,
        "com_compensacao_e_regressao_offset": {k: v for k, v in reg_final.items() if k != "y_pred"},
        "equacao_firmware": (
            f"v = 331.3 + 0.606*T; d_cm = {reg_final['a']:.5f} * (v*dt_us/20000.0) + ({reg_final['b']:+.4f})"
        ),
    }


def calibrar_manejo(grupos: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    """Calibra YF-S201 (gravimetria) e HX711 + celula de carga 5 kg (massas padrao)."""
    yf_rows = grupos["YFS201_VAZAO"]
    q_ref = [r["valor_ref"] for r in yf_rows]
    f_med = [r["media"] for r in yf_rows]
    q_nominal = [f / YFS201_K_NOMINAL for f in f_med]
    met_yf_nom = metricas_erro(q_ref, q_nominal)
    reg_yf = ols_linear(f_med, q_ref)
    k_real = 1.0 / reg_yf["a"]

    hx_rows = grupos["HX711_PESO"]
    m_ref = [r["valor_ref"] for r in hx_rows]
    c_med = [r["media"] for r in hx_rows]
    reg_hx = ols_linear(c_med, m_ref)
    counts_por_g = 1.0 / reg_hx["a"]

    return {
        "yfs201": {
            "pontos": yf_rows,
            "k_nominal_hz_lmin": YFS201_K_NOMINAL,
            "k_calibrado_hz_lmin": round(k_real, 4),
            "pulsos_por_litro_calibrado": round(k_real * 60.0, 1),
            "com_k_nominal": met_yf_nom,
            "apos_calibracao": {k: v for k, v in reg_yf.items() if k != "y_pred"},
            "y_pred": reg_yf["y_pred"],
            "equacao_firmware": f"Q_lmin = {reg_yf['a']:.5f} * freq_Hz + ({reg_yf['b']:+.4f})",
        },
        "hx711": {
            "pontos": hx_rows,
            "fator_escala_counts_por_g": round(counts_por_g, 3),
            "apos_calibracao": {k: v for k, v in reg_hx.items() if k != "y_pred"},
            "y_pred": reg_hx["y_pred"],
            "equacao_firmware": f"massa_g = (counts - ({-reg_hx['b']/reg_hx['a']:.1f})) / {counts_por_g:.3f}",
        },
    }


# =============================================================================
# 3. GERADOR VETORIAL SVG PURO (SEM DEPENDENCIAS EXTERNAS)
# =============================================================================

def esc(texto: str) -> str:
    return html.escape(str(texto), quote=True)


def gerar_ticks(vmin: float, vmax: float, n_div: int = 5) -> List[float]:
    passo = (vmax - vmin) / n_div
    return [vmin + i * passo for i in range(n_div + 1)]


def fmt_num(v: float, casas: int = 1) -> str:
    if casas == 0:
        return f"{v:.0f}"
    return f"{v:.{casas}f}"


def svg_header(width: int, height: int, titulo: str, subtitulo: str) -> List[str]:
    return [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        "<style>",
        "  text { font-family: 'Segoe UI', Arial, Helvetica, sans-serif; fill: #1e293b; }",
        "  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }",
        "  .subtitle { font-size: 12px; fill: #475569; }",
        "  .panel-title { font-size: 14px; font-weight: 700; fill: #0f172a; }",
        "  .axis-label { font-size: 11.5px; font-weight: 600; fill: #334155; }",
        "  .tick { font-size: 10.5px; fill: #475569; }",
        "  .legend { font-size: 11px; fill: #1e293b; }",
        "  .stat { font-size: 10.8px; font-family: Consolas, 'Courier New', monospace; fill: #0f172a; }",
        "  .footer { font-size: 10.5px; fill: #64748b; font-style: italic; }",
        "</style>",
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#f8fafc" rx="10"/>',
        f'<rect x="12" y="12" width="{width-24}" height="{height-24}" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.2" rx="8"/>',
        f'<text x="30" y="40" class="title">{esc(titulo)}</text>',
        f'<text x="30" y="58" class="subtitle">{esc(subtitulo)}</text>',
        f'<line x1="28" y1="68" x2="{width-28}" y2="68" stroke="#e2e8f0" stroke-width="1.2"/>',
    ]


def svg_footer(width: int, height: int) -> List[str]:
    rodape = (
        "AVISO: Dados sinteticos de bancada (exemplo) gerados para validacao do pipeline "
        "AviSense-OestePR — PPGTCA / TCA29 (UTFPR Medianeira). Barras de erro: +/- 1 desvio-padrao (triplicata, n=3)."
    )
    return [
        f'<text x="30" y="{height-22}" class="footer">{esc(rodape)}</text>',
        "</svg>",
    ]


def desenhar_eixos(
    parts: List[str],
    px: float,
    py: float,
    pw: float,
    ph: float,
    xmin: float,
    xmax: float,
    ymin: float,
    ymax: float,
    xlabel: str,
    ylabel: str,
    panel_title: str,
    x_casas: int = 1,
    y_casas: int = 1,
    n_x: int = 5,
    n_y: int = 5,
) -> Tuple[Any, Any]:
    def sx(v: float) -> float:
        return px + (v - xmin) / (xmax - xmin) * pw

    def sy(v: float) -> float:
        return py + ph - (v - ymin) / (ymax - ymin) * ph

    parts.append(f'<text x="{px}" y="{py-12}" class="panel-title">{esc(panel_title)}</text>')
    parts.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#fcfdff" stroke="#94a3b8" stroke-width="1.2"/>')

    for tx in gerar_ticks(xmin, xmax, n_x):
        gx = sx(tx)
        parts.append(f'<line x1="{gx:.1f}" y1="{py}" x2="{gx:.1f}" y2="{py+ph}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<line x1="{gx:.1f}" y1="{py+ph}" x2="{gx:.1f}" y2="{py+ph+5}" stroke="#475569" stroke-width="1.2"/>')
        parts.append(f'<text x="{gx:.1f}" y="{py+ph+18}" text-anchor="middle" class="tick">{esc(fmt_num(tx, x_casas))}</text>')

    for ty in gerar_ticks(ymin, ymax, n_y):
        gy = sy(ty)
        parts.append(f'<line x1="{px}" y1="{gy:.1f}" x2="{px+pw}" y2="{gy:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<line x1="{px-5}" y1="{gy:.1f}" x2="{px}" y2="{gy:.1f}" stroke="#475569" stroke-width="1.2"/>')
        parts.append(f'<text x="{px-9}" y="{gy+3.5:.1f}" text-anchor="end" class="tick">{esc(fmt_num(ty, y_casas))}</text>')

    parts.append(f'<text x="{px + pw/2:.1f}" y="{py+ph+38}" text-anchor="middle" class="axis-label">{esc(xlabel)}</text>')
    parts.append(
        f'<text x="{px-46:.1f}" y="{py+ph/2:.1f}" text-anchor="middle" class="axis-label" '
        f'transform="rotate(-90 {px-46:.1f} {py+ph/2:.1f})">{esc(ylabel)}</text>'
    )
    return sx, sy


def desenhar_caixa_stats(parts: List[str], x: float, y: float, w: float, linhas: Sequence[str], cor_borda: str = "#cbd5e1") -> None:
    h = 16 + len(linhas) * 16
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f8fafc" fill-opacity="0.95" stroke="{cor_borda}" stroke-width="1.1" rx="5"/>')
    for idx, ln in enumerate(linhas):
        parts.append(f'<text x="{x+9}" y="{y+18+idx*16}" class="stat">{esc(ln)}</text>')


def gerar_svg_bme280(res_bme: Dict[str, Any], destino: pathlib.Path) -> None:
    W, H = 1120, 520
    parts = svg_header(
        W,
        H,
        "01. Curvas de Calibracao Linear — Sensor BME280 (Temperatura e Umidade Relativa)",
        "Comparacao entre leituras brutas, reta identidade (y=x) e ajuste linear MQO (triplicata vs. referencia)",
    )

    # Painel A: Temperatura
    t_data = res_bme["temperatura"]
    sx, sy = desenhar_eixos(
        parts, 82, 108, 445, 325, 5.0, 50.0, 5.0, 50.0,
        "Temperatura lida no BME280 (C)", "Temperatura de referencia (C)",
        "A) Temperatura do Ar (Banho/Camara Termostatizada)", 0, 0, 5, 5,
    )
    # Identidade y=x
    parts.append(f'<line x1="{sx(5):.1f}" y1="{sy(5):.1f}" x2="{sx(50):.1f}" y2="{sy(50):.1f}" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="6,4"/>')
    # Reta ajustada
    a, b = t_data["apos_calibracao"]["a"], t_data["apos_calibracao"]["b"]
    parts.append(f'<line x1="{sx(8):.1f}" y1="{sy(a*8+b):.1f}" x2="{sx(47):.1f}" y2="{sy(a*47+b):.1f}" stroke="#0284c7" stroke-width="2.4"/>')
    # Pontos com barra de erro horizontal (+/- 1 sd ampliada visivelmente quando pequena)
    for p in t_data["pontos"]:
        cx, cy = sx(p["media"]), sy(p["valor_ref"])
        err_px = max(abs(sx(p["media"] + p["sd"]) - cx), 3.0)
        parts.append(f'<line x1="{cx-err_px:.1f}" y1="{cy:.1f}" x2="{cx+err_px:.1f}" y2="{cy:.1f}" stroke="#0369a1" stroke-width="1.6"/>')
        parts.append(f'<line x1="{cx-err_px:.1f}" y1="{cy-4:.1f}" x2="{cx-err_px:.1f}" y2="{cy+4:.1f}" stroke="#0369a1" stroke-width="1.4"/>')
        parts.append(f'<line x1="{cx+err_px:.1f}" y1="{cy-4:.1f}" x2="{cx+err_px:.1f}" y2="{cy+4:.1f}" stroke="#0369a1" stroke-width="1.4"/>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#0ea5e9" stroke="#0c4a6e" stroke-width="1.4"/>')

    desenhar_caixa_stats(
        parts, 94, 120, 270,
        [
            f"y = {a:.4f}*x {b:+.3f} C",
            f"R2 = {t_data['apos_calibracao']['r2']:.5f}",
            f"RMSE bruto: {t_data['antes_calibracao']['rmse']:.3f} C",
            f"RMSE cal.:  {t_data['apos_calibracao']['rmse']:.3f} C",
        ],
        "#0284c7",
    )

    # Painel B: Umidade Relativa
    u_data = res_bme["umidade_relativa"]
    sx2, sy2 = desenhar_eixos(
        parts, 628, 108, 445, 325, 25.0, 100.0, 25.0, 100.0,
        "Umidade relativa lida no BME280 (%UR)", "Umidade de referencia ASTM E104 (%UR)",
        "B) Umidade Relativa (Solucoes Salinas Saturadas 25 C)", 0, 0, 5, 5,
    )
    parts.append(f'<line x1="{sx2(25):.1f}" y1="{sy2(25):.1f}" x2="{sx2(100):.1f}" y2="{sy2(100):.1f}" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="6,4"/>')
    au, bu = u_data["apos_calibracao"]["a"], u_data["apos_calibracao"]["b"]
    parts.append(f'<line x1="{sx2(28):.1f}" y1="{sy2(au*28+bu):.1f}" x2="{sx2(93):.1f}" y2="{sy2(au*93+bu):.1f}" stroke="#059669" stroke-width="2.4"/>')
    for p in u_data["pontos"]:
        cx, cy = sx2(p["media"]), sy2(p["valor_ref"])
        err_px = max(abs(sx2(p["media"] + p["sd"]) - cx), 3.0)
        parts.append(f'<line x1="{cx-err_px:.1f}" y1="{cy:.1f}" x2="{cx+err_px:.1f}" y2="{cy:.1f}" stroke="#047857" stroke-width="1.6"/>')
        parts.append(f'<line x1="{cx-err_px:.1f}" y1="{cy-4:.1f}" x2="{cx-err_px:.1f}" y2="{cy+4:.1f}" stroke="#047857" stroke-width="1.4"/>')
        parts.append(f'<line x1="{cx+err_px:.1f}" y1="{cy-4:.1f}" x2="{cx+err_px:.1f}" y2="{cy+4:.1f}" stroke="#047857" stroke-width="1.4"/>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#10b981" stroke="#064e3b" stroke-width="1.4"/>')

    itu_imp = res_bme["impacto_itu_verao_32c_75ur"]
    desenhar_caixa_stats(
        parts, 640, 120, 290,
        [
            f"y = {au:.4f}*x {bu:+.3f} %UR",
            f"R2 = {u_data['apos_calibracao']['r2']:.5f}",
            f"RMSE bruto: {u_data['antes_calibracao']['rmse']:.2f} -> cal.: {u_data['apos_calibracao']['rmse']:.2f} %UR",
            f"Erro ITU (32C/75%): {itu_imp['erro_itu_sem_calibracao']:+.2f} -> {itu_imp['erro_itu_com_calibracao']:+.2f}",
        ],
        "#059669",
    )

    # Legenda geral
    parts.append('<line x1="360" y1="478" x2="395" y2="478" stroke="#94a3b8" stroke-width="1.8" stroke-dasharray="6,4"/>')
    parts.append('<text x="402" y="482" class="legend">Identidade ideal (y = x)</text>')
    parts.append('<line x1="560" y1="478" x2="595" y2="478" stroke="#0284c7" stroke-width="2.4"/>')
    parts.append('<text x="602" y="482" class="legend">Curva calibrada MQO</text>')
    parts.append('<circle cx="765" cy="478" r="4.8" fill="#10b981" stroke="#064e3b" stroke-width="1.3"/>')
    parts.append('<text x="776" y="482" class="legend">Media de triplicata (+/- 1 DP)</text>')

    parts.extend(svg_footer(W, H))
    destino.write_text("\n".join(parts), encoding="utf-8")


def gerar_svg_mq135(res_mq: Dict[str, Any], destino: pathlib.Path) -> None:
    W, H = 1120, 560
    parts = svg_header(
        W,
        H,
        "02. Calibracao do MQ-135 (NH3) — Impacto da Compensacao de Temperatura e Umidade (T/UR)",
        "Circuito Ciclo 03 (divisor 10k/15k, RL=20 kOhm, R0=76.5 kOhm) sob delineamento fatorial 2x2 de T e UR",
    )

    cores_regime = {
        (15.0, 45.0): ("#2563eb", "15 C / 45% UR (Frio/Seco)"),
        (15.0, 80.0): ("#0891b2", "15 C / 80% UR (Frio/Umido)"),
        (34.0, 45.0): ("#d97706", "34 C / 45% UR (Quente/Seco)"),
        (34.0, 85.0): ("#dc2626", "34 C / 85% UR (Quente/Umido)"),
    }

    # Painel A: Espaco log-log (sem compensacao vs compensado)
    sx, sy = desenhar_eixos(
        parts, 82, 108, 445, 325, -0.22, 0.58, 0.50, 1.85,
        "log10(Rs / R0)", "log10(Concentracao NH3 em ppm)",
        "A) Linearizacao Log-Log: Bruto (aberto) vs. Compensado T/UR (cheio)", 2, 2, 8, 5,
    )
    a_c = res_mq["com_compensacao_tur"]["a"]
    b_c = res_mq["com_compensacao_tur"]["b"]
    x1_l, x2_l = -0.05, 0.45
    y1_l = math.log10(a_c) + b_c * x1_l
    y2_l = math.log10(a_c) + b_c * x2_l
    parts.append(f'<line x1="{sx(x1_l):.1f}" y1="{sy(y1_l):.1f}" x2="{sx(x2_l):.1f}" y2="{sy(y2_l):.1f}" stroke="#0f172a" stroke-width="2.2"/>')

    for p in res_mq["pontos"]:
        chave = (p["temp_amb_c"], p["ur_amb_pct"])
        cor, _ = cores_regime.get(chave, ("#475569", "Outro"))
        lx_b = math.log10(p["rs_r0_med"])
        lx_c = math.log10(p["rs_r0_comp_med"])
        ly = math.log10(p["valor_ref"])
        parts.append(f'<line x1="{sx(lx_b):.1f}" y1="{sy(ly):.1f}" x2="{sx(lx_c):.1f}" y2="{sy(ly):.1f}" stroke="{cor}" stroke-opacity="0.35" stroke-width="1.2" stroke-dasharray="3,2"/>')
        parts.append(f'<circle cx="{sx(lx_b):.1f}" cy="{sy(ly):.1f}" r="4.3" fill="#ffffff" stroke="{cor}" stroke-width="1.7"/>')
        parts.append(f'<circle cx="{sx(lx_c):.1f}" cy="{sy(ly):.1f}" r="4.8" fill="{cor}" stroke="#0f172a" stroke-width="1.0"/>')

    desenhar_caixa_stats(
        parts, 260, 118, 258,
        [
            f"k_T  = {res_mq['com_compensacao_tur']['k_temp_por_c']:+.5f} /C",
            f"k_UR = {res_mq['com_compensacao_tur']['k_ur_por_pct']:+.5f} /%UR",
            f"R2 bruto (log): {res_mq['sem_compensacao']['r2_loglog']:.4f}",
            f"R2 comp. (log): {res_mq['com_compensacao_tur']['r2_loglog']:.4f}",
        ],
        "#475569",
    )

    # Painel B: Concentracao prevista vs referencia (ppm)
    sx2, sy2 = desenhar_eixos(
        parts, 628, 108, 445, 325, 0.0, 60.0, 0.0, 105.0,
        "Concentracao de referencia NH3 (ppm)", "Concentracao estimada pelo MQ-135 (ppm)",
        "B) NH3 Estimado vs. Referencia (Zonas de Alerta Avicola)", 0, 0, 6, 5,
    )
    parts.append(f'<line x1="{sx2(20):.1f}" y1="{sy2(0):.1f}" x2="{sx2(20):.1f}" y2="{sy2(105):.1f}" stroke="#f59e0b" stroke-width="1.4" stroke-dasharray="4,3"/>')
    parts.append(f'<text x="{sx2(21):.1f}" y="{sy2(6):.1f}" class="tick" style="fill:#b45309;font-weight:700;">Alerta 20 ppm</text>')
    parts.append(f'<line x1="{sx2(0):.1f}" y1="{sy2(0):.1f}" x2="{sx2(60):.1f}" y2="{sy2(60):.1f}" stroke="#0f172a" stroke-width="1.8" stroke-dasharray="6,4"/>')

    for p in res_mq["pontos"]:
        chave = (p["temp_amb_c"], p["ur_amb_pct"])
        cor, _ = cores_regime.get(chave, ("#475569", "Outro"))
        cx = sx2(p["valor_ref"])
        cy_b = sy2(min(p["c_pred_bruto"], 104.0))
        cy_c = sy2(p["c_pred_comp"])
        parts.append(f'<rect x="{cx-4:.1f}" y="{cy_b-4:.1f}" width="8" height="8" fill="#ffffff" stroke="{cor}" stroke-width="1.6"/>')
        err_y = max(abs(sy2(p["c_pred_comp"] + p["c_pred_comp_sd"]) - cy_c), 2.5)
        parts.append(f'<line x1="{cx:.1f}" y1="{cy_c-err_y:.1f}" x2="{cx:.1f}" y2="{cy_c+err_y:.1f}" stroke="{cor}" stroke-width="1.5"/>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy_c:.1f}" r="4.6" fill="{cor}" stroke="#0f172a" stroke-width="1.0"/>')

    mb = res_mq["sem_compensacao"]["metricas_ppm"]
    mc = res_mq["com_compensacao_tur"]["metricas_ppm"]
    desenhar_caixa_stats(
        parts, 638, 118, 296,
        [
            f"Sem comp.: RMSE={mb['rmse']:.2f} ppm | MAPE={mb['mape_pct']:.1f}%",
            f"Com comp.: RMSE={mc['rmse']:.2f} ppm | MAPE={mc['mape_pct']:.1f}%",
            f"R2 (ppm):  {mb['r2']:.3f} -> {mc['r2']:.4f}",
            f"C = {a_c:.2f} * (Rs/R0_corr)^({b_c:.3f})",
        ],
        "#dc2626",
    )

    # Legenda em duas linhas bem espacadas
    lx = 75
    for _, (cor, label) in cores_regime.items():
        parts.append(f'<circle cx="{lx}" cy="480" r="5" fill="{cor}" stroke="#0f172a" stroke-width="1"/>')
        parts.append(f'<text x="{lx+10}" y="484" class="legend">{esc(label)}</text>')
        lx += 248
    parts.append('<rect x="260" y="501" width="9" height="9" fill="#ffffff" stroke="#475569" stroke-width="1.7"/>')
    parts.append('<text x="276" y="510" class="legend">Simbolo vazado = Sem compensacao T/UR</text>')
    parts.append('<circle cx="585" cy="505" r="5" fill="#475569" stroke="#0f172a" stroke-width="1"/>')
    parts.append('<text x="597" y="510" class="legend">Simbolo cheio = Compensado T/UR (com barra +/- 1 DP)</text>')

    parts.extend(svg_footer(W, H))
    destino.write_text("\n".join(parts), encoding="utf-8")


def gerar_svg_hcsr04(res_us: Dict[str, Any], destino: pathlib.Path) -> None:
    W, H = 1120, 520
    parts = svg_header(
        W,
        H,
        "03. Calibracao do Ultrassom HC-SR04 — Compensacao Termica da Velocidade do Som (TCA29)",
        "Impacto de v_som(T) = 331,3 + 0,606*T em silos metalicos do Oeste PR (15 C inverno a 45 C verao)",
    )

    cores_t = {
        15.0: ("#2563eb", "15 C (Inverno, v=340,4 m/s)"),
        25.0: ("#16a34a", "25 C (Padrao, v=346,5 m/s)"),
        45.0: ("#ea580c", "45 C (Silo ao sol, v=358,6 m/s)"),
    }

    # Painel A: Erro de medicao (cm) sem compensacao vs com compensacao + offset
    sx, sy = desenhar_eixos(
        parts, 82, 108, 445, 325, 20.0, 260.0, -14.0, 6.0,
        "Distancia real no silo (cm)", "Erro de medicao: d_medido - d_real (cm)",
        "A) Erro Sistematico: Sem Compensacao (343 m/s) vs. Calibrado", 0, 0, 6, 5,
    )
    # Linha erro zero
    parts.append(f'<line x1="{sx(20):.1f}" y1="{sy(0):.1f}" x2="{sx(260):.1f}" y2="{sy(0):.1f}" stroke="#0f172a" stroke-width="1.5" stroke-dasharray="5,4"/>')

    # Polilinhas por temperatura (sem compensacao tracejada, calibrada cheia)
    for t_val, (cor, _) in cores_t.items():
        sub = sorted([p for p in res_us["pontos"] if p["temp_amb_c"] == t_val], key=lambda x: x["valor_ref"])
        pts_bruto = " ".join(f"{sx(p['valor_ref']):.1f},{sy(p['erro_fixa_cm']):.1f}" for p in sub)
        pts_cal = " ".join(f"{sx(p['valor_ref']):.1f},{sy(p['erro_cal_cm']):.1f}" for p in sub)
        parts.append(f'<polyline points="{pts_bruto}" fill="none" stroke="{cor}" stroke-width="1.8" stroke-dasharray="5,3"/>')
        parts.append(f'<polyline points="{pts_cal}" fill="none" stroke="{cor}" stroke-width="2.2"/>')
        for p in sub:
            parts.append(f'<rect x="{sx(p["valor_ref"])-4:.1f}" y="{sy(p["erro_fixa_cm"])-4:.1f}" width="8" height="8" fill="#ffffff" stroke="{cor}" stroke-width="1.7"/>')
            parts.append(f'<circle cx="{sx(p["valor_ref"]):.1f}" cy="{sy(p["erro_cal_cm"]):.1f}" r="4.5" fill="{cor}" stroke="#0f172a" stroke-width="1"/>')

    mf = res_us["sem_compensacao_343ms"]
    mc = res_us["com_compensacao_e_regressao_offset"]
    desenhar_caixa_stats(
        parts, 94, 326, 305,
        [
            f"Sem comp. (343 m/s): RMSE={mf['rmse']:.2f} cm | Max={mf['erro_max_abs']:.2f} cm",
            f"Comp. v(T) + offset: RMSE={mc['rmse']:.2f} cm | Max={mc['erro_max_abs']:.2f} cm",
            f"Reducao do erro maximo: {(1 - mc['erro_max_abs']/mf['erro_max_abs'])*100:.1f}%",
        ],
        "#ea580c",
    )

    # Painel B: Curva final calibrada (d_cal vs d_ref)
    sx2, sy2 = desenhar_eixos(
        parts, 628, 108, 445, 325, 20.0, 260.0, 20.0, 260.0,
        "Distancia compensada termicamente d_comp (cm)", "Distancia real de referencia (cm)",
        "B) Curva Linear Final (Compensacao Termica + Remocao de Offset)", 0, 0, 6, 6,
    )
    parts.append(f'<line x1="{sx2(20):.1f}" y1="{sy2(20):.1f}" x2="{sx2(260):.1f}" y2="{sy2(260):.1f}" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="5,4"/>')
    a_u, b_u = mc["a"], mc["b"]
    parts.append(f'<line x1="{sx2(35):.1f}" y1="{sy2(a_u*35+b_u):.1f}" x2="{sx2(248):.1f}" y2="{sy2(a_u*248+b_u):.1f}" stroke="#0f766e" stroke-width="2.4"/>')
    for p in res_us["pontos"]:
        cor, _ = cores_t[p["temp_amb_c"]]
        cx, cy = sx2(p["d_comp_cm"]), sy2(p["valor_ref"])
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.8" fill="{cor}" stroke="#0f172a" stroke-width="1"/>')

    desenhar_caixa_stats(
        parts, 640, 120, 295,
        [
            f"d_cal = {a_u:.5f} * d_comp {b_u:+.3f} cm",
            f"Offset mecanico removido: {abs(b_u):.2f} cm",
            f"R2 = {mc['r2']:.6f}",
            f"MAPE = {mc['mape_pct']:.2f}% (40 a 240 cm)",
        ],
        "#0f766e",
    )

    lx = 60
    for _, (cor, label) in cores_t.items():
        parts.append(f'<circle cx="{lx}" cy="478" r="5" fill="{cor}" stroke="#0f172a" stroke-width="1"/>')
        parts.append(f'<text x="{lx+10}" y="482" class="legend">{esc(label)}</text>')
        lx += 245
    parts.append('<rect x="805" y="473" width="9" height="9" fill="#ffffff" stroke="#475569" stroke-width="1.6"/>')
    parts.append('<text x="820" y="482" class="legend">Tracejado = 343 m/s fixo</text>')

    parts.extend(svg_footer(W, H))
    destino.write_text("\n".join(parts), encoding="utf-8")


def gerar_svg_manejo(res_man: Dict[str, Any], destino: pathlib.Path) -> None:
    W, H = 1120, 520
    parts = svg_header(
        W,
        H,
        "04. Calibracao do No de Manejo — Vazao de Agua (YF-S201) e Balanca de Aves (HX711)",
        "Determinacao gravimetrica do fator K real (YF-S201) e regressao linear com massas-padrao (HX711 24 bits)",
    )

    # Painel A: YF-S201
    yf = res_man["yfs201"]
    sx, sy = desenhar_eixos(
        parts, 82, 108, 445, 325, 0.0, 170.0, 0.0, 25.0,
        "Frequencia de pulsos Hall medida (Hz)", "Vazao gravimetrica real (L/min)",
        "A) Hidrometro YF-S201 (K nominal 7,5 vs. K calibrado)", 0, 0, 5, 5,
    )
    # Reta nominal K=7.5 (Q = f / 7.5)
    parts.append(f'<line x1="{sx(0):.1f}" y1="{sy(0):.1f}" x2="{sx(165):.1f}" y2="{sy(165/7.5):.1f}" stroke="#dc2626" stroke-width="1.7" stroke-dasharray="6,4"/>')
    # Reta calibrada
    ay, by = yf["apos_calibracao"]["a"], yf["apos_calibracao"]["b"]
    parts.append(f'<line x1="{sx(5):.1f}" y1="{sy(ay*5+by):.1f}" x2="{sx(160):.1f}" y2="{sy(ay*160+by):.1f}" stroke="#0284c7" stroke-width="2.4"/>')
    for p in yf["pontos"]:
        cx, cy = sx(p["media"]), sy(p["valor_ref"])
        err_px = max(abs(sx(p["media"] + p["sd"]) - cx), 3.0)
        parts.append(f'<line x1="{cx-err_px:.1f}" y1="{cy:.1f}" x2="{cx+err_px:.1f}" y2="{cy:.1f}" stroke="#0369a1" stroke-width="1.5"/>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#0ea5e9" stroke="#0c4a6e" stroke-width="1.3"/>')

    desenhar_caixa_stats(
        parts, 94, 120, 295,
        [
            f"K nominal: 7.50 -> K real: {yf['k_calibrado_hz_lmin']:.2f} Hz/(L/min)",
            f"Fator: {yf['pulsos_por_litro_calibrado']:.1f} pulsos/L",
            f"RMSE nominal: {yf['com_k_nominal']['rmse']:.2f} -> cal.: {yf['apos_calibracao']['rmse']:.2f} L/min",
            f"R2 = {yf['apos_calibracao']['r2']:.5f} | MAPE = {yf['apos_calibracao']['mape_pct']:.2f}%",
        ],
        "#0284c7",
    )

    # Painel B: HX711
    hx = res_man["hx711"]
    sx2, sy2 = desenhar_eixos(
        parts, 628, 108, 445, 325, 0.0, 1800.0, 0.0, 4500.0,
        "Contagem liquida ADC HX711 (x 1.000 counts)", "Massa-padrao certificada (g)",
        "B) Balanca Suspensa de Aves (HX711 10 SPS + Celula 5 kg)", 0, 0, 6, 5,
    )
    ah, bh = hx["apos_calibracao"]["a"], hx["apos_calibracao"]["b"]
    # eixo X esta em kcounts
    parts.append(f'<line x1="{sx2(0):.1f}" y1="{sy2(bh):.1f}" x2="{sx2(1750):.1f}" y2="{sy2(ah*1750000+bh):.1f}" stroke="#7c3aed" stroke-width="2.4"/>')
    for p in hx["pontos"]:
        cx, cy = sx2(p["media"] / 1000.0), sy2(p["valor_ref"])
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#8b5cf6" stroke="#4c1d95" stroke-width="1.3"/>')

    erro_fe_pct = hx["apos_calibracao"]["erro_max_abs"] / 5000.0 * 100.0
    desenhar_caixa_stats(
        parts, 640, 120, 295,
        [
            f"Escala: {hx['fator_escala_counts_por_g']:.2f} counts/g",
            f"R2 = {hx['apos_calibracao']['r2']:.7f}",
            f"RMSE = {hx['apos_calibracao']['rmse']:.2f} g (0 a 4.000 g)",
            f"Erro max: {hx['apos_calibracao']['erro_max_abs']:.2f} g ({erro_fe_pct:.2f}% FE 5 kg)",
        ],
        "#7c3aed",
    )

    parts.append('<line x1="250" y1="478" x2="285" y2="478" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="6,4"/>')
    parts.append('<text x="292" y="482" class="legend">Curva nominal datasheet YF-S201 (K=7,5)</text>')
    parts.append('<line x1="590" y1="478" x2="625" y2="478" stroke="#0284c7" stroke-width="2.4"/>')
    parts.append('<text x="632" y="482" class="legend">Ajuste calibrado MQO</text>')
    parts.append('<circle cx="805" cy="478" r="4.8" fill="#8b5cf6" stroke="#4c1d95" stroke-width="1.3"/>')
    parts.append('<text x="816" y="482" class="legend">Media de triplicata</text>')

    parts.extend(svg_footer(W, H))
    destino.write_text("\n".join(parts), encoding="utf-8")


# =============================================================================
# 4. EXECUCAO PRINCIPAL E VALIDACAO XML DOS SVGS
# =============================================================================

def validar_xml_svg(caminho_svg: pathlib.Path) -> None:
    """Valida que o arquivo SVG gerado e XML bem-formado."""
    ET.parse(caminho_svg)


def main() -> None:
    base_dir = pathlib.Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Pipeline de calibracao AviSense-OestePR (TCA29)")
    parser.add_argument(
        "--csv",
        type=pathlib.Path,
        default=base_dir / "dados_bancada_exemplo.csv",
        help="Caminho do CSV de dados de bancada em triplicata.",
    )
    parser.add_argument(
        "--out-dir",
        type=pathlib.Path,
        default=base_dir,
        help="Diretorio de saida para relatorio JSON e subpasta graficos/.",
    )
    args = parser.parse_args()

    grupos = carregar_dados_csv(args.csv)
    res_bme = calibrar_bme280(grupos)
    res_mq = calibrar_mq135(grupos)
    res_us = calibrar_hcsr04(grupos)
    res_man = calibrar_manejo(grupos)

    graf_dir = args.out_dir / "graficos"
    graf_dir.mkdir(parents=True, exist_ok=True)

    svgs = [
        graf_dir / "01-calibracao-bme280-temp-ur.svg",
        graf_dir / "02-calibracao-mq135-compensacao-tur.svg",
        graf_dir / "03-calibracao-hcsr04-compensacao-termica.svg",
        graf_dir / "04-calibracao-manejo-yfs201-hx711.svg",
    ]
    gerar_svg_bme280(res_bme, svgs[0])
    gerar_svg_mq135(res_mq, svgs[1])
    gerar_svg_hcsr04(res_us, svgs[2])
    gerar_svg_manejo(res_man, svgs[3])

    for s in svgs:
        validar_xml_svg(s)

    # Relatorio JSON enxuto e pronto para firmware ESP32 (Ciclo 07) e Dashboard IoT (Ciclo 08)
    relatorio = {
        "projeto": "AviSense-OestePR",
        "disciplina": "TCA29 — PPGTCA / UTFPR Medianeira",
        "origem_dados": "SINTETICO_EXEMPLO_BANCADA (validacao do pipeline analitico)",
        "arquivo_entrada": args.csv.name,
        "bme280": {
            "temperatura": {
                "antes_calibracao": res_bme["temperatura"]["antes_calibracao"],
                "apos_calibracao": res_bme["temperatura"]["apos_calibracao"],
                "equacao_firmware": res_bme["temperatura"]["equacao_firmware"],
            },
            "umidade_relativa": {
                "antes_calibracao": res_bme["umidade_relativa"]["antes_calibracao"],
                "apos_calibracao": res_bme["umidade_relativa"]["apos_calibracao"],
                "equacao_firmware": res_bme["umidade_relativa"]["equacao_firmware"],
            },
            "impacto_itu_verao_32c_75ur": res_bme["impacto_itu_verao_32c_75ur"],
        },
        "mq135_nh3": {
            "hardware": res_mq["hardware"],
            "sem_compensacao": res_mq["sem_compensacao"],
            "com_compensacao_tur": res_mq["com_compensacao_tur"],
        },
        "hcsr04_ultrassom": {
            "sem_compensacao_343ms": res_us["sem_compensacao_343ms"],
            "com_compensacao_termica_pura": res_us["com_compensacao_termica_pura"],
            "com_compensacao_e_regressao_offset": res_us["com_compensacao_e_regressao_offset"],
            "equacao_firmware": res_us["equacao_firmware"],
        },
        "yfs201_vazao": {
            "k_nominal_hz_lmin": res_man["yfs201"]["k_nominal_hz_lmin"],
            "k_calibrado_hz_lmin": res_man["yfs201"]["k_calibrado_hz_lmin"],
            "pulsos_por_litro_calibrado": res_man["yfs201"]["pulsos_por_litro_calibrado"],
            "com_k_nominal": res_man["yfs201"]["com_k_nominal"],
            "apos_calibracao": res_man["yfs201"]["apos_calibracao"],
            "equacao_firmware": res_man["yfs201"]["equacao_firmware"],
        },
        "hx711_balanca": {
            "fator_escala_counts_por_g": res_man["hx711"]["fator_escala_counts_por_g"],
            "apos_calibracao": res_man["hx711"]["apos_calibracao"],
            "equacao_firmware": res_man["hx711"]["equacao_firmware"],
        },
        "graficos_svg_gerados": [f"calibracao/graficos/{s.name}" for s in svgs],
    }

    out_json = args.out_dir / "relatorio_calibracao_exemplo.json"
    out_json.write_text(json.dumps(relatorio, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("=" * 72)
    print("AviSense-OestePR — Relatorio de Calibracao (Dados Sinteticos de Exemplo)")
    print("=" * 72)
    print(f"[BME280 T ] RMSE: {res_bme['temperatura']['antes_calibracao']['rmse']:.3f} -> {res_bme['temperatura']['apos_calibracao']['rmse']:.3f} C | R2={res_bme['temperatura']['apos_calibracao']['r2']:.5f}")
    print(f"[BME280 UR] RMSE: {res_bme['umidade_relativa']['antes_calibracao']['rmse']:.2f} -> {res_bme['umidade_relativa']['apos_calibracao']['rmse']:.2f} %UR | R2={res_bme['umidade_relativa']['apos_calibracao']['r2']:.5f}")
    print(f"[ITU Verao] Erro ITU (32C/75.3%UR): {res_bme['impacto_itu_verao_32c_75ur']['erro_itu_sem_calibracao']:+.2f} -> {res_bme['impacto_itu_verao_32c_75ur']['erro_itu_com_calibracao']:+.2f}")
    print(f"[MQ-135   ] RMSE NH3: {res_mq['sem_compensacao']['metricas_ppm']['rmse']:.2f} -> {res_mq['com_compensacao_tur']['metricas_ppm']['rmse']:.2f} ppm | R2(ppm): {res_mq['sem_compensacao']['metricas_ppm']['r2']:.3f} -> {res_mq['com_compensacao_tur']['metricas_ppm']['r2']:.4f}")
    print(f"[HC-SR04  ] RMSE dist: {res_us['sem_compensacao_343ms']['rmse']:.2f} -> {res_us['com_compensacao_e_regressao_offset']['rmse']:.2f} cm | Max: {res_us['sem_compensacao_343ms']['erro_max_abs']:.2f} -> {res_us['com_compensacao_e_regressao_offset']['erro_max_abs']:.2f} cm")
    print(f"[YF-S201  ] K: 7.50 -> {res_man['yfs201']['k_calibrado_hz_lmin']:.2f} Hz/(L/min) | RMSE: {res_man['yfs201']['com_k_nominal']['rmse']:.2f} -> {res_man['yfs201']['apos_calibracao']['rmse']:.2f} L/min")
    print(f"[HX711    ] Escala: {res_man['hx711']['fator_escala_counts_por_g']:.2f} counts/g | RMSE: {res_man['hx711']['apos_calibracao']['rmse']:.2f} g | R2={res_man['hx711']['apos_calibracao']['r2']:.7f}")
    print("-" * 72)
    print(f"JSON salvo em: {out_json}")
    print("SVGs gerados e validados (XML OK):")
    for s in svgs:
        print(f"  - {s.name} ({s.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
