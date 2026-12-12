/**
 * @file modelo_tinyml.h
 * @brief Classificador TinyML embarcado (MLP 4-8-3) de conforto ambiental avicola
 *        para ESP32 — Projeto AviSense-OestePR (PPGTCA / TCA29 — UTFPR Medianeira).
 *
 * Gerado automaticamente por: tinyml/treinar_modelo_tinyml.py (SEED=20260429)
 *
 * AVISO METODOLOGICO:
 *   Os pesos e parametros de normalizacao abaixo foram treinados sobre um
 *   DATASET SINTETICO DE EXEMPLO (n=3600, divisao 80%/20%) baseado nos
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
 *   - Desempenho no conjunto de validacao sintetico (n=720):
 *       Acuracia = 94.86% | Macro-F1 = 0.9487 | Erros graves (0<->2) = 0
 *
 * Casos de referencia para verificacao de paridade Python <-> C++:
 *   Caso 1: Sem 4, T=24.10 C (dT=+0.10 C), UR=62.0%, NH3=6.5 ppm, CO2=1050 ppm -> Classe 0 (Confortavel, p=[0.9998, 0.0002, 0.0000])
 *   Caso 2: Sem 1, T=32.20 C (dT=+0.20 C), UR=60.0%, NH3=5.0 ppm, CO2=1100 ppm -> Classe 0 (Confortavel, p=[0.9996, 0.0004, 0.0000])
 *   Caso 3: Sem 5, T=24.80 C (dT=+2.80 C), UR=61.0%, NH3=8.5 ppm, CO2=1200 ppm -> Classe 1 (Alerta Baixo, p=[0.0122, 0.9871, 0.0007])
 *   Caso 4: Sem 3, T=26.40 C (dT=-0.10 C), UR=64.0%, NH3=16.5 ppm, CO2=1450 ppm -> Classe 1 (Alerta Baixo, p=[0.1085, 0.8915, 0.0000])
 *   Caso 5: Sem 6, T=25.60 C (dT=+5.10 C), UR=82.0%, NH3=14.0 ppm, CO2=1600 ppm -> Classe 2 (Alerta Critico, p=[0.0000, 0.0000, 1.0000])
 *   Caso 6: Sem 2, T=25.00 C (dT=-4.00 C), UR=81.0%, NH3=24.5 ppm, CO2=3350 ppm -> Classe 2 (Alerta Critico, p=[0.0000, 0.0000, 1.0000])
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

enum ClasseConfortoTinyML : uint8_t {
  TINYML_CONFORTAVEL    = 0,
  TINYML_ALERTA_BAIXO   = 1,
  TINYML_ALERTA_CRITICO = 2
};

struct ResultadoTinyML {
  ClasseConfortoTinyML classe;
  float                probabilidades[TINYML_NUM_CLASSES];
  float                confianca;
  float                delta_t_c;
  bool                 co2_estimado;
};

// =============================================================================
// 2. TABELA DE T_ALVO POR SEMANA (SINCRONIZADA COM config_setpoints.h)
// =============================================================================

static const float TINYML_TEMP_ALVO_SEMANA[6] AVISENSE_RODATA = {
  32.00000000f, 29.00000000f, 26.50000000f, 24.00000000f, 22.00000000f, 20.50000000f
};

// =============================================================================
// 3. PARAMETROS DE PADRONIZACAO Z-SCORE (CALCULADOS APENAS NO TREINO)
//    Ordem: [delta_t_c, ur_pct, nh3_ppm, co2_ppm]
// =============================================================================

static const float TINYML_MEDIA_ENTRADAS[TINYML_NUM_ENTRADAS] AVISENSE_RODATA = {
  0.09530259f, 63.45983662f, 12.04693601f, 1747.93120693f
};

static const float TINYML_STD_ENTRADAS[TINYML_NUM_ENTRADAS] AVISENSE_RODATA = {
  2.51972160f, 13.42859002f, 7.99817912f, 811.34167983f
};

// =============================================================================
// 4. PESOS E BIASES TREINADOS DO MLP 4-8-3 (FLOAT32)
// =============================================================================

// Camada Oculta: W1[8][4] (32 floats = 128 bytes)
static const float TINYML_W1[TINYML_NUM_OCULTOS][TINYML_NUM_ENTRADAS] AVISENSE_RODATA = {
  {  1.52559332f,  2.33907420f,  0.90409827f, -1.56613287f },
  { -1.14884509f,  0.65934073f,  1.74574037f,  1.17558311f },
  {  0.42485685f,  2.35162744f, -2.00330446f,  0.80598610f },
  { -0.44950222f,  0.75304558f,  2.57211397f,  0.44137520f },
  { -3.41045615f, -1.71780020f, -0.62583589f, -0.41400726f },
  {  4.21881774f, -2.30580330f,  0.34182282f,  0.12173310f },
  { -0.04693279f, -0.16246942f, -0.05933361f,  4.18488272f },
  {  0.83217582f, -0.99820600f, -0.99136975f, -0.31601809f }
};

// Bias da Camada Oculta: b1[8] (8 floats = 32 bytes)
static const float TINYML_B1[TINYML_NUM_OCULTOS] AVISENSE_RODATA = {
  -1.22706172f, -1.24414244f, -0.89600269f, 1.25221759f, -1.36995523f, 0.22394170f, -1.44444528f, 4.10885095f
};

// Camada de Saida: W2[3][8] (24 floats = 96 bytes)
static const float TINYML_W2[TINYML_NUM_CLASSES][TINYML_NUM_OCULTOS] AVISENSE_RODATA = {
  { -2.02294508f,  0.04443949f, -2.38502336f, -2.03248806f, -3.50008867f, -3.28968359f, -5.47179940f,  2.31428318f },
  { -0.58834159f, -1.46714175f, -0.46545792f,  0.93700044f, -0.65472871f, -0.53301536f,  0.17150765f,  0.30230880f },
  {  1.42052194f,  2.13069302f,  2.08657307f,  1.09784132f,  2.16427603f,  2.24421380f,  1.65269903f, -2.56304055f }
};

// Bias da Camada de Saida: b2[3] (3 floats = 12 bytes)
static const float TINYML_B2[TINYML_NUM_CLASSES] AVISENSE_RODATA = {
  0.61062356f, 2.21319047f, -3.37415664f
};

// =============================================================================
// 5. FUNCOES DE INFERENCIA EMBARCADA (ZERO ALOCACAO DINAMICA NO HEAP)
// =============================================================================

inline const char* tinymlNomeClasse(ClasseConfortoTinyML classe) {
  switch (classe) {
    case TINYML_CONFORTAVEL:    return "CONFORTAVEL";
    case TINYML_ALERTA_BAIXO:   return "ALERTA_BAIXO";
    case TINYML_ALERTA_CRITICO: return "ALERTA_CRITICO";
    default:                    return "DESCONHECIDO";
  }
}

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
) {
  ResultadoTinyML res = {
    TINYML_CONFORTAVEL,
    { 0.0f, 0.0f, 0.0f },
    0.0f,
    delta_t_c,
    co2_estimado
  };

  // 1. Padronizacao Z-score das 4 entradas
  const float x_bruto[TINYML_NUM_ENTRADAS] = { delta_t_c, ur_pct, nh3_ppm, co2_ppm };
  float x_norm[TINYML_NUM_ENTRADAS];
  for (uint8_t j = 0; j < TINYML_NUM_ENTRADAS; ++j) {
    x_norm[j] = (x_bruto[j] - TINYML_MEDIA_ENTRADAS[j]) / TINYML_STD_ENTRADAS[j];
  }

  // 2. Camada oculta (4 -> 8) com ativacao ReLU
  float oculta[TINYML_NUM_OCULTOS];
  for (uint8_t i = 0; i < TINYML_NUM_OCULTOS; ++i) {
    float soma = TINYML_B1[i];
    for (uint8_t j = 0; j < TINYML_NUM_ENTRADAS; ++j) {
      soma += TINYML_W1[i][j] * x_norm[j];
    }
    oculta[i] = (soma > 0.0f) ? soma : 0.0f;
  }

  // 3. Camada de saida (8 -> 3) -> logits
  float logits[TINYML_NUM_CLASSES];
  float max_logit = -1e30f;
  for (uint8_t k = 0; k < TINYML_NUM_CLASSES; ++k) {
    float soma = TINYML_B2[k];
    for (uint8_t i = 0; i < TINYML_NUM_OCULTOS; ++i) {
      soma += TINYML_W2[k][i] * oculta[i];
    }
    logits[k] = soma;
    if (soma > max_logit) {
      max_logit = soma;
    }
  }

  // 4. Softmax numericamente estavel (subtracao de max_logit evita overflow)
  float soma_exp = 0.0f;
  for (uint8_t k = 0; k < TINYML_NUM_CLASSES; ++k) {
    res.probabilidades[k] = expf(logits[k] - max_logit);
    soma_exp += res.probabilidades[k];
  }

  uint8_t melhor_classe = 0;
  float melhor_prob = -1.0f;
  for (uint8_t k = 0; k < TINYML_NUM_CLASSES; ++k) {
    res.probabilidades[k] = (soma_exp > 0.0f) ? (res.probabilidades[k] / soma_exp) : (1.0f / 3.0f);
    if (res.probabilidades[k] > melhor_prob) {
      melhor_prob = res.probabilidades[k];
      melhor_classe = k;
    }
  }

  res.classe = static_cast<ClasseConfortoTinyML>(melhor_classe);
  res.confianca = melhor_prob;
  return res;
}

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
) {
  uint8_t idx = (semana_lote < 1) ? 0 : ((semana_lote > 6) ? 5 : static_cast<uint8_t>(semana_lote - 1));
  float delta_t_c = temp_c - TINYML_TEMP_ALVO_SEMANA[idx];
  bool usar_fallback = (!co2_disponivel) || (co2_ppm < 0.0f);
  float co2_efetivo = usar_fallback ? TINYML_CO2_FALLBACK_PPM : co2_ppm;
  return tinymlInferirPorDeltaT(delta_t_c, ur_pct, nh3_ppm, co2_efetivo, usar_fallback);
}

#endif // AVISENSE_MODELO_TINYML_H
