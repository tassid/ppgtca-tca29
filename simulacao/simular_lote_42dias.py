#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simulador Dinamico de Lote Completo (42 Dias) — AC vs. ANC (AviSense-OestePR)
=============================================================================
Projeto:    AviSense-OestePR — Monitoramento IoT e Controle Automatico de Baixo Custo
Disciplina: TCA29 - Metodos Analiticos Instrumentais e Sensores (PPGTCA / UTFPR Medianeira)
Ciclo:      12/15 (Fase 2 — Simulacao Fisico-Zootecnica de Lote Completo)

Descricao:
  Simula um ciclo completo de 42 dias (1.008 horas; integracao numerica em sub-passos
  de 5 minutos = 12.096 passos/lote) para um galpao comercial padrao do Oeste do Parana
  (100 m x 12 m = 1.200 m2, 15.600 aves alojadas a 13 aves/m2, cama reutilizada), sob
  perfis climaticos sinteticos representativos do clima Koppen Cfa de Medianeira-PR
  (altitude ~402 m; Verao com ondas de calor e Inverno com incursoes da Massa Polar
  Atlantica), comparando:
    - AC  (Ambiente Controlado): controle automatico AviSense-OestePR baseado nos
          set-points do config_setpoints.h (semanas 1-6), exaustao gradual PWM/VFD
          em bancos escalonados (lei de afinidade), ventilacao minima por demanda de
          NH3/CO2 e resfriamento evaporativo/nebulizacao pulsada com trava UR < 79%.
    - ANC (Ambiente Nao Controlado / Manejo Convencional): acionamento manual/termostato
          por estagios liga-desliga (ON/OFF), sem monitoramento de gases, nebulizacao
          continua sem trava de UR e com inercia operacional noturna.

AVISO DE TRANSPARENCIA CIENTIFICA:
  Todos os dados gerados por este script (CSV, JSON e grafico SVG) sao DADOS SIMULADOS
  DE EXEMPLO obtidos de um modelo matematico de parametros concentrados (lumped-parameter),
  nao substituindo a validacao experimental em aviarios reais prevista na Onda 1.

Uso (Python 3 padrao, sem dependencias externas):
  python simulacao/simular_lote_42dias.py
"""

from __future__ import annotations

import csv
import json
import math
import random
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple


# =============================================================================
# 1. PARAMETROS GLOBAIS E SET-POINTS (CONSISTENTES COM config_setpoints.h)
# =============================================================================

SEED = 20260512
ORIGEM_DADOS = "SIMULADO_EXEMPLO_42D_OESTE_PR"

# Dimensoes do galpao padrao Oeste PR (alinhado aos Ciclos 03, 04 e 14)
GALPAO_COMPRIMENTO_M = 100.0
GALPAO_LARGURA_M = 12.0
GALPAO_ALTURA_MEDIA_M = 3.0
GALPAO_AREA_M2 = GALPAO_COMPRIMENTO_M * GALPAO_LARGURA_M       # 1.200 m2
GALPAO_VOLUME_M3 = GALPAO_AREA_M2 * GALPAO_ALTURA_MEDIA_M      # 3.600 m3
AVES_ALOJADAS = 15600                                           # 13 aves/m2 (Embrapa CIAS)

# Parametros termofisicos do galpao (modelo de parametros concentrados)
RHO_AR = 1.18               # kg/m3
CP_AR = 1006.0              # J/(kg*K)
HV_AGUA = 2430000.0         # J/kg (calor latente de vaporizacao)
P_ATM_PA = 96600.0          # Pa (~402 m altitude de Medianeira-PR)
UA_ENVOLTORIA_WK = 2300.0   # W/K (transmitancia global efetiva com forro termico)
CAP_TERMICA_J_K = 2.85e7    # Capacidade termica efetiva (ar + cama + estrutura)

# Potencia e capacidade dos atuadores (galpao 100 m x 12 m)
N_EXAUSTORES = 8
POT_EXAUSTOR_NOMINAL_KW = 1.10            # 1,5 CV por exaustor de 50"
POT_VENT_MAX_KW = N_EXAUSTORES * POT_EXAUSTOR_NOMINAL_KW  # 8,80 kW
VAZAO_VENT_MAX_M3_S = 88.89               # 320.000 m3/h (~88,9 renovacoes/h; ~2,5 m/s tunel)

POT_BOMBA_NEBULIZ_KW = 1.10               # Bomba de alta pressao da linha de nebulizacao
VAZAO_NEBULIZ_NOMINAL_L_H = 600.0         # 100 bicos x 6 L/h em regime continuo (ANC)
DUTY_NEBULIZ_PULSADA_BASE = 20.0 / 60.0   # 20 s ON / 40 s OFF (config_setpoints.h)
DUTY_NEBULIZ_PULSADA_ALTA = 35.0 / 60.0   # Reforco em onda de calor com UR < 74%

POT_AQUECIMENTO_MAX_KW = 175.0            # Fornalha/aquecedor equivalente (termico)
POT_AQUEC_ELETRICO_AUX_KW = 0.85          # Ventilador insuflador da fornalha
TARIFA_RURAL_PR_BRL_KWH = 0.85            # R$/kWh (alinhado ao Ciclo 04)

# Concentracao de fundo externa (ar limpo rural)
CO2_EXT_PPM = 420.0
NH3_EXT_PPM = 0.3

# Resolucao temporal da simulacao
DIAS_LOTE = 42
HORAS_LOTE = DIAS_LOTE * 24               # 1.008 horas
SUBPASSOS_POR_HORA = 12                   # dt = 5 min (300 s)
DT_S = 3600.0 / SUBPASSOS_POR_HORA


@dataclass(frozen=True)
class SetpointSemana:
    semana: int
    dia_inicio: int
    dia_fim: int
    temp_alvo_c: float
    temp_min_c: float
    temp_max_c: float
    ur_min_pct: float
    ur_max_pct: float
    itu_alerta: float
    itu_critico: float
    nh3_alerta_ppm: float
    nh3_critico_ppm: float
    co2_alerta_ppm: float
    co2_critico_ppm: float
    vent_min_duty: float
    nebulizacao_permitida: bool


# Tabela identica ao firmware/avisense_oestepr/config_setpoints.h (Ciclo 07)
SETPOINTS_SEMANA: Tuple[SetpointSemana, ...] = (
    SetpointSemana(1,  1,  7, 32.0, 30.5, 33.5, 55.0, 65.0, 82.0, 85.0, 15.0, 20.0, 2500.0, 3000.0, 45.0 / 300.0, False),
    SetpointSemana(2,  8, 14, 29.0, 27.5, 30.5, 55.0, 68.0, 79.0, 82.0, 15.0, 20.0, 2500.0, 3000.0, 60.0 / 300.0, False),
    SetpointSemana(3, 15, 21, 26.5, 25.0, 28.0, 55.0, 70.0, 76.0, 80.0, 18.0, 25.0, 2500.0, 3000.0, 90.0 / 300.0, True),
    SetpointSemana(4, 22, 28, 24.0, 22.5, 26.0, 55.0, 70.0, 74.0, 78.0, 20.0, 25.0, 2500.0, 3000.0, 120.0 / 300.0, True),
    SetpointSemana(5, 29, 35, 22.0, 20.5, 24.5, 55.0, 70.0, 73.0, 77.0, 20.0, 25.0, 2500.0, 3000.0, 150.0 / 300.0, True),
    SetpointSemana(6, 36, 42, 20.5, 19.0, 23.0, 55.0, 70.0, 72.0, 76.0, 20.0, 25.0, 2500.0, 3000.0, 180.0 / 300.0, True),
)


def obter_setpoint(dia: int) -> SetpointSemana:
    semana = min(6, max(1, (dia - 1) // 7 + 1))
    return SETPOINTS_SEMANA[semana - 1]


# =============================================================================
# 2. FUNCOES PSICROMETRICAS, BIOLOGICAS E ESTATISTICAS (STDLIB PURA)
# =============================================================================

def calcular_itu(temp_c: float, ur_pct: float) -> float:
    """Formula classica de Thom (1959) adotada nos Ciclos 05, 07, 08 e 11."""
    return 0.8 * temp_c + (ur_pct / 100.0) * (temp_c - 14.4) + 46.4


def temp_bulbo_umido_stull(temp_c: float, ur_pct: float) -> float:
    """Aproximacao psicrometrica de Stull (2011) para temperatura de bulbo umido (C)."""
    rh = max(5.0, min(100.0, ur_pct))
    return (
        temp_c * math.atan(0.151977 * math.sqrt(rh + 8.313659))
        + math.atan(temp_c + rh)
        - math.atan(rh - 1.676331)
        + 0.00391838 * (rh ** 1.5) * math.atan(0.023101 * rh)
        - 4.686035
    )


def pressao_saturacao_pa(temp_c: float) -> float:
    """Equacao de Magnus-Tetens para pressao de saturacao do vapor d'agua (Pa)."""
    return 610.94 * math.exp((17.625 * temp_c) / (temp_c + 243.04))


def razao_mistura_de_t_ur(temp_c: float, ur_pct: float) -> float:
    """Retorna razao de mistura W (kg vapor / kg ar seco)."""
    ur_clamped = max(5.0, min(99.5, ur_pct))
    pv = (ur_clamped / 100.0) * pressao_saturacao_pa(temp_c)
    return 0.62198 * pv / max(1000.0, P_ATM_PA - pv)


def ur_de_t_w(temp_c: float, w: float) -> float:
    """Converte temperatura (C) e razao de mistura W em umidade relativa (%)."""
    w_pos = max(0.001, w)
    pv = (w_pos * P_ATM_PA) / (0.62198 + w_pos)
    pvs = pressao_saturacao_pa(temp_c)
    return max(10.0, min(99.0, 100.0 * pv / pvs))


def peso_medio_ave_kg(dia_continuo: float) -> float:
    """Curva de crescimento Gompertz tipica de frangos de corte (50 g -> 2,86 kg em 42 d)."""
    return 4.85 * math.exp(-4.68 * math.exp(-0.0445 * dia_continuo))


def carga_metabolica_lote(dia_continuo: float, temp_int_c: float, ur_int_pct: float) -> Tuple[float, float, float, float]:
    """
    Estima producoes metabolicas e emissao da cama reutilizada (15.600 aves):
      - q_sensivel_w:  calor sensivel (W)
      - m_vapor_kg_s:  taxa de vapor d'agua de respiracao + cama (kg/s)
      - q_co2_m3_s:    producao de CO2 puro (m3/s)
      - q_nh3_m3_s:    emissao de NH3 puro da cama reutilizada (m3/s)
    Baseado em relacoes alometricas CIGR (Pedersen & Sallvik) e volatilizacao de cama.
    """
    m_kg = peso_medio_ave_kg(dia_continuo)
    phi_tot_ave = 10.62 * (m_kg ** 0.75)
    phi_tot_lote = AVES_ALOJADAS * phi_tot_ave

    # Particao sensivel vs. latente (calor sensivel cai com T_int mais alta, aves ofegam)
    frac_sensivel = max(0.30, min(0.66, 0.60 - 0.017 * (temp_int_c - 20.0)))
    q_sensivel_w = phi_tot_lote * frac_sensivel
    q_latente_aves_w = phi_tot_lote * (1.0 - frac_sensivel)

    # Evaporacao adicional da cama/bebedouros (~15% da carga latente das aves)
    m_vapor_kg_s = (q_latente_aves_w * 1.15) / HV_AGUA

    # Producao de CO2: ~0,185 L_CO2 / (h * W_total) -> m3/s
    q_co2_m3_s = (phi_tot_lote * 0.185) / (1000.0 * 3600.0)

    # Emissao de NH3 pela cama reutilizada (tipica no Oeste PR):
    # possui carga nitrogenada residual na semana 1-2 e cresce com idade, T e UR.
    fator_idade = 0.34 + 0.66 * ((dia_continuo / 42.0) ** 1.15)
    fator_temp = math.exp(0.045 * (temp_int_c - 22.0))
    fator_ur = 1.0 + 0.018 * max(0.0, ur_int_pct - 58.0)
    q_nh3_m3_s = 6.2e-5 * fator_idade * fator_temp * fator_ur

    return q_sensivel_w, m_vapor_kg_s, q_co2_m3_s, q_nh3_m3_s


def potencia_eletrica_vfd_escalonada(u_total: float) -> float:
    """
    Potencia eletrica da bateria de 8 exaustores sob controle PWM/VFD escalonado:
      - Para vazoes baixas (u <= 0,25), apenas 2 exaustores (Banco 1 = 2,2 kW) operam
        modulados por VFD; os outros 6 permanecem desligados (zero perda em vazio).
      - Para vazoes medias/altas (u > 0,25), todos os 8 exaustores operam em paralelo
        com VFD em baixa/media rotacao, explorando a lei de afinidade (expoente real 2,75
        considerando rendimento do inversor e motor).
    """
    if u_total <= 0.001:
        return 0.0
    if u_total <= 0.25:
        u_banco1 = u_total / 0.25
        p_banco1_max = 2.0 * POT_EXAUSTOR_NOMINAL_KW
        return p_banco1_max * (0.05 + 0.95 * (u_banco1 ** 2.75))
    return POT_VENT_MAX_KW * (0.04 + 0.96 * (u_total ** 2.75))


def _simpson_t_pdf(t_val: float, df: int, passos: int = 400) -> float:
    """Calcula p-valor bilateral da distribuicao t de Student via integracao de Simpson."""
    t_abs = abs(t_val)
    if t_abs == 0.0:
        return 1.0
    if t_abs > 30.0:
        return 1e-12
    c = math.gamma((df + 1.0) / 2.0) / (math.sqrt(df * math.pi) * math.gamma(df / 2.0))

    def pdf(x: float) -> float:
        return c * ((1.0 + (x * x) / df) ** (-(df + 1.0) / 2.0))

    n = passos if passos % 2 == 0 else passos + 1
    h = t_abs / n
    soma = pdf(0.0) + pdf(t_abs)
    for i in range(1, n):
        x = i * h
        soma += (4.0 if i % 2 == 1 else 2.0) * pdf(x)
    area_0_t = soma * h / 3.0
    return max(1e-12, min(1.0, 2.0 * (0.5 - area_0_t)))


def teste_t_pareado(x_ac: List[float], x_anc: List[float]) -> Dict[str, float]:
    """Teste t pareado bilateral sobre series diarias (n = 42 dias)."""
    n = len(x_ac)
    diffs = [a - b for a, b in zip(x_ac, x_anc)]
    media_d = sum(diffs) / n
    var_d = sum((d - media_d) ** 2 for d in diffs) / max(1, n - 1)
    dp_d = math.sqrt(var_d)
    if dp_d < 1e-12:
        t_stat = 0.0
        p_val = 1.0
    else:
        t_stat = media_d / (dp_d / math.sqrt(n))
        p_val = _simpson_t_pdf(t_stat, n - 1)
    return {
        "n_pares": n,
        "media_ac": round(sum(x_ac) / n, 3),
        "media_anc": round(sum(x_anc) / n, 3),
        "diferenca_media_ac_menos_anc": round(media_d, 3),
        "desvio_padrao_diferenca": round(dp_d, 3),
        "t_stat": round(t_stat, 3),
        "p_valor": float(f"{p_val:.3e}") if p_val < 0.001 else round(p_val, 4),
    }


# =============================================================================
# 3. GERADOR DE PERFIL CLIMATICO KOPPEN CFA — OESTE DO PARANA (42 DIAS)
# =============================================================================

@dataclass(frozen=True)
class ClimaHora:
    hora_lote: int
    dia: int
    hora_dia: int
    temp_ext_c: float
    ur_ext_pct: float
    rad_solar_w_m2: float


def gerar_clima_oeste_pr(estacao: str, rng: random.Random) -> List[ClimaHora]:
    """
    Gera serie horaria sintetica (1.008 h) representativa do clima Koppen Cfa
    de Medianeira / Oeste do Parana (docs/06-regioes-oeste-parana.md, ~402 m):
      - verao:   T media ~25,3 C, duas ondas de calor (maximas 35,5-37,8 C), UR 44-93%
      - inverno: T media ~14,5 C, duas incursoes de Massa Polar Atlantica (minimas 3,0-5,0 C), UR 46-95%
    """
    serie: List[ClimaHora] = []

    offset_sinotico_dia: List[float] = []
    val = 0.0
    for d in range(1, DIAS_LOTE + 1):
        val = 0.65 * val + rng.gauss(0.0, 0.95)
        evento = 0.0
        if estacao == "verao":
            if 18 <= d <= 21:
                evento = 4.6 * math.sin(math.pi * (d - 17.5) / 4.5)
            elif 34 <= d <= 38:
                evento = 5.4 * math.sin(math.pi * (d - 33.5) / 5.5)
        else:
            if 4 <= d <= 7:
                evento = -6.5 * math.sin(math.pi * (d - 3.5) / 4.5)
            elif 24 <= d <= 27:
                evento = -7.0 * math.sin(math.pi * (d - 23.5) / 4.5)
        offset_sinotico_dia.append(val + evento)

    for h_lote in range(HORAS_LOTE):
        dia = h_lote // 24 + 1
        hora_dia = h_lote % 24
        fase = math.sin(2.0 * math.pi * (hora_dia - 9.0) / 24.0)
        d_idx = dia - 1
        d_next = min(DIAS_LOTE - 1, d_idx + 1)
        frac = hora_dia / 24.0
        sinotico = (1.0 - frac) * offset_sinotico_dia[d_idx] + frac * offset_sinotico_dia[d_next]

        if estacao == "verao":
            t_media_base = 24.6
            amp_diurna = 5.2
            t_ext = t_media_base + amp_diurna * fase + sinotico + rng.gauss(0.0, 0.30)
            t_ext = max(16.5, min(38.2, t_ext))
            ur_base = 70.0 - 16.0 * fase - 0.50 * sinotico + rng.gauss(0.0, 2.0)
            if 34 <= dia <= 38:
                ur_base += 4.0
            ur_ext = max(44.0, min(93.0, ur_base))
            rad_max = 860.0
        else:
            t_media_base = 15.8
            amp_diurna = 5.6
            t_ext = t_media_base + amp_diurna * fase + sinotico + rng.gauss(0.0, 0.30)
            t_ext = max(3.0, min(27.5, t_ext))
            ur_base = 75.0 - 14.0 * fase + 0.35 * (-sinotico) + rng.gauss(0.0, 2.2)
            ur_ext = max(46.0, min(95.0, ur_base))
            rad_max = 560.0

        rad = rad_max * math.sin(math.pi * (hora_dia - 6.0) / 12.0) if 6 <= hora_dia <= 18 else 0.0
        serie.append(ClimaHora(h_lote, dia, hora_dia, t_ext, ur_ext, rad))

    return serie


# =============================================================================
# 4. MOTOR DE SIMULACAO DINAMICA (AC vs. ANC)
# =============================================================================

def simular_tratamento(
    estacao: str,
    tratamento: str,
    clima: List[ClimaHora],
) -> Tuple[List[Dict[str, object]], Dict[str, object]]:
    """
    Executa integracao dinamica de 42 dias para um tratamento ('AC' ou 'ANC').
    Retorna:
      - registros_diarios: lista com 42 dicionarios (1 por dia) para exportacao CSV
      - resumo_tratamento: metricas consolidadas globais e por semana (1..6)
    """
    assert tratamento in ("AC", "ANC")

    sp0 = obter_setpoint(1)
    t_int = sp0.temp_alvo_c if tratamento == "AC" else sp0.temp_alvo_c - 1.2
    ur_int = 60.0
    w_int = razao_mistura_de_t_ur(t_int, ur_int)
    nh3_ppm = 5.0
    co2_ppm = 950.0

    aquec_ativo = False
    nebuliz_ativa = False
    anc_estagio_vent = 0  # 0..4 (0%, 25%, 50%, 75%, 100%)

    registros_diarios: List[Dict[str, object]] = []

    sem_acc: Dict[int, Dict[str, float]] = {
        s: {
            "horas": 0.0,
            "horas_conforto_t": 0.0,
            "horas_fora_t": 0.0,
            "horas_itu_alerta": 0.0,
            "horas_itu_critico": 0.0,
            "horas_nh3_alerta": 0.0,
            "horas_nh3_critico": 0.0,
            "horas_co2_critico": 0.0,
            "pico_t": -99.0,
            "min_t": 99.0,
            "pico_itu": 0.0,
            "pico_nh3": 0.0,
            "pico_co2": 0.0,
            "kwh_vent": 0.0,
            "kwh_vent_equiv_onoff": 0.0,
            "kwh_bomba_neb": 0.0,
            "kwh_aquec_aux": 0.0,
            "kwh_termico_aquec": 0.0,
            "agua_neb_litros": 0.0,
            "soma_erro_abs_t": 0.0,
        }
        for s in range(1, 7)
    }

    for dia in range(1, DIAS_LOTE + 1):
        sp = obter_setpoint(dia)
        sem = sp.semana

        d_t_ext: List[float] = []
        d_t_int: List[float] = []
        d_ur_int: List[float] = []
        d_itu: List[float] = []
        d_nh3: List[float] = []
        d_co2: List[float] = []
        d_u_vent: List[float] = []

        d_horas_conf_t = 0
        d_horas_fora_t = 0
        d_horas_itu_crit = 0
        d_horas_nh3_20 = 0
        d_horas_co2_3000 = 0
        d_kwh_vent = 0.0
        d_kwh_vent_onoff = 0.0
        d_kwh_bomba = 0.0
        d_kwh_aquec_aux = 0.0
        d_kwh_term_aquec = 0.0
        d_agua_neb_l = 0.0

        for hora_dia in range(24):
            h_lote = (dia - 1) * 24 + hora_dia
            cl = clima[h_lote]
            w_ext = razao_mistura_de_t_ur(cl.temp_ext_c, cl.ur_ext_pct)
            t_bu_ext = temp_bulbo_umido_stull(cl.temp_ext_c, cl.ur_ext_pct)

            h_t_acc = 0.0
            h_ur_acc = 0.0
            h_nh3_acc = 0.0
            h_co2_acc = 0.0
            h_u_vent_acc = 0.0

            for sub in range(SUBPASSOS_POR_HORA):
                dia_cont = (h_lote + (sub + 0.5) / SUBPASSOS_POR_HORA) / 24.0
                itu_now = calcular_itu(t_int, ur_int)

                # -------------------------------------------------------------
                # A) LEI DE CONTROLE (AC vs. ANC)
                # -------------------------------------------------------------
                if tratamento == "AC":
                    # 1. Ventilacao minima cronometrada (Banco 1 com 2 exaustores)
                    u_min_crono = 0.025 + 0.068 * sp.vent_min_duty

                    # 2. Demanda por qualidade do ar (NH3 e CO2 medidos por MQ-137/MH-Z19B)
                    u_gas = u_min_crono
                    if nh3_ppm >= sp.nh3_alerta_ppm - 2.0:
                        excesso_nh3 = (nh3_ppm - (sp.nh3_alerta_ppm - 2.0)) / max(4.0, sp.nh3_critico_ppm - sp.nh3_alerta_ppm + 2.0)
                        u_gas = max(u_gas, min(0.45, 0.08 + 0.24 * excesso_nh3))
                    if co2_ppm >= sp.co2_alerta_ppm - 200.0:
                        excesso_co2 = (co2_ppm - (sp.co2_alerta_ppm - 200.0)) / max(400.0, sp.co2_critico_ppm - sp.co2_alerta_ppm + 200.0)
                        u_gas = max(u_gas, min(0.45, 0.08 + 0.22 * excesso_co2))

                    # 3. Demanda termica gradual (PWM/VFD 0-10 V proporcional ao erro)
                    erro_t = t_int - sp.temp_alvo_c
                    if erro_t > 0.3:
                        u_term = min(1.0, 0.12 + 0.88 * ((erro_t - 0.3) / 6.0))
                    else:
                        u_term = 0.0

                    # Reforco moderado por ITU elevado
                    if itu_now >= sp.itu_critico:
                        u_term = max(u_term, 0.88)
                    elif itu_now >= sp.itu_alerta:
                        u_term = max(u_term, 0.62)

                    u_vent = max(u_min_crono, u_gas, u_term)

                    # 4. Nebulizacao / resfriamento evaporativo pulsado (semana >= 3, UR < 79%,
                    #    e prioriza ar externo frio gratuito quando T_ext <= T_alvo)
                    ar_ext_quente = cl.temp_ext_c > (sp.temp_alvo_c - 0.5)
                    if sp.nebulizacao_permitida and ar_ext_quente:
                        if (not nebuliz_ativa) and (t_int > sp.temp_max_c - 0.4 or itu_now >= sp.itu_alerta) and ur_int < 75.5:
                            nebuliz_ativa = True
                        elif nebuliz_ativa and ((t_int < sp.temp_max_c - 1.2 and itu_now < sp.itu_alerta - 1.2) or ur_int >= 79.0):
                            nebuliz_ativa = False
                    else:
                        nebuliz_ativa = False

                    if nebuliz_ativa:
                        if (t_int > sp.temp_max_c + 2.0 or itu_now >= sp.itu_critico) and ur_int < 73.0:
                            frac_neb = DUTY_NEBULIZ_PULSADA_ALTA
                        else:
                            frac_neb = DUTY_NEBULIZ_PULSADA_BASE
                    else:
                        frac_neb = 0.0

                    # 5. Aquecimento automatico com histerese (0,8 C) e corte em 36 C
                    if (not aquec_ativo) and t_int < sp.temp_min_c + 0.15:
                        aquec_ativo = True
                    elif aquec_ativo and (t_int > sp.temp_alvo_c + 0.35 or t_int >= 36.0):
                        aquec_ativo = False

                    if aquec_ativo:
                        deficit = max(0.0, sp.temp_alvo_c + 0.4 - t_int)
                        u_aquec = min(1.0, 0.32 + 0.35 * deficit)
                    else:
                        u_aquec = 0.0

                    # Potencia eletrica sob VFD/PWM escalonado (lei de afinidade)
                    p_vent_kw = potencia_eletrica_vfd_escalonada(u_vent)
                    # Contrafactual: mesma vazao u_vent acionada por estagios ON/OFF
                    p_vent_onoff_kw = POT_VENT_MAX_KW * u_vent

                else:
                    # ---------------------------------------------------------
                    # ANC — Manejo convencional/manual + termostato ON/OFF simples
                    # ---------------------------------------------------------
                    noite = (hora_dia >= 22 or hora_dia < 6)
                    folga_noturna = 1.5 if noite else 0.5
                    t_liga_1 = sp.temp_max_c + folga_noturna
                    t_liga_2 = sp.temp_max_c + folga_noturna + 1.5
                    t_liga_3 = sp.temp_max_c + folga_noturna + 3.0
                    t_liga_4 = sp.temp_max_c + folga_noturna + 4.5

                    # Estagios discretos ON/OFF com histerese larga de termostato mecanico (~2,2 C)
                    if t_int >= t_liga_4:
                        anc_estagio_vent = 4
                    elif t_int >= t_liga_3:
                        anc_estagio_vent = max(anc_estagio_vent, 3)
                    elif t_int >= t_liga_2:
                        anc_estagio_vent = max(anc_estagio_vent, 2)
                    elif t_int >= t_liga_1:
                        anc_estagio_vent = max(anc_estagio_vent, 1)
                    else:
                        if anc_estagio_vent == 4 and t_int < t_liga_4 - 2.2:
                            anc_estagio_vent = 3
                        if anc_estagio_vent == 3 and t_int < t_liga_3 - 2.2:
                            anc_estagio_vent = 2
                        if anc_estagio_vent == 2 and t_int < t_liga_2 - 2.2:
                            anc_estagio_vent = 1
                        if anc_estagio_vent == 1 and t_int < t_liga_1 - 2.4:
                            anc_estagio_vent = 0

                    # Sem ventilacao minima por gases: no inverno cortinas fechadas (~2,0-3,2 renov/h)
                    if anc_estagio_vent == 0:
                        if estacao == "inverno":
                            u_vent_fisica = 0.023 if noite else 0.036
                        else:
                            u_vent_fisica = 0.036 if noite else 0.062
                        u_vent_elec = 0.0
                    else:
                        u_vent_fisica = 0.25 * anc_estagio_vent
                        u_vent_elec = u_vent_fisica

                    u_vent = u_vent_fisica

                    # Nebulizacao ANC: acionada por termostato simples (continua, sem trava de UR!)
                    if sp.nebulizacao_permitida:
                        if (not nebuliz_ativa) and t_int > sp.temp_max_c + 1.2:
                            nebuliz_ativa = True
                        elif nebuliz_ativa and t_int < sp.temp_max_c - 0.5:
                            nebuliz_ativa = False
                    else:
                        nebuliz_ativa = False
                    frac_neb = 1.0 if nebuliz_ativa else 0.0

                    # Aquecimento ANC: manejo manual menos preciso (reage tarde na madrugada fria)
                    margem_frio = 2.6 if noite else 1.2
                    if (not aquec_ativo) and t_int < sp.temp_min_c - margem_frio:
                        aquec_ativo = True
                    elif aquec_ativo and t_int > sp.temp_alvo_c + 1.4:
                        aquec_ativo = False
                    u_aquec = 0.85 if aquec_ativo else 0.0

                    # Potencia eletrica ON/OFF: motores a 100% da rotacao nominal
                    p_vent_kw = POT_VENT_MAX_KW * u_vent_elec
                    p_vent_onoff_kw = p_vent_kw

                # -------------------------------------------------------------
                # B) BALANCOS FISICOS DE ENERGIA, VAPOR, NH3 E CO2
                # -------------------------------------------------------------
                q_ar_m3_s = max(0.8, u_vent * VAZAO_VENT_MAX_M3_S)
                m_dot_ar = q_ar_m3_s * RHO_AR

                q_sens_aves, m_vap_aves, q_co2_prod, q_nh3_prod = carga_metabolica_lote(
                    dia_cont, t_int, ur_int
                )

                # Ganho solar pela cobertura/cortinas
                fator_solar = 0.034 if tratamento == "AC" else 0.056
                q_solar_w = cl.rad_solar_w_m2 * GALPAO_AREA_M2 * fator_solar

                # Resfriamento evaporativo psicrometrico (limitado pela depressao T_bs - T_bu)
                agua_neb_kg_s = (frac_neb * VAZAO_NEBULIZ_NOMINAL_L_H) / 3600.0
                depressao_bu = max(0.5, cl.temp_ext_c - t_bu_ext)
                if tratamento == "AC" and frac_neb > 0.0:
                    eta_evap_ac = min(0.70, 0.48 + 0.35 * frac_neb) * max(0.15, (92.0 - ur_int) / 40.0)
                    eta_evap_ac = min(0.72, eta_evap_ac)
                    dt_evap_ar = eta_evap_ac * depressao_bu
                    q_evap_ar_max = agua_neb_kg_s * HV_AGUA * 2.15
                    q_evap_desejado = m_dot_ar * CP_AR * dt_evap_ar
                    q_evap_w = min(q_evap_desejado, q_evap_ar_max)
                    m_vap_neb_efetiva = q_evap_w / HV_AGUA
                elif tratamento == "ANC" and frac_neb > 0.0:
                    eficiencia_anc = max(0.08, min(0.50, (94.0 - ur_int) / 62.0))
                    m_vap_neb_efetiva = agua_neb_kg_s * eficiencia_anc
                    q_evap_w = m_vap_neb_efetiva * HV_AGUA
                else:
                    m_vap_neb_efetiva = 0.0
                    q_evap_w = 0.0

                q_aquec_w = u_aquec * POT_AQUECIMENTO_MAX_KW * 1000.0
                q_env_w = UA_ENVOLTORIA_WK * (cl.temp_ext_c - t_int)
                q_vent_w = m_dot_ar * CP_AR * (cl.temp_ext_c - t_int)

                # 1. Atualizacao da temperatura interna
                dt_temp = ((q_sens_aves + q_solar_w + q_aquec_w + q_env_w + q_vent_w - q_evap_w) * DT_S) / CAP_TERMICA_J_K
                t_int = max(t_bu_ext + 0.8, min(42.0, t_int + dt_temp))

                # 2. Atualizacao da razao de mistura W (balanco de massa de vapor)
                ach_dt = (q_ar_m3_s * DT_S) / GALPAO_VOLUME_M3
                f_mix = 1.0 - math.exp(-ach_dt)
                w_eq = w_ext + (m_vap_aves + m_vap_neb_efetiva) / max(0.5, m_dot_ar)
                w_int = w_int + f_mix * (w_eq - w_int)
                w_sat = razao_mistura_de_t_ur(t_int, 98.5)
                w_int = min(w_sat, max(0.002, w_int))
                ur_int = ur_de_t_w(t_int, w_int)

                # 3. Atualizacao de CO2 (ppm)
                co2_eq = CO2_EXT_PPM + (q_co2_prod / q_ar_m3_s) * 1.0e6
                co2_ppm = co2_ppm + f_mix * (co2_eq - co2_ppm)
                co2_ppm = max(CO2_EXT_PPM, min(6500.0, co2_ppm))

                # 4. Atualizacao de NH3 (ppm) — penalidade de cama umida se nebulizar com UR>80%
                bonus_cama_umida = 1.28 if (frac_neb > 0.0 and ur_int > 80.0) else 1.0
                nh3_eq = NH3_EXT_PPM + ((q_nh3_prod * bonus_cama_umida) / q_ar_m3_s) * 1.0e6
                nh3_ppm = nh3_ppm + f_mix * (nh3_eq - nh3_ppm)
                nh3_ppm = max(NH3_EXT_PPM, min(65.0, nh3_ppm))

                # -------------------------------------------------------------
                # C) CONTABILIZACAO DE ENERGIA E AGUA NO SUB-PASSO
                # -------------------------------------------------------------
                dt_h = DT_S / 3600.0
                kwh_v = p_vent_kw * dt_h
                kwh_v_onoff = p_vent_onoff_kw * dt_h
                kwh_b = (POT_BOMBA_NEBULIZ_KW * frac_neb) * dt_h
                kwh_a_aux = (POT_AQUEC_ELETRICO_AUX_KW if u_aquec > 0.05 else 0.0) * dt_h
                kwh_a_term = (u_aquec * POT_AQUECIMENTO_MAX_KW) * dt_h
                litros_neb = agua_neb_kg_s * DT_S

                d_kwh_vent += kwh_v
                d_kwh_vent_onoff += kwh_v_onoff
                d_kwh_bomba += kwh_b
                d_kwh_aquec_aux += kwh_a_aux
                d_kwh_term_aquec += kwh_a_term
                d_agua_neb_l += litros_neb

                sem_acc[sem]["kwh_vent"] += kwh_v
                sem_acc[sem]["kwh_vent_equiv_onoff"] += kwh_v_onoff
                sem_acc[sem]["kwh_bomba_neb"] += kwh_b
                sem_acc[sem]["kwh_aquec_aux"] += kwh_a_aux
                sem_acc[sem]["kwh_termico_aquec"] += kwh_a_term
                sem_acc[sem]["agua_neb_litros"] += litros_neb

                h_t_acc += t_int
                h_ur_acc += ur_int
                h_nh3_acc += nh3_ppm
                h_co2_acc += co2_ppm
                h_u_vent_acc += u_vent

            t_h = h_t_acc / SUBPASSOS_POR_HORA
            ur_h = h_ur_acc / SUBPASSOS_POR_HORA
            nh3_h = h_nh3_acc / SUBPASSOS_POR_HORA
            co2_h = h_co2_acc / SUBPASSOS_POR_HORA
            u_vent_h = h_u_vent_acc / SUBPASSOS_POR_HORA
            itu_h = calcular_itu(t_h, ur_h)

            d_t_ext.append(cl.temp_ext_c)
            d_t_int.append(t_h)
            d_ur_int.append(ur_h)
            d_itu.append(itu_h)
            d_nh3.append(nh3_h)
            d_co2.append(co2_h)
            d_u_vent.append(u_vent_h)

            em_conforto_t = (sp.temp_min_c <= t_h <= sp.temp_max_c)
            sem_acc[sem]["horas"] += 1.0
            sem_acc[sem]["soma_erro_abs_t"] += abs(t_h - sp.temp_alvo_c)
            if em_conforto_t:
                d_horas_conf_t += 1
                sem_acc[sem]["horas_conforto_t"] += 1.0
            else:
                d_horas_fora_t += 1
                sem_acc[sem]["horas_fora_t"] += 1.0

            if itu_h >= sp.itu_alerta:
                sem_acc[sem]["horas_itu_alerta"] += 1.0
            if itu_h >= sp.itu_critico:
                d_horas_itu_crit += 1
                sem_acc[sem]["horas_itu_critico"] += 1.0

            if nh3_h >= sp.nh3_alerta_ppm:
                sem_acc[sem]["horas_nh3_alerta"] += 1.0
            if nh3_h >= 20.0:
                d_horas_nh3_20 += 1
            if nh3_h >= sp.nh3_critico_ppm:
                sem_acc[sem]["horas_nh3_critico"] += 1.0

            if co2_h >= sp.co2_critico_ppm:
                d_horas_co2_3000 += 1
                sem_acc[sem]["horas_co2_critico"] += 1.0

            sem_acc[sem]["pico_t"] = max(sem_acc[sem]["pico_t"], t_h)
            sem_acc[sem]["min_t"] = min(sem_acc[sem]["min_t"], t_h)
            sem_acc[sem]["pico_itu"] = max(sem_acc[sem]["pico_itu"], itu_h)
            sem_acc[sem]["pico_nh3"] = max(sem_acc[sem]["pico_nh3"], nh3_h)
            sem_acc[sem]["pico_co2"] = max(sem_acc[sem]["pico_co2"], co2_h)

        registros_diarios.append({
            "origem_dados": ORIGEM_DADOS,
            "estacao": estacao,
            "tratamento": tratamento,
            "dia": dia,
            "semana": sem,
            "temp_alvo_c": round(sp.temp_alvo_c, 2),
            "temp_min_set_c": round(sp.temp_min_c, 2),
            "temp_max_set_c": round(sp.temp_max_c, 2),
            "temp_ext_media_c": round(sum(d_t_ext) / 24.0, 2),
            "temp_ext_max_c": round(max(d_t_ext), 2),
            "temp_ext_min_c": round(min(d_t_ext), 2),
            "temp_int_media_c": round(sum(d_t_int) / 24.0, 2),
            "temp_int_min_c": round(min(d_t_int), 2),
            "temp_int_max_c": round(max(d_t_int), 2),
            "ur_int_media_pct": round(sum(d_ur_int) / 24.0, 2),
            "itu_medio": round(sum(d_itu) / 24.0, 2),
            "itu_max": round(max(d_itu), 2),
            "nh3_media_ppm": round(sum(d_nh3) / 24.0, 2),
            "nh3_max_ppm": round(max(d_nh3), 2),
            "co2_media_ppm": round(sum(d_co2) / 24.0, 1),
            "co2_max_ppm": round(max(d_co2), 1),
            "horas_conforto_t": d_horas_conf_t,
            "horas_fora_t": d_horas_fora_t,
            "horas_itu_critico": d_horas_itu_crit,
            "horas_nh3_ge_20ppm": d_horas_nh3_20,
            "horas_co2_ge_3000ppm": d_horas_co2_3000,
            "vent_media_pct": round(100.0 * sum(d_u_vent) / 24.0, 1),
            "energia_vent_kwh": round(d_kwh_vent, 2),
            "energia_vent_equiv_onoff_kwh": round(d_kwh_vent_onoff, 2),
            "energia_bomba_neb_kwh": round(d_kwh_bomba, 2),
            "energia_aquec_aux_kwh": round(d_kwh_aquec_aux, 2),
            "energia_termica_aquec_kwh": round(d_kwh_term_aquec, 1),
            "agua_nebulizacao_litros": round(d_agua_neb_l, 1),
        })

    total_horas_conf_t = int(sum(sem_acc[s]["horas_conforto_t"] for s in range(1, 7)))
    total_horas_fora_t = int(sum(sem_acc[s]["horas_fora_t"] for s in range(1, 7)))
    total_horas_itu_alerta = int(sum(sem_acc[s]["horas_itu_alerta"] for s in range(1, 7)))
    total_horas_itu_crit = int(sum(sem_acc[s]["horas_itu_critico"] for s in range(1, 7)))
    total_horas_nh3_alerta = int(sum(sem_acc[s]["horas_nh3_alerta"] for s in range(1, 7)))
    total_horas_nh3_crit = int(sum(sem_acc[s]["horas_nh3_critico"] for s in range(1, 7)))
    total_horas_nh3_20 = int(sum(r["horas_nh3_ge_20ppm"] for r in registros_diarios))
    total_horas_co2_crit = int(sum(sem_acc[s]["horas_co2_critico"] for s in range(1, 7)))

    kwh_vent_total = sum(sem_acc[s]["kwh_vent"] for s in range(1, 7))
    kwh_vent_onoff_total = sum(sem_acc[s]["kwh_vent_equiv_onoff"] for s in range(1, 7))
    kwh_bomba_total = sum(sem_acc[s]["kwh_bomba_neb"] for s in range(1, 7))
    kwh_aquec_aux_total = sum(sem_acc[s]["kwh_aquec_aux"] for s in range(1, 7))
    kwh_eletrico_total = kwh_vent_total + kwh_bomba_total + kwh_aquec_aux_total
    kwh_termico_total = sum(sem_acc[s]["kwh_termico_aquec"] for s in range(1, 7))
    agua_neb_litros_total = sum(sem_acc[s]["agua_neb_litros"] for s in range(1, 7))
    mae_t = sum(sem_acc[s]["soma_erro_abs_t"] for s in range(1, 7)) / HORAS_LOTE

    por_semana = []
    for s in range(1, 7):
        a = sem_acc[s]
        por_semana.append({
            "semana": s,
            "pct_tempo_conforto_t": round(100.0 * a["horas_conforto_t"] / a["horas"], 1),
            "horas_fora_t": int(a["horas_fora_t"]),
            "horas_itu_critico": int(a["horas_itu_critico"]),
            "horas_nh3_critico": int(a["horas_nh3_critico"]),
            "horas_co2_critico": int(a["horas_co2_critico"]),
            "pico_temp_c": round(a["pico_t"], 2),
            "min_temp_c": round(a["min_t"], 2),
            "pico_itu": round(a["pico_itu"], 2),
            "pico_nh3_ppm": round(a["pico_nh3"], 2),
            "pico_co2_ppm": round(a["pico_co2"], 1),
            "energia_vent_kwh": round(a["kwh_vent"], 1),
            "energia_vent_equiv_onoff_kwh": round(a["kwh_vent_equiv_onoff"], 1),
            "agua_nebulizacao_m3": round(a["agua_neb_litros"] / 1000.0, 2),
        })

    resumo = {
        "tratamento": tratamento,
        "estacao": estacao,
        "total_horas_lote": HORAS_LOTE,
        "horas_em_conforto_termico": total_horas_conf_t,
        "pct_tempo_em_conforto_termico": round(100.0 * total_horas_conf_t / HORAS_LOTE, 2),
        "horas_fora_termoneutralidade": total_horas_fora_t,
        "mae_temperatura_vs_alvo_c": round(mae_t, 2),
        "horas_itu_alerta": total_horas_itu_alerta,
        "horas_itu_critico": total_horas_itu_crit,
        "pico_itu": round(max(sem_acc[s]["pico_itu"] for s in range(1, 7)), 2),
        "horas_nh3_alerta": total_horas_nh3_alerta,
        "horas_nh3_ge_20ppm": total_horas_nh3_20,
        "horas_nh3_critico": total_horas_nh3_crit,
        "pico_nh3_ppm": round(max(sem_acc[s]["pico_nh3"] for s in range(1, 7)), 2),
        "horas_co2_ge_3000ppm": total_horas_co2_crit,
        "pico_co2_ppm": round(max(sem_acc[s]["pico_co2"] for s in range(1, 7)), 1),
        "energia_ventilacao_kwh": round(kwh_vent_total, 1),
        "energia_ventilacao_equiv_onoff_kwh": round(kwh_vent_onoff_total, 1),
        "energia_bomba_nebulizacao_kwh": round(kwh_bomba_total, 1),
        "energia_aquecimento_aux_kwh": round(kwh_aquec_aux_total, 1),
        "energia_eletrica_total_kwh": round(kwh_eletrico_total, 1),
        "custo_energia_eletrica_brl": round(kwh_eletrico_total * TARIFA_RURAL_PR_BRL_KWH, 2),
        "energia_termica_aquecimento_kwh": round(kwh_termico_total, 1),
        "agua_nebulizacao_litros": round(agua_neb_litros_total, 1),
        "agua_nebulizacao_m3": round(agua_neb_litros_total / 1000.0, 2),
        "por_semana": por_semana,
    }

    return registros_diarios, resumo


# =============================================================================
# 5. GERADOR DE GRAFICO VETORIAL SVG (PAINEL 2x2 VALIDADO EM XML)
# =============================================================================

def gerar_svg_comparativo(
    diarios: Dict[Tuple[str, str], List[Dict[str, object]]],
    resumo: Dict[str, object],
    caminho_svg: Path,
) -> None:
    """Gera painel vetorial 2x2 comparando AC vs. ANC em 42 dias (Verao e Inverno)."""
    W, H = 1200, 780

    ver_ac = diarios[("verao", "AC")]
    ver_anc = diarios[("verao", "ANC")]
    inv_ac = diarios[("inverno", "AC")]
    inv_anc = diarios[("inverno", "ANC")]

    r_ver_ac = resumo["cenarios"]["verao"]["AC"]
    r_ver_anc = resumo["cenarios"]["verao"]["ANC"]
    r_inv_ac = resumo["cenarios"]["inverno"]["AC"]
    r_inv_anc = resumo["cenarios"]["inverno"]["ANC"]

    lines: List[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "<style>",
        "  text { font-family: 'Segoe UI', Arial, Helvetica, sans-serif; fill: #1e293b; }",
        "  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }",
        "  .subtitle { font-size: 11.5px; fill: #475569; }",
        "  .panel-title { font-size: 13.5px; font-weight: 700; fill: #0f172a; }",
        "  .axis-label { font-size: 11px; font-weight: 600; fill: #334155; }",
        "  .tick { font-size: 10px; fill: #475569; }",
        "  .legend { font-size: 10.5px; fill: #1e293b; }",
        "  .val { font-size: 10px; font-weight: 700; fill: #0f172a; }",
        "  .val-sm { font-size: 9.2px; font-weight: 700; fill: #0f172a; }",
        "  .badge { font-size: 10px; font-weight: 700; fill: #9a3412; }",
        "  .footer { font-size: 10px; fill: #64748b; font-style: italic; }",
        "</style>",
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="#f8fafc" rx="10"/>',
        f'<rect x="12" y="12" width="{W-24}" height="{H-24}" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.2" rx="8"/>',
        '<text x="30" y="38" class="title">Simulacao Dinamica de Lote Completo (42 Dias) — AC vs. ANC no Oeste do Parana (Koppen Cfa)</text>',
        '<text x="30" y="56" class="subtitle">Galpao 100 m x 12 m (15.600 aves) | Integracao dt = 5 min (1.008 h/lote) | AC: AviSense-OestePR (PWM/VFD + Vent. Min. Gases + Neb. UR&lt;79%) vs. ANC: Manejo Manual ON/OFF</text>',
        '<rect x="945" y="22" width="228" height="22" fill="#ffedd5" stroke="#fb923c" stroke-width="1" rx="4"/>',
        '<text x="1059" y="37" text-anchor="middle" class="badge">DADOS SIMULADOS DE EXEMPLO</text>',
        '<line x1="28" y1="66" x2="1172" y2="66" stroke="#e2e8f0" stroke-width="1.2"/>',
    ]

    def map_x_dia(d: int, x0: float, w: float) -> float:
        return x0 + ((d - 1) / 41.0) * w

    def map_y(val: float, ymin: float, ymax: float, y0: float, h: float) -> float:
        clamped = max(ymin, min(ymax, val))
        return y0 + h - ((clamped - ymin) / (ymax - ymin)) * h

    # -------------------------------------------------------------------------
    # PAINEL A: Verao — Temperatura Interna Maxima Diaria vs. Faixa de Conforto
    # -------------------------------------------------------------------------
    px, py, pw, ph = 72, 108, 495, 240
    lines.append('<text x="34" y="92" class="panel-title">A) Verao Oeste PR — Temperatura Interna Maxima Diaria vs. Faixa de Conforto</text>')
    lines.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>')

    t_min_y, t_max_y = 18.0, 40.0
    for tv in [20, 24, 28, 32, 36, 40]:
        yy = map_y(tv, t_min_y, t_max_y, py, ph)
        lines.append(f'<line x1="{px}" y1="{yy:.1f}" x2="{px+pw}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="0.9"/>')
        lines.append(f'<text x="{px-7}" y="{yy+3.5:.1f}" text-anchor="end" class="tick">{tv} °C</text>')

    for d in [1, 7, 14, 21, 28, 35, 42]:
        xx = map_x_dia(d, px, pw)
        lines.append(f'<line x1="{xx:.1f}" y1="{py}" x2="{xx:.1f}" y2="{py+ph}" stroke="#e2e8f0" stroke-dasharray="3,3" stroke-width="0.8"/>')
        lines.append(f'<text x="{xx:.1f}" y="{py+ph+15}" text-anchor="middle" class="tick">D{d}</text>')

    for d_ini, d_fim, rot in [(18, 21, "Onda 1"), (34, 38, "Onda 2")]:
        x1 = map_x_dia(d_ini, px, pw)
        x2 = map_x_dia(d_fim, px, pw)
        lines.append(f'<rect x="{x1:.1f}" y="{py}" width="{x2-x1:.1f}" height="{ph}" fill="#fee2e2" opacity="0.55"/>')
        lines.append(f'<text x="{(x1+x2)/2:.1f}" y="{py+13}" text-anchor="middle" class="tick" style="fill:#991b1b;font-weight:700">{rot}</text>')

    poly_top = [f"{map_x_dia(int(r['dia']), px, pw):.1f},{map_y(float(r['temp_max_set_c']), t_min_y, t_max_y, py, ph):.1f}" for r in ver_ac]
    poly_bot = [f"{map_x_dia(int(r['dia']), px, pw):.1f},{map_y(float(r['temp_min_set_c']), t_min_y, t_max_y, py, ph):.1f}" for r in reversed(ver_ac)]
    lines.append(f'<polygon points="{" ".join(poly_top + poly_bot)}" fill="#10b981" opacity="0.22"/>')

    pts_ext = " ".join(f"{map_x_dia(int(r['dia']), px, pw):.1f},{map_y(float(r['temp_ext_max_c']), t_min_y, t_max_y, py, ph):.1f}" for r in ver_ac)
    pts_anc = " ".join(f"{map_x_dia(int(r['dia']), px, pw):.1f},{map_y(float(r['temp_int_max_c']), t_min_y, t_max_y, py, ph):.1f}" for r in ver_anc)
    pts_ac = " ".join(f"{map_x_dia(int(r['dia']), px, pw):.1f},{map_y(float(r['temp_int_max_c']), t_min_y, t_max_y, py, ph):.1f}" for r in ver_ac)

    lines.append(f'<polyline points="{pts_ext}" fill="none" stroke="#94a3b8" stroke-width="1.4" stroke-dasharray="4,3"/>')
    lines.append(f'<polyline points="{pts_anc}" fill="none" stroke="#dc2626" stroke-width="2.2"/>')
    lines.append(f'<polyline points="{pts_ac}" fill="none" stroke="#0f766e" stroke-width="2.4"/>')

    ly = py + ph + 32
    lines.append(f'<rect x="{px}" y="{ly-9}" width="12" height="10" fill="#10b981" opacity="0.35"/>')
    lines.append(f'<text x="{px+16}" y="{ly}" class="legend">Faixa Conforto</text>')
    lines.append(f'<line x1="{px+112}" y1="{ly-4}" x2="{px+130}" y2="{ly-4}" stroke="#0f766e" stroke-width="2.4"/>')
    lines.append(f'<text x="{px+135}" y="{ly}" class="legend">AC Max (AviSense)</text>')
    lines.append(f'<line x1="{px+255}" y1="{ly-4}" x2="{px+273}" y2="{ly-4}" stroke="#dc2626" stroke-width="2.2"/>')
    lines.append(f'<text x="{px+278}" y="{ly}" class="legend">ANC Max (Manual)</text>')
    lines.append(f'<line x1="{px+394}" y1="{ly-4}" x2="{px+412}" y2="{ly-4}" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="4,3"/>')
    lines.append(f'<text x="{px+417}" y="{ly}" class="legend">T_ext Max</text>')

    # -------------------------------------------------------------------------
    # PAINEL B: Inverno — Picos Diarios de NH3 (ppm)
    # -------------------------------------------------------------------------
    bx, by, bw, bh = 655, 108, 495, 240
    lines.append('<text x="615" y="92" class="panel-title">B) Inverno Oeste PR — Pico Diario de Amonia (NH3) e Limiar Critico (20/25 ppm)</text>')
    lines.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>')

    nh3_max_y = max(40.0, math.ceil((float(r_inv_anc["pico_nh3_ppm"]) * 1.12) / 10.0) * 10.0)
    step_nh3 = 10 if nh3_max_y <= 60 else 15
    for nv in range(0, int(nh3_max_y) + 1, step_nh3):
        yy = map_y(nv, 0.0, nh3_max_y, by, bh)
        lines.append(f'<line x1="{bx}" y1="{yy:.1f}" x2="{bx+bw}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="0.9"/>')
        lines.append(f'<text x="{bx-7}" y="{yy+3.5:.1f}" text-anchor="end" class="tick">{nv} ppm</text>')

    for d in [1, 7, 14, 21, 28, 35, 42]:
        xx = map_x_dia(d, bx, bw)
        lines.append(f'<line x1="{xx:.1f}" y1="{by}" x2="{xx:.1f}" y2="{by+bh}" stroke="#e2e8f0" stroke-dasharray="3,3" stroke-width="0.8"/>')
        lines.append(f'<text x="{xx:.1f}" y="{by+bh+15}" text-anchor="middle" class="tick">D{d}</text>')

    for d_ini, d_fim, rot in [(4, 7, "mPa 1"), (24, 27, "mPa 2")]:
        x1 = map_x_dia(d_ini, bx, bw)
        x2 = map_x_dia(d_fim, bx, bw)
        lines.append(f'<rect x="{x1:.1f}" y="{by}" width="{x2-x1:.1f}" height="{bh}" fill="#dbeafe" opacity="0.60"/>')
        lines.append(f'<text x="{(x1+x2)/2:.1f}" y="{by+13}" text-anchor="middle" class="tick" style="fill:#1e40af;font-weight:700">{rot}</text>')

    y20 = map_y(20.0, 0.0, nh3_max_y, by, bh)
    y25 = map_y(25.0, 0.0, nh3_max_y, by, bh)
    lines.append(f'<line x1="{bx}" y1="{y20:.1f}" x2="{bx+bw}" y2="{y20:.1f}" stroke="#d97706" stroke-width="1.3" stroke-dasharray="5,3"/>')
    lines.append(f'<text x="{bx+bw-4}" y="{y20-4:.1f}" text-anchor="end" class="tick" style="fill:#b45309;font-weight:700">Alerta 20 ppm</text>')
    lines.append(f'<line x1="{bx}" y1="{y25:.1f}" x2="{bx+bw}" y2="{y25:.1f}" stroke="#b91c1c" stroke-width="1.3" stroke-dasharray="5,3"/>')
    lines.append(f'<text x="{bx+bw-4}" y="{y25-4:.1f}" text-anchor="end" class="tick" style="fill:#991b1b;font-weight:700">Critico 25 ppm</text>')

    pts_nh3_anc = " ".join(f"{map_x_dia(int(r['dia']), bx, bw):.1f},{map_y(float(r['nh3_max_ppm']), 0.0, nh3_max_y, by, bh):.1f}" for r in inv_anc)
    pts_nh3_ac = " ".join(f"{map_x_dia(int(r['dia']), bx, bw):.1f},{map_y(float(r['nh3_max_ppm']), 0.0, nh3_max_y, by, bh):.1f}" for r in inv_ac)
    lines.append(f'<polyline points="{pts_nh3_anc}" fill="none" stroke="#dc2626" stroke-width="2.2"/>')
    lines.append(f'<polyline points="{pts_nh3_ac}" fill="none" stroke="#0f766e" stroke-width="2.4"/>')

    lines.append(f'<line x1="{bx}" y1="{ly-4}" x2="{bx+18}" y2="{ly-4}" stroke="#0f766e" stroke-width="2.4"/>')
    lines.append(f'<text x="{bx+23}" y="{ly}" class="legend">AC (Vent. Min. Gases — pico {r_inv_ac["pico_nh3_ppm"]:.1f} ppm)</text>')
    lines.append(f'<line x1="{bx+258}" y1="{ly-4}" x2="{bx+276}" y2="{ly-4}" stroke="#dc2626" stroke-width="2.2"/>')
    lines.append(f'<text x="{bx+281}" y="{ly}" class="legend">ANC (Cortina Fechada — pico {r_inv_anc["pico_nh3_ppm"]:.1f} ppm)</text>')

    # -------------------------------------------------------------------------
    # PAINEL C: Horas Fora da Termoneutralidade e Eventos Criticos
    # -------------------------------------------------------------------------
    cx, cy, cw, ch = 72, 438, 495, 225
    lines.append('<text x="34" y="422" class="panel-title">C) Horas Fora da Termoneutralidade e Eventos Criticos (em 1.008 h por lote)</text>')
    lines.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>')

    grupos_c = [
        ("Fora Conforto T\n(Verao)", int(r_ver_ac["horas_fora_termoneutralidade"]), int(r_ver_anc["horas_fora_termoneutralidade"])),
        ("ITU Critico\n(Verao)", int(r_ver_ac["horas_itu_critico"]), int(r_ver_anc["horas_itu_critico"])),
        ("Fora Conforto T\n(Inverno)", int(r_inv_ac["horas_fora_termoneutralidade"]), int(r_inv_anc["horas_fora_termoneutralidade"])),
        ("NH3 >= 20 ppm\n(Inverno)", int(r_inv_ac["horas_nh3_ge_20ppm"]), int(r_inv_anc["horas_nh3_ge_20ppm"])),
        ("CO2 >= 3000 ppm\n(Inverno)", int(r_inv_ac["horas_co2_ge_3000ppm"]), int(r_inv_anc["horas_co2_ge_3000ppm"])),
    ]
    max_hc = max(300, max(max(a, b) for _, a, b in grupos_c))
    max_hc_axis = math.ceil((max_hc * 1.15) / 100.0) * 100

    for hv in range(0, int(max_hc_axis) + 1, max(100, int(max_hc_axis // 5))):
        yy = map_y(hv, 0.0, float(max_hc_axis), cy, ch)
        lines.append(f'<line x1="{cx}" y1="{yy:.1f}" x2="{cx+cw}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="0.9"/>')
        lines.append(f'<text x="{cx-7}" y="{yy+3.5:.1f}" text-anchor="end" class="tick">{hv} h</text>')

    slot_w = cw / len(grupos_c)
    bar_w = 28
    for idx, (label, v_ac, v_anc) in enumerate(grupos_c):
        gx = cx + idx * slot_w + slot_w / 2.0
        h_ac = (v_ac / max_hc_axis) * ch
        y_ac = cy + ch - h_ac
        lines.append(f'<rect x="{gx - bar_w - 3:.1f}" y="{y_ac:.1f}" width="{bar_w}" height="{h_ac:.1f}" fill="#0f766e" rx="3"/>')
        lines.append(f'<text x="{gx - bar_w/2 - 3:.1f}" y="{y_ac - 5:.1f}" text-anchor="middle" class="val" style="fill:#0f766e">{v_ac}h</text>')

        h_anc = (v_anc / max_hc_axis) * ch
        y_anc = cy + ch - h_anc
        lines.append(f'<rect x="{gx + 3:.1f}" y="{y_anc:.1f}" width="{bar_w}" height="{h_anc:.1f}" fill="#dc2626" rx="3"/>')
        lines.append(f'<text x="{gx + bar_w/2 + 3:.1f}" y="{y_anc - 5:.1f}" text-anchor="middle" class="val" style="fill:#b91c1c">{v_anc}h</text>')

        partes = label.split("\n")
        lines.append(f'<text x="{gx:.1f}" y="{cy+ch+15}" text-anchor="middle" class="tick">{partes[0]}</text>')
        lines.append(f'<text x="{gx:.1f}" y="{cy+ch+27}" text-anchor="middle" class="tick">{partes[1]}</text>')

    # -------------------------------------------------------------------------
    # PAINEL D: Energia de Ventilacao (PWM vs ON/OFF) e Agua de Nebulizacao (m3)
    # -------------------------------------------------------------------------
    dx, dy, dw, dh = 655, 438, 495, 225
    lines.append('<text x="615" y="422" class="panel-title">D) Energia de Ventilacao (PWM/VFD vs. ON/OFF) e Agua de Nebulizacao</text>')
    lines.append(f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>')

    en_w = 305
    max_kwh = max(
        float(r_ver_ac["energia_ventilacao_kwh"]),
        float(r_ver_ac["energia_ventilacao_equiv_onoff_kwh"]),
        float(r_ver_anc["energia_ventilacao_kwh"]),
        float(r_inv_ac["energia_ventilacao_kwh"]),
        float(r_inv_ac["energia_ventilacao_equiv_onoff_kwh"]),
        float(r_inv_anc["energia_ventilacao_kwh"]),
    )
    max_kwh_axis = math.ceil((max_kwh * 1.15) / 500.0) * 500.0

    for kv in range(0, int(max_kwh_axis) + 1, max(500, int(max_kwh_axis // 5))):
        yy = map_y(kv, 0.0, max_kwh_axis, dy, dh)
        lines.append(f'<line x1="{dx}" y1="{yy:.1f}" x2="{dx+en_w}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="0.9"/>')
        lines.append(f'<text x="{dx-7}" y="{yy+3.5:.1f}" text-anchor="end" class="tick">{kv} kWh</text>')

    en_grupos = [
        (
            "Ventilacao Verao\n(kWh / lote)",
            float(r_ver_ac["energia_ventilacao_kwh"]),
            float(r_ver_ac["energia_ventilacao_equiv_onoff_kwh"]),
            float(r_ver_anc["energia_ventilacao_kwh"]),
        ),
        (
            "Ventilacao Inverno\n(kWh / lote)",
            float(r_inv_ac["energia_ventilacao_kwh"]),
            float(r_inv_ac["energia_ventilacao_equiv_onoff_kwh"]),
            float(r_inv_anc["energia_ventilacao_kwh"]),
        ),
    ]
    for idx, (label, v_ac_pwm, v_ac_onoff, v_anc) in enumerate(en_grupos):
        gx = dx + (idx + 0.5) * (en_w / 2.0)
        bw2 = 30
        gap = 6
        # Barra 1: AC PWM/VFD
        h1 = (v_ac_pwm / max_kwh_axis) * dh
        y1 = dy + dh - h1
        x1_b = gx - 1.5 * bw2 - gap
        lines.append(f'<rect x="{x1_b:.1f}" y="{y1:.1f}" width="{bw2}" height="{h1:.1f}" fill="#0f766e" rx="3"/>')
        lines.append(f'<text x="{x1_b + bw2/2:.1f}" y="{y1 - 5:.1f}" text-anchor="middle" class="val-sm" style="fill:#0f766e">{v_ac_pwm:.0f}</text>')

        # Barra 2: AC mesma vazao em ON/OFF (contrafactual)
        h2 = (v_ac_onoff / max_kwh_axis) * dh
        y2 = dy + dh - h2
        x2_b = gx - 0.5 * bw2
        lines.append(f'<rect x="{x2_b:.1f}" y="{y2:.1f}" width="{bw2}" height="{h2:.1f}" fill="#64748b" rx="3"/>')
        lines.append(f'<text x="{x2_b + bw2/2:.1f}" y="{y2 - 5:.1f}" text-anchor="middle" class="val-sm" style="fill:#475569">{v_ac_onoff:.0f}</text>')

        # Barra 3: ANC Manual ON/OFF
        h3 = (v_anc / max_kwh_axis) * dh
        y3 = dy + dh - h3
        x3_b = gx + 0.5 * bw2 + gap
        lines.append(f'<rect x="{x3_b:.1f}" y="{y3:.1f}" width="{bw2}" height="{h3:.1f}" fill="#dc2626" rx="3"/>')
        lines.append(f'<text x="{x3_b + bw2/2:.1f}" y="{y3 - 5:.1f}" text-anchor="middle" class="val-sm" style="fill:#b91c1c">{v_anc:.0f}</text>')

        partes = label.split("\n")
        lines.append(f'<text x="{gx:.1f}" y="{dy+dh+15}" text-anchor="middle" class="tick">{partes[0]}</text>')
        lines.append(f'<text x="{gx:.1f}" y="{dy+dh+27}" text-anchor="middle" class="tick">{partes[1]}</text>')

    div_x = dx + en_w + 12
    lines.append(f'<line x1="{div_x}" y1="{dy+10}" x2="{div_x}" y2="{dy+dh-5}" stroke="#cbd5e1" stroke-dasharray="4,3" stroke-width="1.2"/>')

    ag_x = div_x + 40
    ag_w = dw - en_w - 58
    ag_ac = float(r_ver_ac["agua_nebulizacao_m3"])
    ag_anc = float(r_ver_anc["agua_nebulizacao_m3"])
    max_ag_axis = max(50.0, math.ceil((max(ag_ac, ag_anc) * 1.15) / 50.0) * 50.0)

    step_ag = max(25, int(max_ag_axis // 5))
    for av in range(0, int(max_ag_axis) + 1, step_ag):
        yy = map_y(av, 0.0, max_ag_axis, dy, dh)
        lines.append(f'<line x1="{ag_x}" y1="{yy:.1f}" x2="{ag_x+ag_w}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="0.9"/>')
        lines.append(f'<text x="{ag_x-5}" y="{yy+3.5:.1f}" text-anchor="end" class="tick">{av} m³</text>')

    gx_ag = ag_x + ag_w / 2.0
    bw3 = 36
    h_ag_ac = (ag_ac / max_ag_axis) * dh
    y_ag_ac = dy + dh - h_ag_ac
    lines.append(f'<rect x="{gx_ag - bw3 - 5:.1f}" y="{y_ag_ac:.1f}" width="{bw3}" height="{h_ag_ac:.1f}" fill="#0284c7" rx="3"/>')
    lines.append(f'<text x="{gx_ag - bw3/2 - 5:.1f}" y="{y_ag_ac - 5:.1f}" text-anchor="middle" class="val" style="fill:#0369a1">{ag_ac:.1f} m³</text>')

    h_ag_anc = (ag_anc / max_ag_axis) * dh
    y_ag_anc = dy + dh - h_ag_anc
    lines.append(f'<rect x="{gx_ag + 5:.1f}" y="{y_ag_anc:.1f}" width="{bw3}" height="{h_ag_anc:.1f}" fill="#f97316" rx="3"/>')
    lines.append(f'<text x="{gx_ag + bw3/2 + 5:.1f}" y="{y_ag_anc - 5:.1f}" text-anchor="middle" class="val" style="fill:#c2410c">{ag_anc:.1f} m³</text>')

    lines.append(f'<text x="{gx_ag:.1f}" y="{dy+dh+15}" text-anchor="middle" class="tick">Agua Nebulizacao</text>')
    lines.append(f'<text x="{gx_ag:.1f}" y="{dy+dh+27}" text-anchor="middle" class="tick">Verao (Pulsada vs. Cont.)</text>')

    ly2 = 716
    lines.append(f'<rect x="42" y="{ly2-10}" width="12" height="10" fill="#0f766e" rx="2"/>')
    lines.append(f'<text x="58" y="{ly2}" class="legend">AC (AviSense PWM/VFD)</text>')
    lines.append(f'<rect x="220" y="{ly2-10}" width="12" height="10" fill="#64748b" rx="2"/>')
    lines.append(f'<text x="236" y="{ly2}" class="legend">AC mesma vazao em ON/OFF</text>')
    lines.append(f'<rect x="425" y="{ly2-10}" width="12" height="10" fill="#dc2626" rx="2"/>')
    lines.append(f'<text x="441" y="{ly2}" class="legend">ANC (Manual ON/OFF)</text>')
    lines.append(f'<rect x="615" y="{ly2-10}" width="12" height="10" fill="#0284c7" rx="2"/>')
    lines.append(f'<text x="631" y="{ly2}" class="legend">Agua AC (Pulsada UR&lt;79%)</text>')
    lines.append(f'<rect x="835" y="{ly2-10}" width="12" height="10" fill="#f97316" rx="2"/>')
    lines.append(f'<text x="851" y="{ly2}" class="legend">Agua ANC (Continua sem trava UR)</text>')

    lines.append('<line x1="28" y1="734" x2="1172" y2="734" stroke="#e2e8f0" stroke-width="1"/>')
    lines.append(
        '<text x="30" y="753" class="footer">'
        'Aviso metodologico: resultados obtidos por simulacao numerica (SEED=20260512, modelo de parametros concentrados, '
        'simulacao/simular_lote_42dias.py) para analise de engenharia (PPGTCA/TCA29 — UTFPR Medianeira); nao substituem validacao fisica em granja.'
        '</text>'
    )
    lines.append("</svg>")

    conteudo = "\n".join(lines) + "\n"
    caminho_svg.parent.mkdir(parents=True, exist_ok=True)
    caminho_svg.write_text(conteudo, encoding="utf-8")
    ET.fromstring(conteudo)


# =============================================================================
# 6. EXECUCAO PRINCIPAL E EXPORTACAO DOS ARTEFATOS
# =============================================================================

def main() -> None:
    base_dir = Path(__file__).resolve().parent
    csv_path = base_dir / "resultados_lote_42d_exemplo.csv"
    json_path = base_dir / "resumo_simulacao_exemplo.json"
    svg_path = base_dir / "graficos" / "comparativo-ac-vs-anc-42d.svg"

    rng = random.Random(SEED)

    todos_diarios: List[Dict[str, object]] = []
    diarios_mapa: Dict[Tuple[str, str], List[Dict[str, object]]] = {}
    cenarios_json: Dict[str, object] = {}

    for estacao in ("verao", "inverno"):
        clima = gerar_clima_oeste_pr(estacao, rng)
        t_exts = [c.temp_ext_c for c in clima]
        ur_exts = [c.ur_ext_pct for c in clima]

        d_ac, r_ac = simular_tratamento(estacao, "AC", clima)
        d_anc, r_anc = simular_tratamento(estacao, "ANC", clima)

        diarios_mapa[(estacao, "AC")] = d_ac
        diarios_mapa[(estacao, "ANC")] = d_anc
        todos_diarios.extend(d_ac)
        todos_diarios.extend(d_anc)

        econ_kwh_vent_vs_anc = r_anc["energia_ventilacao_kwh"] - r_ac["energia_ventilacao_kwh"]
        econ_kwh_vent_vs_anc_pct = (
            100.0 * econ_kwh_vent_vs_anc / r_anc["energia_ventilacao_kwh"]
            if r_anc["energia_ventilacao_kwh"] > 0 else 0.0
        )
        econ_pwm_vs_onoff_kwh = r_ac["energia_ventilacao_equiv_onoff_kwh"] - r_ac["energia_ventilacao_kwh"]
        econ_pwm_vs_onoff_pct = (
            100.0 * econ_pwm_vs_onoff_kwh / r_ac["energia_ventilacao_equiv_onoff_kwh"]
            if r_ac["energia_ventilacao_equiv_onoff_kwh"] > 0 else 0.0
        )
        econ_kwh_tot = r_anc["energia_eletrica_total_kwh"] - r_ac["energia_eletrica_total_kwh"]
        econ_kwh_tot_pct = (
            100.0 * econ_kwh_tot / r_anc["energia_eletrica_total_kwh"]
            if r_anc["energia_eletrica_total_kwh"] > 0 else 0.0
        )
        econ_agua_l = r_anc["agua_nebulizacao_litros"] - r_ac["agua_nebulizacao_litros"]
        econ_agua_pct = (
            100.0 * econ_agua_l / r_anc["agua_nebulizacao_litros"]
            if r_anc["agua_nebulizacao_litros"] > 0 else 0.0
        )
        red_fora_t_pct = (
            100.0 * (r_anc["horas_fora_termoneutralidade"] - r_ac["horas_fora_termoneutralidade"])
            / r_anc["horas_fora_termoneutralidade"]
            if r_anc["horas_fora_termoneutralidade"] > 0 else 0.0
        )

        cenarios_json[estacao] = {
            "clima_externo_sintetico": {
                "temp_media_c": round(sum(t_exts) / len(t_exts), 2),
                "temp_min_c": round(min(t_exts), 2),
                "temp_max_c": round(max(t_exts), 2),
                "ur_media_pct": round(sum(ur_exts) / len(ur_exts), 2),
            },
            "AC": r_ac,
            "ANC": r_anc,
            "ganhos_ac_vs_anc": {
                "ganho_conforto_termico_pp": round(
                    r_ac["pct_tempo_em_conforto_termico"] - r_anc["pct_tempo_em_conforto_termico"], 2
                ),
                "reducao_horas_fora_termoneutralidade_h": int(
                    r_anc["horas_fora_termoneutralidade"] - r_ac["horas_fora_termoneutralidade"]
                ),
                "reducao_horas_fora_termoneutralidade_pct": round(red_fora_t_pct, 2),
                "reducao_horas_itu_critico_h": int(r_anc["horas_itu_critico"] - r_ac["horas_itu_critico"]),
                "reducao_horas_nh3_ge_20ppm_h": int(r_anc["horas_nh3_ge_20ppm"] - r_ac["horas_nh3_ge_20ppm"]),
                "reducao_horas_co2_ge_3000ppm_h": int(r_anc["horas_co2_ge_3000ppm"] - r_ac["horas_co2_ge_3000ppm"]),
                "economia_energia_ventilacao_vs_anc_kwh": round(econ_kwh_vent_vs_anc, 1),
                "economia_energia_ventilacao_vs_anc_pct": round(econ_kwh_vent_vs_anc_pct, 2),
                "economia_pwm_vfd_vs_mesma_vazao_onoff_kwh": round(econ_pwm_vs_onoff_kwh, 1),
                "economia_pwm_vfd_vs_mesma_vazao_onoff_pct": round(econ_pwm_vs_onoff_pct, 2),
                "economia_pwm_vfd_vs_mesma_vazao_onoff_brl": round(econ_pwm_vs_onoff_kwh * TARIFA_RURAL_PR_BRL_KWH, 2),
                "economia_energia_eletrica_total_vs_anc_kwh": round(econ_kwh_tot, 1),
                "economia_energia_eletrica_total_vs_anc_pct": round(econ_kwh_tot_pct, 2),
                "economia_energia_eletrica_total_vs_anc_brl": round(econ_kwh_tot * TARIFA_RURAL_PR_BRL_KWH, 2),
                "economia_agua_nebulizacao_litros": round(econ_agua_l, 1),
                "economia_agua_nebulizacao_m3": round(econ_agua_l / 1000.0, 2),
                "economia_agua_nebulizacao_pct": round(econ_agua_pct, 2),
            },
            "testes_estatisticos_pareados_diarios": {
                "horas_conforto_termico_por_dia": teste_t_pareado(
                    [float(r["horas_conforto_t"]) for r in d_ac],
                    [float(r["horas_conforto_t"]) for r in d_anc],
                ),
                "pico_diario_nh3_ppm": teste_t_pareado(
                    [float(r["nh3_max_ppm"]) for r in d_ac],
                    [float(r["nh3_max_ppm"]) for r in d_anc],
                ),
                "pico_diario_co2_ppm": teste_t_pareado(
                    [float(r["co2_max_ppm"]) for r in d_ac],
                    [float(r["co2_max_ppm"]) for r in d_anc],
                ),
                "energia_ventilacao_pwm_vs_onoff_mesma_vazao_kwh_dia": teste_t_pareado(
                    [float(r["energia_vent_kwh"]) for r in d_ac],
                    [float(r["energia_vent_equiv_onoff_kwh"]) for r in d_ac],
                ),
                "energia_ventilacao_ac_vs_anc_kwh_dia": teste_t_pareado(
                    [float(r["energia_vent_kwh"]) for r in d_ac],
                    [float(r["energia_vent_kwh"]) for r in d_anc],
                ),
            },
        }

    econ_v_anc = cenarios_json["verao"]["ganhos_ac_vs_anc"]["economia_energia_eletrica_total_vs_anc_brl"]
    econ_i_anc = cenarios_json["inverno"]["ganhos_ac_vs_anc"]["economia_energia_eletrica_total_vs_anc_brl"]
    econ_v_pwm = cenarios_json["verao"]["ganhos_ac_vs_anc"]["economia_pwm_vfd_vs_mesma_vazao_onoff_brl"]
    econ_i_pwm = cenarios_json["inverno"]["ganhos_ac_vs_anc"]["economia_pwm_vfd_vs_mesma_vazao_onoff_brl"]

    resumo_final = {
        "projeto": "AviSense-OestePR",
        "ciclo": 12,
        "origem_dados": ORIGEM_DADOS,
        "aviso_metodologico": (
            "Dados integralmente simulados por modelo fisico-zootecnico de parametros concentrados "
            "(SEED=20260512) sob clima sintetico Koppen Cfa do Oeste do Parana. Nao constituem "
            "medicoes experimentais de granja real."
        ),
        "parametros_simulacao": {
            "seed": SEED,
            "dias_lote": DIAS_LOTE,
            "horas_lote": HORAS_LOTE,
            "subpasso_segundos": int(DT_S),
            "galpao_dimensoes_m": f"{int(GALPAO_COMPRIMENTO_M)}x{int(GALPAO_LARGURA_M)}x{GALPAO_ALTURA_MEDIA_M:.1f}",
            "aves_alojadas": AVES_ALOJADAS,
            "potencia_exaustores_max_kw": POT_VENT_MAX_KW,
            "vazao_max_m3_h": round(VAZAO_VENT_MAX_M3_S * 3600.0, 0),
            "tarifa_rural_pr_brl_kwh": TARIFA_RURAL_PR_BRL_KWH,
        },
        "cenarios": cenarios_json,
        "projecao_anual_energetica_6_28_lotes": {
            "premissa": "3,14 lotes perfil Verao + 3,14 lotes perfil Inverno (giro Embrapa CIAS PR = 6,28 lotes/ano)",
            "economia_eletrica_anual_ac_vs_anc_brl": round(3.14 * econ_v_anc + 3.14 * econ_i_anc, 2),
            "economia_eletrica_anual_pwm_vfd_vs_onoff_mesma_vazao_brl": round(3.14 * econ_v_pwm + 3.14 * econ_i_pwm, 2),
        },
    }

    campos_csv = list(todos_diarios[0].keys())
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos_csv)
        writer.writeheader()
        writer.writerows(todos_diarios)

    json_path.write_text(json.dumps(resumo_final, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    gerar_svg_comparativo(diarios_mapa, resumo_final, svg_path)

    print("=" * 78)
    print("AviSense-OestePR — Simulacao Dinamica de Lote (42 Dias) Concluida [SIMULADO]")
    print("=" * 78)
    for est in ("verao", "inverno"):
        c = cenarios_json[est]
        ac = c["AC"]
        anc = c["ANC"]
        g = c["ganhos_ac_vs_anc"]
        print(f"\n[{est.upper()}] Clima externo: T={c['clima_externo_sintetico']['temp_min_c']}..{c['clima_externo_sintetico']['temp_max_c']} C (media {c['clima_externo_sintetico']['temp_media_c']} C)")
        print(f"  Conforto T (%):    AC = {ac['pct_tempo_em_conforto_termico']:5.2f}% ({ac['horas_fora_termoneutralidade']}h fora) | ANC = {anc['pct_tempo_em_conforto_termico']:5.2f}% ({anc['horas_fora_termoneutralidade']}h fora) | Ganho = +{g['ganho_conforto_termico_pp']:.2f} p.p.")
        print(f"  ITU critico (h):   AC = {ac['horas_itu_critico']:4d}h (pico {ac['pico_itu']:.1f}) | ANC = {anc['horas_itu_critico']:4d}h (pico {anc['pico_itu']:.1f})")
        print(f"  NH3 >=20ppm (h):   AC = {ac['horas_nh3_ge_20ppm']:4d}h (pico {ac['pico_nh3_ppm']:.1f} ppm) | ANC = {anc['horas_nh3_ge_20ppm']:4d}h (pico {anc['pico_nh3_ppm']:.1f} ppm)")
        print(f"  CO2>=3000ppm(h):   AC = {ac['horas_co2_ge_3000ppm']:4d}h (pico {ac['pico_co2_ppm']:.0f} ppm) | ANC = {anc['horas_co2_ge_3000ppm']:4d}h (pico {anc['pico_co2_ppm']:.0f} ppm)")
        print(f"  Ventilacao (kWh):  AC(PWM) = {ac['energia_ventilacao_kwh']:6.1f} | AC(ON/OFF) = {ac['energia_ventilacao_equiv_onoff_kwh']:6.1f} (PWM -{g['economia_pwm_vfd_vs_mesma_vazao_onoff_pct']:.1f}%) | ANC = {anc['energia_ventilacao_kwh']:6.1f} (AC vs ANC {g['economia_energia_ventilacao_vs_anc_pct']:+.1f}%)")
        print(f"  Energia Total:     AC = {ac['energia_eletrica_total_kwh']:6.1f} kWh (R$ {ac['custo_energia_eletrica_brl']:.2f}) | ANC = {anc['energia_eletrica_total_kwh']:6.1f} kWh (R$ {anc['custo_energia_eletrica_brl']:.2f}) | Econ = {g['economia_energia_eletrica_total_vs_anc_pct']:+.1f}%")
        print(f"  Agua Nebuliz:      AC = {ac['agua_nebulizacao_m3']:5.2f} m3 | ANC = {anc['agua_nebulizacao_m3']:5.2f} m3 | Econ = {g['economia_agua_nebulizacao_pct']:+.1f}%")
    print(f"\nProjecao economia anual AC vs ANC:            R$ {resumo_final['projecao_anual_energetica_6_28_lotes']['economia_eletrica_anual_ac_vs_anc_brl']:.2f}/ano")
    print(f"Projecao economia anual PWM vs ON/OFF (AC):   R$ {resumo_final['projecao_anual_energetica_6_28_lotes']['economia_eletrica_anual_pwm_vfd_vs_onoff_mesma_vazao_brl']:.2f}/ano")
    print(f"Arquivos gerados:\n  - {csv_path}\n  - {json_path}\n  - {svg_path} (XML OK)")


if __name__ == "__main__":
    main()
