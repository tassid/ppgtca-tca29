/* ==========================================================================
   AviSense-OestePR — Motor Interativo do Dashboard IoT v2.0 (Ciclo 15/15)
   Zero dependências externas / Zero CDN • Compatível com GitHub Pages e file://
   Integra: Malha Fechada ESP32 + TinyML MLP 4-8-3 Real + Simulação 42d + Planta 100 m
   ========================================================================== */

(function () {
  "use strict";

  const REPO_RAW = "https://raw.githubusercontent.com/tassid/ppgtca-tca29/main/";
  const REPO_BLOB = "https://github.com/tassid/ppgtca-tca29/blob/main/";
  const REPO_PR = "https://github.com/tassid/ppgtca-tca29/pull/";

  // --------------------------------------------------------------------------
  // 1. TABELAS DE REFERÊNCIA (ALINHADAS AOS CICLOS 03–15)
  // --------------------------------------------------------------------------

  // Exatamente igual a firmware/avisense_oestepr/config_setpoints.h
  const SETPOINTS_SEMANA = {
    1: { semana: 1, dias: "1–7", tAlvo: 32.0, tMin: 30.5, tMax: 33.5, urMin: 55, urMax: 65, ituAl: 82, ituCr: 85, nh3Al: 15, nh3Cr: 20, co2Al: 2500, co2Cr: 3000, lux: 25, fotoH: 23, vminC: 300, vminOn: 45, nebOk: false, pesoAveG: 185, aguaBaseLmin: 1.6 },
    2: { semana: 2, dias: "8–14", tAlvo: 29.0, tMin: 27.5, tMax: 30.5, urMin: 55, urMax: 68, ituAl: 79, ituCr: 82, nh3Al: 15, nh3Cr: 20, co2Al: 2500, co2Cr: 3000, lux: 20, fotoH: 20, vminC: 300, vminOn: 60, nebOk: false, pesoAveG: 465, aguaBaseLmin: 3.1 },
    3: { semana: 3, dias: "15–21", tAlvo: 26.5, tMin: 25.0, tMax: 28.0, urMin: 55, urMax: 70, ituAl: 76, ituCr: 80, nh3Al: 18, nh3Cr: 25, co2Al: 2500, co2Cr: 3000, lux: 15, fotoH: 18, vminC: 300, vminOn: 90, nebOk: true, pesoAveG: 940, aguaBaseLmin: 5.2 },
    4: { semana: 4, dias: "22–28", tAlvo: 24.0, tMin: 22.5, tMax: 26.0, urMin: 55, urMax: 70, ituAl: 74, ituCr: 78, nh3Al: 20, nh3Cr: 25, co2Al: 2500, co2Cr: 3000, lux: 10, fotoH: 18, vminC: 300, vminOn: 120, nebOk: true, pesoAveG: 1520, aguaBaseLmin: 7.6 },
    5: { semana: 5, dias: "29–35", tAlvo: 22.0, tMin: 20.5, tMax: 24.5, urMin: 55, urMax: 70, ituAl: 73, ituCr: 77, nh3Al: 20, nh3Cr: 25, co2Al: 2500, co2Cr: 3000, lux: 8, fotoH: 18, vminC: 300, vminOn: 150, nebOk: true, pesoAveG: 2180, aguaBaseLmin: 10.2 },
    6: { semana: 6, dias: "36–42", tAlvo: 20.5, tMin: 19.0, tMax: 23.0, urMin: 55, urMax: 70, ituAl: 72, ituCr: 76, nh3Al: 20, nh3Cr: 25, co2Al: 2500, co2Cr: 3000, lux: 5, fotoH: 20, vminC: 300, vminOn: 180, nebOk: true, pesoAveG: 2880, aguaBaseLmin: 12.8 }
  };

  // Pesos, biases e estatísticas Z-score EXATOS de firmware/avisense_oestepr/modelo_tinyml.h (Ciclo 11)
  const TINYML_MODEL = {
    tempAlvo: [32.0, 29.0, 26.5, 24.0, 22.0, 20.5],
    media: [0.09530259, 63.45983662, 12.04693601, 1747.93120693],
    std: [2.51972160, 13.42859002, 7.99817912, 811.34167983],
    W1: [
      [1.52559332, 2.33907420, 0.90409827, -1.56613287],
      [-1.14884509, 0.65934073, 1.74574037, 1.17558311],
      [0.42485685, 2.35162744, -2.00330446, 0.80598610],
      [-0.44950222, 0.75304558, 2.57211397, 0.44137520],
      [-3.41045615, -1.71780020, -0.62583589, -0.41400726],
      [4.21881774, -2.30580330, 0.34182282, 0.12173310],
      [-0.04693279, -0.16246942, -0.05933361, 4.18488272],
      [0.83217582, -0.99820600, -0.99136975, -0.31601809]
    ],
    b1: [-1.22706172, -1.24414244, -0.89600269, 1.25221759, -1.36995523, 0.22394170, -1.44444528, 4.10885095],
    W2: [
      [-2.02294508, 0.04443949, -2.38502336, -2.03248806, -3.50008867, -3.28968359, -5.47179940, 2.31428318],
      [-0.58834159, -1.46714175, -0.46545792, 0.93700044, -0.65472871, -0.53301536, 0.17150765, 0.30230880],
      [1.42052194, 2.13069302, 2.08657307, 1.09784132, 2.16427603, 2.24421380, 1.65269903, -2.56304055]
    ],
    b2: [0.61062356, 2.21319047, -3.37415664],
    nomes: ["CONFORTÁVEL", "ALERTA BAIXO", "ALERTA CRÍTICO"],
    codigos: ["CONFORTAVEL", "ALERTA_BAIXO", "ALERTA_CRITICO"],
    pills: ["pill-on", "pill-warn", "pill-crit"],
    badges: ["badge-ok", "badge-warn", "badge-crit"],
    fills: ["ok", "warn", "crit"]
  };

  // 6 casos oficiais de paridade Python <-> C++ (tinyml/metricas_tinyml_exemplo.json)
  const TINYML_PRESETS = [
    { label: "Caso 1 • Conforto 4ª Sem.", sem: 4, t: 24.1, ur: 62.0, nh3: 6.5, co2: 1050 },
    { label: "Caso 2 • Pintinhos 1ª Sem.", sem: 1, t: 32.2, ur: 60.0, nh3: 5.0, co2: 1100 },
    { label: "Caso 3 • Calor Mod. 5ª Sem.", sem: 5, t: 24.8, ur: 61.0, nh3: 8.5, co2: 1200 },
    { label: "Caso 4 • NH₃ Mod. 3ª Sem.", sem: 3, t: 26.4, ur: 64.0, nh3: 16.5, co2: 1450 },
    { label: "Caso 5 • Calor Úmido 6ª Sem.", sem: 6, t: 25.6, ur: 82.0, nh3: 14.0, co2: 1600 },
    { label: "Caso 6 • Emerg. Gases 2ª Sem.", sem: 2, t: 25.0, ur: 81.0, nh3: 24.5, co2: 3350 }
  ];

  const TINYML_WEEK_ACC = [
    { sem: "1ª Semana (n=120)", acertos: 115, acc: 95.83 },
    { sem: "2ª Semana (n=120)", acertos: 114, acc: 95.00 },
    { sem: "3ª Semana (n=120)", acertos: 113, acc: 94.17 },
    { sem: "4ª Semana (n=120)", acertos: 115, acc: 95.83 },
    { sem: "5ª Semana (n=120)", acertos: 113, acc: 94.17 },
    { sem: "6ª Semana (n=120)", acertos: 113, acc: 94.17 }
  ];

  // Dados exatos de simulacao/resumo_simulacao_exemplo.json (Ciclo 12 — SEED=20260512)
  const SIM42_DATA = {
    verao: {
      titulo: "Verão (Köppen Cfa • T_ext média 25,4 °C • Pico 37,2 °C • UR 70,1%)",
      kpis: [
        { label: "Conforto Térmico (AC vs. ANC)", tag: "+24,41 p.p.", val: "57,7% vs 33,3%", meta: "−246 h fora da termoneutralidade (−36,6%)", tone: "state-ok" },
        { label: "Gases Críticos (NH₃ / CO₂)", tag: "−100%", val: "0 h vs 42 h", meta: "Pico NH₃: 14,8 ppm (AC) vs 38,5 ppm (ANC)", tone: "state-ok" },
        { label: "Economia PWM/VFD (Mesma Vazão)", tag: "−27,34%", val: "1.153 kWh", meta: "R$ 980,31/lote (AC: 3.065 vs ON/OFF: 4.218 kWh)", tone: "state-purple" },
        { label: "Economia Água Nebulização", tag: "−64,98%", val: "193,6 m³", meta: "AC: 104,3 m³ vs ANC: 297,9 m³ (evita cama molhada)", tone: "state-ok" }
      ],
      semanas: [
        { sem: "S1", acConf: 99.4, ancConf: 76.2, acKwh: 33.6, onoffKwh: 81.3, ancKwh: 21.3 },
        { sem: "S2", acConf: 93.5, ancConf: 57.7, acKwh: 125.5, onoffKwh: 256.5, ancKwh: 146.3 },
        { sem: "S3", acConf: 79.2, ancConf: 43.5, acKwh: 301.7, onoffKwh: 589.4, ancKwh: 229.0 },
        { sem: "S4", acConf: 54.8, ancConf: 19.0, acKwh: 470.0, onoffKwh: 787.9, ancKwh: 457.1 },
        { sem: "S5", acConf: 17.9, ancConf: 3.6, acKwh: 1026.5, onoffKwh: 1227.9, ancKwh: 1013.3 },
        { sem: "S6", acConf: 1.8, ancConf: 0.0, acKwh: 1107.6, onoffKwh: 1275.1, ancKwh: 1145.8 }
      ],
      stats: [
        { ind: "Horas de conforto térmico / dia", ac: "13,86 h", ref: "8,00 h", delta: "+5,86 h", t: "+10,41", p: "< 1×10⁻¹²" },
        { ind: "Pico diário de Amônia NH₃ (ppm)", ac: "6,94 ppm", ref: "15,04 ppm", delta: "−8,10 ppm", t: "−5,02", p: "1,1×10⁻⁵" },
        { ind: "Pico diário de CO₂ (ppm)", ac: "964,6 ppm", ref: "1.480,9 ppm", delta: "−516,3 ppm", t: "−5,52", p: "2,1×10⁻⁶" },
        { ind: "Energia Vent. PWM vs. ON/OFF (kWh/dia)", ac: "72,97 kWh", ref: "100,43 kWh*", delta: "−27,46 kWh", t: "−11,35", p: "< 1×10⁻¹²" },
        { ind: "Energia Vent. AC vs. ANC bruto (kWh/dia)", ac: "72,97 kWh", ref: "71,73 kWh", delta: "+1,24 kWh", t: "+1,05", p: "0,3007 (ns)" }
      ]
    },
    inverno: {
      titulo: "Inverno (mPa / Cfa • T_ext média 14,5 °C • Mín. 3,1 °C • UR 75,4%)",
      kpis: [
        { label: "Conforto Térmico (AC vs. ANC)", tag: "+29,37 p.p.", val: "97,9% vs 68,6%", meta: "−296 h fora da termoneutralidade (−93,4%)", tone: "state-ok" },
        { label: "Gases Críticos (NH₃ ≥ 20 / CO₂ ≥ 3000)", tag: "−100%", val: "0 h vs 175/154 h", meta: "Pico NH₃: 14,1 vs 59,2 ppm • CO₂: 2.296 vs 5.334 ppm", tone: "state-ok" },
        { label: "Economia PWM/VFD (Mesma Vazão)", tag: "−59,95%", val: "658,9 kWh", meta: "R$ 560,06/lote (AC: 440,1 vs ON/OFF: 1.099,0 kWh)", tone: "state-purple" },
        { label: "Economia Água Nebulização", tag: "−80,54%", val: "45,4 m³", meta: "AC: 11,0 m³ vs ANC: 56,4 m³ • Vent. AC −23,9% vs ANC", tone: "state-ok" }
      ],
      semanas: [
        { sem: "S1", acConf: 99.4, ancConf: 82.1, acKwh: 22.4, onoffKwh: 57.9, ancKwh: 2.6 },
        { sem: "S2", acConf: 99.4, ancConf: 77.4, acKwh: 31.2, onoffKwh: 76.9, ancKwh: 4.4 },
        { sem: "S3", acConf: 96.4, ancConf: 78.0, acKwh: 44.6, onoffKwh: 110.7, ancKwh: 31.0 },
        { sem: "S4", acConf: 99.4, ancConf: 83.3, acKwh: 62.5, onoffKwh: 145.5, ancKwh: 69.3 },
        { sem: "S5", acConf: 99.4, ancConf: 45.8, acKwh: 130.4, onoffKwh: 340.3, ancKwh: 226.2 },
        { sem: "S6", acConf: 93.5, ancConf: 44.6, acKwh: 149.0, onoffKwh: 367.7, ancKwh: 244.9 }
      ],
      stats: [
        { ind: "Horas de conforto térmico / dia", ac: "23,50 h", ref: "16,45 h", delta: "+7,05 h", t: "+10,41", p: "< 1×10⁻¹²" },
        { ind: "Pico diário de Amônia NH₃ (ppm)", ac: "10,61 ppm", ref: "27,10 ppm", delta: "−16,49 ppm", t: "−8,88", p: "4,3×10⁻¹¹" },
        { ind: "Pico diário de CO₂ (ppm)", ac: "1.661,0 ppm", ref: "2.979,3 ppm", delta: "−1.318,3 ppm", t: "−10,43", p: "< 1×10⁻¹²" },
        { ind: "Energia Vent. PWM vs. ON/OFF (kWh/dia)", ac: "10,48 kWh", ref: "26,17 kWh*", delta: "−15,69 kWh", t: "−9,15", p: "1,9×10⁻¹¹" },
        { ind: "Energia Vent. AC vs. ANC bruto (kWh/dia)", ac: "10,48 kWh", ref: "13,77 kWh", delta: "−3,29 kWh", t: "−2,76", p: "0,0086" }
      ]
    }
  };

  // Zonas interativas da Planta Baixa 100 m × 12 m (Ciclo 14 — docs/14-instalacao-campo-enclosure-posicionamento.md)
  const FLOOR_ZONES = [
    {
      id: "no01",
      label: "NO-01 • Entrada (12 m)",
      coords: "(12 m, 6,0 m, 0,40 m)",
      sensores: "ESP32 + BME280 (ePTFE) + MQ-135 + BH1750 + DS18B20",
      rf: "ESP-NOW 2,4 GHz → 38 m ao Gateway (Fade Margin > +24 dB)",
      protecao: "Caixa IP65 ABS + Membrana ePTFE + Divisória térmica ≥ 5 cm + Gaiola inox + Içamento ≥ 2,6 m",
      papel: "Mede eficiência real de resfriamento das placas evaporativas no verão e bloqueia entrada de ar frio excessivo no inverno. Afastado ≥ 3 m dos bicos/placas.",
      dTGrad: -1.1,
      dNh3Grad: -2.2
    },
    {
      id: "no02",
      label: "NO-02 • Zona 1 / Pinteiro (33 m)",
      coords: "(33 m, 6,0 m, 0,40 m)",
      sensores: "ESP32 + BME280 (ePTFE) + MQ-135 + BH1750 + DS18B20",
      rf: "ESP-NOW 2,4 GHz → 17 m ao Gateway (enlance curto central)",
      protecao: "Caixa IP65 + O-ring EPDM (zero siloxanos) + Prensa-cabos PG9 inferiores + Drip loop ≥ 8 cm",
      papel: "Ponto de referência térmica principal da área de pinteiro (1ª–2ª semana, quando a cortina divisória isola o terço inicial 0–40 m sob aquecimento).",
      dTGrad: -0.4,
      dNh3Grad: -0.9
    },
    {
      id: "no03",
      label: "NO-03 • Zona 2 / Gases + Balança (67 m)",
      coords: "(67 m, 6,0 m, 0,40 m)",
      sensores: "ESP32 + BME280 + MQ-137 (NH₃) + MH-Z19B (CO₂ NDIR, ABC OFF) + HX711 (Balança 20 kg)",
      rf: "ESP-NOW 2,4 GHz → 17 m ao Gateway (enlance curto central)",
      protecao: "Caixa IP65 + tela dupla inox 80–100 mesh + barreira térmica ≥ 5 cm + conformal coating",
      papel: "Ponto crítico de acúmulo de NH₃ e CO₂ na ventilação mínima de inverno (Timbola, UTFPR 2026) e posição representativa para pesagem voluntária das aves.",
      dTGrad: 0.0,
      dNh3Grad: 0.0
    },
    {
      id: "no04",
      label: "NO-04 • Exaustão / Controle (92 m)",
      coords: "(92 m, 6,0 m, 0,40 m)",
      sensores: "ESP32 + BME280 + MQ-135 + BH1750 + Interface direta com Quadro de Atuadores",
      rf: "ESP-NOW 2,4 GHz → 42 m ao Gateway (P_rx ≈ −68,7 dBm | Margem +23,3 dB)",
      protecao: "Malha blindada aterrada em ponto único + afastamento ≥ 15 cm dos cabos de força dos exaustores",
      papel: "Monitora o pico térmico longitudinal (+3 a +6 °C em túnel) e executa a malha fechada + ESTADO_FAIL_SAFE localmente sem depender de Wi-Fi ou nuvem.",
      dTGrad: +1.3,
      dNh3Grad: +2.6
    },
    {
      id: "manejo",
      label: "Silo & Água (−4 m)",
      coords: "Silo (−4 m, 6,5 m, 5,5 m) • Água (−4 m, 11 m, 1,0 m)",
      sensores: "JSN-SR04T IP66 (silo) + DS18B20 (comp. v_som(T)) + Filtro Y + YF-S201 (hidrômetro)",
      rf: "Cabo blindado ao nó de extremidade ou 5º nó externo deep-sleep",
      protecao: "Zona morta ≥ 25 cm no topo do silo • Trecho reto 10×D / 5×D e Filtro Y antes do YF-S201",
      papel: "Monitoramento contínuo de estoque de ração e consumo de água nas 4 linhas nipple (detecção precoce de falha mecânica ou estresse sanitário).",
      dTGrad: null,
      dNh3Grad: null
    },
    {
      id: "quadro",
      label: "Quadro Atuadores & DPS (103 m)",
      coords: "(103 m, 6,0 m, 1,50 m — Sala seca externa)",
      sensores: "4× Relés JD-VCC isolados • PWM→0–10 V VFD • Termostato 38 °C • Chaves M/0/A",
      rf: "Conexão física segura com NO-04 + Nobreak 600 VA + 2× DPS Classe II (275 V / 20 kA)",
      protecao: "ABNT NBR 5410 / NBR 5419 • BEP cabo ≥ 4 mm² (< 0,5 m) • Snubbers RC + MOV nas bobinas",
      papel: "Isola toda a eletrônica de potência fora da área de lavagem de alta pressão; garante acionamento manual (M/0/A) e corte mecânico em 38 °C.",
      dTGrad: null,
      dNh3Grad: null
    },
    {
      id: "gateway",
      label: "Gateway Borda + LoRa (50 m)",
      coords: "(50 m, 12,8 m, 1,60 m • Antena 5 dBi a h = 5,8 m)",
      sensores: "ESP32 + SX1276/RFM95W (915 MHz AU915) + MicroSD + RTC DS3231 + OLED + Sirene 120 dB",
      rf: "LoRa 915 MHz SF9/125kHz → Sede a 2,0 km (P_rx ≈ −94,7 dBm | Margem +34,3 dB)",
      protecao: "Antena 1,3 m acima da cumeeira metálica (4,5 m) • Alimentação em Nobreak 600 VA",
      papel: "Centro geométrico do galpão: divide ao meio a distância ESP-NOW (−6 dB FSPL), grava buffer offline no MicroSD e integra com Mosquitto/Node-RED na sede.",
      dTGrad: null,
      dNh3Grad: null
    }
  ];

  // Perfis climáticos sintéticos baseados no regime Köppen Cfa do Oeste PR (Ciclo 06)
  const ESTACOES_OESTE_PR = {
    verao: {
      nome: "Verão Quente/Úmido (Santa Helena / Palotina)",
      tExtMin: 22.5,
      tExtMax: 35.8,
      urBase: 68,
      urAmp: 11,
      pressaoHpa: 978.4,
      nh3Fator: 1.05,
      co2Base: 1180
    },
    ameno: {
      nome: "Outono/Primavera (Medianeira • 402 m)",
      tExtMin: 15.0,
      tExtMax: 26.5,
      urBase: 61,
      urAmp: 9,
      pressaoHpa: 966.2,
      nh3Fator: 0.92,
      co2Base: 1320
    },
    inverno: {
      nome: "Inverno Frio / mPa (Cascavel / Céu Azul • 620–781 m)",
      tExtMin: 5.5,
      tExtMax: 16.8,
      urBase: 70,
      urAmp: 12,
      pressaoHpa: 929.5,
      nh3Fator: 1.32,
      co2Base: 2150
    }
  };

  // Coeficientes exatos do Ciclo 05 (calibracao/relatorio_calibracao_exemplo.json)
  const CAL_DATA = [
    { sensor: "BME280 — Temperatura (°C)", r2Antes: 0.9943, rmseAntes: "0,88 °C", r2Dep: 0.9997, rmseDep: "0,19 °C", reducao: "−78,0%", eq: "T_cal = 0,98748·T + (−0,4837)" },
    { sensor: "BME280 — Umidade Relativa (%)", r2Antes: 0.9767, rmseAntes: "3,38 %", r2Dep: 0.9998, rmseDep: "0,35 %", reducao: "−89,7%", eq: "UR_cal = 1,03755·UR + 0,9953" },
    { sensor: "MQ-135 — Amônia NH₃ (Comp. T/UR)", r2Antes: 0.6292, rmseAntes: "10,08 ppm", r2Dep: 0.9859, rmseDep: "1,97 ppm", reducao: "−80,5%", eq: "k = exp(−0,01409·ΔT − 0,00684·ΔUR); NH₃ = 43,025·((Rs/R0)/k)^−2,4296" },
    { sensor: "HC-SR04 — Nível Silo (Comp. v(T))", r2Antes: 0.9974, rmseAntes: "3,71 cm", r2Dep: 0.99997, rmseDep: "0,41 cm", reducao: "−88,9%", eq: "v = 331,3 + 0,606·T; d = 1,00049·(v·Δt/20000) − 0,7691" },
    { sensor: "YF-S201 — Vazão de Água (L/min)", r2Antes: 0.9795, rmseAntes: "1,02 L/min", r2Dep: 0.9995, rmseDep: "0,17 L/min", reducao: "−83,7%", eq: "Q = 0,14321·f_Hz + 0,1449 (419 pulsos/L)" },
    { sensor: "HX711 — Balança de Aves (g)", r2Antes: null, rmseAntes: "N/A", r2Dep: 0.999998, rmseDep: "2,11 g", reducao: "MAPE 0,15%", eq: "massa_g = (counts − 638,9) / 428,449" }
  ];

  const PINOUT_DATA = [
    { gpio: "GPIO 21 / 22", func: "I2C (100 kHz)", periph: "BME280 (0x76) + BH1750 (0x23) + OLED", prot: "Pull-ups externos 4,7 kΩ para 3,3 V; cabo curto blindado" },
    { gpio: "GPIO 34", func: "ADC1_CH6 (Entrada)", periph: "MQ-135 / MQ-137 (Saída AO)", prot: "Divisor 10 kΩ / 15 kΩ (k = 0,60) + filtro RC 100 nF + RL 20 kΩ 1%" },
    { gpio: "GPIO 4", func: "1-Wire", periph: "DS18B20 IP68 (Cama / Globo Negro)", prot: "Pull-up externo 4,7 kΩ para 3,3 V; cabo blindado 3 m" },
    { gpio: "GPIO 16 / 17", func: "UART2 (9600 bps)", periph: "MH-Z19B (CO₂ NDIR 0–5000 ppm)", prot: "Nível lógico nativo 3,3 V; alimentação 5 V desacoplada; ABC OFF" },
    { gpio: "GPIO 26 / 27 / 14 / 33", func: "Saídas Digitais (Ativo-Baixo)", periph: "Relés 4ch: Vent. Mín., Nebuliz., Luz, Aquec.", prot: "Optoacopladores PC817 + fonte JD-VCC isolada + Snubbers RC/MOV" },
    { gpio: "GPIO 25", func: "PWM LEDC (25 kHz / 8 bits)", periph: "MOSFET IRLZ44N ou Conversor PWM→0–10 V (VFD)", prot: "Resistor gate 220 Ω + pull-down 10 kΩ + diodo Schottky 1N5822" },
    { gpio: "GPIO 5 / 32", func: "Trigger / Echo", periph: "HC-SR04 / JSN-SR04T (Silo de Ração)", prot: "Divisor rápido 2,2 kΩ / 3,3 kΩ no Echo (5 V → 3,0 V)" },
    { gpio: "GPIO 18", func: "Interrupção Externa (ISR)", periph: "YF-S201 (Vazão de Água Linha Nipple)", prot: "Pull-up 10 kΩ + divisor 2,2 kΩ / 3,3 kΩ + capacitor 10 nF debounce" },
    { gpio: "GPIO 19 / 23", func: "Clock / Data Serial", periph: "HX711 (ADC 24 bits — Célula 20 kg)", prot: "Taxa 10 SPS (rejeição 50/60 Hz); fios da ponte trançados" }
  ];

  const CIRCUITS_SVG = [
    {
      title: "01 — Nó Sensor ESP32 de Ambiência",
      desc: "BME280, BH1750, MQ-135 (divisor 10k/15k + filtro 100nF), DS18B20 1-Wire, MH-Z19B e proteção de entrada PTC/TVS.",
      relPath: "../circuitos/01-no-sensor-esp32-ambiencia.svg",
      repoPath: "circuitos/01-no-sensor-esp32-ambiencia.svg"
    },
    {
      title: "02 — Módulo de Atuadores (Relés Isolados + PWM/VFD)",
      desc: "4 relés optoacoplados PC817 com fonte JD-VCC isolada, Snubbers RC/MOV, MOSFET IRLZ44N 25 kHz e termostato fail-safe 38 °C.",
      relPath: "../circuitos/02-modulo-atuadores-rele-pwm.svg",
      repoPath: "circuitos/02-modulo-atuadores-rele-pwm.svg"
    },
    {
      title: "03 — Nó de Manejo (Silo, Hidrômetro e Balança)",
      desc: "Ultrassom HC-SR04/JSN-SR04T no silo, sensor Hall YF-S201 na linha nipple, balança HX711 24 bits e sondas DS18B20.",
      relPath: "../circuitos/03-no-racao-agua-ultrassom-fluxo.svg",
      repoPath: "circuitos/03-no-racao-agua-ultrassom-fluxo.svg"
    },
    {
      title: "04 — Topologia de Rede Rural (ESP-NOW + LoRa 915 MHz)",
      desc: "4 nós intra-galpão via ESP-NOW, Gateway de borda com MicroSD/RTC/Sirene 120 dB/Nobreak e enlace LoRa AU915 até a sede.",
      relPath: "../circuitos/04-topologia-rede-rural-lora-espnow.svg",
      repoPath: "circuitos/04-topologia-rede-rural-lora-espnow.svg"
    }
  ];

  const CALIBRATION_SVGS = [
    {
      title: "01 — Calibração BME280 (Temperatura e Umidade Relativa)",
      desc: "Regressão linear MQO frente a termo-higrômetro de referência e redução do erro de ITU.",
      relPath: "../calibracao/graficos/01-calibracao-bme280-temp-ur.svg",
      repoPath: "calibracao/graficos/01-calibracao-bme280-temp-ur.svg"
    },
    {
      title: "02 — Compensação Multivariada T/UR no MQ-135 (NH₃)",
      desc: "Salto de R² de 0,629 para 0,986 (RMSE de 10,08 para 1,97 ppm) com modelo exponencial de compensação.",
      relPath: "../calibracao/graficos/02-calibracao-mq135-compensacao-tur.svg",
      repoPath: "calibracao/graficos/02-calibracao-mq135-compensacao-tur.svg"
    },
    {
      title: "03 — Compensação Térmica do Ultrassom HC-SR04 (Silo)",
      desc: "Correção de v_som(T) entre 10 °C e 50 °C reduzindo RMSE de 3,71 cm para 0,41 cm.",
      relPath: "../calibracao/graficos/03-calibracao-hcsr04-compensacao-termica.svg",
      repoPath: "calibracao/graficos/03-calibracao-hcsr04-compensacao-termica.svg"
    },
    {
      title: "04 — Calibração Gravimétrica (YF-S201 e Balança HX711)",
      desc: "Ajuste de fator K de vazão (6,98 Hz/L·min⁻¹) e linearidade da célula de carga 20 kg (R² = 0,999998).",
      relPath: "../calibracao/graficos/04-calibracao-manejo-yfs201-hx711.svg",
      repoPath: "calibracao/graficos/04-calibracao-manejo-yfs201-hx711.svg"
    }
  ];

  const BOM_TIERS = [
    { title: "Nível 1 — Didático TCA29", valor: "R$ 271,00", faixa: "R$ 199,50 – R$ 389,00", tag: "Bancada UTFPR", meta: "1 ESP32 + 5 sensores + IRLZ44N + cooler 12 V + fontes", tone: "" },
    { title: "Nível 2 — Piloto Campo", valor: "R$ 575,00", faixa: "R$ 413,50 – R$ 799,00", tag: "1 Setor IP65", meta: "Caixa IP65 + ePTFE + relé 4ch JD-VCC + PWM 0–10 V + YF-S201", tone: "state-ok" },
    { title: "Nível 3 — Galpão 100 m", valor: "R$ 3.198,00", faixa: "R$ 2.374 – R$ 4.317", tag: "4 Nós + LoRa", meta: "MQ-137 + MH-Z19B + Silo/Água/Peso + Nobreak + 2× DPS + Sirene", tone: "state-ok" },
    { title: "TCO (3 anos • 367 mil aves)", valor: "1,23 ¢ / ave", faixa: "OPEX: R$ 439,15 / ano", tag: "−51% a −87%", meta: "Economia frente a controladores comerciais (R$ 6,5k–25k+)", tone: "state-ok" }
  ];

  const CAPEX_BLOCOS = [
    { label: "1. Infraestrutura NBR 5410 (Nobreak 600 VA, 2× DPS, cabos)", valor: 746, pct: 23.3, tipo: "campo" },
    { label: "2. Invólucros IP65, ePTFE, 5 fontes isoladas e proteções EMI", valor: 645, pct: 20.2, tipo: "campo" },
    { label: "3. Gateway de Borda + Ponte LoRa 915 MHz + Sirene 120 dB", valor: 623, pct: 19.5, tipo: "campo" },
    { label: "4. Nó 3 — Centro Crítico (MQ-137 NH₃ + MH-Z19B CO₂ NDIR)", valor: 478, pct: 14.9, tipo: "sensor" },
    { label: "5. Nós de Ambiência Entrada e Exaustão (gradiente)", valor: 302, pct: 9.4, tipo: "sensor" },
    { label: "6. Manejo (JSN-SR04T Silo + YF-S201 + HX711)", valor: 242, pct: 7.6, tipo: "sensor" },
    { label: "7. Estágio de Atuação & Fail-Safe (Relé 4ch, 0–10 V, Termostato 38 °C)", valor: 162, pct: 5.1, tipo: "sensor" }
  ];

  const BOM_RESUMO = [
    { nivel: "Nivel 1", modulo: "Bancada TCA29", itens: "ESP32, BME280, MQ-135, BH1750, DS18B20, HC-SR04, IRLZ44N, Cooler 12 V, Protoboard e Fontes", min: 199.5, med: 271.0, max: 389.0 },
    { nivel: "Nivel 2", modulo: "Eletrônica & Sensores", itens: "ESP32, BME280, MQ-135, BH1750, DS18B20 3 m, YF-S201, OLED 0,96\"", min: 155.0, med: 214.0, max: 304.0 },
    { nivel: "Nivel 2", modulo: "Atuação & Confiabilidade IP65", itens: "Relé 4ch JD-VCC, PWM→0–10 V, 2 fontes isoladas, PCB/Snubber/TVS, IP65 + ePTFE, cabos blindados", min: 258.5, med: 361.0, max: 495.0 },
    { nivel: "Nivel 3", modulo: "Nós de Ambiência + Gases", itens: "3× ESP32, 3× BME280, 3× BH1750, 3× DS18B20, 2× MQ-135, MQ-137 (NH₃), MH-Z19B (CO₂ NDIR)", min: 588.0, med: 780.0, max: 1046.0 },
    { nivel: "Nivel 3", modulo: "Manejo (Silo, Água e Balança)", itens: "ESP32, JSN-SR04T IP66, YF-S201, HX711 + célula 20 kg, 2× DS18B20", min: 186.0, med: 242.0, max: 335.0 },
    { nivel: "Nivel 3", modulo: "Atuação, IP65, Gateway LoRa e NBR 5410", itens: "Relé 4ch + 0–10 V + Fail-safe 38 °C, 4× IP65/EMI/fontes, Gateway+Sede LoRa 915 MHz, Nobreak 600 VA, 2× DPS", min: 1600.0, med: 2176.0, max: 2936.0 }
  ];

  const MUNICIPIOS_OESTE_PR = [
    { pos: 1, nome: "Medianeira", micro: "Foz do Iguaçu", alt: 402, dist: "0 km (Hub)", coop: "Lar (Sede), Frimesa (Sede)", score: 4.60, onda: "Onda 1" },
    { pos: 2, nome: "Matelândia", micro: "Foz do Iguaçu", alt: 555, dist: "15–18 km", coop: "Lar (grande UIA), Frimesa", score: 4.45, onda: "Onda 1" },
    { pos: 3, nome: "São Miguel do Iguaçu", micro: "Foz do Iguaçu", alt: 312, dist: "17–18 km", coop: "Lar, integrados regionais", score: 4.40, onda: "Onda 1" },
    { pos: 4, nome: "Cascavel", micro: "Cascavel", alt: 781, dist: "81–83 km", coop: "Coopavel (Sede), Lar (UIA)", score: 4.20, onda: "Onda 2" },
    { pos: 4, nome: "Toledo", micro: "Toledo", alt: 550, dist: "97–98 km", coop: "BRF, C.Vale, Copacol", score: 4.20, onda: "Onda 2" },
    { pos: 6, nome: "Santa Helena", micro: "Toledo", alt: 258, dist: "64–67 km", coop: "Lar, integrados do Lago", score: 4.15, onda: "Onda 2" },
    { pos: 7, nome: "Céu Azul", micro: "Foz do Iguaçu", alt: 620, dist: "35–36 km", coop: "Lar, Coopavel", score: 3.90, onda: "Onda 2" },
    { pos: 8, nome: "Palotina", micro: "Toledo", alt: 338, dist: "156–171 km", coop: "C.Vale (Sede e complexo)", score: 3.80, onda: "Onda 3" },
    { pos: 9, nome: "Marechal Cândido Rondon", micro: "Toledo", alt: 420, dist: "121–158 km", coop: "Lar / Copagril (intercoop.)", score: 3.70, onda: "Onda 3" },
    { pos: 10, nome: "Assis Chateaubriand", micro: "Toledo", alt: 440, dist: "159 km", coop: "C.Vale, Copacol, Frimesa", score: 3.60, onda: "Onda 3" },
    { pos: 11, nome: "Nova Aurora", micro: "Cascavel", alt: 525, dist: "115–130 km", coop: "Copacol (eixo Cafelândia)", score: 3.55, onda: "Onda 3" }
  ];

  const ROADMAP_CICLOS = [
    { n: "01", fase: "Fase 1", titulo: "Fundação, Arquitetura 5 Camadas, 11 Referências e Base Dashboard", status: "Concluído", pr: 1 },
    { n: "02", fase: "Fase 1", titulo: "Catálogo Técnico Completo de 10 Famílias de Sensores de Baixo Custo", status: "Concluído", pr: 2 },
    { n: "03", fase: "Fase 1", titulo: "4 Esquemas Elétricos Vetoriais (SVG), Pinagem e Proteção EMI", status: "Concluído", pr: 3 },
    { n: "04", fase: "Fase 1", titulo: "Levantamento de Custos (BOM 3 Tiers), OPEX/TCO e Payback Embrapa", status: "Concluído", pr: 4 },
    { n: "05", fase: "Fase 1", titulo: "Metodologia de Calibração, Compensação T/UR, Python e 4 Gráficos SVG", status: "Concluído", pr: 5 },
    { n: "06", fase: "Fase 1", titulo: "Estudo Territorial Oeste do Paraná (11 Municípios, Clima Cfa e Mapa SVG)", status: "Concluído", pr: 6 },
    { n: "07", fase: "Fase 1", titulo: "Firmware ESP32 Completo + Controle Malha Fechada + Simulação Wokwi", status: "Concluído", pr: 8 },
    { n: "08", fase: "Fase 1", titulo: "Dashboard IoT Interativo v1.0 (Séries 24h, ITU, Atuadores e Abas)", status: "Concluído", pr: 9 },
    { n: "09", fase: "Fase 1", titulo: "Análise Crítica, Matriz FMEA de Campo (16 Modos) e Segurança IoT", status: "Concluído", pr: 10 },
    { n: "10", fase: "Fase 1", titulo: "Consolidação Fase 1 e Roteiro da Apresentação TCA29", status: "Concluído", pr: 11 },
    { n: "11", fase: "Fase 2", titulo: "TinyML Embarcado e Classificação de Conforto (MLP 4–8–3 Python + C++)", status: "Concluído", pr: 12 },
    { n: "12", fase: "Fase 2", titulo: "Simulação Dinâmica de Lote Completo (42 Dias) — AC vs. ANC", status: "Concluído", pr: 13 },
    { n: "13", fase: "Fase 2", titulo: "Infraestrutura IoT (Docker Mosquitto MQTT + Node-RED + JSON Schema)", status: "Concluído", pr: 14 },
    { n: "14", fase: "Fase 2", titulo: "Projeto de Campo: Enclosure IP65/ePTFE, DPS e Planta Baixa 100 m × 12 m", status: "Concluído", pr: 15 },
    { n: "15", fase: "Fase 2", titulo: "Dashboard IoT v2.0 (TinyML + 42d + Planta 100 m) e Artigo PPGTCA (ABNT)", status: "Concluído", pr: 16 }
  ];

  // --------------------------------------------------------------------------
  // 2. MOTOR TINYML MLP 4-8-3 (PARIDADE EXATA COM modelo_tinyml.h)
  // --------------------------------------------------------------------------

  function tinymlClassificar(tempC, urPct, nh3Ppm, co2Ppm, semana) {
    const idx = Math.max(0, Math.min(5, (semana || 4) - 1));
    const deltaT = tempC - TINYML_MODEL.tempAlvo[idx];
    const xBruto = [deltaT, urPct, nh3Ppm, co2Ppm];
    const xNorm = [0, 0, 0, 0];
    for (let j = 0; j < 4; j++) {
      xNorm[j] = (xBruto[j] - TINYML_MODEL.media[j]) / TINYML_MODEL.std[j];
    }

    const oculta = [0, 0, 0, 0, 0, 0, 0, 0];
    for (let i = 0; i < 8; i++) {
      let soma = TINYML_MODEL.b1[i];
      for (let j = 0; j < 4; j++) {
        soma += TINYML_MODEL.W1[i][j] * xNorm[j];
      }
      oculta[i] = soma > 0 ? soma : 0;
    }

    const logits = [0, 0, 0];
    let maxLogit = -1e30;
    for (let k = 0; k < 3; k++) {
      let soma = TINYML_MODEL.b2[k];
      for (let i = 0; i < 8; i++) {
        soma += TINYML_MODEL.W2[k][i] * oculta[i];
      }
      logits[k] = soma;
      if (soma > maxLogit) maxLogit = soma;
    }

    const exps = [0, 0, 0];
    let somaExp = 0;
    for (let k = 0; k < 3; k++) {
      exps[k] = Math.exp(logits[k] - maxLogit);
      somaExp += exps[k];
    }

    const probs = exps.map((e) => (somaExp > 0 ? e / somaExp : 1 / 3));
    let classe = 0;
    for (let k = 1; k < 3; k++) {
      if (probs[k] > probs[classe]) classe = k;
    }

    return {
      classe,
      nome: TINYML_MODEL.nomes[classe],
      codigo: TINYML_MODEL.codigos[classe],
      probs,
      confianca: probs[classe],
      deltaT,
      xNorm,
      oculta
    };
  }

  // --------------------------------------------------------------------------
  // 3. ESTADO DA SIMULAÇÃO E MODELO FÍSICO-ZOOTÉCNICO (SINTÉTICO 24H)
  // --------------------------------------------------------------------------

  const state = {
    semana: 4,
    estacao: "verao",
    perturbacao: "normal",
    hora: 14,
    playing: false,
    timerId: null,
    series24h: [],
    logs: [],
    sim42Estacao: "verao",
    selectedZoneId: "no03"
  };

  function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
  }

  function calcITU(t, ur) {
    return 0.8 * t + (ur / 100.0) * (t - 14.4) + 46.4;
  }

  function isFotoperiodoAtivo(hora, fotoHoras) {
    const hIni = 5;
    const hFim = (hIni + fotoHoras) % 24;
    if (fotoHoras >= 24) return true;
    if (hIni < hFim) return hora >= hIni && hora < hFim;
    return hora >= hIni || hora < hFim;
  }

  function avaliarControleESP32(leitura, sp, perturbacao) {
    if (perturbacao === "falha_bme") {
      return {
        estado: "FAIL_SAFE",
        severity: "crit",
        ventMin: true,
        ventMinModo: "EMERGÊNCIA CONTÍNUA (modo Fail-Safe)",
        pwmPct: 60,
        nebulizacao: false,
        nebMotivo: "Bloqueada em modo FAIL-SAFE",
        iluminacao: isFotoperiodoAtivo(leitura.hora, sp.fotoH),
        aquecimento: false,
        aquecMotivo: "Desligado por segurança (falha BME280)",
        sirene: true,
        nobreak: false,
        motivoEstado: "3 falhas consecutivas do BME280 — ventilação segura travada em 60% PWM e aquecimento cortado."
      };
    }

    const emNobreak = perturbacao === "queda_energia";
    const fotoAtivo = isFotoperiodoAtivo(leitura.hora, sp.fotoH);
    let estado = "CONFORTO";
    let severity = "ok";
    let motivoEstado = "Variáveis dentro da zona de termoneutralidade e limites de gases.";

    const critTerm = leitura.itu >= sp.ituCr || leitura.t >= sp.tMax + 2.5;
    const critGas = leitura.nh3 >= sp.nh3Cr || leitura.co2 >= sp.co2Cr;
    const alTerm = leitura.itu >= sp.ituAl || leitura.t > sp.tMax || leitura.t < sp.tMin;
    const alGas = leitura.nh3 >= sp.nh3Al || leitura.co2 >= sp.co2Al;

    if (critTerm) {
      estado = "CRITICO_TERMICO";
      severity = "crit";
      motivoEstado = `Estresse térmico crítico (ITU ${leitura.itu.toFixed(1)} ≥ ${sp.ituCr} ou T ${leitura.t.toFixed(1)} °C). Exaustão máxima acionada.`;
    } else if (critGas) {
      estado = "CRITICO_GAS";
      severity = "crit";
      motivoEstado = `Qualidade do ar crítica (NH₃ ${leitura.nh3.toFixed(1)} ppm ou CO₂ ${Math.round(leitura.co2)} ppm). Renovação máxima ativa.`;
    } else if (alTerm) {
      estado = "ALERTA_TERMICO";
      severity = "warn";
      motivoEstado = leitura.t < sp.tMin
        ? `Temperatura abaixo do alvo (${leitura.t.toFixed(1)} < ${sp.tMin.toFixed(1)} °C). Aquecimento auxiliar acionado.`
        : `Acima da meta térmica (T ${leitura.t.toFixed(1)} °C / ITU ${leitura.itu.toFixed(1)}). Modulação PWM escalonada.`;
    } else if (alGas) {
      estado = "ALERTA_GAS";
      severity = "warn";
      motivoEstado = `Gases em nível de alerta (NH₃ ${leitura.nh3.toFixed(1)} ppm / CO₂ ${Math.round(leitura.co2)} ppm). Ventilação mínima elevada.`;
    }

    let pwmPct = 0;
    if (critTerm || critGas) {
      pwmPct = 100;
    } else if (leitura.t > sp.tMax) {
      const exc = leitura.t - sp.tMax;
      pwmPct = Math.round(clamp(35 + exc * 22, 35, 95));
    } else if (alGas) {
      pwmPct = 55;
    } else if (leitura.t >= sp.tAlvo) {
      pwmPct = 35;
    } else {
      pwmPct = 0;
    }

    const ventMin = true;
    const ventMinModo = pwmPct >= 55 ? "CONTÍNUA (demanda térmica/gás)" : `CÍCLICA (${sp.vminOn}s ON / ${sp.vminC - sp.vminOn}s OFF)`;

    let nebulizacao = false;
    let nebMotivo = "Aguardando demanda térmica (T ≤ T_max + 1 °C)";
    if (!sp.nebOk) {
      nebMotivo = `Bloqueada na ${sp.semana}ª semana (risco de hipotermia em pintainhos)`;
    } else if (leitura.ur >= 80.0) {
      nebMotivo = `BLOQUEADA por trava higrométrica (UR ${leitura.ur.toFixed(1)}% ≥ 80% — eficiência evaporativa nula)`;
    } else if (leitura.t >= sp.tMax + 1.0 || leitura.itu >= sp.ituAl) {
      nebulizacao = true;
      nebMotivo = "PULSADA ATIVA (20 s ON / 40 s OFF para evitar molhamento da cama)";
    }

    let aquecimento = false;
    let aquecMotivo = "Inativo (temperatura adequada)";
    if (leitura.t >= 36.0) {
      aquecMotivo = "Corte de software ativo (T ≥ 36 °C • Termostato bimetálico 38 °C em série)";
    } else if (leitura.t < sp.tMin) {
      aquecimento = true;
      aquecMotivo = `ATIVO (T ${leitura.t.toFixed(1)} °C < T_min ${sp.tMin.toFixed(1)} °C • histerese 0,8 °C)`;
    }

    const sirene = critTerm || critGas || emNobreak;
    if (emNobreak) {
      estado = "NOBREAK_ALERTA";
      severity = "crit";
      motivoEstado = "Queda da rede Copel detectada! Gateway + Nó 4 em Nobreak 600 VA, Sirene 120 dB ligada e alerta LoRa 915 MHz enviado à sede.";
    }

    return {
      estado,
      severity,
      ventMin,
      ventMinModo,
      pwmPct: emNobreak ? 0 : pwmPct,
      nebulizacao: emNobreak ? false : nebulizacao,
      nebMotivo: emNobreak ? "Sem alimentação de potência (rede AC caída)" : nebMotivo,
      iluminacao: emNobreak ? false : fotoAtivo,
      aquecimento: emNobreak ? false : aquecimento,
      aquecMotivo: emNobreak ? "Sem alimentação de potência (rede AC caída)" : aquecMotivo,
      sirene,
      nobreak: emNobreak,
      motivoEstado
    };
  }

  function gerarSerie24h() {
    const sp = SETPOINTS_SEMANA[state.semana];
    const est = ESTACOES_OESTE_PR[state.estacao];
    const series = [];

    for (let h = 0; h < 24; h++) {
      const ondaDiurna = Math.sin(((h - 9) / 24) * Math.PI * 2);
      const tExt = (est.tExtMin + est.tExtMax) / 2 + ((est.tExtMax - est.tExtMin) / 2) * ondaDiurna;

      let tInt = sp.tAlvo + (tExt - sp.tAlvo) * (state.estacao === "verao" ? 0.14 : 0.16) + Math.sin(h * 1.3) * 0.2;
      let ur = est.urBase - est.urAmp * ondaDiurna + (state.semana >= 5 ? 3.5 : 0);
      let nh3 = (6.8 + state.semana * 1.35) * est.nh3Fator + (ondaDiurna < 0 ? 2.4 : -0.8) + Math.cos(h * 0.9) * 0.5;
      let co2 = est.co2Base + state.semana * 110 + (ondaDiurna < 0 ? 320 : -140) + Math.sin(h * 0.7) * 55;

      if (state.perturbacao === "onda_calor") {
        const pesoCalor = h >= 11 && h <= 18 ? 1.0 : 0.45;
        tInt += 7.5 * pesoCalor;
        ur = pesoCalor >= 1.0 ? clamp(Math.max(82.5, ur + 25), 82.0, 88.0) : clamp(ur + 12, 55, 84);
      } else if (state.perturbacao === "pico_gases") {
        const pesoGas = h <= 9 || h >= 20 ? 1.0 : 0.85;
        nh3 += 18.5 * pesoGas;
        co2 += 1550 * pesoGas;
      }

      tInt = +clamp(tInt, 14.0, 41.5).toFixed(1);
      ur = +clamp(ur, 38.0, 92.0).toFixed(1);
      nh3 = +clamp(nh3, 2.5, 48.0).toFixed(1);
      co2 = Math.round(clamp(co2, 550, 4600));
      const itu = +calcITU(tInt, ur).toFixed(1);

      const fotoAtivo = isFotoperiodoAtivo(h, sp.fotoH);
      const lux = fotoAtivo ? +(sp.lux + Math.sin(h) * 1.2).toFixed(1) : 0.4;
      const tCama = +(tInt + 1.4 + state.semana * 0.2).toFixed(1);
      const siloPct = +clamp(76 - h * 0.85, 16, 95).toFixed(1);
      const siloDistCm = +(35 + (1 - siloPct / 100) * (320 - 35)).toFixed(1);
      const vazaoLmin = +(sp.aguaBaseLmin * (fotoAtivo ? 1.15 : 0.35) * (tInt > sp.tMax ? 1.25 : 1.0)).toFixed(2);
      const nh3SemComp = +(nh3 * (1 + (tInt - 20) * 0.022 + (ur - 65) * 0.011)).toFixed(1);

      const ponto = {
        hora: h,
        t: tInt,
        tExt: +tExt.toFixed(1),
        ur,
        itu,
        nh3,
        nh3SemComp,
        co2,
        lux,
        tCama,
        pressao: +(est.pressaoHpa + Math.cos(h * 0.3) * 0.8).toFixed(1),
        siloPct,
        siloDistCm,
        vazaoLmin,
        pesoAveG: sp.pesoAveG
      };
      ponto.controle = avaliarControleESP32(ponto, sp, state.perturbacao);
      ponto.tinyml = tinymlClassificar(ponto.t, ponto.ur, ponto.nh3, ponto.co2, state.semana);
      series.push(ponto);
    }

    state.series24h = series;
  }

  // --------------------------------------------------------------------------
  // 4. RENDERIZAÇÃO DA ABA 1 — TELEMETRIA, TINYML LIVE, GRÁFICOS E ATUADORES
  // --------------------------------------------------------------------------

  function kpiCardHTML(label, sensor, value, meta, statusClass) {
    return `
      <div class="kpi-card ${statusClass || ""}">
        <div class="kpi-top">
          <span class="kpi-label">${label}</span>
          <span class="kpi-sensor">${sensor}</span>
        </div>
        <div class="kpi-value">${value}</div>
        <div class="kpi-meta">${meta}</div>
      </div>
    `;
  }

  function renderProbBarsHTML(probs) {
    return TINYML_MODEL.nomes.map((nome, idx) => {
      const pct = probs[idx] * 100;
      return `
        <div class="prob-row">
          <div class="prob-head">
            <span><strong>Classe ${idx} — ${nome}</strong></span>
            <span class="mono">${pct.toFixed(2).replace(".", ",")}%</span>
          </div>
          <div class="progress-track">
            <div class="progress-fill ${TINYML_MODEL.fills[idx]}" style="width:${pct.toFixed(2)}%"></div>
          </div>
        </div>
      `;
    }).join("");
  }

  function renderTelemetry() {
    const sp = SETPOINTS_SEMANA[state.semana];
    const p = state.series24h[state.hora];
    const c = p.controle;
    const tml = p.tinyml;
    const falhaBme = state.perturbacao === "falha_bme";

    // Header badges
    const badgeGlobal = document.getElementById("globalStateBadge");
    badgeGlobal.className = "badge " + (c.severity === "ok" ? "badge-ok" : c.severity === "warn" ? "badge-warn" : "badge-crit");
    badgeGlobal.innerHTML = `<span class="dot-pulse"></span> ${c.estado.replace(/_/g, " ")}`;

    const badgeTml = document.getElementById("globalTinyMlBadge");
    if (falhaBme) {
      badgeTml.className = "badge badge-crit";
      badgeTml.textContent = "TinyML: SUSPENSO (FAIL-SAFE)";
    } else {
      badgeTml.className = "badge " + TINYML_MODEL.badges[tml.classe];
      badgeTml.textContent = `TinyML: ${tml.nome} (${(tml.confianca * 100).toFixed(1).replace(".", ",")}%)`;
    }

    const hStr = String(state.hora).padStart(2, "0") + ":00";
    document.getElementById("simClockBadge").textContent = `Hora simulada: ${hStr} • ${state.semana}ª Semana`;
    document.getElementById("lblHora").textContent = hStr;
    document.getElementById("badgeSetTemp").textContent = `Meta: ${sp.tMin.toFixed(1)}–${sp.tMax.toFixed(1)} °C`;
    document.getElementById("badgeSetGas").textContent = `Alerta: ${sp.nh3Al} ppm NH₃ / ${sp.co2Al} ppm CO₂`;
    document.getElementById("badgeSetpointSummary").textContent = `Fotoperíodo: ${sp.fotoH}h/dia • Vent. mín.: ${sp.vminOn}s/${sp.vminC}s`;

    // Status individuais dos KPIs
    const stTemp = falhaBme ? "state-crit" : (p.t >= sp.tMax + 2.5 ? "state-crit" : (p.t > sp.tMax || p.t < sp.tMin ? "state-warn" : "state-ok"));
    const stUr = falhaBme ? "state-crit" : (p.ur >= 80 ? "state-warn" : (p.ur < sp.urMin || p.ur > sp.urMax ? "state-warn" : "state-ok"));
    const stItu = falhaBme ? "state-crit" : (p.itu >= sp.ituCr ? "state-crit" : (p.itu >= sp.ituAl ? "state-warn" : "state-ok"));
    const stNh3 = p.nh3 >= sp.nh3Cr ? "state-crit" : (p.nh3 >= sp.nh3Al ? "state-warn" : "state-ok");
    const stCo2 = p.co2 >= sp.co2Cr ? "state-crit" : (p.co2 >= sp.co2Al ? "state-warn" : "state-ok");
    const stSilo = p.siloPct <= 20 ? "state-warn" : "state-ok";

    const ituTexto = falhaBme ? "Leitura inválida (NaN)" : (p.itu >= sp.ituCr ? `CRÍTICO (≥ ${sp.ituCr})` : (p.itu >= sp.ituAl ? `Alerta térmico (≥ ${sp.ituAl})` : `Zona de conforto (< ${sp.ituAl})`));

    document.getElementById("kpiGrid").innerHTML = [
      kpiCardHTML("Temperatura do Ar", "BME280 Cal.", falhaBme ? "ERRO / NaN" : `${p.t.toFixed(1)} °C`, `Meta ${state.semana}ª sem.: ${sp.tMin.toFixed(1)}–${sp.tMax.toFixed(1)} °C • Ext.: ${p.tExt.toFixed(1)} °C`, stTemp),
      kpiCardHTML("Umidade Relativa", "BME280 Cal.", falhaBme ? "ERRO / NaN" : `${p.ur.toFixed(1)} %`, p.ur >= 80 && !falhaBme ? "⚠ ≥ 80%: nebulização bloqueada" : `Ideal: ${sp.urMin}–${sp.urMax}% • P: ${p.pressao} hPa`, stUr),
      kpiCardHTML("ITU (Thom, 1959)", "Calculado", falhaBme ? "—" : p.itu.toFixed(1), ituTexto, stItu),
      kpiCardHTML("Amônia (NH₃)", "MQ-135/137 Comp.", `${p.nh3.toFixed(1)} ppm`, `Sem comp. T/UR leria ~${p.nh3SemComp.toFixed(1)} ppm • Alerta ≥ ${sp.nh3Al}`, stNh3),
      kpiCardHTML("Dióxido de Carbono", "MH-Z19B NDIR", `${p.co2} ppm`, `Vent. mín. ≥ ${sp.co2Al} ppm • Crítico ≥ ${sp.co2Cr} ppm`, stCo2),
      kpiCardHTML("Luminosidade", "BH1750 I2C", `${p.lux.toFixed(1)} lux`, `Alvo: ${sp.lux} lux • Fotoperíodo ${sp.fotoH}h/dia (05h+)`, "state-ok"),
      kpiCardHTML("Temp. Cama / TGN", "DS18B20 IP68", `${p.tCama.toFixed(1)} °C`, `ΔT cama-ar: +${(p.tCama - p.t).toFixed(1)} °C (monitora fermentação)`, "state-ok"),
      kpiCardHTML("Nível Silo Ração", "JSN-SR04T v(T)", `${p.siloPct.toFixed(0)} %`, `Dist. compensada: ${p.siloDistCm.toFixed(0)} cm • Alerta < 20%`, stSilo),
      kpiCardHTML("Água &amp; Peso Médio", "YF-S201 / HX711", `${p.vazaoLmin.toFixed(1)} L/min`, `Consumo ~${Math.round(p.vazaoLmin * 60)} L/h • Peso ref.: ${p.pesoAveG} g`, "state-ok")
    ].join("");

    // Bloco TinyML ao vivo na Aba 1
    const livePill = document.getElementById("liveTinyMlClassPill");
    const liveInBadge = document.getElementById("liveTinyMlInputsBadge");
    if (falhaBme) {
      livePill.className = "badge badge-crit";
      livePill.textContent = "INFERÊNCIA SUSPENSA (FAIL-SAFE)";
      liveInBadge.textContent = "BME280 inválido — regras determinísticas têm soberania absoluta";
      document.getElementById("liveTinyMlProbs").innerHTML = renderProbBarsHTML([0, 0, 1]);
      document.getElementById("liveTinyMlCrossCheck").innerHTML = `
        <div class="actuator-row"><span class="actuator-name">Arquitetura Híbrida de Segurança (Doc 11)</span><span class="pill pill-crit">Soberania Fail-Safe</span></div>
        <div class="actuator-detail">Quando há falha de sensor (<code>BME280 NaN</code>), o firmware ignora a inferência TinyML e aciona imediatamente a proteção determinística (60% PWM, aquecimento/nebulização cortados).</div>
      `;
    } else {
      livePill.className = "badge " + TINYML_MODEL.badges[tml.classe];
      livePill.textContent = `${tml.nome} (${(tml.confianca * 100).toFixed(1).replace(".", ",")}%)`;
      liveInBadge.textContent = `ΔT=${tml.deltaT >= 0 ? "+" : ""}${tml.deltaT.toFixed(1)} °C • UR=${p.ur.toFixed(1)}% • NH₃=${p.nh3.toFixed(1)} ppm • CO₂=${p.co2} ppm`;
      document.getElementById("liveTinyMlProbs").innerHTML = renderProbBarsHTML(tml.probs);

      const sevMap = { ok: 0, warn: 1, crit: 2 };
      const detNivel = sevMap[c.severity];
      const concordam = detNivel === tml.classe;
      const textoCruz = concordam
        ? `<strong>Convergência total:</strong> tanto a máquina de estados determinística (<code>${c.estado}</code>) quanto o classificador neural MLP 4–8–3 (<code>${tml.codigo}</code>) apontam o mesmo grau de severidade.`
        : `<strong>Sinal antecipatório / complementar:</strong> a máquina de estados está em <code>${c.estado}</code> enquanto o TinyML indica <code>${tml.codigo}</code> (efeito combinado de ΔT, UR, NH₃ e CO₂). No firmware, as travas determinísticas mantêm prioridade de segurança.`;
      document.getElementById("liveTinyMlCrossCheck").innerHTML = `
        <div class="actuator-row">
          <span class="actuator-name">Cruzamento Determinístico × TinyML</span>
          <span class="pill ${concordam ? "pill-on" : "pill-accent"}">${concordam ? "CONVERGENTE" : "COMPLEMENTAR"}</span>
        </div>
        <div class="actuator-detail">${textoCruz}</div>
        <div class="actuator-detail mono">Latência ESP32 (240 MHz): ~12–25 µs • 56 MACs • 0 B heap</div>
      `;
    }

    // Atuadores
    const vfdVolts = (c.pwmPct / 10).toFixed(1);
    const pwmFillClass = c.pwmPct >= 85 ? "crit" : (c.pwmPct >= 55 ? "warn" : "");
    document.getElementById("actuatorList").innerHTML = `
      <li class="actuator-item">
        <div class="actuator-row">
          <span class="actuator-name">Estado da Máquina de Controle (ESP32)</span>
          <span class="pill ${c.severity === "ok" ? "pill-on" : c.severity === "warn" ? "pill-warn" : "pill-crit"}">${c.estado}</span>
        </div>
        <div class="actuator-detail">${c.motivoEstado}</div>
      </li>
      <li class="actuator-item">
        <div class="actuator-row">
          <span class="actuator-name">Exaustor Gradual (GPIO25 • PWM LEDC 25 kHz)</span>
          <span class="pill ${c.pwmPct > 0 ? "pill-accent" : "pill-off"}">${c.pwmPct}% PWM (${vfdVolts} V VFD)</span>
        </div>
        <div class="progress-track"><div class="progress-fill ${pwmFillClass}" style="width:${c.pwmPct}%"></div></div>
        <div class="actuator-detail">Saída 0–10 V isolada para inversor VFD trifásico (economia −27% a −60% energia no Ciclo 12) ou MOSFET IRLZ44N.</div>
      </li>
      <li class="actuator-item">
        <div class="actuator-row">
          <span class="actuator-name">Ventilação Mínima — Relé CH1 (GPIO26)</span>
          <span class="pill ${c.ventMin ? "pill-on" : "pill-off"}">${c.ventMin ? "ATIVO" : "DESLIGADO"}</span>
        </div>
        <div class="actuator-detail">${c.ventMinModo}</div>
      </li>
      <li class="actuator-item">
        <div class="actuator-row">
          <span class="actuator-name">Nebulização Evaporativa — Relé CH2 (GPIO27)</span>
          <span class="pill ${c.nebulizacao ? "pill-on" : (p.ur >= 80 || !sp.nebOk ? "pill-warn" : "pill-off")}">${c.nebulizacao ? "PULSADO ON" : "BLOQ. / OFF"}</span>
        </div>
        <div class="actuator-detail">${c.nebMotivo}</div>
      </li>
      <li class="actuator-item">
        <div class="actuator-row">
          <span class="actuator-name">Iluminação Artificial — Relé CH3 (GPIO14)</span>
          <span class="pill ${c.iluminacao ? "pill-on" : "pill-off"}">${c.iluminacao ? "LIGADA" : "ESCURO (DESCANSO)"}</span>
        </div>
        <div class="actuator-detail">Programa da ${state.semana}ª semana: ${sp.fotoH} h de luz / ${24 - sp.fotoH} h de escuro (início às 05:00).</div>
      </li>
      <li class="actuator-item">
        <div class="actuator-row">
          <span class="actuator-name">Aquecimento Auxiliar — Relé CH4 (GPIO33)</span>
          <span class="pill ${c.aquecimento ? "pill-warn" : "pill-off"}">${c.aquecimento ? "AQUECENDO" : "DESLIGADO"}</span>
        </div>
        <div class="actuator-detail">${c.aquecMotivo}</div>
      </li>
      <li class="actuator-item">
        <div class="actuator-row">
          <span class="actuator-name">Contingência Rural (Sirene 120 dB + Nobreak 600 VA + LoRa)</span>
          <span class="pill ${c.sirene ? "pill-crit" : "pill-off"}">${c.sirene ? "ALARME ATIVO" : "STANDBY OK"}</span>
        </div>
        <div class="actuator-detail">${c.nobreak ? "Alimentação por bateria (autonomia ~45–90 min) • Alerta enviado à sede em 915 MHz AU915." : "Rede elétrica normal • Gateway LoRa 915 MHz e buffer MicroSD operacionais."}</div>
      </li>
    `;

    // Payload JSON alinhado ao contrato iot/schema-telemetria.json (Ciclo 13) + TinyML (Ciclo 11)
    const payload = {
      node_id: "NO-03-ZONA2",
      galpao: "GALPAO-01-MEDIANEIRA",
      fw: "2.0.0-ciclo15",
      simulado: true,
      hora_sim: hStr,
      semana: state.semana,
      estado: c.estado,
      sensores: {
        temp_c: falhaBme ? null : p.t,
        ur_pct: falhaBme ? null : p.ur,
        pressao_hpa: falhaBme ? null : p.pressao,
        itu: falhaBme ? null : p.itu,
        nh3_ppm: p.nh3,
        co2_ppm: p.co2,
        lux: p.lux,
        temp_cama_c: p.tCama,
        silo_pct: p.siloPct,
        agua_lmin: p.vazaoLmin
      },
      tinyml: falhaBme ? null : {
        modelo: "MLP-4-8-3",
        classe_id: tml.classe,
        classe: tml.codigo,
        confianca: +tml.confianca.toFixed(4),
        delta_t_c: +tml.deltaT.toFixed(2),
        probs: tml.probs.map((v) => +v.toFixed(4))
      },
      atuadores: {
        vent_min: c.ventMin,
        exaustor_pwm_pct: c.pwmPct,
        nebulizacao: c.nebulizacao,
        iluminacao: c.iluminacao,
        aquecimento: c.aquecimento,
        sirene_alarme: c.sirene
      }
    };
    document.getElementById("mqttPayloadPre").textContent = JSON.stringify(payload, null, 2);

    registrarEventoSeNovo(hStr, c, falhaBme ? null : tml);
    renderCharts();
    renderFloorZoneDetail();
  }

  function registrarEventoSeNovo(hStr, c, tml) {
    const tmlTag = tml ? ` | TinyML:${tml.codigo}` : "";
    const assinatura = `${state.semana}|${state.estacao}|${state.perturbacao}|${hStr}|${c.estado}${tmlTag}`;
    if (state.logs.length > 0 && state.logs[0].sig === assinatura) return;
    state.logs.unshift({
      sig: assinatura,
      hora: hStr,
      estado: c.estado,
      severity: c.severity,
      msg: c.motivoEstado + (tml ? ` (TinyML: ${tml.nome} ${(tml.confianca * 100).toFixed(0)}%)` : "")
    });
    if (state.logs.length > 12) state.logs.pop();

    const listEl = document.getElementById("eventLogList");
    listEl.innerHTML = state.logs.map((ev) => `
      <li class="log-entry sev-${ev.severity}">
        <span><strong>[${ev.hora} • ${ev.estado}]</strong> ${ev.msg}</span>
      </li>
    `).join("");
    document.getElementById("logCountBadge").textContent = `${state.logs.length} eventos`;
  }

  // --------------------------------------------------------------------------
  // 5. GRÁFICOS VETORIAIS SVG NATIVOS (24H) COM TOOLTIP INTERATIVO
  // --------------------------------------------------------------------------

  function buildLinePath(pts) {
    return pts.map((pt, idx) => `${idx === 0 ? "M" : "L"}${pt.x.toFixed(1)},${pt.y.toFixed(1)}`).join(" ");
  }

  function renderCharts() {
    renderThermalChart();
    renderGasChart();
  }

  function renderThermalChart() {
    const svg = document.getElementById("chartThermal");
    const sp = SETPOINTS_SEMANA[state.semana];
    const s = state.series24h;
    const W = 620, H = 270;
    const padL = 44, padR = 44, padT = 18, padB = 30;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const xOf = (h) => padL + (h / 23) * plotW;
    const yTemp = (t) => padT + plotH - ((clamp(t, 10, 44) - 10) / 34) * plotH;
    const yPct = (v) => padT + plotH - ((clamp(v, 30, 100) - 30) / 70) * plotH;

    let grid = "";
    [15, 20, 25, 30, 35, 40].forEach((tv) => {
      const y = yTemp(tv);
      grid += `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="#203354" stroke-dasharray="3,4" />`;
      grid += `<text x="${padL - 7}" y="${(y + 4).toFixed(1)}" fill="#93a9cb" font-size="10" text-anchor="end">${tv}°</text>`;
    });
    [40, 60, 80, 100].forEach((pv) => {
      const y = yPct(pv);
      grid += `<text x="${W - padR + 7}" y="${(y + 4).toFixed(1)}" fill="#a78bfa" font-size="10" text-anchor="start">${pv}</text>`;
    });
    [0, 3, 6, 9, 12, 15, 18, 21, 23].forEach((h) => {
      const x = xOf(h);
      grid += `<text x="${x.toFixed(1)}" y="${H - 8}" fill="#93a9cb" font-size="10" text-anchor="middle">${String(h).padStart(2, "0")}h</text>`;
    });

    const yBandTop = yTemp(sp.tMax);
    const yBandBot = yTemp(sp.tMin);
    const band = `<rect x="${padL}" y="${yBandTop.toFixed(1)}" width="${plotW}" height="${Math.max(2, yBandBot - yBandTop).toFixed(1)}" fill="rgba(34,197,94,0.16)" stroke="rgba(34,197,94,0.45)" stroke-dasharray="4,3" />`;

    const pathT = buildLinePath(s.map((p) => ({ x: xOf(p.hora), y: yTemp(p.t) })));
    const pathUr = buildLinePath(s.map((p) => ({ x: xOf(p.hora), y: yPct(p.ur) })));
    const pathItu = buildLinePath(s.map((p) => ({ x: xOf(p.hora), y: yPct(p.itu) })));

    const cur = s[state.hora];
    const cx = xOf(cur.hora);

    const hits = s.map((p) => {
      const x = xOf(p.hora);
      return `<rect class="chart-hit" data-chart="thermal" data-hora="${p.hora}" x="${(x - plotW / 46).toFixed(1)}" y="${padT}" width="${(plotW / 23).toFixed(1)}" height="${plotH}" fill="transparent" style="cursor:pointer" />`;
    }).join("");

    svg.innerHTML = `
      ${grid}
      ${band}
      <line x1="${cx.toFixed(1)}" y1="${padT}" x2="${cx.toFixed(1)}" y2="${padT + plotH}" stroke="#38bdf8" stroke-width="1.5" stroke-dasharray="4,3" />
      <path d="${pathUr}" fill="none" stroke="#a78bfa" stroke-width="2" opacity="0.88" />
      <path d="${pathItu}" fill="none" stroke="#f59e0b" stroke-width="2.2" />
      <path d="${pathT}" fill="none" stroke="#38bdf8" stroke-width="2.8" />
      <circle cx="${cx.toFixed(1)}" cy="${yTemp(cur.t).toFixed(1)}" r="4.8" fill="#38bdf8" stroke="#08101d" stroke-width="2" />
      <circle cx="${cx.toFixed(1)}" cy="${yPct(cur.itu).toFixed(1)}" r="4.2" fill="#f59e0b" stroke="#08101d" stroke-width="1.8" />
      <circle cx="${cx.toFixed(1)}" cy="${yPct(cur.ur).toFixed(1)}" r="4.0" fill="#a78bfa" stroke="#08101d" stroke-width="1.8" />
      ${hits}
    `;
  }

  function renderGasChart() {
    const svg = document.getElementById("chartGas");
    const sp = SETPOINTS_SEMANA[state.semana];
    const s = state.series24h;
    const W = 620, H = 270;
    const padL = 44, padR = 44, padT = 18, padB = 30;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;

    const xOf = (h) => padL + (h / 23) * plotW;
    const yGas = (v) => padT + plotH - (clamp(v, 0, 50) / 50) * plotH;
    const yPwm = (pct) => padT + plotH - (clamp(pct, 0, 100) / 100) * plotH;

    let grid = "";
    [0, 10, 20, 30, 40, 50].forEach((gv) => {
      const y = yGas(gv);
      grid += `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="#203354" stroke-dasharray="3,4" />`;
      grid += `<text x="${padL - 7}" y="${(y + 4).toFixed(1)}" fill="#93a9cb" font-size="10" text-anchor="end">${gv}</text>`;
    });
    [0, 25, 50, 75, 100].forEach((pv) => {
      const y = yPwm(pv);
      grid += `<text x="${W - padR + 7}" y="${(y + 4).toFixed(1)}" fill="#38bdf8" font-size="10" text-anchor="start">${pv}%</text>`;
    });
    [0, 3, 6, 9, 12, 15, 18, 21, 23].forEach((h) => {
      const x = xOf(h);
      grid += `<text x="${x.toFixed(1)}" y="${H - 8}" fill="#93a9cb" font-size="10" text-anchor="middle">${String(h).padStart(2, "0")}h</text>`;
    });

    const pwmBars = s.map((p) => {
      const x = xOf(p.hora);
      const y = yPwm(p.controle.pwmPct);
      const bh = padT + plotH - y;
      return `<rect x="${(x - 7).toFixed(1)}" y="${y.toFixed(1)}" width="14" height="${Math.max(0, bh).toFixed(1)}" rx="2" fill="rgba(56,189,248,0.22)" stroke="rgba(56,189,248,0.45)" />`;
    }).join("");

    const yLimNh3 = yGas(sp.nh3Al);
    const limLine = `<line x1="${padL}" y1="${yLimNh3.toFixed(1)}" x2="${W - padR}" y2="${yLimNh3.toFixed(1)}" stroke="#f59e0b" stroke-width="1.4" stroke-dasharray="5,4" />`;

    const pathNh3 = buildLinePath(s.map((p) => ({ x: xOf(p.hora), y: yGas(p.nh3) })));
    const pathCo2 = buildLinePath(s.map((p) => ({ x: xOf(p.hora), y: yGas(p.co2 / 100) })));

    const cur = s[state.hora];
    const cx = xOf(cur.hora);

    const hits = s.map((p) => {
      const x = xOf(p.hora);
      return `<rect class="chart-hit" data-chart="gas" data-hora="${p.hora}" x="${(x - plotW / 46).toFixed(1)}" y="${padT}" width="${(plotW / 23).toFixed(1)}" height="${plotH}" fill="transparent" style="cursor:pointer" />`;
    }).join("");

    svg.innerHTML = `
      ${grid}
      ${pwmBars}
      ${limLine}
      <line x1="${cx.toFixed(1)}" y1="${padT}" x2="${cx.toFixed(1)}" y2="${padT + plotH}" stroke="#38bdf8" stroke-width="1.5" stroke-dasharray="4,3" />
      <path d="${pathCo2}" fill="none" stroke="#14b8a6" stroke-width="2.2" />
      <path d="${pathNh3}" fill="none" stroke="#ef4444" stroke-width="2.6" />
      <circle cx="${cx.toFixed(1)}" cy="${yGas(cur.nh3).toFixed(1)}" r="4.6" fill="#ef4444" stroke="#08101d" stroke-width="2" />
      <circle cx="${cx.toFixed(1)}" cy="${yGas(cur.co2 / 100).toFixed(1)}" r="4.2" fill="#14b8a6" stroke="#08101d" stroke-width="1.8" />
      ${hits}
    `;
  }

  function setupChartTooltips() {
    ["chartThermal", "chartGas"].forEach((id) => {
      const svg = document.getElementById(id);
      const box = document.getElementById(id + "Box");
      const tip = document.getElementById(id === "chartThermal" ? "tipThermal" : "tipGas");

      svg.addEventListener("mousemove", (ev) => {
        const target = ev.target;
        if (!target || !target.classList || !target.classList.contains("chart-hit")) return;
        const h = Number(target.getAttribute("data-hora"));
        const p = state.series24h[h];
        if (!p) return;
        const rect = box.getBoundingClientRect();
        const left = clamp(ev.clientX - rect.left + 12, 8, rect.width - 195);
        const top = clamp(ev.clientY - rect.top - 10, 8, rect.height - 105);
        tip.style.left = left + "px";
        tip.style.top = top + "px";
        tip.style.display = "block";
        if (id === "chartThermal") {
          tip.innerHTML = `
            <strong>${String(h).padStart(2, "0")}:00</strong><br/>
            Temp. Ar: <span class="text-accent">${p.t.toFixed(1)} °C</span><br/>
            Umidade: <span style="color:#a78bfa">${p.ur.toFixed(1)} %</span><br/>
            ITU: <span class="text-warn">${p.itu.toFixed(1)}</span><br/>
            TinyML: <strong>${p.tinyml.nome}</strong>
          `;
        } else {
          tip.innerHTML = `
            <strong>${String(h).padStart(2, "0")}:00</strong><br/>
            NH₃: <span class="text-crit">${p.nh3.toFixed(1)} ppm</span><br/>
            CO₂: <span style="color:#14b8a6">${p.co2} ppm</span><br/>
            Exaustor PWM: <span class="text-accent">${p.controle.pwmPct}%</span>
          `;
        }
      });

      svg.addEventListener("mouseleave", () => {
        tip.style.display = "none";
      });

      svg.addEventListener("click", (ev) => {
        const target = ev.target;
        if (!target || !target.classList || !target.classList.contains("chart-hit")) return;
        const h = Number(target.getAttribute("data-hora"));
        state.hora = h;
        document.getElementById("rngHora").value = String(h);
        renderTelemetry();
      });
    });
  }

  // --------------------------------------------------------------------------
  // 6. ABA 2 — LABORATÓRIO INTERATIVO TINYML MLP 4-8-3 (CICLO 11)
  // --------------------------------------------------------------------------

  function updateTinyMlSandbox() {
    const sem = Number(document.getElementById("tmlSemana").value);
    const t = Number(document.getElementById("tmlTemp").value);
    const ur = Number(document.getElementById("tmlUr").value);
    const nh3 = Number(document.getElementById("tmlNh3").value);
    const co2 = Number(document.getElementById("tmlCo2").value);

    const res = tinymlClassificar(t, ur, nh3, co2, sem);
    document.getElementById("lblTmlTemp").textContent = `${t.toFixed(1).replace(".", ",")} °C`;
    document.getElementById("lblTmlDt").textContent = `ΔT ${res.deltaT >= 0 ? "+" : ""}${res.deltaT.toFixed(1).replace(".", ",")} °C`;
    document.getElementById("lblTmlUr").textContent = `${ur.toFixed(1).replace(".", ",")} %`;
    document.getElementById("lblTmlNh3").textContent = `${nh3.toFixed(1).replace(".", ",")} ppm`;
    document.getElementById("lblTmlCo2").textContent = `${co2} ppm`;

    const badge = document.getElementById("tmlPredBadge");
    badge.className = "pill " + TINYML_MODEL.pills[res.classe];
    badge.textContent = `${res.nome} • ${(res.confianca * 100).toFixed(2).replace(".", ",")}%`;

    document.getElementById("tmlSandboxProbs").innerHTML = renderProbBarsHTML(res.probs);
    document.getElementById("tmlZscoreText").textContent =
      `Z-score = [ΔT:${res.xNorm[0].toFixed(2)}, UR:${res.xNorm[1].toFixed(2)}, NH₃:${res.xNorm[2].toFixed(2)}, CO₂:${res.xNorm[3].toFixed(2)}]`;

    document.getElementById("tmlNeuronsGrid").innerHTML = res.oculta.map((val, idx) => `
      <div class="neuron-chip ${val > 0 ? "active-relu" : ""}">
        <span class="mono">H${idx}</span>
        <strong class="mono">${val.toFixed(2)}</strong>
      </div>
    `).join("");
  }

  function renderTinyMlTabStatic() {
    document.getElementById("tinymlPresetRow").innerHTML = TINYML_PRESETS.map((pr, idx) => `
      <button class="btn btn-sm btn-tml-preset" data-preset="${idx}">${pr.label}</button>
    `).join("");

    document.getElementById("tmlWeekBars").innerHTML = TINYML_WEEK_ACC.map((w) => `
      <div class="bar-row">
        <div class="bar-label">
          <span>${w.sem}</span>
          <span class="mono"><strong>${w.acc.toFixed(2).replace(".", ",")}%</strong> (${w.acertos}/120)</span>
        </div>
        <div class="progress-track">
          <div class="progress-fill ok" style="width:${w.acc.toFixed(1)}%"></div>
        </div>
      </div>
    `).join("");
  }

  // --------------------------------------------------------------------------
  // 7. ABA 3 — SIMULAÇÃO DINÂMICA 42 DIAS AC vs. ANC (CICLO 12)
  // --------------------------------------------------------------------------

  function renderSim42Tab() {
    const est = state.sim42Estacao;
    const d = SIM42_DATA[est];
    const estNome = est === "verao" ? "Verão (Köppen Cfa)" : "Inverno (mPa / Cfa)";

    document.getElementById("btnSimVerao").classList.toggle("active-toggle", est === "verao");
    document.getElementById("btnSimInverno").classList.toggle("active-toggle", est === "inverno");

    document.getElementById("sim42KpiGrid").innerHTML = d.kpis.map((k) =>
      kpiCardHTML(k.label, k.tag, k.val, k.meta, k.tone)
    ).join("");

    document.getElementById("sim42ChartComfortTitle").textContent = `Conforto Térmico Semanal (% Horas) — ${estNome}`;
    document.getElementById("sim42ChartEnergyTitle").textContent = `Energia de Ventilação Semanal (kWh) — ${estNome}`;
    document.getElementById("sim42TableTitle").textContent = `Testes Estatísticos Pareados Diários (n = 42 dias) — ${d.titulo}`;

    renderSim42ComfortChart(d.semanas);
    renderSim42EnergyChart(d.semanas);

    document.getElementById("sim42StatsBody").innerHTML = d.stats.map((r) => `
      <tr>
        <td><strong>${r.ind}</strong></td>
        <td class="num text-ok"><strong>${r.ac}</strong></td>
        <td class="num">${r.ref}</td>
        <td class="num text-accent"><strong>${r.delta}</strong></td>
        <td class="num mono">${r.t}</td>
        <td class="num mono">${r.p}</td>
      </tr>
    `).join("");
  }

  function renderSim42ComfortChart(semanas) {
    const svg = document.getElementById("chartSim42Comfort");
    const W = 620, H = 260;
    const padL = 44, padR = 20, padT = 20, padB = 34;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const yOf = (pct) => padT + plotH - (clamp(pct, 0, 100) / 100) * plotH;

    let out = "";
    [0, 25, 50, 75, 100].forEach((v) => {
      const y = yOf(v);
      out += `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="#203354" stroke-dasharray="3,4" />`;
      out += `<text x="${padL - 7}" y="${(y + 4).toFixed(1)}" fill="#93a9cb" font-size="10" text-anchor="end">${v}%</text>`;
    });

    const grpW = plotW / semanas.length;
    const barW = 24;
    semanas.forEach((s, idx) => {
      const cx = padL + idx * grpW + grpW / 2;
      const yAc = yOf(s.acConf);
      const yAnc = yOf(s.ancConf);
      out += `<rect x="${(cx - barW - 2).toFixed(1)}" y="${yAc.toFixed(1)}" width="${barW}" height="${Math.max(1, padT + plotH - yAc).toFixed(1)}" rx="3" fill="#22c55e" />`;
      out += `<text x="${(cx - barW / 2 - 2).toFixed(1)}" y="${(yAc - 5).toFixed(1)}" fill="#86efac" font-size="9.5" text-anchor="middle">${s.acConf.toFixed(0)}%</text>`;
      out += `<rect x="${(cx + 2).toFixed(1)}" y="${yAnc.toFixed(1)}" width="${barW}" height="${Math.max(1, padT + plotH - yAnc).toFixed(1)}" rx="3" fill="#f59e0b" opacity="0.88" />`;
      out += `<text x="${(cx + barW / 2 + 2).toFixed(1)}" y="${(yAnc - 5).toFixed(1)}" fill="#fcd34d" font-size="9.5" text-anchor="middle">${s.ancConf.toFixed(0)}%</text>`;
      out += `<text x="${cx.toFixed(1)}" y="${H - 10}" fill="#e8effa" font-size="11" font-weight="600" text-anchor="middle">${s.sem}</text>`;
    });

    svg.innerHTML = out;
  }

  function renderSim42EnergyChart(semanas) {
    const svg = document.getElementById("chartSim42Energy");
    const W = 620, H = 260;
    const padL = 48, padR = 20, padT = 20, padB = 34;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const maxV = Math.max(400, ...semanas.map((s) => Math.max(s.acKwh, s.onoffKwh, s.ancKwh))) * 1.12;
    const yOf = (v) => padT + plotH - (clamp(v, 0, maxV) / maxV) * plotH;

    let out = "";
    for (let step = 0; step <= 4; step++) {
      const val = (maxV / 4) * step;
      const y = yOf(val);
      out += `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="#203354" stroke-dasharray="3,4" />`;
      out += `<text x="${padL - 7}" y="${(y + 4).toFixed(1)}" fill="#93a9cb" font-size="10" text-anchor="end">${Math.round(val)}</text>`;
    }

    const grpW = plotW / semanas.length;
    const barW = 17;
    semanas.forEach((s, idx) => {
      const cx = padL + idx * grpW + grpW / 2;
      const bars = [
        { val: s.acKwh, x: cx - barW * 1.5 - 2, color: "#38bdf8" },
        { val: s.onoffKwh, x: cx - barW / 2, color: "#a78bfa" },
        { val: s.ancKwh, x: cx + barW / 2 + 2, color: "#64748b" }
      ];
      bars.forEach((b) => {
        const y = yOf(b.val);
        out += `<rect x="${b.x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW}" height="${Math.max(1, padT + plotH - y).toFixed(1)}" rx="2.5" fill="${b.color}" />`;
      });
      out += `<text x="${cx.toFixed(1)}" y="${H - 10}" fill="#e8effa" font-size="11" font-weight="600" text-anchor="middle">${s.sem}</text>`;
    });

    svg.innerHTML = out;
  }

  // --------------------------------------------------------------------------
  // 8. ABA 4 — PLANTA BAIXA INTERATIVA (100 m × 12 m) & CIRCUITOS SVG
  // --------------------------------------------------------------------------

  function renderFloorZoneButtons() {
    document.getElementById("floorZoneButtons").innerHTML = FLOOR_ZONES.map((z) => `
      <button class="btn btn-sm btn-floor-zone ${z.id === state.selectedZoneId ? "active-toggle" : ""}" data-zone="${z.id}">${z.label}</button>
    `).join("");
  }

  function renderFloorZoneDetail() {
    const z = FLOOR_ZONES.find((item) => item.id === state.selectedZoneId) || FLOOR_ZONES[2];
    const p = state.series24h[state.hora];
    let liveStrip = "";
    if (p && z.dTGrad !== null) {
      const tLocal = +(p.t + z.dTGrad).toFixed(1);
      const nh3Local = +Math.max(2.0, p.nh3 + z.dNh3Grad).toFixed(1);
      const tmlLocal = tinymlClassificar(tLocal, p.ur, nh3Local, p.co2, state.semana);
      liveStrip = `
        <div class="spec-mini">
          <span>Leitura Simulada (${String(state.hora).padStart(2, "0")}:00 • Gradiente Túnel)</span>
          <strong class="text-accent">${tLocal.toFixed(1)} °C • ${nh3Local.toFixed(1)} ppm NH₃ • TinyML: ${tmlLocal.nome}</strong>
        </div>
      `;
    }

    document.getElementById("floorZoneDetail").innerHTML = `
      <div class="actuator-row">
        <h3 style="margin:0;">${z.label}</h3>
        <span class="pill pill-accent mono">${z.coords}</span>
      </div>
      <p class="card-sub" style="color:var(--text);">${z.papel}</p>
      <div class="zone-specs">
        <div class="spec-mini"><span>Sensores / Hardware</span><strong>${z.sensores}</strong></div>
        <div class="spec-mini"><span>Comunicação / Enlace RF</span><strong>${z.rf}</strong></div>
        <div class="spec-mini"><span>Proteção IP65 / Elétrica</span><strong>${z.protecao}</strong></div>
        ${liveStrip}
      </div>
    `;
  }

  // --------------------------------------------------------------------------
  // 9. ABAS SECUNDÁRIAS: CIRCUITOS, CALIBRAÇÃO, CUSTOS, OESTE PR E PROGRESSO
  // --------------------------------------------------------------------------

  function getSvgSrc(item) {
    if (window.location.hostname && window.location.hostname.endsWith("github.io")) {
      return REPO_RAW + item.repoPath;
    }
    return item.relPath;
  }

  function bindStandaloneSvg(imgId, btnId, repoPath, title) {
    const img = document.getElementById(imgId);
    if (!img) return;
    const rawUrl = REPO_RAW + repoPath;
    const blobUrl = REPO_BLOB + repoPath;
    if (window.location.hostname && window.location.hostname.endsWith("github.io")) {
      img.src = rawUrl;
    }
    img.addEventListener("error", () => {
      if (!img.dataset.triedFallback) {
        img.dataset.triedFallback = "1";
        img.src = rawUrl;
      }
    });
    const openFn = () => openModal(img.src, title, blobUrl);
    img.addEventListener("click", openFn);
    if (btnId) {
      const btn = document.getElementById(btnId);
      if (btn) btn.addEventListener("click", openFn);
    }
  }

  function renderSvgGallery(containerId, list) {
    const el = document.getElementById(containerId);
    el.innerHTML = list.map((item, idx) => {
      const src = getSvgSrc(item);
      const rawUrl = REPO_RAW + item.repoPath;
      const blobUrl = REPO_BLOB + item.repoPath;
      return `
        <article class="svg-card">
          <div>
            <h3>${item.title}</h3>
            <p class="card-sub">${item.desc}</p>
          </div>
          <div class="svg-stage">
            <img src="${src}" data-fallback="${rawUrl}" data-title="${item.title}" data-blob="${blobUrl}" alt="${item.title}" loading="lazy" class="zoomable-svg" />
          </div>
          <div class="btn-row">
            <button class="btn btn-sm btn-zoom-card" data-idx="${idx}" data-gallery="${containerId}">Ampliar SVG</button>
            <a class="btn btn-sm" href="${blobUrl}" target="_blank" rel="noopener noreferrer">Abrir no GitHub ↗</a>
          </div>
        </article>
      `;
    }).join("");

    el.querySelectorAll("img[data-fallback]").forEach((img) => {
      img.addEventListener("error", () => {
        if (!img.dataset.triedFallback) {
          img.dataset.triedFallback = "1";
          img.src = img.dataset.fallback;
        }
      });
      img.addEventListener("click", () => openModal(img.src, img.dataset.title, img.dataset.blob));
    });

    el.querySelectorAll(".btn-zoom-card").forEach((btn) => {
      btn.addEventListener("click", () => {
        const card = btn.closest(".svg-card");
        const img = card.querySelector("img");
        openModal(img.src, img.dataset.title, img.dataset.blob);
      });
    });
  }

  function renderStaticTabs() {
    renderTinyMlTabStatic();
    renderFloorZoneButtons();
    renderSvgGallery("circuitsGallery", CIRCUITS_SVG);
    renderSvgGallery("calibrationGallery", CALIBRATION_SVGS);

    bindStandaloneSvg("imgTinyMlSvg", "btnZoomTinyMlSvg", "tinyml/graficos/matriz-confusao-tinyml.svg", "Matriz de Confusão e Convergência — TinyML MLP 4–8–3");
    bindStandaloneSvg("imgSim42Svg", "btnZoomSim42Svg", "simulacao/graficos/comparativo-ac-vs-anc-42d.svg", "Simulação Dinâmica 42 Dias — AC vs. ANC (Verão e Inverno Oeste PR)");
    bindStandaloneSvg("imgPlantaGalpao", "btnZoomPlantaSvg", "circuitos/05-planta-baixa-posicionamento-galpao.svg", "Planta Baixa em Escala (100 m × 12 m), Corte Longitudinal e Detalhe IP65/ePTFE");

    document.getElementById("pinoutTableBody").innerHTML = PINOUT_DATA.map((r) => `
      <tr>
        <td class="mono text-accent">${r.gpio}</td>
        <td>${r.func}</td>
        <td><strong>${r.periph}</strong></td>
        <td>${r.prot}</td>
      </tr>
    `).join("");

    document.getElementById("calTableBody").innerHTML = CAL_DATA.map((c) => `
      <tr>
        <td><strong>${c.sensor}</strong></td>
        <td class="num">${c.r2Antes !== null ? c.r2Antes.toFixed(4).replace(".", ",") : "—"}</td>
        <td class="num">${c.rmseAntes}</td>
        <td class="num text-ok"><strong>${c.r2Dep.toFixed(4).replace(".", ",")}</strong></td>
        <td class="num text-ok"><strong>${c.rmseDep}</strong></td>
        <td class="num"><span class="pill pill-on">${c.reducao}</span></td>
        <td class="mono" style="font-size:0.75rem;">${c.eq}</td>
      </tr>
    `).join("");

    document.getElementById("bomTierCards").innerHTML = BOM_TIERS.map((t) => `
      <div class="kpi-card ${t.tone}">
        <div class="kpi-top"><span class="kpi-label">${t.title}</span><span class="kpi-sensor">${t.tag}</span></div>
        <div class="kpi-value">${t.valor}</div>
        <div class="kpi-meta">${t.faixa} • ${t.meta}</div>
      </div>
    `).join("");

    document.getElementById("capexBars").innerHTML = CAPEX_BLOCOS.map((b) => `
      <div class="bar-row">
        <div class="bar-label">
          <span>${b.label}</span>
          <span class="mono"><strong>R$ ${b.valor.toFixed(2).replace(".", ",")}</strong> (${b.pct.toFixed(1).replace(".", ",")}%)</span>
        </div>
        <div class="progress-track">
          <div class="progress-fill ${b.tipo === "campo" ? "" : "warn"}" style="width:${(b.pct / 25 * 100).toFixed(1)}%"></div>
        </div>
      </div>
    `).join("");

    renderBomTable("todos");
    renderMunicipiosTable("todas");

    document.getElementById("roadmapTableBody").innerHTML = ROADMAP_CICLOS.map((c) => {
      const prLink = c.pr ? `<a href="${REPO_PR}${c.pr}" target="_blank" rel="noopener noreferrer">PR #${c.pr} ↗</a>` : "—";
      return `
        <tr>
          <td class="center mono"><strong>${c.n}/15</strong></td>
          <td>${c.fase}</td>
          <td>${c.titulo}</td>
          <td class="center"><span class="pill pill-on">${c.status}</span></td>
          <td class="center">${prLink}</td>
        </tr>
      `;
    }).join("");
  }

  function renderBomTable(filtro) {
    const rows = filtro === "todos" ? BOM_RESUMO : BOM_RESUMO.filter((r) => r.nivel === filtro);
    document.getElementById("bomTableBody").innerHTML = rows.map((r) => `
      <tr>
        <td><span class="pill pill-accent">${r.nivel}</span></td>
        <td><strong>${r.modulo}</strong></td>
        <td>${r.itens}</td>
        <td class="num">${r.min.toFixed(2).replace(".", ",")}</td>
        <td class="num text-ok"><strong>${r.med.toFixed(2).replace(".", ",")}</strong></td>
        <td class="num">${r.max.toFixed(2).replace(".", ",")}</td>
      </tr>
    `).join("");
  }

  function renderMunicipiosTable(onda) {
    const rows = onda === "todas" ? MUNICIPIOS_OESTE_PR : MUNICIPIOS_OESTE_PR.filter((m) => m.onda === onda);
    document.getElementById("municipiosTableBody").innerHTML = rows.map((m) => {
      const pillCls = m.onda === "Onda 1" ? "pill-on" : (m.onda === "Onda 2" ? "pill-accent" : "pill-warn");
      return `
        <tr>
          <td class="center mono">${m.pos}º</td>
          <td><strong>${m.nome}</strong></td>
          <td>${m.micro}</td>
          <td class="num">${m.alt}</td>
          <td class="num">${m.dist}</td>
          <td>${m.coop}</td>
          <td class="num text-ok"><strong>${m.score.toFixed(2).replace(".", ",")}</strong></td>
          <td class="center"><span class="pill ${pillCls}">${m.onda}</span></td>
        </tr>
      `;
    }).join("");
  }

  // --------------------------------------------------------------------------
  // 10. CALCULADORAS INTERATIVAS (MQ-135, SILO HC-SR04 E PAYBACK)
  // --------------------------------------------------------------------------

  function updateCalCalculators() {
    const t = Number(document.getElementById("calTemp").value);
    const ur = Number(document.getElementById("calUr").value);
    const rsr0 = Number(document.getElementById("calRsR0").value);
    document.getElementById("lblCalTemp").textContent = `${t.toFixed(1).replace(".", ",")} °C`;
    document.getElementById("lblCalUr").textContent = `${ur} %`;
    document.getElementById("lblCalRsR0").textContent = rsr0.toFixed(2).replace(".", ",");

    const nh3Bruto = 31.4548 * Math.pow(rsr0, -1.8493);
    const kTur = Math.exp(-0.014089 * (t - 20.0) - 0.006843 * (ur - 65.0));
    const nh3Comp = 43.025 * Math.pow(rsr0 / kTur, -2.4296);
    const diff = nh3Bruto - nh3Comp;

    document.getElementById("mqCalcResults").innerHTML = `
      <div class="kpi-card state-warn">
        <div class="kpi-label">Sem Compensação T/UR</div>
        <div class="kpi-value">${nh3Bruto.toFixed(1)} ppm</div>
        <div class="kpi-meta">Curva simples (R² = 0,629)</div>
      </div>
      <div class="kpi-card state-ok">
        <div class="kpi-label">Com Compensação T/UR</div>
        <div class="kpi-value">${nh3Comp.toFixed(1)} ppm</div>
        <div class="kpi-meta">Fator k_TUR = ${kTur.toFixed(3)} (R² = 0,986)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Desvio Corrigido</div>
        <div class="kpi-value">${diff >= 0 ? "+" : ""}${diff.toFixed(1)} ppm</div>
        <div class="kpi-meta">Evita falsos alarmes no verão/inverno</div>
      </div>
    `;

    const tSilo = Number(document.getElementById("calSiloTemp").value);
    const dReal = Number(document.getElementById("calSiloDist").value);
    document.getElementById("lblSiloTemp").textContent = `${tSilo.toFixed(1).replace(".", ",")} °C`;
    document.getElementById("lblSiloDist").textContent = `${dReal} cm`;

    const vReal = 331.3 + 0.606 * tSilo;
    const dtUs = (2.0 * dReal * 10000.0) / vReal;
    const dFixa = (343.0 * dtUs) / 20000.0;
    const erroSemComp = dFixa - dReal;

    document.getElementById("siloCalcResults").innerHTML = `
      <div class="kpi-card">
        <div class="kpi-label">Velocidade v(T)</div>
        <div class="kpi-value">${vReal.toFixed(1)} m/s</div>
        <div class="kpi-meta">Tempo de eco: ${Math.round(dtUs)} µs</div>
      </div>
      <div class="kpi-card state-warn">
        <div class="kpi-label">Fixo 343 m/s (Sem Comp.)</div>
        <div class="kpi-value">${dFixa.toFixed(1)} cm</div>
        <div class="kpi-meta">Erro de ${erroSemComp >= 0 ? "+" : ""}${erroSemComp.toFixed(1)} cm</div>
      </div>
      <div class="kpi-card state-ok">
        <div class="kpi-label">Com Compensação v(T)</div>
        <div class="kpi-value">${dReal.toFixed(1)} cm</div>
        <div class="kpi-meta">RMSE bancada: 0,41 cm</div>
      </div>
    `;
  }

  function updateEconCalculator() {
    const cen = document.getElementById("selCenarioEcon").value;
    const aves = clamp(Number(document.getElementById("numAvesLote").value) || 19500, 5000, 45000);
    const fatorEscala = aves / 19500;
    const capex = 3198.0;
    const opex = 439.15;
    const lotesAno = 6.28;
    const tma = 0.12;

    const ganhosBaseLote = { c1: 497.26, c2: 962.35, c3: 3113.54 };
    const ganhoLote = ganhosBaseLote[cen] * fatorEscala;
    const fluxoAnual = ganhoLote * lotesAno - opex;
    const paybackMeses = fluxoAnual > 0 ? (capex / fluxoAnual) * 12 : 999;
    const paybackLotes = fluxoAnual > 0 ? (capex / (fluxoAnual / lotesAno)) : 999;

    let vpl = -capex;
    for (let ano = 1; ano <= 3; ano++) {
      vpl += fluxoAnual / Math.pow(1 + tma, ano);
    }

    document.getElementById("econResultsGrid").innerHTML = `
      <div class="kpi-card state-ok">
        <div class="kpi-label">Fluxo Líquido Anual</div>
        <div class="kpi-value">R$ ${fluxoAnual.toFixed(0).replace(/\B(?=(\d{3})+(?!\d))/g, ".")}</div>
        <div class="kpi-meta">Ganho/lote: R$ ${ganhoLote.toFixed(2).replace(".", ",")} (−OPEX)</div>
      </div>
      <div class="kpi-card ${paybackMeses <= 15 ? "state-ok" : "state-warn"}">
        <div class="kpi-label">Payback Simples</div>
        <div class="kpi-value">${paybackMeses.toFixed(1).replace(".", ",")} meses</div>
        <div class="kpi-meta">Equivalente a ~${paybackLotes.toFixed(1).replace(".", ",")} lotes</div>
      </div>
      <div class="kpi-card ${vpl > 0 ? "state-ok" : "state-crit"}">
        <div class="kpi-label">VPL (3 anos • TMA 12%)</div>
        <div class="kpi-value">${vpl >= 0 ? "+" : ""}R$ ${vpl.toFixed(0).replace(/\B(?=(\d{3})+(?!\d))/g, ".")}</div>
        <div class="kpi-meta">CAPEX médio Nível 3: R$ 3.198,00</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Proteção Onda de Calor (3%)</div>
        <div class="kpi-value">R$ ${(Math.round(aves * 0.03) * 1.65).toFixed(0).replace(/\B(?=(\d{3})+(?!\d))/g, ".")}</div>
        <div class="kpi-meta">Produtor (${Math.round(aves * 0.03)} aves) • Coop.: R$ ${(Math.round(aves * 0.03) * 11.5).toFixed(0).replace(/\B(?=(\d{3})+(?!\d))/g, ".")}</div>
      </div>
    `;
  }

  // --------------------------------------------------------------------------
  // 11. MODAL LIGHTBOX, EVENTOS E INICIALIZAÇÃO
  // --------------------------------------------------------------------------

  function openModal(src, title, externalUrl) {
    document.getElementById("modalTitle").textContent = title || "Visualização Ampliada";
    document.getElementById("modalImg").src = src;
    document.getElementById("modalExternalLink").href = externalUrl || src;
    document.getElementById("svgModal").classList.add("open");
  }

  function closeModal() {
    document.getElementById("svgModal").classList.remove("open");
  }

  function setupEvents() {
    // Abas
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const tabId = btn.getAttribute("data-tab");
        document.querySelectorAll(".tab-btn").forEach((b) => {
          b.classList.toggle("active", b === btn);
          b.setAttribute("aria-selected", b === btn ? "true" : "false");
        });
        document.querySelectorAll(".tab-panel").forEach((panel) => {
          panel.classList.toggle("active", panel.id === "tab-" + tabId);
        });
      });
    });

    // Controles do simulador 24h
    document.getElementById("selSemana").addEventListener("change", (e) => {
      state.semana = Number(e.target.value);
      gerarSerie24h();
      renderTelemetry();
    });

    document.getElementById("selEstacao").addEventListener("change", (e) => {
      state.estacao = e.target.value;
      gerarSerie24h();
      renderTelemetry();
    });

    document.getElementById("selPerturbacao").addEventListener("change", (e) => {
      state.perturbacao = e.target.value;
      gerarSerie24h();
      renderTelemetry();
    });

    document.getElementById("rngHora").addEventListener("input", (e) => {
      state.hora = Number(e.target.value);
      renderTelemetry();
    });

    document.getElementById("btnPlayPause").addEventListener("click", (e) => {
      state.playing = !state.playing;
      e.target.textContent = state.playing ? "⏸ Pausar 24h" : "▶ Reproduzir 24h";
      if (state.playing) {
        state.timerId = window.setInterval(() => {
          state.hora = (state.hora + 1) % 24;
          document.getElementById("rngHora").value = String(state.hora);
          renderTelemetry();
        }, 1400);
      } else if (state.timerId) {
        window.clearInterval(state.timerId);
        state.timerId = null;
      }
    });

    document.getElementById("btnResetSim").addEventListener("click", () => {
      if (state.timerId) {
        window.clearInterval(state.timerId);
        state.timerId = null;
      }
      state.playing = false;
      document.getElementById("btnPlayPause").textContent = "▶ Reproduzir 24h";
      state.semana = 4;
      state.estacao = "verao";
      state.perturbacao = "normal";
      state.hora = 14;
      document.getElementById("selSemana").value = "4";
      document.getElementById("selEstacao").value = "verao";
      document.getElementById("selPerturbacao").value = "normal";
      document.getElementById("rngHora").value = "14";
      gerarSerie24h();
      renderTelemetry();
    });

    document.getElementById("btnCopyJson").addEventListener("click", (e) => {
      const txt = document.getElementById("mqttPayloadPre").textContent;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(() => {
          e.target.textContent = "✓ Copiado!";
          window.setTimeout(() => { e.target.textContent = "Copiar JSON"; }, 1600);
        }).catch(() => {});
      }
    });

    // Controles do Laboratório TinyML (Aba 2)
    ["tmlSemana", "tmlTemp", "tmlUr", "tmlNh3", "tmlCo2"].forEach((id) => {
      document.getElementById(id).addEventListener("input", updateTinyMlSandbox);
      document.getElementById(id).addEventListener("change", updateTinyMlSandbox);
    });

    document.getElementById("tinymlPresetRow").addEventListener("click", (e) => {
      const btn = e.target.closest(".btn-tml-preset");
      if (!btn) return;
      const pr = TINYML_PRESETS[Number(btn.getAttribute("data-preset"))];
      if (!pr) return;
      document.getElementById("tmlSemana").value = String(pr.sem);
      document.getElementById("tmlTemp").value = String(pr.t);
      document.getElementById("tmlUr").value = String(pr.ur);
      document.getElementById("tmlNh3").value = String(pr.nh3);
      document.getElementById("tmlCo2").value = String(pr.co2);
      updateTinyMlSandbox();
    });

    // Controles da Simulação 42d (Aba 3)
    document.getElementById("btnSimVerao").addEventListener("click", () => {
      state.sim42Estacao = "verao";
      renderSim42Tab();
    });
    document.getElementById("btnSimInverno").addEventListener("click", () => {
      state.sim42Estacao = "inverno";
      renderSim42Tab();
    });

    // Zonas da Planta Baixa (Aba 4)
    document.getElementById("floorZoneButtons").addEventListener("click", (e) => {
      const btn = e.target.closest(".btn-floor-zone");
      if (!btn) return;
      state.selectedZoneId = btn.getAttribute("data-zone");
      renderFloorZoneButtons();
      renderFloorZoneDetail();
    });

    // Calculadoras e filtros
    ["calTemp", "calUr", "calRsR0", "calSiloTemp", "calSiloDist"].forEach((id) => {
      document.getElementById(id).addEventListener("input", updateCalCalculators);
    });
    document.getElementById("selCenarioEcon").addEventListener("change", updateEconCalculator);
    document.getElementById("numAvesLote").addEventListener("input", updateEconCalculator);
    document.getElementById("selBomFilter").addEventListener("change", (e) => renderBomTable(e.target.value));
    document.getElementById("selOndaFilter").addEventListener("change", (e) => renderMunicipiosTable(e.target.value));

    // Zoom mapa Oeste PR + Modal
    const mapImg = document.getElementById("imgMapaOestePr");
    const openMap = () => openModal(mapImg.src, "Mapa Estratégico da Avicultura no Oeste do Paraná (IBGE/SRTM)", REPO_BLOB + "docs/img/mapa-oeste-parana-avicultura.svg");
    mapImg.addEventListener("click", openMap);
    document.getElementById("btnZoomMap").addEventListener("click", openMap);
    document.getElementById("btnCloseModal").addEventListener("click", closeModal);
    document.getElementById("svgModal").addEventListener("click", (e) => {
      if (e.target.id === "svgModal") closeModal();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeModal();
    });
  }

  function init() {
    gerarSerie24h();
    renderStaticTabs();
    renderTelemetry();
    updateTinyMlSandbox();
    renderSim42Tab();
    updateCalCalculators();
    updateEconCalculator();
    setupChartTooltips();
    setupEvents();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
