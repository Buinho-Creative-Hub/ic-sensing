# IC Sensing — Sensory Map / Mapa Sensorial

**Invisible Cartographies** · Creative Europe · [Buinho FabLab](https://buinho.eu) — Messejana, Alentejo, Portugal

---

## PT

Plataforma open-source de *citizen sensing* para museus neuroinclusivos, inspirada no [Smart Citizen](https://smartcitizen.me/) do Fab Lab Barcelona e adaptada ao scope do projeto Invisible Cartographies.

Nós sensores ESP-12 (um por sala) medem **nível sonoro, luz, ocupação (CO₂ como proxy), temperatura e humidade** e publicam para uma plataforma central. O dashboard traduz os valores num **semáforo sensorial** (calmo · moderado · intenso) que permite a visitantes com hipersensibilidade escolher os espaços certos para si — antes e durante a visita.

### Arquitetura

```
[ESP-12 + sensores]  --POST JSON/30s-->  [Flask + SQLite]  <--polling-->  [Dashboard]
 mic → A0                                 /api/v1/ingest                   semáforo sensorial
 BH1750 (lux) → I2C                       /api/v1/rooms                    por sala, 4 línguas
 SCD41 (CO2/temp/RH) → I2C                /api/v1/.../history              (EN/PT/ES/SR)
```

### Arranque rápido (demo sem hardware)

```bash
pip install -r requirements.txt
python simulator.py        # semeia 4 salas fictícias com 24h de histórico
python app.py              # http://localhost:5195
```

### Registar uma sala real

```bash
python manage.py add-room "Sala de Exposição" --floor "Piso 0"
# → imprime o token a colar no firmware/ic_sense_node/ic_sense_node.ino
```

### Hardware por nó (~25–35 € / sala)

Ver [firmware/README.md](firmware/README.md) para BOM e esquema de ligações. Nota: o ESP-12 tem um único pin analógico — microfone no A0, restantes sensores em I²C (filosofia Smart Citizen Kit).

### Acessibilidade

WCAG 2.1 AA · `prefers-reduced-motion` respeitado · sem autoplay nem animações · 4 línguas desde o início · contrastes verificados sobre Paper `#FAF8F3`. Identidade visual do projeto IC (Direção Atlas/Editorial).

---

## EN

Open-source citizen-sensing platform for neuroinclusive museums, inspired by Fab Lab Barcelona's [Smart Citizen](https://smartcitizen.me/) and adapted to the scope of the Invisible Cartographies project (Creative Europe).

ESP-12 sensor nodes (one per room) measure **sound level, light, occupancy (CO₂ as proxy), temperature and humidity** and publish to a central platform. The dashboard translates raw values into a **sensory traffic light** (calm · moderate · intense) so hypersensitive visitors can choose the right spaces for them — before and during their visit.

### Quick start (demo without hardware)

```bash
pip install -r requirements.txt
python simulator.py        # seeds 4 demo rooms with 24h of history
python app.py              # http://localhost:5195
```

### Register a real room

```bash
python manage.py add-room "Exhibition Hall" --floor "Floor 0"
# → prints the token to paste into firmware/ic_sense_node/ic_sense_node.ino
```

See [firmware/README.md](firmware/README.md) for the bill of materials and wiring. Deployment instructions in [DEPLOY.md](DEPLOY.md).

---

**License:** CC-BY-SA 4.0 — Buinho FabLab, Messejana, Alentejo, Portugal
Co-funded by the European Union (Creative Europe — Invisible Cartographies).
