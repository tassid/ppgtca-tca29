/**
 * @file avisense_oestepr.ino
 * @brief Firmware ESP32 completo de sensoriamento calibrado, controle em malha fechada
 *        e telemetria IoT para avicultura de precisao (AviSense-OestePR).
 *
 * Projeto: AviSense-OestePR (PPGTCA / TCA29 — UTFPR Campus Medianeira)
 * Ciclo: 07/15 — Firmware ESP32 Completo + Controle Malha Fechada + Simulacao Wokwi
 *
 * Funcionalidades implementadas:
 *   1. Aquisicao calibrada: BME280 (I2C 0x76), MQ-135 (ADC1 GPIO34 com media movel e
 *      compensacao fisico-quimica de T/UR), BH1750 (I2C 0x23), DS18B20 (1-Wire GPIO4),
 *      HC-SR04 (GPIO5/GPIO32 com mediana de 5 pings e compensacao termica v_som(T)),
 *      YF-S201 (IRQ GPIO18) e suporte opcional a MH-Z19B (UART2 GPIO16/17).
 *   2. Modo Wokwi (#define AVISENSE_WOKWI_MODE 1 em config_setpoints.h): utiliza DHT22,
 *      potenciometro MQ-135, LDR analogico e HC-SR04 mantendo 100% da mesma logica de
 *      calculo de ITU, compensacao, maquina de estados e JSON.
 *   3. Controle autonomo em malha fechada (100% operacional offline / fail-safe):
 *      - Set-points zootecnicos da 1a a 6a semana de vida;
 *      - Aquecimento com histerese + trava de seguranca em 36 C;
 *      - Ventilacao minima temporizada (ciclo liga/desliga);
 *      - Exaustao gradual PWM (LEDC 25 kHz, 30% a 100%) por temperatura, ITU e gases;
 *      - Nebulizacao pulsada (20s ON / 40s OFF) com bloqueio acima de 80% UR e nas sem. 1-2;
 *      - Fotoperiodo automatizado com histerese de luminosidade;
 *      - Protecao anti-curto-ciclo (15 s) nos reles optoacoplados (JD-VCC isolado).
 *   4. Telemetria JSON estruturada (sem fragmentacao dinamica de String) pronta para
 *      Monitor Serial, MQTT (Node-RED / Ciclo 13), ThingSpeak e quadro binario ESP-NOW.
 *   5. Comandos interativos via Serial (115200 bps) para ensaios em bancada/Wokwi:
 *      SEM=1..6 | HORA=0..23 | CAL_R0 | STATUS | HELP
 */

#include <Arduino.h>
#include <Wire.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <esp_task_wdt.h>

#include "config_setpoints.h"

// Bibliotecas de sensores conforme o modo de compilacao
#if AVISENSE_WOKWI_MODE
  #include <DHT.h>
#else
  #include <Adafruit_BME280.h>
  #include <BH1750.h>
  #include <OneWire.h>
  #include <DallasTemperature.h>
#endif

// Bibliotecas opcionais de rede e telemetria
#if AVISENSE_ENABLE_WIFI_MQTT
  #include <WiFi.h>
  #include <PubSubClient.h>
  #if AVISENSE_ENABLE_THINGSPEAK
    #include <HTTPClient.h>
  #endif
#endif

#if AVISENSE_ENABLE_ESPNOW
  #include <WiFi.h>
  #include <esp_now.h>
#endif

#if AVISENSE_ENABLE_TINYML
  #include "modelo_tinyml.h"
#endif

// =============================================================================
// 1. ESTRUTURAS DE DADOS E MAQUINA DE ESTADOS
// =============================================================================

enum EstadoSistema : uint8_t {
  ESTADO_AQUECIMENTO     = 0,
  ESTADO_CONFORTO        = 1,
  ESTADO_VENT_MINIMA     = 2,
  ESTADO_EXAUSTAO_PWM    = 3,
  ESTADO_NEBULIZACAO     = 4,
  ESTADO_EMERGENCIA_GAS  = 5,
  ESTADO_FAIL_SAFE       = 6
};

enum NivelAlerta : uint8_t {
  ALERTA_NORMAL   = 0,
  ALERTA_ATENCAO  = 1,
  ALERTA_CRITICO  = 2
};

struct LeituraSensores {
  float temp_c;             // Temperatura calibrada (°C)
  float ur_pct;             // Umidade relativa calibrada (%)
  float pressao_hpa;        // Pressao atmosferica BME280 (hPa)
  float temp_cama_c;        // Temperatura cama/silo DS18B20 (°C)
  float itu;                // Indice de Temperatura e Umidade (Thom, 1959)
  float mq135_v_adc;        // Tensao medida no pino ADC1 apos divisor (V)
  float mq135_rs_kohm;      // Resistencia Rs calculada (kOhm)
  float nh3_ppm;            // Amonia estimada compensada por T/UR (ppm)
  float co2_ppm;            // CO2 NDIR MH-Z19B (ppm; -1.0 se ausente)
  float lux;                // Luminosidade ambiente (lux)
  float silo_dist_cm;       // Distancia ultrassonica compensada no silo (cm)
  float silo_nivel_pct;     // Nivel estimado de racao no silo (0-100%)
  float vazao_agua_lmin;    // Vazao instantanea linha nipple (L/min)
  float agua_acumulada_l;   // Volume acumulado de agua desde o boot (L)
  bool  temp_ur_ok;         // Integridade do sensor primario T/UR
  bool  co2_ok;             // Integridade do MH-Z19B
  bool  silo_ok;            // Integridade da leitura HC-SR04
};

struct EstadoAtuadores {
  bool    vent_minima;      // Canal 1 (GPIO26)
  bool    nebulizacao;      // Canal 2 (GPIO27)
  bool    iluminacao;       // Canal 3 (GPIO14)
  bool    aquecimento;      // Canal 4 (GPIO33)
  uint8_t exaustor_pwm_pct; // Canal PWM (GPIO25): 0 ou 30..100%
};

struct DiagnosticoControle {
  EstadoSistema estado;
  NivelAlerta   nivel_alerta;
  bool          fail_safe_ativo;
  const char*   motivo;
};

// Quadro binario compacto (<= 250 bytes) para transmissao ESP-NOW intra-galpao
struct __attribute__((packed)) PacoteEspNow {
  char     node_id[16];
  uint32_t uptime_s;
  uint8_t  semana_lote;
  float    temp_c;
  float    ur_pct;
  float    itu;
  float    nh3_ppm;
  float    co2_ppm;
  float    lux;
  float    silo_nivel_pct;
  float    vazao_agua_lmin;
  uint8_t  exaustor_pwm_pct;
  uint8_t  flags_atuadores; // bit0=vent_min, bit1=neb, bit2=luz, bit3=aquec, bit4=fail_safe
  uint8_t  estado_sistema;
  uint8_t  nivel_alerta;
};

// Filtro de media movel circular sem alocacao dinamica
template <uint8_t N>
class MediaMovel {
public:
  void limpar() {
    indice_ = 0;
    contagem_ = 0;
    soma_ = 0.0f;
    for (uint8_t i = 0; i < N; ++i) {
      amostras_[i] = 0.0f;
    }
  }

  float atualizar(float valor) {
    if (contagem_ == N) {
      soma_ -= amostras_[indice_];
    } else {
      contagem_++;
    }
    amostras_[indice_] = valor;
    soma_ += valor;
    indice_ = (indice_ + 1) % N;
    return soma_ / static_cast<float>(contagem_);
  }

  uint8_t contagem() const { return contagem_; }

private:
  float   amostras_[N] = {0.0f};
  float   soma_        = 0.0f;
  uint8_t indice_      = 0;
  uint8_t contagem_    = 0;
};

// =============================================================================
// 2. INSTANCIAS DE PERIFERICOS E VARIAVEIS DE ESTADO GLOBAL
// =============================================================================

#if AVISENSE_WOKWI_MODE
  static DHT g_dht(PIN_WOKWI_DHT22, DHT22);
#else
  static Adafruit_BME280   g_bme280;
  static BH1750            g_bh1750(I2C_ADDR_BH1750);
  static OneWire           g_oneWire(PIN_DS18B20_DQ);
  static DallasTemperature g_ds18b20(&g_oneWire);
  static bool              g_bme_presente    = false;
  static bool              g_bh1750_presente = false;
  static bool              g_ds18b20_presente = false;
#endif

#if AVISENSE_ENABLE_WIFI_MQTT
  static WiFiClient   g_wifiClient;
  static PubSubClient g_mqttClient(g_wifiClient);
#endif

static MediaMovel<MQ135_JANELA_MEDIA> g_filtroMq135;

static LeituraSensores     g_sensores     = {};
static EstadoAtuadores     g_atuadores    = {};
static DiagnosticoControle g_controle     = {ESTADO_CONFORTO, ALERTA_NORMAL, false, "INICIALIZACAO"};

static uint8_t  g_semana_lote             = 4;       // Padrao: 4a semana (fase de crescimento)
static uint8_t  g_hora_simulada           = 14;      // Hora do dia (0..23) ajustavel via Serial ou RTC
static float    g_mq135_r0_kohm           = MQ135_R0_DEFAULT;
static uint8_t  g_falhas_consecutivas_tur = 0;

// Contadores de temporizacao nao-bloqueante
static uint32_t g_ultima_leitura_ms       = 0;
static uint32_t g_ultima_telemetria_ms    = 0;
#if AVISENSE_ENABLE_WIFI_MQTT
static uint32_t g_ultima_reconexao_ms     = 0;
#endif
static uint32_t g_ultimo_debounce_btn_ms  = 0;
static bool     g_btn_estado_anterior     = true;    // INPUT_PULLUP (repouso = HIGH)

// Timestamps anti-curto-ciclo para cada canal de rele
static uint32_t g_ts_rele_vent_min_ms     = 0;
static uint32_t g_ts_rele_nebuliz_ms      = 0;
static uint32_t g_ts_rele_luz_ms          = 0;
static uint32_t g_ts_rele_aquec_ms        = 0;

// Contagem de pulsos de fluxo de agua (YF-S201) via interrupcao de hardware
static volatile uint32_t g_pulsos_agua_isr = 0;
static uint32_t          g_ts_fluxo_ms     = 0;

// Buffer fixo para comandos seriais e payload JSON
static char    g_serial_cmd_buf[64] = {0};
static uint8_t g_serial_cmd_len     = 0;

// =============================================================================
// 3. FUNCOES AUXILIARES DE NOMENCLATURA E MATEMATICA INSTRUMENTAL
// =============================================================================

const char* nomeEstadoSistema(EstadoSistema st) {
  switch (st) {
    case ESTADO_AQUECIMENTO:    return "AQUECIMENTO";
    case ESTADO_CONFORTO:       return "CONFORTO";
    case ESTADO_VENT_MINIMA:    return "VENTILACAO_MINIMA";
    case ESTADO_EXAUSTAO_PWM:   return "EXAUSTAO_PWM";
    case ESTADO_NEBULIZACAO:    return "NEBULIZACAO";
    case ESTADO_EMERGENCIA_GAS: return "EMERGENCIA_GAS";
    case ESTADO_FAIL_SAFE:      return "FAIL_SAFE";
    default:                    return "DESCONHECIDO";
  }
}

const char* nomeNivelAlerta(NivelAlerta nv) {
  switch (nv) {
    case ALERTA_NORMAL:  return "NORMAL";
    case ALERTA_ATENCAO: return "ATENCAO";
    case ALERTA_CRITICO: return "CRITICO";
    default:             return "DESCONHECIDO";
  }
}

/**
 * @brief Indice de Temperatura e Umidade (Thom, 1959) - identico ao Ciclo 05.
 *        ITU = 0.8 * T + (UR / 100) * (T - 14.4) + 46.4
 */
float calcularITU(float temp_c, float ur_pct) {
  return 0.8f * temp_c + (ur_pct / 100.0f) * (temp_c - 14.4f) + 46.4f;
}

/**
 * @brief Aplica curva de calibracao linear do BME280 (Ciclo 05).
 */
float calibrarTemperaturaBME(float t_bruta_c) {
  return CAL_BME_T_A * t_bruta_c + CAL_BME_T_B;
}

float calibrarUmidadeBME(float ur_bruta_pct) {
  float ur = CAL_BME_UR_A * ur_bruta_pct + CAL_BME_UR_B;
  if (ur < 0.0f)   ur = 0.0f;
  if (ur > 100.0f) ur = 100.0f;
  return ur;
}

/**
 * @brief Converte tensao medida no ADC1 (GPIO34) em concentracao estimada de NH3 (ppm),
 *        reconstruindo V_RL antes do divisor 10k/15k e aplicando compensacao T/UR (Ciclo 05).
 */
float calcularNh3Compensada(float v_adc_v, float temp_c, float ur_pct, float r0_kohm, float* rs_out_kohm) {
  // Limita tensao para evitar divisao por zero ou saturacao fisica
  float v_adc_seguro = v_adc_v;
  if (v_adc_seguro < 0.05f) v_adc_seguro = 0.05f;
  float v_adc_max = MQ135_VC_V * MQ135_K_DIV - 0.05f; // ~2.95 V
  if (v_adc_seguro > v_adc_max) v_adc_seguro = v_adc_max;

  // Reconstrucao de V_RL na saida A0 do modulo MQ-135 (antes do divisor k_div = 0.60)
  float v_rl = v_adc_seguro / MQ135_K_DIV;
  float rs_kohm = MQ135_RL_KOHM * ((MQ135_VC_V - v_rl) / v_rl);
  if (rs_kohm < 0.5f) rs_kohm = 0.5f;
  if (rs_out_kohm != nullptr) {
    *rs_out_kohm = rs_kohm;
  }

  // Fator de compensacao higrotermica (ajustado por MQO multivariado no Ciclo 05)
  float expoente_tur = CAL_MQ135_KT * (temp_c - MQ135_T_REF_C)
                     + CAL_MQ135_KUR * (ur_pct - MQ135_UR_REF_PCT);
  float k_tur = expf(expoente_tur);
  if (k_tur < 0.25f) k_tur = 0.25f;

  float razao_corrigida = (rs_kohm / r0_kohm) / k_tur;
  if (razao_corrigida < 0.05f) razao_corrigida = 0.05f;

  float nh3_ppm = CAL_MQ135_A * powf(razao_corrigida, CAL_MQ135_B);
  if (nh3_ppm < 0.0f) nh3_ppm = 0.0f;
  if (nh3_ppm > MQ135_NH3_MAX_CLAMP) nh3_ppm = MQ135_NH3_MAX_CLAMP;
  return nh3_ppm;
}

/**
 * @brief Converte tempo de eco (us) e temperatura do ar no silo (°C) em distancia (cm)
 *        usando v_som(T) = 331.3 + 0.606*T e regressao de offset do Ciclo 05.
 */
float calcularDistanciaUltrassomCm(uint32_t dt_us, float temp_ar_c) {
  float v_som_ms = 331.3f + 0.606f * temp_ar_c;
  float d_bruta_cm = (v_som_ms * static_cast<float>(dt_us)) / 20000.0f;
  float d_cal_cm = CAL_HCSR04_A * d_bruta_cm + CAL_HCSR04_B;
  if (d_cal_cm < 2.0f) d_cal_cm = 2.0f;
  return d_cal_cm;
}

float converterDistanciaParaNivelSiloPct(float dist_cm) {
  float faixa = SILO_ALTURA_VAZIO_CM - SILO_DIST_CHEIO_CM;
  if (faixa <= 1.0f) return 0.0f;
  float pct = ((SILO_ALTURA_VAZIO_CM - dist_cm) / faixa) * 100.0f;
  if (pct < 0.0f)   pct = 0.0f;
  if (pct > 100.0f) pct = 100.0f;
  return pct;
}

/**
 * @brief Mediana de um pequeno vetor (descarta ecos espurios de poeira no silo).
 */
float calcularMediana(float* valores, uint8_t n) {
  if (n == 0) return -1.0f;
  for (uint8_t i = 0; i < n; ++i) {
    for (uint8_t j = i + 1; j < n; ++j) {
      if (valores[j] < valores[i]) {
        float tmp = valores[i];
        valores[i] = valores[j];
        valores[j] = tmp;
      }
    }
  }
  return valores[n / 2];
}

// =============================================================================
// 4. INTERRUPCOES E DRIVERS DE SENSORES
// =============================================================================

void IRAM_ATTR isrPulsoAgua() {
  g_pulsos_agua_isr++;
}

#if AVISENSE_ENABLE_MHZ19B
static uint8_t calcularChecksumMHZ19(const uint8_t* frame) {
  uint8_t soma = 0;
  for (uint8_t i = 1; i < 8; ++i) {
    soma += frame[i];
  }
  return static_cast<uint8_t>(0xFF - soma + 1);
}

static void desativarABCMHZ19B() {
  // Comando Winsen 0x79 0x00: desativa calibracao automatica de linha de base (ABC)
  // Obrigatorio em aviarios pois CO2 raramente cai para 400 ppm com lote alojado.
  const uint8_t cmd_abc_off[9] = {0xFF, 0x01, 0x79, 0x00, 0x00, 0x00, 0x00, 0x00, 0x86};
  Serial2.write(cmd_abc_off, sizeof(cmd_abc_off));
}

static bool lerMHZ19B(float* co2_out_ppm) {
  const uint8_t cmd_ler[9] = {0xFF, 0x01, 0x86, 0x00, 0x00, 0x00, 0x00, 0x00, 0x79};
  while (Serial2.available()) {
    Serial2.read();
  }
  Serial2.write(cmd_ler, sizeof(cmd_ler));

  uint8_t resp[9] = {0};
  uint8_t lidos = 0;
  uint32_t inicio = millis();
  while (lidos < 9 && (millis() - inicio) < 120UL) {
    if (Serial2.available()) {
      resp[lidos++] = static_cast<uint8_t>(Serial2.read());
    }
  }
  if (lidos != 9 || resp[0] != 0xFF || resp[1] != 0x86) {
    return false;
  }
  if (calcularChecksumMHZ19(resp) != resp[8]) {
    return false;
  }
  uint16_t ppm = (static_cast<uint16_t>(resp[2]) << 8) | resp[3];
  if (ppm < 350 || ppm > 10000) {
    return false;
  }
  *co2_out_ppm = static_cast<float>(ppm);
  return true;
}
#endif

static bool lerUltrassomSilo(float temp_ar_c, float* dist_cm_out, float* nivel_pct_out) {
  float amostras[HCSR04_NUM_PINGS];
  uint8_t validas = 0;

  for (uint8_t i = 0; i < HCSR04_NUM_PINGS; ++i) {
    digitalWrite(PIN_HCSR04_TRIG, LOW);
    delayMicroseconds(2);
    digitalWrite(PIN_HCSR04_TRIG, HIGH);
    delayMicroseconds(10);
    digitalWrite(PIN_HCSR04_TRIG, LOW);

    // Timeout de 25 ms (~4,2 m ida e volta) impede travamento do loop
    uint32_t dt_us = pulseIn(PIN_HCSR04_ECHO, HIGH, 25000UL);
    if (dt_us > 100UL && dt_us < 24500UL) {
      amostras[validas++] = calcularDistanciaUltrassomCm(dt_us, temp_ar_c);
    }
    delay(15); // Evita eco residual do pulso anterior
  }

  if (validas == 0) {
    return false;
  }
  float mediana_cm = calcularMediana(amostras, validas);
  *dist_cm_out = mediana_cm;
  *nivel_pct_out = converterDistanciaParaNivelSiloPct(mediana_cm);
  return true;
}

static void lerSensoresCompletos(uint32_t agora_ms) {
  float t_bruta = NAN;
  float ur_bruta = NAN;
  float pressao = 1013.25f;
  float t_cama = NAN;
  float lux_medido = 0.0f;

#if AVISENSE_WOKWI_MODE
  // No Wokwi: DHT22 fornece T/UR interativos; aplicamos a mesma validacao de faixa
  t_bruta = g_dht.readTemperature();
  ur_bruta = g_dht.readHumidity();
  pressao = 971.0f; // Pressao tipica de Medianeira-PR (~410 m de altitude)
  t_cama = t_bruta;

  // Fotoresistor analogico no GPIO35 mapeado para 0..50 lux (faixa avicola)
  uint32_t mv_ldr = analogReadMilliVolts(PIN_WOKWI_LDR_AO);
  // Modulo LDR Wokwi entrega tensao menor quanto maior a iluminancia
  float frac_luz = 1.0f - (static_cast<float>(mv_ldr) / 3300.0f);
  if (frac_luz < 0.0f) frac_luz = 0.0f;
  if (frac_luz > 1.0f) frac_luz = 1.0f;
  lux_medido = frac_luz * 50.0f;
#else
  if (g_bme_presente) {
    g_bme280.takeForcedMeasurement(); // Modo Forced reduz autoaquecimento do sensor
    t_bruta = g_bme280.readTemperature();
    ur_bruta = g_bme280.readHumidity();
    pressao = g_bme280.readPressure() / 100.0f;
  }
  if (g_bh1750_presente) {
    float l = g_bh1750.readLightLevel();
    lux_medido = (l >= 0.0f) ? l : 0.0f;
  }
  if (g_ds18b20_presente) {
    g_ds18b20.requestTemperatures();
    float tc = g_ds18b20.getTempCByIndex(0);
    if (tc > -50.0f && tc < 85.0f) {
      t_cama = tc;
    }
  }
#endif

  // Validacao de sanidade fisica de T e UR
  bool leitura_valida = !isnan(t_bruta) && !isnan(ur_bruta)
                        && (t_bruta >= TEMP_SENSOR_MIN_VALIDA) && (t_bruta <= TEMP_SENSOR_MAX_VALIDA)
                        && (ur_bruta >= UR_SENSOR_MIN_VALIDA)  && (ur_bruta <= UR_SENSOR_MAX_VALIDA);

  if (leitura_valida) {
    g_falhas_consecutivas_tur = 0;
    g_sensores.temp_ur_ok = true;
#if AVISENSE_WOKWI_MODE
    // No Wokwi o slider ja representa o valor verdadeiro; mantemos leitura direta
    g_sensores.temp_c = t_bruta;
    g_sensores.ur_pct = ur_bruta;
#else
    g_sensores.temp_c = calibrarTemperaturaBME(t_bruta);
    g_sensores.ur_pct = calibrarUmidadeBME(ur_bruta);
#endif
    g_sensores.pressao_hpa = pressao;
    g_sensores.temp_cama_c = isnan(t_cama) ? g_sensores.temp_c : t_cama;
    g_sensores.itu = calcularITU(g_sensores.temp_c, g_sensores.ur_pct);
  } else {
    if (g_falhas_consecutivas_tur < 255) {
      g_falhas_consecutivas_tur++;
    }
    g_sensores.temp_ur_ok = false;
  }

  g_sensores.lux = lux_medido;

  // MQ-135 (ADC1 GPIO34): media de 8 leituras rapidas + filtro de media movel circular
  uint32_t soma_mv = 0;
  for (uint8_t k = 0; k < 8; ++k) {
    soma_mv += analogReadMilliVolts(PIN_MQ135_ADC);
  }
  float v_adc_inst = (static_cast<float>(soma_mv) / 8.0f) / 1000.0f;
  float v_adc_filtrado = g_filtroMq135.atualizar(v_adc_inst);
  g_sensores.mq135_v_adc = v_adc_filtrado;

  float t_comp = g_sensores.temp_ur_ok ? g_sensores.temp_c : MQ135_T_REF_C;
  float ur_comp = g_sensores.temp_ur_ok ? g_sensores.ur_pct : MQ135_UR_REF_PCT;
  g_sensores.nh3_ppm = calcularNh3Compensada(
    v_adc_filtrado, t_comp, ur_comp, g_mq135_r0_kohm, &g_sensores.mq135_rs_kohm
  );

  // MH-Z19B (CO2 NDIR opcional)
#if AVISENSE_ENABLE_MHZ19B
  float co2_lido = -1.0f;
  g_sensores.co2_ok = lerMHZ19B(&co2_lido);
  g_sensores.co2_ppm = g_sensores.co2_ok ? co2_lido : -1.0f;
#else
  g_sensores.co2_ok = false;
  g_sensores.co2_ppm = -1.0f;
#endif

  // Modulo de manejo (HC-SR04 silo + YF-S201 vazao agua)
#if AVISENSE_ENABLE_MANEJO
  float dist_cm = 0.0f;
  float nivel_pct = 0.0f;
  g_sensores.silo_ok = lerUltrassomSilo(t_comp, &dist_cm, &nivel_pct);
  if (g_sensores.silo_ok) {
    g_sensores.silo_dist_cm = dist_cm;
    g_sensores.silo_nivel_pct = nivel_pct;
  }

  uint32_t dt_fluxo_ms = agora_ms - g_ts_fluxo_ms;
  if (dt_fluxo_ms >= 1000UL) {
    noInterrupts();
    uint32_t pulsos = g_pulsos_agua_isr;
    g_pulsos_agua_isr = 0;
    interrupts();

    g_ts_fluxo_ms = agora_ms;
    float freq_hz = static_cast<float>(pulsos) / (static_cast<float>(dt_fluxo_ms) / 1000.0f);
    if (pulsos == 0) {
      g_sensores.vazao_agua_lmin = 0.0f;
    } else {
      g_sensores.vazao_agua_lmin = CAL_YFS201_A * freq_hz + CAL_YFS201_B;
      g_sensores.agua_acumulada_l += static_cast<float>(pulsos) / CAL_YFS201_PULSOS_L;
    }
  }
#endif
}

// =============================================================================
// 5. APLICACAO SEGURA DE ATUADORES (ANTI-CURTO-CICLO + PWM 25 kHz)
// =============================================================================

static void escreverPWMExaustor(uint8_t pwm_pct) {
  if (pwm_pct > 100) pwm_pct = 100;
  uint32_t duty = (static_cast<uint32_t>(pwm_pct) * 255UL) / 100UL;
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
  ledcWrite(PIN_PWM_EXAUSTOR, duty);
#else
  ledcWrite(PWM_EXAUSTOR_CHANNEL, duty);
#endif
}

static bool aplicarReleComProtecao(
  uint8_t pino,
  bool* estado_atual,
  bool estado_desejado,
  uint32_t* ultimo_toggle_ms,
  uint32_t agora_ms,
  bool forcar_imediato
) {
  if (*estado_atual == estado_desejado) {
    return false;
  }
  if (!forcar_imediato && (*ultimo_toggle_ms != 0)
      && ((agora_ms - *ultimo_toggle_ms) < RELE_TEMPO_MIN_COMUTACAO_MS)) {
    return false; // Protege contator AC contra chaveamento excessivo
  }
  *estado_atual = estado_desejado;
  *ultimo_toggle_ms = agora_ms;
  digitalWrite(pino, estado_desejado ? RELE_NIVEL_ATIVO : RELE_NIVEL_INATIVO);
  return true;
}

static void inicializarHardwareAtuadores() {
  // Regra critica do Ciclo 03: escrever nivel INATIVO ANTES de configurar OUTPUT
  // impede o acionamento momentaneo (glitch) de reles ativo-baixo durante o boot.
  digitalWrite(PIN_RELAY_VENT_MIN, RELE_NIVEL_INATIVO);
  digitalWrite(PIN_RELAY_NEBULIZ,  RELE_NIVEL_INATIVO);
  digitalWrite(PIN_RELAY_LUZ,      RELE_NIVEL_INATIVO);
  digitalWrite(PIN_RELAY_AQUEC,    RELE_NIVEL_INATIVO);

  pinMode(PIN_RELAY_VENT_MIN, OUTPUT);
  pinMode(PIN_RELAY_NEBULIZ,  OUTPUT);
  pinMode(PIN_RELAY_LUZ,      OUTPUT);
  pinMode(PIN_RELAY_AQUEC,    OUTPUT);

#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
  ledcAttach(PIN_PWM_EXAUSTOR, PWM_EXAUSTOR_FREQ_HZ, PWM_EXAUSTOR_RES_BITS);
#else
  ledcSetup(PWM_EXAUSTOR_CHANNEL, PWM_EXAUSTOR_FREQ_HZ, PWM_EXAUSTOR_RES_BITS);
  ledcAttachPin(PIN_PWM_EXAUSTOR, PWM_EXAUSTOR_CHANNEL);
#endif
  escreverPWMExaustor(0);
}

// =============================================================================
// 6. LOGICA DE CONTROLE EM MALHA FECHADA (1a A 6a SEMANA + FAIL-SAFE)
// =============================================================================

static bool horarioDentroDoFotoperiodo(uint8_t hora_atual, uint8_t duracao_horas) {
  if (duracao_horas >= 24) return true;
  uint8_t hora_relativa = (hora_atual + 24 - HORA_INICIO_FOTOPERIODO) % 24;
  return hora_relativa < duracao_horas;
}

/**
 * @brief Avalia a maquina de estados de controle ambiental de forma pura e deterministica.
 *        Pode ser executada offline no ESP32 ou testada diretamente em bancada/host.
 */
void avaliarLogicaControle(
  const LeituraSensores& s,
  const SetpointSemana& sp,
  uint8_t falhas_tur,
  uint8_t hora_atual,
  uint32_t agora_ms,
  const EstadoAtuadores& atual,
  EstadoAtuadores* desejado,
  DiagnosticoControle* diag,
  bool* forcar_seguranca
) {
  *desejado = atual;
  *forcar_seguranca = false;
  diag->fail_safe_ativo = false;
  diag->nivel_alerta = ALERTA_NORMAL;
  diag->estado = ESTADO_CONFORTO;
  diag->motivo = "FAIXA_TERMONEUTRALIDADE";

  // ---------------------------------------------------------------------------
  // 6.1 MODO FAIL-SAFE (falha persistente no sensor primario de T/UR)
  // ---------------------------------------------------------------------------
  if (!s.temp_ur_ok && falhas_tur >= N_MAX_FALHAS_SENSOR) {
    desejado->aquecimento      = false; // Jamais manter aquecedor ligado sem leitura de T
    desejado->nebulizacao      = false; // Evita encharcar a cama sem leitura de UR
    desejado->vent_minima      = true;  // Garante renovacao basica de ar
    desejado->exaustor_pwm_pct = 50;    // Ventilacao de contingencia
    desejado->iluminacao       = horarioDentroDoFotoperiodo(hora_atual, sp.fotoperiodo_horas);

    diag->estado          = ESTADO_FAIL_SAFE;
    diag->nivel_alerta    = ALERTA_CRITICO;
    diag->fail_safe_ativo = true;
    diag->motivo          = "FALHA_SENSOR_T_UR_CONTINGENCIA";
    *forcar_seguranca     = true;
    return;
  }

  // Se houve apenas 1 ou 2 falhas pontuais, mantem estado atual aguardando proxima leitura
  if (!s.temp_ur_ok) {
    diag->nivel_alerta = ALERTA_ATENCAO;
    diag->motivo = "LEITURA_T_UR_INSTAVEL";
    return;
  }

  // ---------------------------------------------------------------------------
  // 6.2 AQUECIMENTO COM HISTERESE E TRAVA DE SEGURANCA DE SOFTWARE (36 C)
  // ---------------------------------------------------------------------------
  bool aquec_desejado = atual.aquecimento;
  if (s.temp_c >= TEMP_CORTE_AQUEC_MAX_C) {
    aquec_desejado = false;
    *forcar_seguranca = true;
  } else if (s.temp_c < sp.temp_min_c) {
    aquec_desejado = true;
  } else if (s.temp_c >= sp.temp_alvo_c) {
    aquec_desejado = false;
  }

  // ---------------------------------------------------------------------------
  // 6.3 EXAUSTAO GRADUAL PWM (TEMPERATURA + ITU + QUALIDADE DO AR NH3/CO2)
  // ---------------------------------------------------------------------------
  uint8_t pwm_termico = 0;
  if (s.temp_c > sp.temp_max_c) {
    // Rampa proporcional de 30% (em temp_max) ate 100% (em temp_max + 4.0 C)
    float excesso_c = s.temp_c - sp.temp_max_c;
    float fracao = excesso_c / 4.0f;
    if (fracao > 1.0f) fracao = 1.0f;
    pwm_termico = static_cast<uint8_t>(
      PWM_EXAUSTOR_MIN_PCT + fracao * static_cast<float>(100 - PWM_EXAUSTOR_MIN_PCT)
    );
  } else if (atual.exaustor_pwm_pct > 0 && s.temp_c > (sp.temp_max_c - HIST_TEMP_C)) {
    // Histerese de desligamento: mantem velocidade minima ate baixar 0,8 C
    pwm_termico = PWM_EXAUSTOR_MIN_PCT;
  }

  if (s.itu >= sp.itu_critico) {
    pwm_termico = 100;
  } else if (s.itu >= sp.itu_alerta && pwm_termico < 70) {
    pwm_termico = 70;
  }

  // Avaliacao de gases (NH3 obrigatoria via MQ-135; CO2 quando MH-Z19B estiver ativo)
  bool gas_critico = (s.nh3_ppm >= sp.nh3_critico_ppm)
                     || (s.co2_ok && s.co2_ppm >= sp.co2_critico_ppm);
  bool gas_alerta  = (s.nh3_ppm >= sp.nh3_alerta_ppm)
                     || (s.co2_ok && s.co2_ppm >= sp.co2_alerta_ppm);
  bool gas_hist    = (s.nh3_ppm >= (sp.nh3_alerta_ppm - HIST_NH3_PPM))
                     || (s.co2_ok && s.co2_ppm >= (sp.co2_alerta_ppm - HIST_CO2_PPM));

  uint8_t pwm_gas = 0;
  if (gas_critico) {
    pwm_gas = 100;
  } else if (gas_alerta) {
    pwm_gas = 65;
  } else if (atual.exaustor_pwm_pct >= 65 && gas_hist) {
    pwm_gas = 50;
  }

  uint8_t pwm_final = (pwm_gas > pwm_termico) ? pwm_gas : pwm_termico;

  // Bloqueio de conflito: exaustao forte/emergencia gas nao opera junto com aquecimento
  if (pwm_final >= 65 || s.temp_c >= sp.temp_max_c) {
    aquec_desejado = false;
  }

  // ---------------------------------------------------------------------------
  // 6.4 VENTILACAO MINIMA TEMPORIZADA (EVITA ACUMULO DE NH3/CO2 EM DIAS FRIOS)
  // ---------------------------------------------------------------------------
  uint32_t ciclo_ms = static_cast<uint32_t>(sp.vent_min_ciclo_s) * 1000UL;
  uint32_t on_ms    = static_cast<uint32_t>(sp.vent_min_on_s) * 1000UL;
  bool janela_vent_min = (ciclo_ms > 0) && ((agora_ms % ciclo_ms) < on_ms);
  bool vent_min_desejada = (pwm_final > 0) || janela_vent_min;

  // ---------------------------------------------------------------------------
  // 6.5 NEBULIZACAO PULSADA (20s ON / 40s OFF) COM BLOQUEIO POR UR >= 80%
  // ---------------------------------------------------------------------------
  bool demanda_neb = sp.nebulizacao_permitida
                     && !aquec_desejado
                     && ((s.temp_c >= (sp.temp_max_c + 1.5f)) || (s.itu >= sp.itu_alerta));

  bool ur_permite_neb = atual.nebulizacao
                        ? (s.ur_pct < UR_BLOQUEIO_NEBULIZ_PCT)
                        : (s.ur_pct < (UR_BLOQUEIO_NEBULIZ_PCT - HIST_UR_PCT));

  uint32_t ciclo_neb_ms = NEBULIZACAO_PULSO_ON_MS + NEBULIZACAO_PULSO_OFF_MS;
  bool pulso_neb_ativo  = (agora_ms % ciclo_neb_ms) < NEBULIZACAO_PULSO_ON_MS;
  bool neb_desejada     = demanda_neb && ur_permite_neb && pulso_neb_ativo;

  // ---------------------------------------------------------------------------
  // 6.6 FOTOPERIODO E ILUMINACAO LED COM HISTERESE DE LUX
  // ---------------------------------------------------------------------------
  bool luz_desejada = atual.iluminacao;
  if (horarioDentroDoFotoperiodo(hora_atual, sp.fotoperiodo_horas)) {
    if (s.lux < (sp.lux_alvo - HIST_LUX)) {
      luz_desejada = true;
    } else if (s.lux > (sp.lux_alvo + HIST_LUX)) {
      luz_desejada = false;
    }
  } else {
    luz_desejada = false;
  }

  // ---------------------------------------------------------------------------
  // 6.7 CLASSIFICACAO DO ESTADO GLOBAL E NIVEL DE ALERTA
  // ---------------------------------------------------------------------------
  desejado->aquecimento      = aquec_desejado;
  desejado->vent_minima      = vent_min_desejada;
  desejado->nebulizacao      = neb_desejada;
  desejado->iluminacao       = luz_desejada;
  desejado->exaustor_pwm_pct = pwm_final;

  if (gas_critico) {
    diag->estado       = ESTADO_EMERGENCIA_GAS;
    diag->nivel_alerta = ALERTA_CRITICO;
    diag->motivo       = "NH3_OU_CO2_CRITICO";
    *forcar_seguranca  = true;
  } else if (s.itu >= sp.itu_critico || s.temp_c >= (sp.temp_max_c + 4.0f)) {
    diag->estado       = demanda_neb && ur_permite_neb ? ESTADO_NEBULIZACAO : ESTADO_EXAUSTAO_PWM;
    diag->nivel_alerta = ALERTA_CRITICO;
    diag->motivo       = "ESTRESSE_TERMICO_CRITICO";
    *forcar_seguranca  = true;
  } else if (demanda_neb && ur_permite_neb) {
    diag->estado       = ESTADO_NEBULIZACAO;
    diag->nivel_alerta = ALERTA_ATENCAO;
    diag->motivo       = "RESFRIAMENTO_EVAPORATIVO";
  } else if (pwm_final > 0) {
    diag->estado       = ESTADO_EXAUSTAO_PWM;
    diag->nivel_alerta = (gas_alerta || s.itu >= sp.itu_alerta) ? ALERTA_ATENCAO : ALERTA_NORMAL;
    diag->motivo       = gas_alerta ? "EXAUSTAO_POR_GAS" : "EXAUSTAO_TERMICA_PWM";
  } else if (aquec_desejado) {
    diag->estado       = ESTADO_AQUECIMENTO;
    diag->nivel_alerta = (s.temp_c < (sp.temp_min_c - 2.0f)) ? ALERTA_ATENCAO : ALERTA_NORMAL;
    diag->motivo       = "AQUECIMENTO_ATIVO";
  } else if (vent_min_desejada) {
    diag->estado       = ESTADO_VENT_MINIMA;
    diag->nivel_alerta = ALERTA_NORMAL;
    diag->motivo       = "CICLO_VENTILACAO_MINIMA";
  } else {
    diag->estado       = ESTADO_CONFORTO;
    diag->nivel_alerta = ALERTA_NORMAL;
    diag->motivo       = "FAIXA_TERMONEUTRALIDADE";
  }

  // Eleva alerta de atencao se o silo de racao estiver abaixo do limite minimo
  if (s.silo_ok && s.silo_nivel_pct < SILO_ALERTA_BAIXO_PCT && diag->nivel_alerta == ALERTA_NORMAL) {
    diag->nivel_alerta = ALERTA_ATENCAO;
    diag->motivo       = "SILO_RACAO_BAIXO";
  }
}

static void executarCicloControle(uint32_t agora_ms) {
  const SetpointSemana& sp = obterSetpointSemana(g_semana_lote);
  EstadoAtuadores desejado = {};
  bool forcar_seguranca = false;

  avaliarLogicaControle(
    g_sensores, sp, g_falhas_consecutivas_tur, g_hora_simulada, agora_ms,
    g_atuadores, &desejado, &g_controle, &forcar_seguranca
  );

  aplicarReleComProtecao(
    PIN_RELAY_VENT_MIN, &g_atuadores.vent_minima, desejado.vent_minima,
    &g_ts_rele_vent_min_ms, agora_ms, forcar_seguranca
  );
  aplicarReleComProtecao(
    PIN_RELAY_NEBULIZ, &g_atuadores.nebulizacao, desejado.nebulizacao,
    &g_ts_rele_nebuliz_ms, agora_ms, forcar_seguranca
  );
  aplicarReleComProtecao(
    PIN_RELAY_LUZ, &g_atuadores.iluminacao, desejado.iluminacao,
    &g_ts_rele_luz_ms, agora_ms, false
  );
  // Corte de aquecimento por seguranca nunca espera tempo minimo de comutacao
  bool corte_aquec = (!desejado.aquecimento) && (forcar_seguranca || g_sensores.temp_c >= TEMP_CORTE_AQUEC_MAX_C);
  aplicarReleComProtecao(
    PIN_RELAY_AQUEC, &g_atuadores.aquecimento, desejado.aquecimento,
    &g_ts_rele_aquec_ms, agora_ms, corte_aquec
  );

  g_atuadores.exaustor_pwm_pct = desejado.exaustor_pwm_pct;
  escreverPWMExaustor(g_atuadores.exaustor_pwm_pct);

  // LED onboard pisca em alerta/fail-safe e permanece aceso em operacao normal
  if (g_controle.nivel_alerta == ALERTA_CRITICO) {
    digitalWrite(PIN_LED_STATUS, ((agora_ms / 250UL) % 2UL) ? HIGH : LOW);
  } else {
    digitalWrite(PIN_LED_STATUS, HIGH);
  }
}

// =============================================================================
// 7. TELEMETRIA JSON, MQTT, THINGSPEAK E ESP-NOW
// =============================================================================

/**
 * @brief Serializa telemetria completa em buffer estatico (zero alocacao no heap).
 */
int formatarPayloadJson(
  char* out_buf,
  size_t out_size,
  uint32_t uptime_s,
  uint8_t semana,
  uint8_t hora_atual,
  const LeituraSensores& s,
  const EstadoAtuadores& a,
  const DiagnosticoControle& c
) {
  char co2_str[16];
  if (s.co2_ok && s.co2_ppm >= 0.0f) {
    snprintf(co2_str, sizeof(co2_str), "%.0f", s.co2_ppm);
  } else {
    snprintf(co2_str, sizeof(co2_str), "null");
  }

  char silo_str[16];
  if (s.silo_ok) {
    snprintf(silo_str, sizeof(silo_str), "%.1f", s.silo_nivel_pct);
  } else {
    snprintf(silo_str, sizeof(silo_str), "null");
  }

  return snprintf(
    out_buf, out_size,
    "{\"node_id\":\"%s\",\"galpao\":\"%s\",\"fw\":\"%s\",\"wokwi\":%s,"
    "\"uptime_s\":%lu,\"semana_lote\":%u,\"hora_dia\":%u,"
    "\"sensores\":{\"temp_c\":%.2f,\"ur_pct\":%.1f,\"pressao_hpa\":%.1f,"
    "\"temp_cama_c\":%.2f,\"itu\":%.2f,\"nh3_ppm\":%.2f,\"co2_ppm\":%s,"
    "\"lux\":%.1f,\"silo_pct\":%s,\"vazao_lmin\":%.2f,\"agua_total_l\":%.2f},"
    "\"atuadores\":{\"vent_min\":%s,\"exaustor_pwm_pct\":%u,\"nebulizacao\":%s,"
    "\"aquecimento\":%s,\"iluminacao\":%s},"
    "\"controle\":{\"estado\":\"%s\",\"nivel_alerta\":\"%s\",\"fail_safe\":%s,\"motivo\":\"%s\"}}",
    AVISENSE_NODE_ID, AVISENSE_GALPAO_ID, AVISENSE_FW_VERSION,
    AVISENSE_WOKWI_MODE ? "true" : "false",
    static_cast<unsigned long>(uptime_s),
    static_cast<unsigned int>(semana),
    static_cast<unsigned int>(hora_atual),
    s.temp_c, s.ur_pct, s.pressao_hpa,
    s.temp_cama_c, s.itu, s.nh3_ppm, co2_str,
    s.lux, silo_str, s.vazao_agua_lmin, s.agua_acumulada_l,
    a.vent_minima ? "true" : "false",
    static_cast<unsigned int>(a.exaustor_pwm_pct),
    a.nebulizacao ? "true" : "false",
    a.aquecimento ? "true" : "false",
    a.iluminacao ? "true" : "false",
    nomeEstadoSistema(c.estado),
    nomeNivelAlerta(c.nivel_alerta),
    c.fail_safe_ativo ? "true" : "false",
    c.motivo
  );
}

#if AVISENSE_ENABLE_ESPNOW
static void enviarQuadroEspNow(uint32_t uptime_s) {
  PacoteEspNow pkt = {};
  strncpy(pkt.node_id, AVISENSE_NODE_ID, sizeof(pkt.node_id) - 1);
  pkt.uptime_s         = uptime_s;
  pkt.semana_lote      = g_semana_lote;
  pkt.temp_c           = g_sensores.temp_c;
  pkt.ur_pct           = g_sensores.ur_pct;
  pkt.itu              = g_sensores.itu;
  pkt.nh3_ppm          = g_sensores.nh3_ppm;
  pkt.co2_ppm          = g_sensores.co2_ppm;
  pkt.lux              = g_sensores.lux;
  pkt.silo_nivel_pct   = g_sensores.silo_ok ? g_sensores.silo_nivel_pct : -1.0f;
  pkt.vazao_agua_lmin  = g_sensores.vazao_agua_lmin;
  pkt.exaustor_pwm_pct = g_atuadores.exaustor_pwm_pct;
  pkt.flags_atuadores  = (g_atuadores.vent_minima ? 0x01 : 0)
                       | (g_atuadores.nebulizacao ? 0x02 : 0)
                       | (g_atuadores.iluminacao  ? 0x04 : 0)
                       | (g_atuadores.aquecimento ? 0x08 : 0)
                       | (g_controle.fail_safe_ativo ? 0x10 : 0);
  pkt.estado_sistema   = static_cast<uint8_t>(g_controle.estado);
  pkt.nivel_alerta     = static_cast<uint8_t>(g_controle.nivel_alerta);

  esp_now_send(ESPNOW_GATEWAY_MAC, reinterpret_cast<const uint8_t*>(&pkt), sizeof(pkt));
}
#endif

#if AVISENSE_ENABLE_WIFI_MQTT
static void manterConectividadeNaoBloqueante(uint32_t agora_ms) {
  if (WiFi.status() == WL_CONNECTED) {
    if (!g_mqttClient.connected() && (agora_ms - g_ultima_reconexao_ms) >= INTERVALO_RECONEXAO_NET_MS) {
      g_ultima_reconexao_ms = agora_ms;
      g_mqttClient.connect(AVISENSE_NODE_ID);
    }
    if (g_mqttClient.connected()) {
      g_mqttClient.loop();
    }
  } else if ((agora_ms - g_ultima_reconexao_ms) >= INTERVALO_RECONEXAO_NET_MS) {
    g_ultima_reconexao_ms = agora_ms;
    WiFi.begin(WIFI_SSID_PADRAO, WIFI_PASS_PADRAO);
  }
}
#endif

static void publicarTelemetria(uint32_t agora_ms) {
  char json_buf[640];
  uint32_t uptime_s = agora_ms / 1000UL;
  int len = formatarPayloadJson(
    json_buf, sizeof(json_buf), uptime_s, g_semana_lote, g_hora_simulada,
    g_sensores, g_atuadores, g_controle
  );
  if (len <= 0) return;

  // 1. Saida padrao Serial (integracao Wokwi, depuracao em bancada e logger USB)
  Serial.println(json_buf);

  // 2. Publicacao MQTT (quando habilitada e conectada; nao bloqueia se offline)
#if AVISENSE_ENABLE_WIFI_MQTT
  if (g_mqttClient.connected()) {
    g_mqttClient.publish(MQTT_TOPIC_TELEMETRIA, json_buf);
    if (g_controle.nivel_alerta != ALERTA_NORMAL) {
      g_mqttClient.publish(MQTT_TOPIC_ALERTAS, json_buf);
    }
  }
  #if AVISENSE_ENABLE_THINGSPEAK
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    char url[256];
    snprintf(
      url, sizeof(url),
      "http://api.thingspeak.com/update?api_key=%s&field1=%.2f&field2=%.1f&field3=%.2f&field4=%.2f&field5=%u",
      THINGSPEAK_API_KEY, g_sensores.temp_c, g_sensores.ur_pct, g_sensores.itu,
      g_sensores.nh3_ppm, static_cast<unsigned int>(g_atuadores.exaustor_pwm_pct)
    );
    http.begin(url);
    http.setTimeout(1500);
    http.GET();
    http.end();
  }
  #endif
#endif

  // 3. Quadro binario ESP-NOW para o Gateway local do aviario
#if AVISENSE_ENABLE_ESPNOW
  enviarQuadroEspNow(uptime_s);
#endif
}

// =============================================================================
// 8. INTERFACE SERIAL INTERATIVA E BOTAO FISICO DE SEMANA/CALIBRACAO
// =============================================================================

static void processarComandoSerial(const char* cmd) {
  if (strncmp(cmd, "SEM=", 4) == 0) {
    int sem = atoi(cmd + 4);
    if (sem >= 1 && sem <= TOTAL_SEMANAS_LOTE) {
      g_semana_lote = static_cast<uint8_t>(sem);
      const SetpointSemana& sp = obterSetpointSemana(g_semana_lote);
      Serial.printf(
        "[CLI] Semana ajustada para %u (T_alvo=%.1f C, faixa=%.1f..%.1f C, neb=%s)\n",
        g_semana_lote, sp.temp_alvo_c, sp.temp_min_c, sp.temp_max_c,
        sp.nebulizacao_permitida ? "SIM" : "NAO"
      );
    } else {
      Serial.println("[CLI] Valor invalido. Use SEM=1 ate SEM=6.");
    }
  } else if (strncmp(cmd, "HORA=", 5) == 0) {
    int h = atoi(cmd + 5);
    if (h >= 0 && h <= 23) {
      g_hora_simulada = static_cast<uint8_t>(h);
      Serial.printf("[CLI] Hora simulada ajustada para %02u:00.\n", g_hora_simulada);
    } else {
      Serial.println("[CLI] Valor invalido. Use HORA=0 ate HORA=23.");
    }
  } else if (strcmp(cmd, "CAL_R0") == 0) {
    // Registra o Rs atual em ar limpo como novo R0 de referencia local (apos burn-in 48h)
    if (g_sensores.mq135_rs_kohm > 5.0f) {
      g_mq135_r0_kohm = g_sensores.mq135_rs_kohm;
      Serial.printf("[CLI] Novo R0 do MQ-135 calibrado em ar limpo: %.2f kOhm\n", g_mq135_r0_kohm);
    } else {
      Serial.println("[CLI] Rs fora da faixa segura para calibracao de R0.");
    }
  } else if (strcmp(cmd, "STATUS") == 0) {
    publicarTelemetria(millis());
  } else if (strcmp(cmd, "HELP") == 0) {
    Serial.println("[CLI] Comandos: SEM=1..6 | HORA=0..23 | CAL_R0 | STATUS | HELP");
  }
}

static void lerComandosSeriais() {
  while (Serial.available() > 0) {
    char c = static_cast<char>(Serial.read());
    if (c == '\r' || c == '\n') {
      if (g_serial_cmd_len > 0) {
        g_serial_cmd_buf[g_serial_cmd_len] = '\0';
        processarComandoSerial(g_serial_cmd_buf);
        g_serial_cmd_len = 0;
      }
    } else if (g_serial_cmd_len < (sizeof(g_serial_cmd_buf) - 1)) {
      g_serial_cmd_buf[g_serial_cmd_len++] = c;
    }
  }
}

static void verificarBotaoSemana(uint32_t agora_ms) {
  bool estado_atual = (digitalRead(PIN_BTN_CAL) == HIGH);
  if (!estado_atual && g_btn_estado_anterior && (agora_ms - g_ultimo_debounce_btn_ms) > 300UL) {
    g_ultimo_debounce_btn_ms = agora_ms;
    g_semana_lote = (g_semana_lote % TOTAL_SEMANAS_LOTE) + 1;
    const SetpointSemana& sp = obterSetpointSemana(g_semana_lote);
    Serial.printf(
      "[BTN] Semana do lote avancada para %u (T_alvo=%.1f C, faixa=%.1f..%.1f C)\n",
      g_semana_lote, sp.temp_alvo_c, sp.temp_min_c, sp.temp_max_c
    );
  }
  g_btn_estado_anterior = estado_atual;
}

// =============================================================================
// 9. SETUP E LOOP PRINCIPAL (NAO-BLOQUEANTE + WATCHDOG DE HARDWARE)
// =============================================================================

void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.println("\n==============================================================");
  Serial.printf(" AviSense-OestePR Firmware %s (%s)\n", AVISENSE_FW_VERSION, AVISENSE_NODE_ID);
  Serial.printf(" Modo: %s | Semana inicial: %u\n",
                AVISENSE_WOKWI_MODE ? "SIMULACAO WOKWI" : "HARDWARE CAMPO/BANCADA",
                g_semana_lote);
  Serial.println(" Comandos Serial: SEM=1..6 | HORA=0..23 | CAL_R0 | STATUS | HELP");
  Serial.println("==============================================================");

  // 1. Atuadores em estado seguro ANTES de inicializar perifericos
  inicializarHardwareAtuadores();
  pinMode(PIN_LED_STATUS, OUTPUT);
  pinMode(PIN_BTN_CAL, INPUT_PULLUP);

  // 2. Configuracao do ADC1 (12 bits, atenuacao 11 dB -> ~0 a 3,1 V)
  analogReadResolution(12);
  analogSetPinAttenuation(PIN_MQ135_ADC, ADC_11db);
  g_filtroMq135.limpar();

  // 3. Sensores de ambiencia
#if AVISENSE_WOKWI_MODE
  g_dht.begin();
  analogSetPinAttenuation(PIN_WOKWI_LDR_AO, ADC_11db);
#else
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  Wire.setClock(I2C_CLOCK_HZ);

  g_bme_presente = g_bme280.begin(I2C_ADDR_BME280, &Wire);
  if (g_bme_presente) {
    // Forced Mode (recomendacao Bosch Sensortec) minimiza autoaquecimento
    g_bme280.setSampling(
      Adafruit_BME280::MODE_FORCED,
      Adafruit_BME280::SAMPLING_X2,
      Adafruit_BME280::SAMPLING_X2,
      Adafruit_BME280::SAMPLING_X1,
      Adafruit_BME280::FILTER_X4
    );
  } else {
    Serial.println("[ERRO] BME280 nao detectado no endereco I2C 0x76.");
  }

  g_bh1750_presente = g_bh1750.begin(BH1750::CONTINUOUS_HIGH_RES_MODE, I2C_ADDR_BH1750, &Wire);
  if (!g_bh1750_presente) {
    Serial.println("[AVISO] BH1750 nao detectado no endereco I2C 0x23.");
  }

  g_ds18b20.begin();
  g_ds18b20_presente = (g_ds18b20.getDeviceCount() > 0);
#endif

  // 4. Sensor NDIR CO2 opcional (UART2)
#if AVISENSE_ENABLE_MHZ19B
  Serial2.begin(9600, SERIAL_8N1, PIN_MHZ19_RX, PIN_MHZ19_TX);
  desativarABCMHZ19B();
#endif

  // 5. Modulo de manejo (HC-SR04 silo + YF-S201 fluxo de agua)
#if AVISENSE_ENABLE_MANEJO
  pinMode(PIN_HCSR04_TRIG, OUTPUT);
  digitalWrite(PIN_HCSR04_TRIG, LOW);
  pinMode(PIN_HCSR04_ECHO, INPUT);
  pinMode(PIN_YFS201_PULSE, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_YFS201_PULSE), isrPulsoAgua, RISING);
  g_ts_fluxo_ms = millis();
#endif

  // 6. Comunicacao opcional (Wi-Fi / MQTT / ESP-NOW)
#if AVISENSE_ENABLE_WIFI_MQTT
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID_PADRAO, WIFI_PASS_PADRAO);
  g_mqttClient.setServer(MQTT_BROKER_HOST, MQTT_BROKER_PORT);
#elif AVISENSE_ENABLE_ESPNOW
  WiFi.mode(WIFI_STA);
#endif

#if AVISENSE_ENABLE_ESPNOW
  if (esp_now_init() == ESP_OK) {
    esp_now_peer_info_t peer = {};
    memcpy(peer.peer_addr, ESPNOW_GATEWAY_MAC, 6);
    peer.channel = 0;
    peer.encrypt = false;
    esp_now_add_peer(&peer);
  }
#endif

  // 7. Watchdog de hardware (recupera automaticamente de travamentos por EMI)
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
  esp_task_wdt_config_t wdt_cfg = {
    .timeout_ms = WDT_TIMEOUT_SEGUNDOS * 1000,
    .idle_core_mask = 0,
    .trigger_panic = true
  };
  esp_task_wdt_reconfigure(&wdt_cfg);
  esp_task_wdt_add(NULL);
#else
  esp_task_wdt_init(WDT_TIMEOUT_SEGUNDOS, true);
  esp_task_wdt_add(NULL);
#endif

  // Primeira leitura e avaliacao imediata no boot
  uint32_t agora = millis();
  lerSensoresCompletos(agora);
  executarCicloControle(agora);
  publicarTelemetria(agora);
  g_ultima_leitura_ms = agora;
  g_ultima_telemetria_ms = agora;
}

void loop() {
  esp_task_wdt_reset();

  uint32_t agora_ms = millis();
  lerComandosSeriais();
  verificarBotaoSemana(agora_ms);

#if AVISENSE_ENABLE_WIFI_MQTT
  manterConectividadeNaoBloqueante(agora_ms);
#endif

  if ((agora_ms - g_ultima_leitura_ms) >= INTERVALO_LEITURA_MS) {
    g_ultima_leitura_ms = agora_ms;
    lerSensoresCompletos(agora_ms);
    executarCicloControle(agora_ms);
  }

  if ((agora_ms - g_ultima_telemetria_ms) >= INTERVALO_TELEMETRIA_MS) {
    g_ultima_telemetria_ms = agora_ms;
    publicarTelemetria(agora_ms);
  }
}
