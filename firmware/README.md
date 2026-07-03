# Firmware — nó sensor ESP-12 / ESP-12 sensor node

## PT

### BOM por nó (~25–35 €)

| Componente | Função | Ligação | Preço aprox. |
|---|---|---|---|
| ESP-12 (NodeMCU ou Wemos D1 mini) | MCU + WiFi | — | 4–6 € |
| MAX9814 (ou MAX4466) | Microfone amplificado → nível sonoro | OUT → **A0** | 3–5 € |
| BH1750 | Luminosidade (lux) | I²C | 2–3 € |
| SCD41 (Sensirion) | CO₂ (proxy de ocupação) + temp + humidade | I²C | 12–18 € |
| Fonte USB 5V + caixa impressa 3D | Alimentação + montagem | — | 3–5 € |

**Porquê CO₂ para "concentração de pessoas"?** É o método standard em edifícios: cada pessoa exala CO₂ a ritmo previsível, e a concentração numa sala fechada correlaciona bem com a ocupação — sem câmaras, sem privacidade em risco (importante num projeto com públicos vulneráveis). Alternativa barata (menos fiável): PIR para atividade/movimento.

**Restrição-chave do ESP-12:** só existe **um** pin analógico (A0). Por isso o microfone é o único sensor analógico; tudo o resto vai no barramento I²C (SDA=GPIO4/D2, SCL=GPIO5/D1). É a mesma filosofia do Smart Citizen Kit.

### Ligações

```
ESP-12 (NodeMCU)          Sensor
  A0  ──────────────────  MAX9814 OUT
  D2 (GPIO4, SDA) ──┬───  BH1750 SDA
                    └───  SCD41 SDA
  D1 (GPIO5, SCL) ──┬───  BH1750 SCL
                    └───  SCD41 SCL
  3V3 / GND ────────────  VCC / GND de todos
```

### Configurar e gravar

1. Arduino IDE → instalar core ESP8266 + bibliotecas `BH1750` e `Sensirion I2C SCD4x`
2. Editar o bloco CONFIG de `ic_sense_node.ino`: WiFi, URL da plataforma, token da sala
3. Board: "NodeMCU 1.0 (ESP-12E Module)" → Upload
4. Calibrar o microfone no local (constantes `MIC_DB_*`) com um sonómetro de referência

## EN

One node per room: ESP-12 (ESP8266) + amplified microphone on A0 (the single analog pin) + BH1750 (lux) and SCD41 (CO₂/temp/RH) on the shared I²C bus. CO₂ is used as a privacy-preserving occupancy proxy — no cameras. Configure WiFi credentials, platform URL and room token in the CONFIG block of `ic_sense_node.ino`, flash with the Arduino IDE (ESP8266 core), then calibrate the `MIC_DB_*` constants on site against a reference sound-level meter.
