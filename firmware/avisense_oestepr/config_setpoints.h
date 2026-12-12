/**
 * @file config_setpoints.h
 * @brief Configuracoes de hardware, coeficientes de calibracao e tabela de set-points
 *        zootecnicos (1a a 6a semana) do firmware AviSense-OestePR (ESP32).
 *
 * Projeto: AviSense-OestePR — Monitoramento IoT e Controle Automatico de Baixo Custo
 * Disciplina: TCA29 - Metodos Analiticos Instrumentais e Sensores (PPGTCA / UTFPR Medianeira)
 *
 * Consistencia documental:
 *   - Pinagem identica ao Ciclo 03 (docs/03-circuitos-e-implementacao.md)
 *   - Coeficientes de calibracao identicos ao Ciclo 05 (calibracao/relatorio_calibracao_exemplo.json)
 *     NOTA: Os coeficientes numericos abaixo sao oriundos do dataset SINTETICO DE EXEMPLO de bancada
 *     e devem ser substituidos pelos valores gerados por calibracao/calibracao_sensores.py apos a
 *     calibracao fisica de cada unidade antes da implantacao em granja.
 */

#ifndef AVISENSE_CONFIG_SETPOINTS_H
#define AVISENSE_CONFIG_SETPOINTS_H

#include <stdint.h>
#include <stdbool.h>

// =============================================================================
// 1. MODOS DE COMPILACAO E RECURSOS OPCIONAIS
// =============================================================================

// 0 = Hardware real de bancada/campo (BME280 + BH1750 + MQ-135 + DS18B20 + HC-SR04 + YF-S201)
// 1 = Simulacao no Wokwi (DHT22 no GPIO4 + Potenciometro MQ-135 no GPIO34 + LDR no GPIO35 + HC-SR04)
#ifndef AVISENSE_WOKWI_MODE
#define AVISENSE_WOKWI_MODE 0
#endif

// Habilita conexao Wi-Fi + publicacao MQTT (e opcionalmente ThingSpeak HTTP)
#ifndef AVISENSE_ENABLE_WIFI_MQTT
#define AVISENSE_ENABLE_WIFI_MQTT 0
#endif

// Habilita envio de quadros binarios curtos via ESP-NOW para o Gateway do galpao
#ifndef AVISENSE_ENABLE_ESPNOW
#define AVISENSE_ENABLE_ESPNOW 0
#endif

// Habilita envio adicional para ThingSpeak (requer AVISENSE_ENABLE_WIFI_MQTT == 1)
#ifndef AVISENSE_ENABLE_THINGSPEAK
#define AVISENSE_ENABLE_THINGSPEAK 0
#endif

// Habilita leitura UART2 do sensor NDIR de CO2 MH-Z19B (GPIO16 RX / GPIO17 TX)
#ifndef AVISENSE_ENABLE_MHZ19B
#define AVISENSE_ENABLE_MHZ19B 0
#endif

// Habilita modulo auxiliar de manejo no mesmo no (HC-SR04 silo + YF-S201 vazao agua)
#ifndef AVISENSE_ENABLE_MANEJO
#define AVISENSE_ENABLE_MANEJO 1
#endif

// Gancho preparado para o classificador TinyML MLP 4-8-3 (Ciclo 11: modelo_tinyml.h)
#ifndef AVISENSE_ENABLE_TINYML
#define AVISENSE_ENABLE_TINYML 0
#endif

// Identificacao do no sensor e galpao (Oeste do Parana)
#define AVISENSE_NODE_ID        "NO-03-ZONA2"
#define AVISENSE_GALPAO_ID      "GALPAO-01-MEDIANEIRA"
#define AVISENSE_FW_VERSION     "1.0.0-ciclo07"

// =============================================================================
// 2. CREDENCIAIS E ENDPOINTS DE REDE (PREENCHER ANTES DO DEPLOY EM CAMPO)
//    Nunca comitar senhas reais no repositorio publico.
// =============================================================================
#define WIFI_SSID_PADRAO        "SUBSTITUIR_SSID_GRANJA"
#define WIFI_PASS_PADRAO        "SUBSTITUIR_SENHA_WIFI"
#define MQTT_BROKER_HOST        "192.168.1.50"
#define MQTT_BROKER_PORT        1883
#define MQTT_TOPIC_TELEMETRIA   "avisense/oestepr/galpao01/no03/telemetria"
#define MQTT_TOPIC_ALERTAS      "avisense/oestepr/galpao01/no03/alertas"
#define THINGSPEAK_API_KEY      "SUBSTITUIR_API_KEY"

// Endereco MAC do Gateway ESP-NOW (FF:FF:FF:FF:FF:FF = broadcast intra-galpao)
static const uint8_t ESPNOW_GATEWAY_MAC[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};

// =============================================================================
// 3. MAPA DE PINOS ESP32 DEVKIT V1 (PADRONIZADO NO CICLO 03)
// =============================================================================

// Barramento I2C (pull-ups externos 4,7 kOhm para 3V3; clock 100 kHz)
#define PIN_I2C_SDA             21
#define PIN_I2C_SCL             22
#define I2C_CLOCK_HZ            100000UL
#define I2C_ADDR_BME280         0x76
#define I2C_ADDR_BH1750         0x23

// Sensor de gas MOX MQ-135 / MQ-137 (ADC1 obrigatorio - ADC2 conflita com Wi-Fi/ESP-NOW)
// Circuito: divisor R1=10 kOhm / R2=15 kOhm (k_div = 0.60) + Cf = 100 nF
#define PIN_MQ135_ADC           34  // ADC1_CH6 (somente entrada)
#define PIN_MQ135_D0            35  // ADC1_CH7 (alarme D0 no hardware real; LDR AO no modo Wokwi)

// Sonda 1-Wire DS18B20 IP68 (cama / TGN / ar do silo) - reutilizado pelo DHT22 no modo Wokwi
#define PIN_DS18B20_DQ          4
#define PIN_WOKWI_DHT22         4
#define PIN_WOKWI_LDR_AO        35

// UART2 para MH-Z19B (CO2 NDIR 0-5000 ppm)
#define PIN_MHZ19_RX            16
#define PIN_MHZ19_TX            17

// Interface local do no
#define PIN_BTN_CAL             13  // Botao fisico (INPUT_PULLUP): alterna semana em bancada/Wokwi
#define PIN_LED_STATUS          2   // LED onboard ESP32

// Modulo de Atuadores - 4 Reles Optoacoplados (JD-VCC isolado!) + MOSFET PWM IRLZ44N
#define PIN_RELAY_VENT_MIN      26  // Canal 1 (IN1): Ventilacao minima / Exaustor estagio 1
#define PIN_RELAY_NEBULIZ       27  // Canal 2 (IN2): Nebulizacao / Bomba evaporativa
#define PIN_RELAY_LUZ           14  // Canal 3 (IN3): Iluminacao LED (fotoperiodo)
#define PIN_RELAY_AQUEC         33  // Canal 4 (IN4): Aquecimento (em serie com termostato 38 C)
#define PIN_PWM_EXAUSTOR        25  // LEDC 25 kHz -> IRLZ44N (bancada 12V) ou PWM->0-10V (VFD)

// Modulo de Manejo (No 4 ou bancada integrada)
#define PIN_HCSR04_TRIG         5   // Saida 3,3 V direta
#define PIN_HCSR04_ECHO         32  // Entrada via divisor rapido 2,2 kOhm / 3,3 kOhm
#define PIN_YFS201_PULSE        18  // Sensor Hall fluxo agua (pull-up + divisor 2,2k/3,3k + 10 nF)
#define PIN_HX711_DOUT          19  // Balanca de aves (reservado / expansao)
#define PIN_HX711_SCK           23  // Clock HX711 (10 SPS)

// Logica de acionamento dos reles:
// Hardware real com PC817 + JD-VCC usa logica ATIVO-BAIXO (LOW liga a bobina).
// No simulador Wokwi, wokwi-relay-module aciona em nivel ALTO (HIGH).
#if AVISENSE_WOKWI_MODE
  #define RELE_NIVEL_ATIVO      1
  #define RELE_NIVEL_INATIVO    0
#else
  #define RELE_NIVEL_ATIVO      0
  #define RELE_NIVEL_INATIVO    1
#endif

// Configuracao PWM (LEDC) do exaustor gradual
#define PWM_EXAUSTOR_CHANNEL    0
#define PWM_EXAUSTOR_FREQ_HZ    25000UL
#define PWM_EXAUSTOR_RES_BITS   8       // 0 a 255
#define PWM_EXAUSTOR_MIN_PCT    30      // Velocidade minima ativa (evita sobreaquecimento do motor)

// =============================================================================
// 4. COEFICIENTES DE CALIBRACAO E COMPENSACAO (BASE CICLO 05 - EXEMPLO BANCADA)
// =============================================================================

// 4.1 BME280 (regressao linear y = a * x + b frente a termo-higrometro calibrado)
static const float CAL_BME_T_A          = 0.987483f;
static const float CAL_BME_T_B          = -0.483724f;
static const float CAL_BME_UR_A         = 1.037547f;
static const float CAL_BME_UR_B         = 0.995346f;

// 4.2 MQ-135 (NH3 com compensacao T/UR multivariada)
static const float MQ135_VC_V           = 5.0f;     // Tensao de alimentacao do circuito sensor
static const float MQ135_RL_KOHM        = 20.0f;    // Resistor de carga modificado (datasheet Winsen)
static const float MQ135_K_DIV          = 0.60f;    // Divisor R1=10k / R2=15k -> 15/25 = 0.60
static const float MQ135_R0_DEFAULT     = 76.5f;    // kOhm em ar limpo (20 C / 65% UR apos 48h burn-in)
static const float MQ135_T_REF_C        = 20.0f;
static const float MQ135_UR_REF_PCT     = 65.0f;
static const float CAL_MQ135_KT         = -0.014089f; // Coeficiente termico (1/C)
static const float CAL_MQ135_KUR        = -0.006843f; // Coeficiente higrometrico (1/%UR)
static const float CAL_MQ135_A          = 43.025f;    // Fator pre-exponencial lei de potencia
static const float CAL_MQ135_B          = -2.4296f;   // Expoente log-log (negativo)
static const float MQ135_NH3_MAX_CLAMP  = 150.0f;     // Saturacao segura de leitura (ppm)

// 4.3 HC-SR04 (silo de racao com compensacao termica v(T) = 331.3 + 0.606*T)
static const float CAL_HCSR04_A         = 1.000488f;
static const float CAL_HCSR04_B         = -0.769091f;
static const float SILO_ALTURA_VAZIO_CM = 320.0f;   // Distancia sensor -> fundo do cone vazio (cm)
static const float SILO_DIST_CHEIO_CM   = 35.0f;    // Distancia sensor -> topo da racao cheia (cm)
static const float SILO_ALERTA_BAIXO_PCT = 20.0f;   // Alerta de reposicao de racao (%)

// 4.4 YF-S201 (vazao de agua na linha nipple)
static const float CAL_YFS201_A         = 0.143210f; // L/min por Hz
static const float CAL_YFS201_B         = 0.144922f; // Intercepto (L/min) quando freq > 0
static const float CAL_YFS201_PULSOS_L  = 419.0f;    // Pulsos por litro calibrado

// 4.5 HX711 (balanca auxiliar de aves - reservado para expansao no No 4)
static const float CAL_HX711_OFFSET     = 638.9f;
static const float CAL_HX711_SCALE      = 428.449f;  // Counts por grama

// =============================================================================
// 5. PARAMETROS DE TEMPORIZACAO, FILTRAGEM, HISTERESE E FAIL-SAFE
// =============================================================================

#define INTERVALO_LEITURA_MS            5000UL  // Aquisicao e controle a cada 5 s (RF01)
#define INTERVALO_TELEMETRIA_MS         10000UL // Envio JSON Serial/MQTT/ESP-NOW a cada 10 s
#define INTERVALO_RECONEXAO_NET_MS      30000UL // Backoff nao-bloqueante para Wi-Fi/MQTT
#define WDT_TIMEOUT_SEGUNDOS            15      // Watchdog de hardware ESP32

#define MQ135_JANELA_MEDIA              10      // Media movel circular de 10 amostras ADC
#define HCSR04_NUM_PINGS                5       // Mediana de 5 pulsos ultrassonicos
#define N_MAX_FALHAS_SENSOR             3       // Falhas consecutivas para acionar modo Fail-Safe

// Bandas de histerese (evitam oscilacao rapida / chatter de contatores)
static const float HIST_TEMP_C          = 0.8f;
static const float HIST_UR_PCT          = 5.0f;
static const float HIST_NH3_PPM         = 3.0f;
static const float HIST_CO2_PPM         = 300.0f;
static const float HIST_LUX             = 3.0f;

// Protecoes fisicas e zootecnicas de software
static const float UR_BLOQUEIO_NEBULIZ_PCT  = 80.0f;  // Acima de 80% UR bloqueia nebulizacao
static const float TEMP_CORTE_AQUEC_MAX_C   = 36.0f;  // Corte de software abaixo do termostato 38 C
static const float TEMP_SENSOR_MIN_VALIDA   = -5.0f;  // Faixa de sanidade fisica (Oeste PR)
static const float TEMP_SENSOR_MAX_VALIDA   = 60.0f;
static const float UR_SENSOR_MIN_VALIDA     = 5.0f;
static const float UR_SENSOR_MAX_VALIDA     = 100.0f;

// Temporizacoes de protecao dos atuadores
#define RELE_TEMPO_MIN_COMUTACAO_MS     15000UL // Tempo minimo entre comutacoes normais (15 s)
#define NEBULIZACAO_PULSO_ON_MS         20000UL // Nebulizacao pulsada: 20 s ligada
#define NEBULIZACAO_PULSO_OFF_MS        40000UL // Nebulizacao pulsada: 40 s desligada (evita cama umida)

// =============================================================================
// 6. TABELA DE SET-POINTS ZOOTECNICOS POR SEMANA DE VIDA (FRANGO DE CORTE)
//    Referencias: Manuais Cobb 500 / Ross 308, Embrapa Suinos e Aves,
//    Trujillo (USP/FZEA, 2024) e Timbola (UTFPR, 2026).
// =============================================================================

struct SetpointSemana {
  uint8_t semana;                 // 1 a 6
  uint8_t dia_inicio;             // Dia inicial do lote
  uint8_t dia_fim;                // Dia final da semana
  float temp_alvo_c;              // Temperatura alvo de conforto (°C)
  float temp_min_c;               // Limite inferior -> aciona aquecimento (°C)
  float temp_max_c;               // Limite superior -> inicia exaustao gradual (°C)
  float ur_min_pct;               // Umidade relativa minima ideal (%)
  float ur_max_pct;               // Umidade relativa maxima ideal (%)
  float itu_alerta;               // Limiar de alerta de estresse termico (Thom, 1959)
  float itu_critico;              // Limiar critico -> exaustao 100% + alarme
  float nh3_alerta_ppm;           // Amonia nivel de alerta (ppm) -> eleva ventilacao
  float nh3_critico_ppm;          // Amonia nivel critico (ppm) -> emergencia gas
  float co2_alerta_ppm;           // CO2 nivel de alerta (ppm) -> eleva ventilacao
  float co2_critico_ppm;          // CO2 nivel critico (ppm) -> emergencia gas
  float lux_alvo;                 // Iluminancia alvo durante fotoperiodo (lux)
  uint8_t fotoperiodo_horas;      // Horas de luz por dia (inicio fixo as 05:00)
  uint16_t vent_min_ciclo_s;      // Periodo total do ciclo de ventilacao minima (s)
  uint16_t vent_min_on_s;         // Tempo ligado por ciclo de ventilacao minima (s)
  bool nebulizacao_permitida;     // Bloqueada nas semanas 1 e 2 (risco de hipotermia)
};

static const uint8_t TOTAL_SEMANAS_LOTE = 6;
static const uint8_t HORA_INICIO_FOTOPERIODO = 5; // Luz liga as 05:00 da manha

static const SetpointSemana SETPOINTS_SEMANA[TOTAL_SEMANAS_LOTE] = {
  // sem, d_ini, d_fim, t_alvo, t_min, t_max, ur_min, ur_max, itu_al, itu_cr, nh3_al, nh3_cr, co2_al, co2_cr, lux, foto_h, vmin_c, vmin_on, neb_ok
  {  1,     1,     7,   32.0f, 30.5f, 33.5f,  55.0f,  65.0f,  82.0f,  85.0f,  15.0f,  20.0f, 2500.0f, 3000.0f, 25.0f,  23,    300,     45,   false },
  {  2,     8,    14,   29.0f, 27.5f, 30.5f,  55.0f,  68.0f,  79.0f,  82.0f,  15.0f,  20.0f, 2500.0f, 3000.0f, 20.0f,  20,    300,     60,   false },
  {  3,    15,    21,   26.5f, 25.0f, 28.0f,  55.0f,  70.0f,  76.0f,  80.0f,  18.0f,  25.0f, 2500.0f, 3000.0f, 15.0f,  18,    300,     90,   true  },
  {  4,    22,    28,   24.0f, 22.5f, 26.0f,  55.0f,  70.0f,  74.0f,  78.0f,  20.0f,  25.0f, 2500.0f, 3000.0f, 10.0f,  18,    300,    120,   true  },
  {  5,    29,    35,   22.0f, 20.5f, 24.5f,  55.0f,  70.0f,  73.0f,  77.0f,  20.0f,  25.0f, 2500.0f, 3000.0f,  8.0f,  18,    300,    150,   true  },
  {  6,    36,    42,   20.5f, 19.0f, 23.0f,  55.0f,  70.0f,  72.0f,  76.0f,  20.0f,  25.0f, 2500.0f, 3000.0f,  5.0f,  20,    300,    180,   true  }
};

/**
 * @brief Retorna ponteiro seguro para o set-point da semana informada (1..6).
 */
inline const SetpointSemana& obterSetpointSemana(uint8_t semana) {
  if (semana < 1) {
    semana = 1;
  } else if (semana > TOTAL_SEMANAS_LOTE) {
    semana = TOTAL_SEMANAS_LOTE;
  }
  return SETPOINTS_SEMANA[semana - 1];
}

#endif // AVISENSE_CONFIG_SETPOINTS_H
