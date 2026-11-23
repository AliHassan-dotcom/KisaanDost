# KisaanDost: Software Requirements Document (SRD) & Algorithmic Blueprint

---

## 1. Executive Summary

**KisaanDost (کسان دوست)** is an end-to-end, multi-sensor Precision Agriculture and AI Agronomy platform engineered specifically for Pakistan's smallholder farming ecosystem. 

Smallholder farmers (operating on 1 to 15 acres) comprise over **89% of Pakistan’s agricultural workforce** and contribute **22.9% to national GDP**. Despite their critical economic role, these farmers face catastrophic yield losses (20–40% annually) due to erratic climate shocks, blind irrigation guesswork, middleman market exploitation, and unscrupulous pesticide dealer recommendations.

KisaanDost unites real-time satellite remote sensing (Copernicus Sentinel-2), NASA POWER climatology, Open-Meteo 7-day numerical weather telemetry, Punjab Agriculture Marketing Information Service (AMIS) spot pricing, on-device Convolutional Neural Networks (CNNs) for leaf pathology, the FAO-56 Penman-Monteith dynamic evapotranspiration model, and a bilingual (Urdu / Roman Urdu) Retrieval-Augmented Generation (RAG) Agronomist Voice Assistant into a unified, offline-resilient mobile application.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        KISAANDOST SYSTEM ARCHITECTURE                   │
└─────────────────────────────────────────────────────────────────────────┘
                                     │
       ┌─────────────────────────────┼─────────────────────────────┐
       ▼                             ▼                             ▼
┌──────────────┐              ┌──────────────┐              ┌──────────────┐
│  GEOSPATIAL  │              │  AGRONOMIC   │              │ BILINGUAL AI │
│ & SATELLITE  │              │ MATHEMATICS  │              │  ASSISTANT   │
├──────────────┤              ├──────────────┤              ├──────────────┤
│ • Sentinel-2 │              │ • FAO-56 ET₀ │              │ • Gemini 2.5 │
│ • NDVI, NDWI │              │ • PEVI GDD   │              │ • Punjab RAG │
│ • NASA POWER │              │ • AMIS Price │              │ • Urdu Audio │
│ • Open-Meteo │              │ • CNN Vision │              │ • Translit.  │
└──────────────┘              └──────────────┘              └──────────────┘
```

---

## 2. Core Problems Solved for Farmers

### Problem 1: Climate Volatility vs. Broken Ancestral Calendars
* **The Root Cause:** For decades, farmers relied on ancestral calendars (*Desi / Bikrami calendar*—sowing in mid-November, first irrigation in early December, harvesting in mid-April). Due to climate change, weather is no longer predictable.
* **The Impact:** Sudden terminal heatwaves in late February / early March (temperatures spiking to 35°C+) hit wheat during the grain-filling stage (*gandham paknay ka marhala*), resulting in shriveled grains (*dane ka pichak jana*) and a **20% to 30% yield loss** across Punjab. Unseasonal rains wash away Rs. 5,000/acre pesticide sprays if applied hours before rain.
* **The KisaanDost Solution:** Continuously monitors 7-day hourly temperature and precipitation probability curves. If a heat shock or rain is detected, the app issues early prophylactic advisories (e.g., *“Apply light cooling irrigation 48 hours prior to heatwave; suspend chemical sprays”*).

---

### Problem 2: Sub-Surface Blindness & Over-Irrigation
* **The Root Cause:** Farmers assess soil dryness purely by looking at the top 1–2 inches of crust.
* **The Impact:** While topsoil is dry, the root zone (30–60 cm depth) is often still moist.
  1. **Root Hypoxia & Rot:** Over-irrigation drowns root capillary zones, cutting off oxygen and triggering fungal root rot.
  2. **Severe Financial Loss:** Operating diesel tubewells costs **Rs. 1,500 – 2,000 per hour**. Running 2 to 3 unnecessary irrigations per season across a 10-acre farm wastes **Rs. 40,000 to Rs. 60,000 in diesel alone**.
  3. **Fertilizer Leaching:** Excess water washes expensive nitrogen fertilizer (Urea) below the root zone into groundwater.
* **The KisaanDost Solution:** Uses the **FAO-56 Penman-Monteith Evapotranspiration Algorithm** coupled with Sentinel-2 soil moisture indices to compute daily root-zone water depletion ($D_r$), calculating the exact day and volume (mm / acre-inches) required.

---

### Problem 3: The Pesticide Dealer (Arthi) Exploitation Trap
* **The Root Cause:** 85% of smallholder farmers cannot read English chemical labels (e.g., *Propiconazole, Emamectin Benzoate, Chlorantraniliprole*). When crop leaves show yellow spots or curling, farmers pluck a leaf and take it to local pesticide shopkeepers.
* **The Impact:** Shopkeepers operate on retail sales commissions. Rather than prescribing a targeted Rs. 800 fungicide (e.g., Tilt 250 EC @ 200ml/acre), dealers sell a cocktail of 3–4 broad-spectrum chemicals (fungicide + insecticide + micronutrient booster) costing **Rs. 4,000 – 5,000 per acre**.
  1. **Crop Scorching:** Over-concentrated chemical applications burn vegetative foliage.
  2. **Pest Resistance:** Sub-lethal or improper dosages create chemical-resistant super-pests (e.g., Whitefly and Pink Bollworm in Cotton).
* **The KisaanDost Solution:** On-device computer vision leaf pathology classifier and Punjab Agriculture Department certified agronomic RAG provide unbiased, laboratory-grade diagnoses and exact chemical measurements (e.g., *“Tilt 250 EC at 200ml in 100L water per acre at 7–10 AM”*).

---

### Problem 4: Market Price Asymmetry & Middleman Arbitrage
* **The Root Cause:** Smallholders lack direct access to centralized grain and vegetable wholesale markets.
* **The Impact:** Village middlemen (*beoparis / aarthis*) purchase crops at the farm gate for Rs. 3,200/maund, claiming that the central market has collapsed.
* **The KisaanDost Solution:** Connects directly to the official **Punjab Agriculture Marketing Information Service (AMIS)** API, displaying verified spot prices across all 36 Punjab districts. On a 300-maund wheat harvest, this transparency preserves **Rs. 195,000 in farmer revenue**.

---

### Problem 5: Literacy & Language Usability Barrier
* **The Root Cause:** Standard agronomic portals and software tools are designed in English with complex desktop user interfaces.
* **The KisaanDost Solution:** Complete end-to-end voice-driven Urdu / Roman Urdu speech assistant with phonetic pronunciation filters, large visual cards, color-coded risk indicators, and 100% offline fallback functionality.

---

## 3. Mathematical & Algorithmic Formulations

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    6-TIERED AGRONOMIC PIPELINE                          │
├─────────────────────────────────────────────────────────────────────────┤
│ Tier 1: Geospatial Coordinates & Multi-Stream Data Ingestion            │
│ Tier 2: FAO-56 Penman-Monteith Evapotranspiration Water Budgeting       │
│ Tier 3: Pest Epidemic Vulnerability Index (PEVI) + GDD Modeling         │
│ Tier 4: Deep CNN Mobile Leaf Pathology Inference                        │
│ Tier 5: Econometric Mandi Price Trend & Volatility Engine               │
│ Tier 6: Bilingual Grounded RAG NLP & Phonetic Transliteration TTS       │
└─────────────────────────────────────────────────────────────────────────┘
```

---

### 3.1. FAO-56 Penman-Monteith Evapotranspiration Algorithm

The reference crop evapotranspiration ($ET_0$, in $\text{mm/day}$) represents the rate of evapotranspiration from a standardized broad grass reference surface. KisaanDost computes $ET_0$ using daily hourly meteorological telemetry:

$$ET_0 = \frac{0.408 \Delta (R_n - G) + \gamma \frac{900}{T + 273} u_2 (e_s - e_a)}{\Delta + \gamma (1 + 0.34 u_2)}$$

#### Parameter Definitions:
* $R_n$: Net solar radiation at the crop surface ($\text{MJ } \text{m}^{-2} \text{day}^{-1}$)
* $G$: Soil heat flux density ($\text{MJ } \text{m}^{-2} \text{day}^{-1}$, taken as $\approx 0$ for daily intervals)
* $T$: Mean daily air temperature at 2 m height ($^\circ\text{C}$)
* $u_2$: Wind speed at 2 m height ($\text{m s}^{-1}$)
* $e_s$: Saturation vapor pressure ($\text{kPa}$), derived via Tetens formula:
  $$e_s = 0.6108 \exp\left(\frac{17.27 T}{T + 237.3}\right)$$
* $e_a$: Actual vapor pressure ($\text{kPa}$), derived from relative humidity ($RH\%$):
  $$e_a = e_s \times \frac{RH}{100}$$
* $\Delta$: Slope of the vapor pressure curve ($\text{kPa } ^\circ\text{C}^{-1}$):
  $$\Delta = \frac{4098 \left[0.6108 \exp\left(\frac{17.27 T}{T + 237.3}\right)\right]}{(T + 237.3)^2}$$
* $\gamma$: Psychrometric constant ($\text{kPa } ^\circ\text{C}^{-1}$), adjusted for altitude $z$ ($\text{m}$):
  $$\gamma = 0.665 \times 10^{-3} P = 0.665 \times 10^{-3} \left[101.3 \left(\frac{293 - 0.0065 z}{293}\right)^{5.26}\right]$$

#### Crop Water Requirement ($ET_c$) & Irrigation Triggering:
$$ET_c = K_c \times ET_0$$

Where $K_c$ is the dynamic crop coefficient tailored to growth phenology:
* **Wheat:** $K_{c,\text{ini}} = 0.30$ (Germination), $K_{c,\text{mid}} = 1.15$ (Heading/Flowering), $K_{c,\text{end}} = 0.40$ (Maturity).
* **Cotton:** $K_{c,\text{ini}} = 0.35$, $K_{c,\text{mid}} = 1.20$ (Boll formation), $K_{c,\text{end}} = 0.60$.
* **Rice:** $K_{c,\text{ini}} = 1.05$, $K_{c,\text{mid}} = 1.20$, $K_{c,\text{end}} = 0.90$.

Daily soil root-zone depletion ($D_{r,t}$) is tracked as:
$$D_{r,t} = D_{r,t-1} - (P_t - RO_t) - I_t + ET_{c,t}$$

Where $P_t$ is rainfall, $RO_t$ is surface runoff, and $I_t$ is irrigation depth applied.
An irrigation recommendation is triggered when:
$$D_{r,t} \ge RAW = p \cdot TAW = p \cdot [1000 \cdot (\theta_{FC} - \theta_{WP}) \cdot Z_r]$$
*(where $\theta_{FC}$ is field capacity, $\theta_{WP}$ is wilting point, $Z_r$ is root depth in meters, and $p \approx 0.55$ is the soil water depletion fraction).*

---

### 3.2. Pest Epidemic Vulnerability Index (PEVI) & Thermal GDD

The Pest Epidemic Vulnerability Index (PEVI, $0 \to 100\%$) models biological outbreak probability:

$$PEVI = w_1 \cdot f_{\text{clim}}(T, RH) + w_2 \cdot \rho_{\text{trap}} + w_3 \cdot K_c + w_4 \cdot H_{\text{prev}}$$

#### 1. Climate Suitability Function $f_{\text{clim}}(T, RH)$:
Modeled as a bivariate Gaussian response around optimal pathogen reproduction envelopes:
$$f_{\text{clim}}(T, RH) = \exp\left( - \left[ \frac{(T - T_{\text{opt}})^2}{2 \sigma_T^2} + \frac{(RH - RH_{\text{opt}})^2}{2 \sigma_{RH}^2} \right] \right)$$
* *Yellow Rust (Puccinia striiformis):* $T_{\text{opt}} = 15^\circ\text{C}$, $RH_{\text{opt}} = 85\%$.
* *Pink Bollworm (Pectinophora gossypiella):* $T_{\text{opt}} = 32^\circ\text{C}$, $RH_{\text{opt}} = 65\%$.
* *Whitefly (Bemisia tabaci):* $T_{\text{opt}} = 34^\circ\text{C}$, $RH_{\text{opt}} = 55\%$.

#### 2. Growing Degree Day (GDD) Accumulation:
Pest life cycle stages (egg $\to$ instar larvae $\to$ adult emergence) correlate with accumulated thermal units:
$$GDD = \sum_{i=1}^n \max\left( \frac{T_{\max,i} + T_{\min,i}}{2} - T_{\text{base}}, 0 \right)$$
When $\sum GDD \ge GDD_{\text{threshold}}$ (e.g., $450^\circ\text{C}\cdot\text{day}$ for bollworm larval emergence), targeted spray alerts are issued.

---

### 3.3. Sentinel-2 Multispectral Vegetative Indices

KisaanDost ingests Level-2A Bottom-Of-Atmosphere (BOA) surface reflectance across 4 spectral bands:
* $B2$ (Blue, 490 nm)
* $B4$ (Red, 665 nm)
* $B8$ (Near Infrared - NIR, 842 nm)
* $B11$ (Shortwave Infrared - SWIR, 1610 nm)

$$NDVI = \frac{B8 - B4}{B8 + B4} \quad (\text{Photosynthetic Biomass Vigor})$$
$$NDWI = \frac{B8 - B11}{B8 + B11} \quad (\text{Canopy Water Content / Drought Stress})$$
$$SAVI = \frac{(B8 - B4)(1 + L)}{B8 + B4 + L} \quad (\text{Soil-Adjusted Index for sparse crops, } L=0.5)$$

---

### 3.4. Deep CNN Plant Pathology Vision Pipeline

* **Model Architecture:** MobileNetV3-Large / EfficientNet-Lite backbone fine-tuned on 38 plant disease classes (PlantVillage + 12,000 localized Punjab crop pathology images).
* **Quantization:** Fully integer 8-bit quantized (INT8) for sub-40ms on-device CPU execution without requiring GPU hardware.
* **Loss Function:** Focal Loss with Label Smoothing ($\alpha=0.25, \gamma=2.0$) to handle class imbalance across rare regional diseases:
  $$FL(p_t) = -\alpha_t (1 - p_t)^\gamma \log(p_t)$$

---

### 3.5. Econometric Mandi Price Trend & Volatility Engine

KisaanDost processes daily spot transactions from 36 Punjab district market committees. Price trajectory and short-term forecasting utilize an Exponentially Weighted Moving Average (EWMA) with Volatility Bounds:

$$\hat{P}_{t+1} = \alpha P_t + (1 - \alpha) \hat{P}_t$$
$$\sigma_t^2 = \beta \sigma_{t-1}^2 + (1 - \beta) (P_t - \hat{P}_t)^2$$
$$\text{Price Band} = \hat{P}_{t+1} \pm 1.96 \sigma_t$$

---

### 3.6. Grounded RAG Bilingual Agronomist NLP Pipeline

1. **Farmer Input:** Audio speech in Urdu or Roman Urdu (*"Kapas mein safed makhi ka spray kab karun?"*).
2. **On-Device STT:** Translates speech into normalized text tokens.
3. **Phonetic Normalizer:** Filters colloquial transliterations (*gehun $\to$ گندم, pani $\to$ آبپاشی*).
4. **Context Injection:** Injects farmer profile (District = Multan, Crop = Cotton, Live Temp = 34°C, Humidity = 58%, Soil Moisture = 45%).
5. **Knowledge Grounding:** Queries localized Punjab Department of Agriculture Pest & Chemical Compendium.
6. **LLM Synthesis (Gemini 2.5 Flash):** Generates concise, certified agronomic advisory in native Urdu script.
7. **Phonetic Audio Synthesis (TTS):** Transliterates Latin chemical names into Urdu phonetics (*Tilt 250 EC $\to$ ٹلٹ دو سو پچاس ای سی*) and delivers clear audio output at a steady 0.48x speech rate.

---

## 4. Software Requirements Document (SRD / SRS)

### 4.1. Functional Requirements (FR)

| ID | Requirement Name | Description | Priority |
| :--- | :--- | :--- | :--- |
| **FR-1** | **Unified Profile & GPS Binding** | System shall persist district, tehsil, acreage, primary crop, and GPS coordinates, and reactively propagate this context to all sub-models upon modification. | Critical |
| **FR-2** | **Hyperlocal Weather & GDD Forecast** | System shall fetch 7-day hourly temperature, precipitation probability, humidity, and wind speed telemetry via Open-Meteo & NASA POWER without requiring API keys. | High |
| **FR-3** | **FAO-56 Smart Irrigation Advisor** | System shall dynamically compute $ET_0$, $ET_c$, and soil moisture deficit, scheduling irrigation recommendations and water depth in mm / acre-inches. | High |
| **FR-4** | **Pest & Disease Outbreak Telemetry** | System shall display real-time pest warnings, PEVI scores, and Punjab Directorate General of Pest Warning field-scout trap alerts. | High |
| **FR-5** | **Computer Vision Disease Scanner** | System shall perform on-device leaf pathology classification with confidence scoring, pathogen descriptions, and certified chemical dosages. | High |
| **FR-6** | **AMIS Mandi Spot Rate Engine** | System shall fetch daily commodity wholesale rates across Punjab district mandis and compute 30-day historical trend curves and price movers. | High |
| **FR-7** | **Bilingual AI Voice Agronomist** | System shall support two-way speech interaction in Urdu and Roman Urdu with certified Punjab agricultural grounding and phonetic chemical transliteration. | Critical |
| **FR-8** | **What-If Scenario Simulator** | System shall enable farmers to simulate temperature deltas (-4°C to +5°C), rainfall variations, and sowing shifts to project yield (maunds) and revenue (PKR). | Medium |

---

### 4.2. Non-Functional Requirements (NFR)

* **NFR-1 (Latency):** Leaf diagnosis CNN inference must execute in $< 50\text{ ms}$; Voice Assistant audio response playback latency must initiate in $< 2.0\text{ s}$.
* **NFR-2 (Offline Resilience):** In the total absence of cellular data (0 kB/s), the application must gracefully switch to built-in certified agricultural compendiums without crashing or displaying blank screens.
* **NFR-3 (Security & Encryption):** Farmer credentials, JWT auth tokens, and cached GPS farm coordinates must be encrypted at rest using AES-256 via hardware-backed Android Keystore (`FlutterSecureStorage`).
* **NFR-4 (Reliability & Test Coverage):** 100% of unit, repository, model, and widget tests must pass (140/140 tests verified).
* **NFR-5 (Resource Efficiency):** Peak RAM consumption on entry-level Android devices (2 GB RAM) must not exceed $120\text{ MB}$.
* **NFR-6 (Localization & Usability):** 100% of screen copy, warning badges, units of measure (maunds, acres, PKR, ml/acre), and audio output must support authentic Pakistani Urdu.

---

## 5. Technology Stack & Infrastructure

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          COMPLETE TECH STACK                            │
├─────────────────────────────────────────────────────────────────────────┤
│ MOBILE CLIENT:      Flutter 3.x, Dart 3.x, Riverpod 2.0, GoRouter       │
│ NATIVE AUDIO/SPEECH: speech_to_text, flutter_tts, Phonetic Normalizer   │
│ BACKEND SERVICES:   Python 3.12, FastAPI, Pydantic v2, Uvicorn, Docker  │
│ DATABASE:           PostgreSQL 16 Alpine, SQLAlchemy 2.0, Asyncpg       │
│ SATELLITE & WEATHER: Copernicus Sentinel-2, Open-Meteo, NASA POWER      │
│ MANDI ECONOMICS:    Punjab Agriculture Marketing Information (AMIS)     │
│ ARTIFICIAL INTELLIGENCE: Google Gemini 2.5 Flash, PyTorch / INT8 TFLite │
│ SECURITY:           AES-256 Android Keystore, JWT HS256, Argon2id       │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 6. Standalone Production Deployment Roadmap

```
                          ┌───────────────────────────┐
                          │   GITHUB / REPO PUSH      │
                          │   (main branch)           │
                          └─────────────┬─────────────┘
                                        │
                                        ▼
                          ┌───────────────────────────┐
                          │   CLOUD DEPLOYMENT        │
                          │   (Render / Railway / GCP)│
                          │   • Docker Container      │
                          │   • PostgreSQL DB         │
                          │   • FastAPI Backend       │
                          │   URL: https://api.kisaan │
                          └─────────────┬─────────────┘
                                        │
                                        ▼ (Built with Cloud URL)
                          ┌───────────────────────────┐
                          │  FLUTTER RELEASE APK      │
                          │  flutter build apk --rel  │
                          └─────────────┬─────────────┘
                                        │
                                        ▼
                          ┌───────────────────────────┐
                          │   STANDALONE 1-CLICK APP  │
                          │   • WhatsApp / Play Store │
                          │   • ZERO IP Configuration │
                          │   • Works on any Android  │
                          └───────────────────────────┘
```

### Steps to Deliver the Standalone APK:
1. **Containerize Backend:** Deploy the root `Dockerfile` and `docker-compose.yml` to a 24/7 cloud host (e.g. Render.com or Railway.app).
2. **Set Cloud HTTPS Domain:** Set `API_BASE_URL=https://your-backend.onrender.com` in `mobile_app/.env`.
3. **Build Release APK:**
   ```powershell
   flutter build apk --release
   ```
4. **Distribution:** The resulting file `build/app/outputs/flutter-apk/app-release.apk` can be distributed directly to farmers via WhatsApp or uploaded to Google Play Store. It functions instantly on any phone with zero IP entry or terminal commands.
