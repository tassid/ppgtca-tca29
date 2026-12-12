# Simulação Wokwi — AviSense-OestePR (Firmware ESP32 + Controle em Malha Fechada)

> **Projeto:** AviSense-OestePR — PPGTCA / TCA29 (UTFPR — Câmpus Medianeira)  
> **Escopo:** Guia passo a passo para executar e validar o firmware [`avisense_oestepr.ino`](../avisense_oestepr/avisense_oestepr.ino) diretamente no simulador online **[Wokwi](https://wokwi.com/projects/new/esp32)** sem necessidade de hardware físico.

---

## 1. Correspondência entre Hardware Real (Ciclo 03) e Simulação Wokwi

Como o Wokwi não oferece módulo nativo de `MQ-135` com câmara de gás nem `BME280` com controle deslizante interativo de umidade, a simulação usa substitutos elétricos equivalentes **nos mesmos pinos GPIO do projeto real**, preservando integralmente o algoritmo de compensação $T$/$UR$, o cálculo do ITU, a máquina de estados das 6 semanas e o JSON de telemetria:

| Função no Galpão | Hardware Real (Ciclo 03) | Componente no `diagram.json` (Wokwi) | Pino ESP32 | Observação |
| :--- | :--- | :--- | :---: | :--- |
| **Temperatura e Umidade** | `BME280` (I2C `0x76`) | `wokwi-dht22` (`dht_ambiencia`) | `GPIO4` | Sliders interativos de $T$ e $UR$ durante a simulação |
| **Amonia ($\text{NH}_3$)** | `MQ-135` + divisor `10k/15k` | `wokwi-potentiometer` (`pot_mq135`) | `GPIO34` (`ADC1_CH6`) | Simula $V_{\text{ADC}} \in [0;\,3{,}3\text{ V}]$ na entrada do algoritmo de compensação |
| **Luminosidade (lux)** | `BH1750` (I2C `0x23`) | `wokwi-photoresistor-sensor` (`ldr_lux`) | `GPIO35` (`ADC1_CH7`) | Slider interativo de iluminância para testar fotoperíodo |
| **Nível do Silo de Ração** | `HC-SR04` + divisor `2,2k/3,3k` | `wokwi-hc-sr04` (`silo_ultrassom`) | `GPIO5` (`TRIG`) / `GPIO32` (`ECHO`) | Slider de distância ($2\text{–}400\text{ cm}$) com compensação $v_{\text{som}}(T)$ |
| **Ventilação Mínima (`IN1`)** | Relé `PC817` (ativo-baixo) | `wokwi-relay-module` (`relay_vent_min`) | `GPIO26` | LED verde do módulo indica acionamento |
| **Nebulização (`IN2`)** | Relé `PC817` (ativo-baixo) | `wokwi-relay-module` (`relay_nebuliz`) | `GPIO27` | Pulso `20 s ON / 40 s OFF`; bloqueia em $UR \ge 80\%$ e sem. 1–2 |
| **Iluminação LED (`IN3`)** | Relé `PC817` (ativo-baixo) | `wokwi-relay-module` (`relay_luz`) | `GPIO14` | Histerese de $\pm 3\text{ lux}$ dentro do fotoperíodo |
| **Aquecimento (`IN4`)** | Relé `PC817` + termostato $38\,^\circ\text{C}$ | `wokwi-relay-module` (`relay_aquec`) | `GPIO33` | Histerese + corte de software em $36\,^\circ\text{C}$ |
| **Exaustor Gradual PWM** | `IRLZ44N` / `PWM→0–10V` VFD | `wokwi-led` ciano + `220 Ω` (`led_pwm_exaustor`) | `GPIO25` (`LEDC 25 kHz`) | Brilho proporcional à rampa de $30\%$ a $100\%$ |
| **Seleção da Semana (1–6)** | Botão de serviço / calibração | `wokwi-pushbutton` (`btn_semana`) | `GPIO13` (`INPUT_PULLUP`) | Cada clique avança da 1ª à 6ª semana do lote |

---

## 2. Como Executar no Wokwi (em 4 Passos)

1. Acesse **[wokwi.com/projects/new/esp32](https://wokwi.com/projects/new/esp32)**.
2. Copie os arquivos do firmware para as abas do projeto no Wokwi:
   - Aba `sketch.ino`: conteúdo de [`firmware/avisense_oestepr/avisense_oestepr.ino`](../avisense_oestepr/avisense_oestepr.ino);
   - Crie uma nova aba `config_setpoints.h` com o conteúdo de [`firmware/avisense_oestepr/config_setpoints.h`](../avisense_oestepr/config_setpoints.h) e **altere a linha 25** para ativar o modo simulador:
     ```cpp
     #define AVISENSE_WOKWI_MODE 1
     ```
   - Aba `diagram.json`: substitua pelo conteúdo de [`firmware/wokwi/diagram.json`](diagram.json);
   - Aba `Library Manager` (ou arquivo `libraries.txt`): adicione a biblioteca **`DHT sensor library`** (Adafruit).
3. Clique em **Start Simulation** e abra o **Serial Monitor** (`115200 bps`).
4. A cada 10 segundos o ESP32 emitirá o JSON completo de telemetria, no formato:
   ```json
   {"node_id":"NO-03-ZONA2","galpao":"GALPAO-01-MEDIANEIRA","fw":"1.0.0-ciclo07","wokwi":true,"uptime_s":10,"semana_lote":4,"hora_dia":14,"sensores":{"temp_c":25.50,"ur_pct":62.0,"pressao_hpa":971.0,"temp_cama_c":25.50,"itu":73.68,"nh3_ppm":4.82,"co2_ppm":null,"lux":21.4,"silo_pct":73.8,"vazao_lmin":0.00,"agua_total_l":0.00},"atuadores":{"vent_min":true,"exaustor_pwm_pct":0,"nebulizacao":false,"aquecimento":false,"iluminacao":false},"controle":{"estado":"VENTILACAO_MINIMA","nivel_alerta":"NORMAL","fail_safe":false,"motivo":"CICLO_VENTILACAO_MINIMA"}}
   ```

---

## 3. Bibliotecas Necessárias

### Modo Wokwi (`AVISENSE_WOKWI_MODE 1`)
```text
DHT sensor library
```

### Hardware Real de Bancada / Campo (`AVISENSE_WOKWI_MODE 0`)
```text
Adafruit BME280 Library
Adafruit Unified Sensor
BH1750
OneWire
DallasTemperature
PubSubClient
```

---

## 4. Roteiro de Ensaios Interativos Recomendados (Apresentação TCA29)

Com a simulação rodando, utilize os **sliders dos componentes** e os **comandos no Serial Monitor** (`SEM=1..6`, `HORA=0..23`, `CAL_R0`, `STATUS`, `HELP`) para demonstrar os 6 cenários de engenharia de controle:

| Cenário | Ação na Simulação Wokwi | Comportamento Esperado no Firmware |
| :---: | :--- | :--- |
| **1. Aquecimento (Semana 1)** | Enviar `SEM=1` no Serial e ajustar `dht_ambiencia` para **`T = 28,0 °C`** | Liga `relay_aquec` (`estado: "AQUECIMENTO"`); desliga ao atingir `32,0 °C` (histerese). |
| **2. Bloqueio de Nebulização em Pintinhos** | Ainda em `SEM=1`, elevar `dht_ambiencia` para **`T = 35,5 °C` / `UR = 50%`** | Liga exaustão PWM gradual (`led_pwm_exaustor`), mas **mantém `relay_nebuliz` bloqueado** (`nebulizacao_permitida = false`). |
| **3. Onda de Calor no Oeste PR (Semana 5)** | Enviar `SEM=5` e ajustar `dht_ambiencia` para **`T = 30,0 °C` / `UR = 60%`** | `ITU ≈ 79,8` ($\ge 77$ crítico) → `exaustor_pwm_pct: 100`, `relay_nebuliz` pulsa `20 s ON / 40 s OFF`, `nivel_alerta: "CRITICO"`. |
| **4. Bloqueio Higrométrico ($UR \ge 80\%$)** | Manter `SEM=5`, `T = 30,0 °C` e subir `UR` para **`85%`** | Desliga imediatamente `relay_nebuliz` (evita encharcar a cama) mantendo exaustão em `100%`. |
| **5. Emergência por Amônia ($\text{NH}_3$)** | Em `SEM=4` com `T = 23,5 °C` (conforto), girar `pot_mq135` acima de `70%` | `nh3_ppm >= 25 ppm` → sobrepõe conforto térmico, força `exaustor_pwm_pct: 100` e `estado: "EMERGENCIA_GAS"`. |
| **6. Fotoperíodo e Nível de Silo** | Enviar `HORA=2` (madrugada) e ajustar `silo_ultrassom` para **`290 cm`** | Desliga `relay_luz` fora do fotoperíodo; `silo_pct < 20%` eleva `motivo: "SILO_RACAO_BAIXO"`. |

---

## 5. Observação sobre Validação Local

A lógica C++ embarcada (equações de calibração do Ciclo 05, cálculo de ITU, compensação $T$/$UR$ do `MQ-135`, compensação térmica do `HC-SR04`, máquina de estados das 6 semanas, proteção *fail-safe* e serialização JSON) foi compilada e validada localmente via `g++ -std=c++17` com *mocks* determinísticos dos periféricos Arduino/ESP32, e o arquivo `diagram.json` foi validado sintática e estruturalmente quanto a todos os IDs e pinos Wokwi. A execução interativa visual no navegador em `wokwi.com` e a gravação física em uma placa `ESP32 DevKit v1` permanecem como etapa de bancada na UTFPR Medianeira.
