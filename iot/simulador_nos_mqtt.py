#!/usr/bin/env python3
"""
Simulador de 4 Nos Sensores MQTT para o projeto AviSense-OestePR.

Disciplina: TCA29 - Metodos Analiticos Instrumentais e Sensores (PPGTCA / UTFPR Medianeira)
Ciclo 13/15: Infraestrutura IoT Pronta para Implantacao (MQTT + Node-RED)

Funcionalidades:
  - Emula 4 nos ESP32 distribuidos em um galpao de 100 m x 12 m no Oeste do Parana:
      NO-01-ENTRADA  (Zona ENTRADA, proximo as placas evaporativas)
      NO-02-ZONA1    (Zona ZONA1, 33 m)
      NO-03-ZONA2    (Zona ZONA2, 67 m, equipado com sensor NDIR MH-Z19B de CO2)
      NO-04-EXAUSTAO (Zona EXAUSTAO, 92 m, + sensores de manejo HC-SR04 silo e YF-S201 agua)
  - Aplica os mesmos set-points zootecnicos de firmware/avisense_oestepr/config_setpoints.h,
    o calculo de ITU (Thom, 1959) e a inferencia exata do classificador embarcado TinyML
    MLP 4-8-3 (pesos identicos a firmware/avisense_oestepr/modelo_tinyml.h).
  - Marca todos os pacotes com `"simulado": true` para transparencia cientifica.
  - Valida pacotes contra `iot/schema-telemetria.json` (usa `jsonschema` se disponivel ou
    validador nativo em biblioteca padrao).
  - Funciona 100% sem dependencias externas em modo `--dry-run` e tambem pode publicar em
    broker Mosquitto real (via `paho-mqtt` se instalado, ou cliente MQTT 3.1.1 nativo em socket).

Exemplos de uso:
  python iot/simulador_nos_mqtt.py --dry-run --ciclos 2 --cenario verao_normal --validate-schema
  python iot/simulador_nos_mqtt.py --dry-run --ciclos 2 --cenario onda_calor --validate-schema
  python iot/simulador_nos_mqtt.py --broker 127.0.0.1 --port 1883 --ciclos 10 --interval 5
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import pathlib
import random
import re
import socket
import struct
import sys
import time
from typing import Any, Dict, List, Optional, Tuple


# =============================================================================
# 1. SET-POINTS ZOOTECNICOS (IDENTICOS A config_setpoints.h)
# =============================================================================

SETPOINTS_SEMANA: Dict[int, Dict[str, Any]] = {
    1: {
        "temp_alvo_c": 32.0, "temp_min_c": 30.5, "temp_max_c": 33.5,
        "ur_min_pct": 55.0, "ur_max_pct": 65.0, "itu_alerta": 82.0, "itu_critico": 85.0,
        "nh3_alerta_ppm": 15.0, "nh3_critico_ppm": 20.0, "co2_alerta_ppm": 2500.0, "co2_critico_ppm": 3000.0,
        "lux_alvo": 25.0, "fotoperiodo_horas": 23, "nebulizacao_permitida": False,
    },
    2: {
        "temp_alvo_c": 29.0, "temp_min_c": 27.5, "temp_max_c": 30.5,
        "ur_min_pct": 55.0, "ur_max_pct": 68.0, "itu_alerta": 79.0, "itu_critico": 82.0,
        "nh3_alerta_ppm": 15.0, "nh3_critico_ppm": 20.0, "co2_alerta_ppm": 2500.0, "co2_critico_ppm": 3000.0,
        "lux_alvo": 20.0, "fotoperiodo_horas": 20, "nebulizacao_permitida": False,
    },
    3: {
        "temp_alvo_c": 26.5, "temp_min_c": 25.0, "temp_max_c": 28.0,
        "ur_min_pct": 55.0, "ur_max_pct": 70.0, "itu_alerta": 76.0, "itu_critico": 80.0,
        "nh3_alerta_ppm": 18.0, "nh3_critico_ppm": 25.0, "co2_alerta_ppm": 2500.0, "co2_critico_ppm": 3000.0,
        "lux_alvo": 15.0, "fotoperiodo_horas": 18, "nebulizacao_permitida": True,
    },
    4: {
        "temp_alvo_c": 24.0, "temp_min_c": 22.5, "temp_max_c": 26.0,
        "ur_min_pct": 55.0, "ur_max_pct": 70.0, "itu_alerta": 74.0, "itu_critico": 78.0,
        "nh3_alerta_ppm": 20.0, "nh3_critico_ppm": 25.0, "co2_alerta_ppm": 2500.0, "co2_critico_ppm": 3000.0,
        "lux_alvo": 10.0, "fotoperiodo_horas": 18, "nebulizacao_permitida": True,
    },
    5: {
        "temp_alvo_c": 22.0, "temp_min_c": 20.5, "temp_max_c": 24.5,
        "ur_min_pct": 55.0, "ur_max_pct": 70.0, "itu_alerta": 73.0, "itu_critico": 77.0,
        "nh3_alerta_ppm": 20.0, "nh3_critico_ppm": 25.0, "co2_alerta_ppm": 2500.0, "co2_critico_ppm": 3000.0,
        "lux_alvo": 8.0, "fotoperiodo_horas": 18, "nebulizacao_permitida": True,
    },
    6: {
        "temp_alvo_c": 20.5, "temp_min_c": 19.0, "temp_max_c": 23.0,
        "ur_min_pct": 55.0, "ur_max_pct": 70.0, "itu_alerta": 72.0, "itu_critico": 76.0,
        "nh3_alerta_ppm": 20.0, "nh3_critico_ppm": 25.0, "co2_alerta_ppm": 2500.0, "co2_critico_ppm": 3000.0,
        "lux_alvo": 5.0, "fotoperiodo_horas": 20, "nebulizacao_permitida": True,
    },
}


# =============================================================================
# 2. PESOS TINYML MLP 4-8-3 (IDENTICOS A firmware/avisense_oestepr/modelo_tinyml.h)
# =============================================================================

TINYML_MEDIA = [0.09530259, 63.45983662, 12.04693601, 1747.93120693]
TINYML_STD = [2.51972160, 13.42859002, 7.99817912, 811.34167983]
TINYML_W1 = [
    [1.52559332, 2.33907420, 0.90409827, -1.56613287],
    [-1.14884509, 0.65934073, 1.74574037, 1.17558311],
    [0.42485685, 2.35162744, -2.00330446, 0.80598610],
    [-0.44950222, 0.75304558, 2.57211397, 0.44137520],
    [-3.41045615, -1.71780020, -0.62583589, -0.41400726],
    [4.21881774, -2.30580330, 0.34182282, 0.12173310],
    [-0.04693279, -0.16246942, -0.05933361, 4.18488272],
    [0.83217582, -0.99820600, -0.99136975, -0.31601809],
]
TINYML_B1 = [
    -1.22706172, -1.24414244, -0.89600269, 1.25221759,
    -1.36995523, 0.22394170, -1.44444528, 4.10885095,
]
TINYML_W2 = [
    [-2.02294508, 0.04443949, -2.38502336, -2.03248806, -3.50008867, -3.28968359, -5.47179940, 2.31428318],
    [-0.58834159, -1.46714175, -0.46545792, 0.93700044, -0.65472871, -0.53301536, 0.17150765, 0.30230880],
    [1.42052194, 2.13069302, 2.08657307, 1.09784132, 2.16427603, 2.24421380, 1.65269903, -2.56304055],
]
TINYML_B2 = [0.61062356, 2.21319047, -3.37415664]
TINYML_CLASSES = ["CONFORTAVEL", "ALERTA_BAIXO", "ALERTA_CRITICO"]
TINYML_CO2_FALLBACK_PPM = 900.0


def inferir_tinyml(
    temp_c: float,
    ur_pct: float,
    nh3_ppm: float,
    co2_ppm: Optional[float],
    semana: int,
) -> Dict[str, Any]:
    sp = SETPOINTS_SEMANA[semana]
    delta_t = temp_c - sp["temp_alvo_c"]
    co2_estimado = co2_ppm is None
    co2_val = TINYML_CO2_FALLBACK_PPM if co2_estimado else float(co2_ppm)

    x_bruto = [delta_t, ur_pct, nh3_ppm, co2_val]
    x_norm = [(x_bruto[j] - TINYML_MEDIA[j]) / TINYML_STD[j] for j in range(4)]

    oculta = []
    for i in range(8):
        s = TINYML_B1[i] + sum(TINYML_W1[i][j] * x_norm[j] for j in range(4))
        oculta.append(s if s > 0.0 else 0.0)

    logits = [
        TINYML_B2[k] + sum(TINYML_W2[k][i] * oculta[i] for i in range(8))
        for k in range(3)
    ]
    m = max(logits)
    exps = [math.exp(v - m) for v in logits]
    soma = sum(exps)
    probs = [v / soma for v in exps]
    classe_id = max(range(3), key=lambda k: probs[k])
    return {
        "classe_id": classe_id,
        "classe": TINYML_CLASSES[classe_id],
        "confianca": round(probs[classe_id], 4),
        "probabilidades": [round(p, 4) for p in probs],
        "delta_t_c": round(delta_t, 2),
        "co2_estimado": co2_estimado,
    }


def calcular_itu(temp_c: float, ur_pct: float) -> float:
    return 0.8 * temp_c + (ur_pct / 100.0) * (temp_c - 14.4) + 46.4


# =============================================================================
# 3. TOPOLOGIA DOS 4 NOS DO GALPAO (100 m x 12 m — OESTE DO PARANA)
# =============================================================================

NOS_GALPAO: List[Dict[str, Any]] = [
    {
        "node_id": "NO-01-ENTRADA",
        "slug": "no01",
        "zona": "ENTRADA",
        "offset_t": -0.9,
        "offset_ur": +4.5,
        "offset_nh3": -2.2,
        "offset_co2": -220.0,
        "tem_co2": False,
        "tem_silo": False,
        "proto": "ESPNOW_GW",
        "rssi_base": -61,
    },
    {
        "node_id": "NO-02-ZONA1",
        "slug": "no02",
        "zona": "ZONA1",
        "offset_t": 0.0,
        "offset_ur": 0.0,
        "offset_nh3": 0.0,
        "offset_co2": 0.0,
        "tem_co2": False,
        "tem_silo": False,
        "proto": "ESPNOW_GW",
        "rssi_base": -56,
    },
    {
        "node_id": "NO-03-ZONA2",
        "slug": "no03",
        "zona": "ZONA2",
        "offset_t": +0.6,
        "offset_ur": -1.5,
        "offset_nh3": +2.1,
        "offset_co2": +180.0,
        "tem_co2": True,
        "tem_silo": False,
        "proto": "WIFI_MQTT",
        "rssi_base": -59,
    },
    {
        "node_id": "NO-04-EXAUSTAO",
        "slug": "no04",
        "zona": "EXAUSTAO",
        "offset_t": +1.4,
        "offset_ur": -3.0,
        "offset_nh3": +4.8,
        "offset_co2": +420.0,
        "tem_co2": True,
        "tem_silo": True,
        "proto": "LORA_AU915",
        "rssi_base": -74,
    },
]

CENARIOS: Dict[str, Dict[str, Any]] = {
    "verao_normal": {
        "hora_inicial": 14,
        "dt_base": +0.5,
        "ur_base": 63.0,
        "nh3_base": 8.5,
        "co2_base": 1250.0,
        "silo_inicial": 72.0,
        "falha_no": None,
    },
    "onda_calor": {
        "hora_inicial": 15,
        "dt_base": +5.2,
        "ur_base": 69.0,
        "nh3_base": 14.0,
        "co2_base": 1680.0,
        "silo_inicial": 58.0,
        "falha_no": None,
    },
    "inverno_frio": {
        "hora_inicial": 5,
        "dt_base": -3.2,
        "ur_base": 72.0,
        "nh3_base": 15.5,
        "co2_base": 2450.0,
        "silo_inicial": 46.0,
        "falha_no": None,
    },
    "pico_nh3": {
        "hora_inicial": 6,
        "dt_base": +0.2,
        "ur_base": 77.0,
        "nh3_base": 23.5,
        "co2_base": 2950.0,
        "silo_inicial": 17.5,
        "falha_no": None,
    },
    "falha_sensor": {
        "hora_inicial": 13,
        "dt_base": +0.4,
        "ur_base": 64.0,
        "nh3_base": 9.0,
        "co2_base": 1300.0,
        "silo_inicial": 64.0,
        "falha_no": "NO-02-ZONA1",
    },
}


# =============================================================================
# 4. LOGICA DE CONTROLE ESPELHADA DO FIRMWARE ESP32
# =============================================================================

def avaliar_controle(
    temp_c: float,
    ur_pct: float,
    itu: float,
    nh3_ppm: float,
    co2_ppm: Optional[float],
    lux: float,
    silo_pct: Optional[float],
    semana: int,
    hora_dia: int,
    ciclo_idx: int,
    forcar_fail_safe: bool = False,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    sp = SETPOINTS_SEMANA[semana]
    hora_rel = (hora_dia + 24 - 5) % 24
    dentro_foto = sp["fotoperiodo_horas"] >= 24 or hora_rel < sp["fotoperiodo_horas"]

    if forcar_fail_safe:
        return (
            {
                "vent_min": True,
                "exaustor_pwm_pct": 50,
                "nebulizacao": False,
                "aquecimento": False,
                "iluminacao": dentro_foto,
            },
            {
                "estado": "FAIL_SAFE",
                "nivel_alerta": "CRITICO",
                "fail_safe": True,
                "motivo": "FALHA_SENSOR_T_UR_CONTINGENCIA",
            },
        )

    aquec = (temp_c < sp["temp_min_c"]) and (temp_c < 36.0)

    pwm_termico = 0
    if temp_c > sp["temp_max_c"]:
        frac = min(1.0, (temp_c - sp["temp_max_c"]) / 4.0)
        pwm_termico = int(round(30 + frac * 70))
    if itu >= sp["itu_critico"]:
        pwm_termico = 100
    elif itu >= sp["itu_alerta"] and pwm_termico < 70:
        pwm_termico = 70

    gas_critico = (nh3_ppm >= sp["nh3_critico_ppm"]) or (
        co2_ppm is not None and co2_ppm >= sp["co2_critico_ppm"]
    )
    gas_alerta = (nh3_ppm >= sp["nh3_alerta_ppm"]) or (
        co2_ppm is not None and co2_ppm >= sp["co2_alerta_ppm"]
    )
    pwm_gas = 100 if gas_critico else (65 if gas_alerta else 0)
    pwm_final = max(pwm_termico, pwm_gas)
    if pwm_final >= 65 or temp_c >= sp["temp_max_c"]:
        aquec = False

    vent_min = (pwm_final > 0) or (ciclo_idx % 3 == 0)
    demanda_neb = sp["nebulizacao_permitida"] and (not aquec) and (
        temp_c >= (sp["temp_max_c"] + 1.5) or itu >= sp["itu_alerta"]
    )
    ur_permite_neb = ur_pct < 75.0
    neb = demanda_neb and ur_permite_neb and (ciclo_idx % 2 == 0)
    luz = dentro_foto and (lux < sp["lux_alvo"] + 3.0)

    if gas_critico:
        estado, nivel, motivo = "EMERGENCIA_GAS", "CRITICO", "NH3_OU_CO2_CRITICO"
    elif itu >= sp["itu_critico"] or temp_c >= (sp["temp_max_c"] + 4.0):
        estado = "NEBULIZACAO" if (demanda_neb and ur_permite_neb) else "EXAUSTAO_PWM"
        nivel, motivo = "CRITICO", "ESTRESSE_TERMICO_CRITICO"
    elif demanda_neb and ur_permite_neb:
        estado, nivel, motivo = "NEBULIZACAO", "ATENCAO", "RESFRIAMENTO_EVAPORATIVO"
    elif pwm_final > 0:
        estado = "EXAUSTAO_PWM"
        nivel = "ATENCAO" if (gas_alerta or itu >= sp["itu_alerta"]) else "NORMAL"
        motivo = "EXAUSTAO_POR_GAS" if gas_alerta else "EXAUSTAO_TERMICA_PWM"
    elif aquec:
        estado = "AQUECIMENTO"
        nivel = "ATENCAO" if temp_c < (sp["temp_min_c"] - 2.0) else "NORMAL"
        motivo = "AQUECIMENTO_ATIVO"
    elif vent_min:
        estado, nivel, motivo = "VENTILACAO_MINIMA", "NORMAL", "CICLO_VENTILACAO_MINIMA"
    else:
        estado, nivel, motivo = "CONFORTO", "NORMAL", "FAIXA_TERMONEUTRALIDADE"

    if silo_pct is not None and silo_pct < 20.0 and nivel == "NORMAL":
        nivel, motivo = "ATENCAO", "SILO_RACAO_BAIXO"

    atuadores = {
        "vent_min": vent_min,
        "exaustor_pwm_pct": pwm_final,
        "nebulizacao": neb,
        "aquecimento": aquec,
        "iluminacao": luz,
    }
    controle = {
        "estado": estado,
        "nivel_alerta": nivel,
        "fail_safe": False,
        "motivo": motivo,
    }
    return atuadores, controle


# =============================================================================
# 5. CLIENTE MQTT MINIMALISTA (PAHO OPCIONAL + FALLBACK SOCKET MQTT 3.1.1)
# =============================================================================

class MiniMqttClient:
    """Cliente MQTT 3.1.1 basico (CONNECT / PUBLISH QoS 0 / DISCONNECT) em Python puro."""

    def __init__(self, host: str, port: int, client_id: str, username: Optional[str] = None, password: Optional[str] = None):
        self.host = host
        self.port = port
        self.client_id = client_id
        self.username = username
        self.password = password
        self.sock: Optional[socket.socket] = None

    @staticmethod
    def _encode_remaining_length(length: int) -> bytes:
        out = bytearray()
        while True:
            digit = length % 128
            length //= 128
            if length > 0:
                digit |= 0x80
            out.append(digit)
            if length == 0:
                break
        return bytes(out)

    @staticmethod
    def _encode_str(text: str) -> bytes:
        b = text.encode("utf-8")
        return struct.pack("!H", len(b)) + b

    def connect(self, timeout: float = 5.0) -> None:
        self.sock = socket.create_connection((self.host, self.port), timeout=timeout)
        var_header = bytearray(b"\x00\x04MQTT\x04")
        flags = 0x02  # Clean Session
        payload = bytearray(self._encode_str(self.client_id))
        if self.username:
            flags |= 0x80
            payload.extend(self._encode_str(self.username))
            if self.password:
                flags |= 0x40
                payload.extend(self._encode_str(self.password))
        var_header.append(flags)
        var_header.extend(struct.pack("!H", 60))  # Keepalive 60 s
        body = bytes(var_header) + bytes(payload)
        packet = b"\x10" + self._encode_remaining_length(len(body)) + body
        self.sock.sendall(packet)
        connack = self.sock.recv(4)
        if len(connack) < 4 or connack[0] != 0x20 or connack[3] != 0x00:
            raise ConnectionError(f"Broker MQTT recusou conexao (CONNACK={connack!r}).")

    def publish(self, topic: str, message: str, retain: bool = False) -> None:
        if self.sock is None:
            raise RuntimeError("Cliente MQTT nao conectado.")
        header_byte = 0x31 if retain else 0x30  # QoS 0
        body = self._encode_str(topic) + message.encode("utf-8")
        packet = bytes([header_byte]) + self._encode_remaining_length(len(body)) + body
        self.sock.sendall(packet)

    def disconnect(self) -> None:
        if self.sock is not None:
            try:
                self.sock.sendall(b"\xE0\x00")
            except OSError:
                pass
            self.sock.close()
            self.sock = None


def criar_publicador_mqtt(
    host: str,
    port: int,
    username: Optional[str],
    password: Optional[str],
    use_tls: bool,
    ca_certs: Optional[str],
):
    """Usa paho-mqtt se disponivel (necessario para TLS/QoS 1); senao usa MiniMqttClient."""
    try:
        import paho.mqtt.client as mqtt  # type: ignore

        client_kwargs: Dict[str, Any] = {"client_id": "avisense-simulador-4nos"}
        if hasattr(mqtt, "CallbackAPIVersion"):
            client_kwargs["callback_api_version"] = mqtt.CallbackAPIVersion.VERSION2
        client = mqtt.Client(**client_kwargs)
        if username:
            client.username_pw_set(username, password)
        if use_tls:
            client.tls_set(ca_certs=ca_certs)
        client.connect(host, port, keepalive=60)
        client.loop_start()
        return ("paho", client)
    except ImportError:
        if use_tls:
            raise RuntimeError("TLS requer `pip install paho-mqtt`.")
        client = MiniMqttClient(host, port, "avisense-simulador-4nos", username, password)
        client.connect()
        return ("socket", client)


# =============================================================================
# 6. VALIDACAO CONTRA iot/schema-telemetria.json
# =============================================================================

def validar_pacote_schema(pacote: Dict[str, Any], schema: Dict[str, Any]) -> List[str]:
    try:
        import jsonschema  # type: ignore

        validator = jsonschema.Draft202012Validator(schema)
        return [f"{list(err.path)}: {err.message}" for err in validator.iter_errors(pacote)]
    except ImportError:
        erros: List[str] = []
        for campo in schema.get("required", []):
            if campo not in pacote:
                erros.append(f"campo obrigatorio ausente: {campo}")
        if not re.match(r"^NO-[0-9]{2}-[A-Z0-9_]{2,20}$", str(pacote.get("node_id", ""))):
            erros.append("node_id fora do padrao")
        s = pacote.get("sensores", {})
        if not (-10.0 <= s.get("temp_c", -999) <= 65.0):
            erros.append("temp_c fora de faixa")
        if not (0.0 <= s.get("ur_pct", -1) <= 100.0):
            erros.append("ur_pct fora de faixa")
        return erros


# =============================================================================
# 7. GERACAO DE TELEMETRIA SINTETICA DOS 4 NOS
# =============================================================================

def gerar_pacote_no(
    no_cfg: Dict[str, Any],
    galpao_id: str,
    semana: int,
    cenario_cfg: Dict[str, Any],
    ciclo_idx: int,
    intervalo_s: float,
    rng: random.Random,
    agua_acum_ref: Dict[str, float],
) -> Tuple[str, Dict[str, Any]]:
    sp = SETPOINTS_SEMANA[semana]
    hora_dia = (cenario_cfg["hora_inicial"] + (ciclo_idx // 6)) % 24
    uptime_s = int(120 + ciclo_idx * max(1, int(intervalo_s)))

    # Gradiente espacial + ruido instrumental realista (Ciclo 05)
    temp_c = sp["temp_alvo_c"] + cenario_cfg["dt_base"] + no_cfg["offset_t"] + rng.gauss(0.0, 0.22)
    ur_pct = max(25.0, min(96.0, cenario_cfg["ur_base"] + no_cfg["offset_ur"] + rng.gauss(0.0, 1.1)))
    pressao_hpa = 971.5 + rng.gauss(0.0, 0.4)  # Altitude media Medianeira-PR (~410 m)
    temp_cama_c = temp_c + 1.8 + rng.gauss(0.0, 0.3)
    nh3_ppm = max(1.0, cenario_cfg["nh3_base"] + no_cfg["offset_nh3"] + rng.gauss(0.0, 0.9))
    co2_ppm: Optional[float] = (
        round(max(420.0, cenario_cfg["co2_base"] + no_cfg["offset_co2"] + rng.gauss(0.0, 45.0)), 0)
        if no_cfg["tem_co2"]
        else None
    )

    hora_rel = (hora_dia + 24 - 5) % 24
    dentro_foto = sp["fotoperiodo_horas"] >= 24 or hora_rel < sp["fotoperiodo_horas"]
    lux = max(0.0, (sp["lux_alvo"] + rng.gauss(0.0, 1.2)) if dentro_foto else rng.uniform(0.0, 0.8))

    if no_cfg["tem_silo"]:
        silo_pct: Optional[float] = round(max(2.0, cenario_cfg["silo_inicial"] - ciclo_idx * 0.35), 1)
        vazao_lmin = round(max(0.0, 1.45 + 0.25 * semana + rng.gauss(0.0, 0.18)), 2)
        agua_acum_ref[no_cfg["node_id"]] = agua_acum_ref.get(no_cfg["node_id"], 18.0) + vazao_lmin * (
            max(1.0, intervalo_s) / 60.0
        )
        agua_total_l = round(agua_acum_ref[no_cfg["node_id"]], 2)
    else:
        silo_pct = None
        vazao_lmin = 0.0
        agua_total_l = 0.0

    temp_c = round(temp_c, 2)
    ur_pct = round(ur_pct, 1)
    itu = round(calcular_itu(temp_c, ur_pct), 2)
    nh3_ppm = round(nh3_ppm, 2)

    forcar_fail_safe = cenario_cfg["falha_no"] == no_cfg["node_id"]
    atuadores, controle = avaliar_controle(
        temp_c=temp_c,
        ur_pct=ur_pct,
        itu=itu,
        nh3_ppm=nh3_ppm,
        co2_ppm=co2_ppm,
        lux=lux,
        silo_pct=silo_pct,
        semana=semana,
        hora_dia=hora_dia,
        ciclo_idx=ciclo_idx,
        forcar_fail_safe=forcar_fail_safe,
    )
    tinyml = inferir_tinyml(temp_c, ur_pct, nh3_ppm, co2_ppm, semana)

    tz_br = dt.timezone(dt.timedelta(hours=-3))
    agora_iso = dt.datetime.now(tz_br).isoformat(timespec="seconds")

    pacote: Dict[str, Any] = {
        "node_id": no_cfg["node_id"],
        "galpao": galpao_id,
        "fw": "1.1.0-ciclo13-sim",
        "wokwi": False,
        "simulado": True,
        "timestamp_iso": agora_iso,
        "zona": no_cfg["zona"],
        "uptime_s": uptime_s,
        "semana_lote": semana,
        "hora_dia": hora_dia,
        "sensores": {
            "temp_c": temp_c,
            "ur_pct": ur_pct,
            "pressao_hpa": round(pressao_hpa, 1),
            "temp_cama_c": round(temp_cama_c, 2),
            "itu": itu,
            "nh3_ppm": nh3_ppm,
            "co2_ppm": co2_ppm,
            "lux": round(lux, 1),
            "silo_pct": silo_pct,
            "vazao_lmin": vazao_lmin,
            "agua_total_l": agua_total_l,
        },
        "atuadores": atuadores,
        "controle": controle,
        "tinyml": tinyml,
        "rede": {
            "proto": no_cfg["proto"],
            "rssi_dbm": int(no_cfg["rssi_base"] + rng.randint(-4, 4)),
            "snr_db": round(rng.uniform(5.5, 11.5), 1) if no_cfg["proto"] == "LORA_AU915" else None,
            "bateria_v": round(rng.uniform(3.92, 4.15), 2) if no_cfg["proto"] != "WIFI_MQTT" else None,
        },
    }
    topico = f"avisense/oestepr/galpao01/{no_cfg['slug']}/telemetria"
    return topico, pacote


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Simulador MQTT dos 4 nos ESP32 do galpao AviSense-OestePR (dados sinteticos)."
    )
    parser.add_argument("--dry-run", action="store_true", help="Nao conecta ao broker; imprime e valida localmente.")
    parser.add_argument("--broker", default="127.0.0.1", help="Host do broker Mosquitto (padrao: 127.0.0.1).")
    parser.add_argument("--port", type=int, default=1883, help="Porta MQTT (1883 padrao ou 8883 com --tls).")
    parser.add_argument("--username", default=None, help="Usuario MQTT (quando autenticacao estiver ativa).")
    parser.add_argument("--password", default=None, help="Senha MQTT (preferir variavel de ambiente em producao).")
    parser.add_argument("--tls", action="store_true", help="Habilita TLS (requer paho-mqtt).")
    parser.add_argument("--ca-certs", default=None, help="Caminho para ca.crt ao usar --tls.")
    parser.add_argument("--galpao", default="GALPAO-01-MEDIANEIRA", help="Identificador do galpao.")
    parser.add_argument("--semana", type=int, default=4, choices=[1, 2, 3, 4, 5, 6], help="Semana do lote (1..6).")
    parser.add_argument("--cenario", default="verao_normal", choices=list(CENARIOS.keys()), help="Cenario sintetico.")
    parser.add_argument("--ciclos", type=int, default=2, help="Numero de rodadas (4 pacotes por rodada).")
    parser.add_argument("--interval", type=float, default=1.0, help="Intervalo entre rodadas em segundos (ignorado em --dry-run se 0).")
    parser.add_argument("--seed", type=int, default=20260512, help="Semente PRNG para reprodutibilidade.")
    parser.add_argument("--validate-schema", action="store_true", help="Valida todos os pacotes contra iot/schema-telemetria.json.")
    parser.add_argument("--schema-path", default=None, help="Caminho opcional para schema-telemetria.json.")
    parser.add_argument("--out-jsonl", default=None, help="Grava os pacotes gerados em arquivo JSONL local.")
    parser.add_argument("--print-json", action="store_true", help="Exibe tambem o JSON completo do primeiro pacote.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rng = random.Random(args.seed)
    cenario_cfg = CENARIOS[args.cenario]

    schema: Optional[Dict[str, Any]] = None
    if args.validate_schema:
        schema_file = (
            pathlib.Path(args.schema_path)
            if args.schema_path
            else pathlib.Path(__file__).resolve().parent / "schema-telemetria.json"
        )
        with schema_file.open("r", encoding="utf-8") as fh:
            schema = json.load(fh)

    pub_tipo = None
    pub_client = None
    if not args.dry_run:
        pub_tipo, pub_client = criar_publicador_mqtt(
            args.broker, args.port, args.username, args.password, args.tls, args.ca_certs
        )
        for no_cfg in NOS_GALPAO:
            status_topic = f"avisense/oestepr/galpao01/{no_cfg['slug']}/status"
            if pub_tipo == "paho":
                pub_client.publish(status_topic, "online", qos=1, retain=True)
            else:
                pub_client.publish(status_topic, "online", retain=True)

    out_fh = pathlib.Path(args.out_jsonl).open("w", encoding="utf-8") if args.out_jsonl else None
    agua_acum_ref: Dict[str, float] = {}
    total_pacotes = 0
    total_erros_schema = 0
    alertas_por_nivel = {"NORMAL": 0, "ATENCAO": 0, "CRITICO": 0}
    primeiro_pacote: Optional[Dict[str, Any]] = None

    modo = "DRY-RUN (sem broker)" if args.dry_run else f"MQTT {args.broker}:{args.port} ({pub_tipo})"
    print(f"=== AviSense-OestePR Simulador 4 Nos | Modo: {modo} ===")
    print(
        f"Galpao: {args.galpao} | Semana: {args.semana} | Cenario: {args.cenario} | "
        f"Ciclos: {args.ciclos} | Seed: {args.seed} | [DADOS SINTETICOS DE TESTE]"
    )

    try:
        for ciclo in range(args.ciclos):
            temps_ciclo: List[float] = []
            for no_cfg in NOS_GALPAO:
                topico, pacote = gerar_pacote_no(
                    no_cfg=no_cfg,
                    galpao_id=args.galpao,
                    semana=args.semana,
                    cenario_cfg=cenario_cfg,
                    ciclo_idx=ciclo,
                    intervalo_s=max(1.0, args.interval),
                    rng=rng,
                    agua_acum_ref=agua_acum_ref,
                )
                if primeiro_pacote is None:
                    primeiro_pacote = pacote

                if schema is not None:
                    erros = validar_pacote_schema(pacote, schema)
                    if erros:
                        total_erros_schema += len(erros)
                        print(f"[ERRO SCHEMA] {pacote['node_id']}: {erros}", file=sys.stderr)

                payload_str = json.dumps(pacote, ensure_ascii=False, separators=(",", ":"))
                if out_fh is not None:
                    out_fh.write(payload_str + "\n")

                if not args.dry_run and pub_client is not None:
                    if pub_tipo == "paho":
                        pub_client.publish(topico, payload_str, qos=1)
                        if pacote["controle"]["nivel_alerta"] != "NORMAL":
                            pub_client.publish(
                                f"avisense/oestepr/galpao01/{no_cfg['slug']}/alertas",
                                payload_str,
                                qos=1,
                            )
                    else:
                        pub_client.publish(topico, payload_str)

                s = pacote["sensores"]
                c = pacote["controle"]
                t = pacote["tinyml"]
                temps_ciclo.append(s["temp_c"])
                alertas_por_nivel[c["nivel_alerta"]] += 1
                total_pacotes += 1

                co2_txt = f"{int(s['co2_ppm'])}ppm" if s["co2_ppm"] is not None else "N/D"
                silo_txt = f"{s['silo_pct']:.1f}%" if s["silo_pct"] is not None else "N/D"
                print(
                    f"[C{ciclo + 1:02d}] {topico} | T={s['temp_c']:5.2f}C UR={s['ur_pct']:4.1f}% "
                    f"ITU={s['itu']:5.2f} NH3={s['nh3_ppm']:5.2f}ppm CO2={co2_txt:>7} "
                    f"Silo={silo_txt:>5} | PWM={pacote['atuadores']['exaustor_pwm_pct']:3d}% "
                    f"Est={c['estado']:<17} Alerta={c['nivel_alerta']:<7} "
                    f"TinyML={t['classe']}({t['confianca']:.2f})"
                )

            grad = max(temps_ciclo) - min(temps_ciclo)
            print(f"      -> Gradiente longitudinal (Entrada -> Exaustao): {grad:.2f} C")
            if not args.dry_run and ciclo < (args.ciclos - 1) and args.interval > 0:
                time.sleep(args.interval)
    finally:
        if out_fh is not None:
            out_fh.close()
        if pub_client is not None:
            if pub_tipo == "paho":
                pub_client.loop_stop()
                pub_client.disconnect()
            else:
                pub_client.disconnect()

    if args.print_json and primeiro_pacote is not None:
        print("\n--- Exemplo de Payload JSON Gerado ---")
        print(json.dumps(primeiro_pacote, indent=2, ensure_ascii=False))

    print("\n--- Resumo da Execucao ---")
    print(
        f"Pacotes gerados: {total_pacotes} | Alertas NORMAL={alertas_por_nivel['NORMAL']} "
        f"ATENCAO={alertas_por_nivel['ATENCAO']} CRITICO={alertas_por_nivel['CRITICO']} | "
        f"Erros de schema: {total_erros_schema}"
    )
    return 1 if total_erros_schema > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
