# Ciclo 13 — Infraestrutura IoT Pronta para Implantação (MQTT, Node-RED, Contrato JSON e Simulador)

> **Projeto:** AviSense-OestePR — Monitoramento IoT e Controle Automático de Baixo Custo na Avicultura  
> **Programa / Disciplina:** PPGTCA / TCA29 — UTFPR Câmpus Medianeira  
> **Artefatos deste módulo:** [`iot/docker-compose.yml`](../iot/docker-compose.yml) • [`iot/mosquitto/config/mosquitto.conf`](../iot/mosquitto/config/mosquitto.conf) • [`iot/schema-telemetria.json`](../iot/schema-telemetria.json) • [`iot/nodered-flow-avisense.json`](../iot/nodered-flow-avisense.json) • [`iot/simulador_nos_mqtt.py`](../iot/simulador_nos_mqtt.py)  
> **Transparência metodológica:** Todos os ensaios executados neste documento utilizam **telemetria sintética** gerada por `iot/simulador_nos_mqtt.py` (explicitamente marcada com `"simulado": true`) e validada localmente em modo `--dry-run` + teste funcional JavaScript em Node.js. A pilha Docker ainda não foi instanciada em um aviário físico.

---

## 1. Arquitetura de Borda (*Edge Gateway*) para Granja Rural

No ambiente avícola do Oeste do Paraná, a conectividade à internet rural (rádio, 4G ou fibra rural) sofre oscilações durante temporais convectivos de verão. Por essa razão, a arquitetura do **AviSense-OestePR** (definida no [Ciclo 01](01-arquitetura-e-escopo.md) e analisada na FMEA do [Ciclo 09](09-analise-critica-limitacoes.md)) adota o paradigma ***Local-First* (borda autônoma)**:

1. **Camada de Controle Crítico (ESP32):** a malha fechada (aquecimento, ventilação mínima, exaustão PWM 25 kHz, nebulização pulsada e `FAIL_SAFE`) roda 100% no firmware [`avisense_oestepr.ino`](../firmware/avisense_oestepr/avisense_oestepr.ino), independente da rede.
2. **Camada de Borda Local (*Edge Stack* em Docker):** um Raspberry Pi 4 (4 GB RAM, arquitetura `arm64`) ou mini-PC na sala de controle do aviário hospeda dois contêineres leves:
   - **Eclipse Mosquitto 2.0 (`eclipse-mosquitto:2.0.20`):** *broker* MQTT (protocolo leve de publicação/assinatura *pub/sub*) com persistência de sessões, *Last Will and Testament* (LWT) e limite de consumo de memória (`128 MiB`).
   - **Node-RED 4.0 (`nodered/node-red:4.0.9-22`):** orquestrador visual baseado em eventos (`512 MiB` de teto, `--max-old-space-size=256`) que valida o contrato JSON, calcula o gradiente térmico longitudinal do galpão, grava séries históricas em CSV/JSONL (com instruções parametrizadas prontas para SQLite), dispara alertas com janela anti-spam e expõe uma API HTTP local.
3. **Camada de Nuvem Opcional:** envio assíncrono e sujeito a controle de taxa (*rate-limit* $\ge 16\text{ s}$) para **ThingSpeak** e **Webhooks** (Telegram/Discord/HTTP) quando há acesso à internet, sem jamais bloquear o registro local.

```mermaid
flowchart LR
    subgraph Galpao["Galpão Avícola 100 m × 12 m (Oeste PR)"]
        N1["NO-01-ENTRADA<br/>ESP32 + BME280 + MQ-135<br/>(ESP-NOW)"]
        N2["NO-02-ZONA1<br/>ESP32 + BME280 + MQ-135<br/>(ESP-NOW)"]
        N3["NO-03-ZONA2<br/>ESP32 + BME280 + MQ-135 + MH-Z19B<br/>(Wi-Fi MQTT)"]
        N4["NO-04-EXAUSTAO<br/>ESP32 + BME280 + MQ-135 + CO2 + HC-SR04 + YF-S201<br/>(LoRa AU915 / Gateway)"]
    end

    subgraph Edge["Edge Gateway Local (Raspberry Pi 4 / PC UTFPR — docker-compose.yml)"]
        MQ["Eclipse Mosquitto 2.0<br/>TCP 1883 / TLS 8883 / WS 9001"]
        NR["Node-RED 4.0<br/>Validação Schema + Regras + Watchdog 60s"]
        DISK[("Persistência Local<br/>CSV + JSONL + SQLite*")]
        API["API HTTP Local<br/>/api/avisense/estado<br/>/api/avisense/alertas"]
    end

    subgraph Externo["Serviços Externos (Opcionais)"]
        TS["ThingSpeak Cloud<br/>(rate-limit ≥ 16 s)"]
        WH["Webhook Alertas<br/>(Telegram / WhatsApp / HTTP)"]
        DASH["Dashboard Web<br/>(docs/index.html / Grafana)"]
    end

    N1 --> MQ
    N2 --> MQ
    N3 --> MQ
    N4 --> MQ
    MQ <-->|"MQTT QoS 1 + LWT"| NR
    NR --> DISK
    NR --> API
    NR -.->|"se API key ativa"| TS
    NR -.->|"anti-spam 2–5 min"| WH
    API --> DASH
```

---

## 2. Taxonomia de Tópicos MQTT, QoS e LWT

A árvore de tópicos foi projetada para ser compatível com as constantes `MQTT_TOPIC_TELEMETRIA` e `MQTT_TOPIC_ALERTAS` definidas em [`firmware/avisense_oestepr/config_setpoints.h`](../firmware/avisense_oestepr/config_setpoints.h) e permitir escalar de 1 galpão piloto para dezenas de aviários integrados a uma cooperativa do Oeste PR.

| Tópico MQTT | Direção | QoS | *Retain* | Função e Conteúdo |
| :--- | :--- | :---: | :---: | :--- |
| `avisense/oestepr/<galpao>/<no>/telemetria` | Nó $\to$ Broker | `1` | `false` | Pacote JSON completo a cada 10 s (ex.: `avisense/oestepr/galpao01/no03/telemetria`) |
| `avisense/oestepr/<galpao>/<no>/alertas` | Nó $\to$ Broker | `1` | `false` | Cópia imediata do pacote quando `controle.nivel_alerta != "NORMAL"` |
| `avisense/oestepr/<galpao>/<no>/status` | Nó $\to$ Broker | `1` | `true` | **LWT (*Last Will and Testament*):** publica `"online"` ao conectar e o broker publica `"offline"` automaticamente em queda abrupta |
| `avisense/oestepr/<galpao>/alertas/consolidado` | Node-RED $\to$ Broker | `1` | `false` | Alerta consolidado após validação de regras e filtro anti-spam (inclui alertas de nó silencioso > 60 s e gradiente térmico $\ge 3{,}0\text{ }^\circ\text{C}$) |
| `avisense/oestepr/edge/nodered/status` | Node-RED $\to$ Broker | `1` | `true` | LWT do próprio servidor Node-RED (`"online"` / `"offline"`) |
| `avisense/oestepr/sys/health` | Healthcheck Docker | `0` | `false` | Sonda local de disponibilidade do Mosquitto (`docker-compose.yml`) |

> **Por que QoS 1 e não QoS 2?** O nível **QoS 1 (*at least once*)** garante entrega confirmada (`PUBACK`) com apenas 2 quadros TCP por mensagem, evitando a sobrecarga de 4 quadros do QoS 2 em microcontroladores ESP32 de baixa RAM. Duplicações esporádicas são absorvidas sem impacto porque cada mensagem carrega `node_id`, `uptime_s` e `timestamp_iso`.

---

## 3. Contrato Formal de Telemetria (`iot/schema-telemetria.json`)

O arquivo [`iot/schema-telemetria.json`](../iot/schema-telemetria.json) segue o padrão **JSON Schema Draft 2020-12** (`additionalProperties: false` em todos os níveis) e foi validado simultaneamente contra:
1. O payload exato produzido por `formatarPayloadJson()` em [`firmware/avisense_oestepr/avisense_oestepr.ino`](../firmware/avisense_oestepr/avisense_oestepr.ino) (sem campos opcionais, com `co2_ppm: null` e `silo_pct: null`);
2. Os pacotes enriquecidos emitidos por [`iot/simulador_nos_mqtt.py`](../iot/simulador_nos_mqtt.py) contendo metadados de rede, carimbo `timestamp_iso`, flag `"simulado": true` e a inferência embarcada **TinyML MLP 4–8–3** ([`modelo_tinyml.h`](../firmware/avisense_oestepr/modelo_tinyml.h)).

### 3.1 Campos Obrigatórios vs. Opcionais

| Bloco | Campos | Tipos / Faixas Validadas | Origem |
| :--- | :--- | :--- | :--- |
| **Raiz (obrigatórios)** | `node_id`, `galpao`, `fw`, `wokwi`, `uptime_s`, `semana_lote`, `hora_dia` | `node_id`: `^NO-[0-9]{2}-[A-Z0-9_]{2,20}$`; `semana_lote`: `1..6`; `hora_dia`: `0..23` | Firmware ESP32 |
| **`sensores` (obrigatório)** | `temp_c`, `ur_pct`, `pressao_hpa`, `temp_cama_c`, `itu`, `nh3_ppm`, `co2_ppm`, `lux`, `silo_pct`, `vazao_lmin`, `agua_total_l` | $T \in [-10; 65]\text{ }^\circ\text{C}$; $UR \in [0; 100]\%$; $P \in [850; 1100]\text{ hPa}$; $\text{NH}_3 \in [0; 200]\text{ ppm}$; `co2_ppm` $\in [300; 10000]$ ou `null`; `silo_pct` $\in [0; 100]$ ou `null` | BME280, DS18B20, MQ-135, MH-Z19B, BH1750, HC-SR04, YF-S201 |
| **`atuadores` (obrigatório)** | `vent_min`, `exaustor_pwm_pct`, `nebulizacao`, `aquecimento`, `iluminacao` | 4 booleanos + `exaustor_pwm_pct` inteiro em `[0..100]` | Relés `JD-VCC` + LEDC 25 kHz |
| **`controle` (obrigatório)** | `estado`, `nivel_alerta`, `fail_safe`, `motivo` | `estado` $\in$ 7 estados da FSM (`AQUECIMENTO` .. `FAIL_SAFE`); `nivel_alerta` $\in$ `{NORMAL, ATENCAO, CRITICO}` | Máquina de estados local |
| **Extensões (opcionais)** | `timestamp_iso`, `zona`, `simulado`, `tinyml`, `rede` | `tinyml`: `{classe_id, classe, confianca, probabilidades[3], delta_t_c, co2_estimado}`; `rede`: `{proto, rssi_dbm, snr_db, bateria_v}` | Gateway / TinyML / Simulador |

---

## 4. Fluxo Node-RED (`iot/nodered-flow-avisense.json`)

O fluxo contém **30 nós exclusivamente nativos do core do Node-RED** (zero dependência de pacotes comunitários externos para importar e executar sem erros de *missing node types*), divididos em 4 seções:

1. **Ingestão MQTT e Validação de Contrato (`avisense_mqtt_in_tel` $\to$ `avisense_json_parse` $\to$ `avisense_fn_validar`):**
   - Rejeita payloads malformados ou fora das faixas físicas (ex.: falha de leitura corrompida, temperatura impossível, `semana_lote` inválida), encaminhando-os para a saída de quarentena (`avisense_dbg_rejeitados`) sem contaminar o banco histórico.
2. **Motor de Regras, Agregação Longitudinal, Persistência e Alertas (`avisense_fn_regras`):**
   - Mantém em contexto (`flow.get('avisense_nos')`) o estado mais recente dos 4 nós e calcula o **gradiente térmico longitudinal** ($\Delta T_{\text{long}} = T_{\max} - T_{\min}$ entre a entrada evaporativa e a exaustão), sinalizando atenção quando $\Delta T_{\text{long}} \ge 3{,}0\text{ }^\circ\text{C}$.
   - **Saída 1 (CSV):** grava cada leitura em `/data/historico/telemetria_avisense.csv` (28 colunas com cabeçalho automático na inicialização da sessão).
   - **Saída 2 (JSONL + SQL parametrizado):** grava em `/data/historico/telemetria_avisense.jsonl` e simultaneamente anexa `msg.topic = "INSERT INTO telemetria (...) VALUES ($ts, ...)"` e `msg.params` — bastando conectar um nó `node-red-node-sqlite` quando se desejar banco relacional SQLite embarcado.
   - **Saída 3 (Alertas com Anti-Spam):** aplica janela de supressão de **2 minutos para `CRITICO`** e **5 minutos para `ATENCAO`** por chave `(node_id, severidade, motivo)`, publicando em `avisense/oestepr/galpao01/alertas/consolidado`, gravando em `/data/historico/alertas_criticos.jsonl` e enviando `POST` ao Webhook externo somente se `AVISENSE_ALERT_WEBHOOK_URL` estiver configurada no ambiente.
   - **Saída 4 (ThingSpeak Opcional):** aplica *rate-limit* mínimo de **16 s** (respeitando o teto de 15 s do plano gratuito do ThingSpeak) e mapeia os 8 *fields* (`field1=T`, `field2=UR`, `field3=ITU`, `field4=NH3`, `field5=PWM`, `field6=CO2`, `field7=Silo`, `field8=TinyML_classe_id`), ativo somente se `AVISENSE_THINGSPEAK_API_KEY` estiver definida.
3. **Supervisão de Saúde dos Nós (LWT + Watchdog 60 s):**
   - Escuta `avisense/oestepr/+/+/status` para desconexões imediatas via LWT e executa um `inject` a cada 60 s (`avisense_fn_watchdog`) para alarmar qualquer nó mudo por mais de 60 s.
4. **API HTTP Local (CORS habilitado):**
   - `GET http://<ip-edge>:1880/api/avisense/estado` — estado consolidado dos 4 nós, temperatura média e gradiente longitudinal (usado também no `healthcheck` do Docker).
   - `GET http://<ip-edge>:1880/api/avisense/alertas` — histórico em memória dos últimos 50 alertas disparados.

### Esquema SQL Recomendado (caso ative `node-red-node-sqlite`)

```sql
CREATE TABLE IF NOT EXISTS telemetria (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  timestamp_iso TEXT NOT NULL,
  galpao TEXT NOT NULL,
  node_id TEXT NOT NULL,
  semana_lote INTEGER NOT NULL,
  temp_c REAL NOT NULL,
  ur_pct REAL NOT NULL,
  itu REAL NOT NULL,
  nh3_ppm REAL NOT NULL,
  co2_ppm REAL,
  silo_pct REAL,
  exaustor_pwm_pct INTEGER NOT NULL,
  estado TEXT NOT NULL,
  nivel_alerta TEXT NOT NULL,
  tinyml_classe TEXT,
  simulado INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_tel_node_ts ON telemetria (node_id, timestamp_iso);
```

---

## 5. Guia Passo a Passo de Deploy Local (Raspberry Pi 4 / PC UTFPR)

### 5.1 Pré-requisitos
- Docker Engine ($\ge 24.0$) com plugin `docker compose` v2 (compatível com Raspberry Pi OS 64-bit, Ubuntu/Debian ou Windows com WSL2).
- Python 3.9+ (apenas para executar o simulador de validação `simulador_nos_mqtt.py`).

### 5.2 Inicialização da Pilha em Bancada / Laboratório

```bash
# 1. Acessar o diretório da infraestrutura IoT
cd iot

# 2. Criar diretório local para persistência CSV/JSONL (evita permissão root no Linux)
mkdir -p dados_runtime
chmod 777 dados_runtime   # Em produção Linux, preferir: chown 1000:1000 dados_runtime

# 3. Subir Eclipse Mosquitto + Node-RED em segundo plano
docker compose up -d

# 4. Verificar saúde (healthchecks) dos dois contêineres
docker compose ps
docker compose logs -f --tail=50
```

Após ~20 segundos:
- **Editor Node-RED:** `http://localhost:1880` (o fluxo `flows_avisense.json` já é carregado automaticamente via variável `FLOWS=flows_avisense.json`; alternativamente, pode ser importado em *Menu $\to$ Import* selecionando `iot/nodered-flow-avisense.json`).
- **API de Estado:** `http://localhost:1880/api/avisense/estado`.

### 5.3 Teste de Carga com o Simulador de 4 Nós

```bash
# Modo 1: Validação offline sem broker (--dry-run + JSON Schema)
python iot/simulador_nos_mqtt.py --dry-run --ciclos 2 --semana 4 --cenario onda_calor --validate-schema --print-json

# Modo 2: Publicação real no Mosquitto local (funciona mesmo sem instalar paho-mqtt)
python iot/simulador_nos_mqtt.py --broker 127.0.0.1 --port 1883 --ciclos 20 --interval 5 --cenario verao_normal --validate-schema

# Consultar estado consolidado no Node-RED via curl
curl -s http://127.0.0.1:1880/api/avisense/estado
```

---

## 6. Hardening e Segurança IoT para Implantação em Granja

Em alinhamento com as mitigações da matriz FMEA do [Ciclo 09](09-analise-critica-limitacoes.md) (modos de falha `F15` e `F16`), o `allow_anonymous true` de `mosquitto.conf` deve ser usado **somente em laboratório fechado**. Antes de colocar o sistema em rede rural:

### 6.1 Autenticação por Usuário/Senha e ACL por Nó

```bash
# Criar arquivo de credenciais dentro do contêiner Mosquitto (nunca comitar no Git)
docker exec -it avisense-mosquitto mosquitto_passwd -c /mosquitto/config/passwd nodered_edge
docker exec -it avisense-mosquitto mosquitto_passwd -b /mosquitto/config/passwd no01_entrada "<SENHA_FORTE_NO01>"
docker exec -it avisense-mosquitto mosquitto_passwd -b /mosquitto/config/passwd no02_zona1   "<SENHA_FORTE_NO02>"
docker exec -it avisense-mosquitto mosquitto_passwd -b /mosquitto/config/passwd no03_zona2   "<SENHA_FORTE_NO03>"
docker exec -it avisense-mosquitto mosquitto_passwd -b /mosquitto/config/passwd no04_exaustao "<SENHA_FORTE_NO04>"
```

Exemplo de arquivo de controle de acesso mínimo (`iot/mosquitto/config/acl.conf` — princípio do menor privilégio):

```text
# Servico Node-RED: leitura de telemetria/status e escrita apenas em alertas consolidados
user nodered_edge
topic read  avisense/oestepr/+/+/telemetria
topic read  avisense/oestepr/+/+/status
topic write avisense/oestepr/+/alertas/consolidado
topic write avisense/oestepr/edge/nodered/status

# Cada ESP32 publica apenas nos proprios topicos (impede spoofing entre nos)
user no03_zona2
topic write avisense/oestepr/galpao01/no03/telemetria
topic write avisense/oestepr/galpao01/no03/alertas
topic write avisense/oestepr/galpao01/no03/status
```

### 6.2 Criptografia TLS 1.2/1.3 na Porta 8883 (CA Local)

```bash
mkdir -p iot/mosquitto/certs && cd iot/mosquitto/certs
# 1. Autoridade Certificadora (CA) local da granja/cooperativa
openssl req -new -x509 -days 1825 -extensions v3_ca -keyout ca.key -out ca.crt -subj "/CN=AviSense-OestePR-CA"
# 2. Chave e CSR do broker (CN ou SAN deve bater com o IP/hostname LAN do Raspberry Pi)
openssl genrsa -out server.key 2048
openssl req -new -key server.key -out server.csr -subj "/CN=192.168.1.50"
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt -days 825
```

Em seguida, descomente o bloco `BLOCO DE PRODUCAO` em [`iot/mosquitto/config/mosquitto.conf`](../iot/mosquitto/config/mosquitto.conf), exponha `8883:8883` em [`iot/docker-compose.yml`](../iot/docker-compose.yml), habilite `usetls: true` no nó `avisense_broker_cfg` do Node-RED e utilize `WiFiClientSecure` com `ca.crt` fixado (*certificate pinning*) no ESP32.

### 6.3 Segredos Fora do Repositório
- Defina `AVISENSE_THINGSPEAK_API_KEY` e `AVISENSE_ALERT_WEBHOOK_URL` apenas em um arquivo `.env` local (listado em `.gitignore`), nunca no `docker-compose.yml` nem no `nodered-flow-avisense.json`.
- Ative autenticação no editor Node-RED (`adminAuth` em `settings.js`) e restrinja a porta `1880` à VLAN de gerenciamento da granja via `ufw`/`iptables`.

---

## 7. Dimensionamento de Recursos para um Lote Completo (42 Dias)

Estimativa analítica para um galpão padrão do Oeste PR equipado com **4 nós** transmitindo a cada **10 segundos** (`INTERVALO_TELEMETRIA_MS = 10000` em `config_setpoints.h`):

| Parâmetro | Cálculo | Estimativa por Lote (42 dias) | Estimativa Anual (6 lotes/ano) |
| :--- | :--- | :---: | :---: |
| **Total de mensagens MQTT** | $4 \text{ nós} \times 6 \text{ msg/min} \times 60 \times 24 \times 42$ | **1.451.520 pacotes** | **8.709.120 pacotes** |
| **Taxa média no broker** | $4 / 10\text{ s}$ | **0,4 msg/s** (~240 B/s) | **0,4 msg/s** |
| **Tamanho do CSV local** | ~195 bytes/linha × 1.451.520 | **~270 MB** (~25 MB compactado `.gz`) | **~1,62 GB** (~150 MB `.gz`) |
| **Tamanho do JSONL local** | ~620 bytes/linha × 1.451.520 | **~858 MB** (~65 MB compactado `.gz`) | **~5,15 GB** (~390 MB `.gz`) |
| **RAM total da pilha Docker** | Mosquitto (~18 MB) + Node-RED (~150–240 MB) | **< 260 MB** (teto configurado: 640 MB) | Folga ampla em Raspberry Pi 4 (4 GB) |

> **Recomendação de operação:** configurar `logrotate` (ou rotina de fechamento de lote durante o vazio sanitário de 10–14 dias) para arquivar e compactar (`gzip`) os arquivos de `/data/historico/` ao final de cada lote de 42 dias, mantendo o cartão microSD industrial abaixo de 15% de ocupação.

---

## 8. Resultados dos Ensaios Locais de Validação (Telemetria Sintética)

Todos os artefatos deste ciclo foram validados localmente em **Python 3.13.6** (`pyyaml`, `jsonschema`) e **Node.js v24.15.0**:

| Verificação Executada | Escopo | Resultado Obtido |
| :--- | :--- | :--- |
| **YAML + Compose (`iot/docker-compose.yml`)** | Sintaxe YAML, serviços `mosquitto` e `nodered`, portas, volumes, rede e healthchecks | **Aprovado** |
| **JSON Schema Draft 2020-12 (`iot/schema-telemetria.json`)** | Meta-validação do schema + payload exato do firmware `avisense_oestepr.ino` + rejeição de payload fora de faixa | **Aprovado** (100% compatível) |
| **Integridade do Fluxo Node-RED (`iot/nodered-flow-avisense.json`)** | JSON válido, 30 nós exclusivamente nativos, IDs únicos, 0 *wires* quebrados, sintaxe JS compilada em 8 nós `function` via Node.js | **Aprovado** |
| **Simulador `--dry-run --validate-schema` (5 cenários)** | 5 cenários × 2 ciclos × 4 nós = **40 pacotes sintéticos** (`SEED=20260512`, Semana 4) | **40/40 válidos (0 erros de schema)** |
| **Teste E2E dos nós `function` do Node-RED** | Injeção dos 8 pacotes de `onda_calor` no validador + motor de regras via Node.js | **8 validados, 8 linhas CSV/SQL, 4 alertas (anti-spam ativo), $T_{\text{méd}}=29{,}55\text{ }^\circ\text{C}$, $\Delta T_{\text{long}}=2{,}35\text{ }^\circ\text{C}$** |

### 8.1 Resumo dos 5 Cenários Sintéticos Executados (`simulador_nos_mqtt.py --dry-run`)

| Cenário Sintético (Semana 4, `SEED=20260512`) | Faixa de $T$ (4 Nós) | $\Delta T_{\text{long}}$ | Estados de Controle Observados | Distribuição de Alertas (8 pacotes) | Destaque TinyML MLP 4–8–3 |
| :--- | :---: | :---: | :--- | :---: | :--- |
| `verao_normal` | `23,48 – 25,98 °C` | `2,35 – 2,38 °C` | `VENTILACAO_MINIMA`, `CONFORTO` | `8 NORMAL` | `NO-01/02 CONFORTAVEL (1,00)`; `NO-04 ALERTA_BAIXO` por proximidade do teto |
| `onda_calor` | `28,18 – 30,68 °C` | `2,35 – 2,38 °C` | `NEBULIZACAO` (PWM `100%`) | `8 CRITICO` | `ALERTA_CRITICO` (`0,99–1,00`) nos 4 nós |
| `inverno_frio` | `19,78 – 22,28 °C` | `2,35 – 2,38 °C` | `AQUECIMENTO` (`NO-01/02`), `EXAUSTAO_PWM 65%` por $\text{CO}_2$ (`NO-03/04`) | `2 NORMAL`, `6 ATENCAO` | `ALERTA_BAIXO` na entrada; `ALERTA_CRITICO (1,00)` na exaustão ($\text{CO}_2 > 2600\text{ ppm}$) |
| `pico_nh3` | `23,18 – 25,68 °C` | `2,35 – 2,38 °C` | `EXAUSTAO_PWM 65%` (`NO-01/02`), `EMERGENCIA_GAS 100%` (`NO-03/04`) + Silo `17,5%` | `4 ATENCAO`, `4 CRITICO` | `ALERTA_CRITICO` nos 4 nós (`1,00` nos nós com $\text{NH}_3 > 25\text{ ppm}$ e $\text{CO}_2 > 3100\text{ ppm}$) |
| `falha_sensor` (`NO-02-ZONA1`) | `23,38 – 25,88 °C` | `2,35 – 2,38 °C` | `NO-02` em `FAIL_SAFE` (`PWM 50%`, aquec./neb. bloqueados); demais em operação normal | `6 NORMAL`, `2 CRITICO` | Regra determinística `FAIL_SAFE` sobrepõe o classificador estatístico |

---

## 9. Limitações Conhecidas e Próximos Passos

- **Validação em daemon Docker real:** neste ciclo, o `docker-compose.yml` foi validado sintática e estruturalmente via `pyyaml`, mas os contêineres não foram executados em um *daemon* Docker físico nem testados sob rede Wi-Fi/ESP-NOW real com 4 placas ESP32.
- **Cabeçalho CSV após reinício do Node-RED:** o controle `flow.get('avisense_csv_header_ok')` reside em memória volátil; ao reiniciar o contêiner sem rotacionar o arquivo CSV existente, uma nova linha de cabeçalho será anexada (mitigável com rotação de arquivo por lote/dia ou uso de `node-red-node-sqlite`).
- **Próximo passo (Ciclo 14):** detalhar a engenharia física de instalação no galpão de `100 m × 12 m` (caixa IP65, membrana hidrofóbica PTFE, proteção contra lavagem no vazio sanitário, DPS e planta baixa vetorial SVG com posicionamento exato dos 4 nós e atenuação RF).

---

## 10. Referências Técnicas

- **OASIS.** *MQTT Version 3.1.1 / 5.0 Standard.* Disponível em: <https://mqtt.org/>.
- **ECLIPSE FOUNDATION.** *Eclipse Mosquitto Documentation (mosquitto.conf, mosquitto_passwd, TLS).* Disponível em: <https://mosquitto.org/documentation/>.
- **OPENJS FOUNDATION.** *Node-RED User Guide and Running under Docker.* Disponível em: <https://nodered.org/docs/>.
- **JSON SCHEMA ORGANIZATION.** *JSON Schema Draft 2020-12 Specification.* Disponível em: <https://json-schema.org/>.
- **TRUJILLO, J. C. R.** *Avi-Sense ViewFarm: sistema embarcado de baixo custo e IoT para monitoramento e controle ambiental na avicultura de precisão.* Dissertação (Mestrado) — FZEA/USP, Pirassununga, 2024.
- **TIMBOLA, G. R.** *Desenvolvimento de sistema de monitoramento microclimático de baixo custo para aviários no Oeste do Paraná.* UTFPR, 2026.
