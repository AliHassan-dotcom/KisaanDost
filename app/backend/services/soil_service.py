"""Live GPS-based Soil & Fertilizer Advisory Service (ISRIC SoilGrids v2.0).

Queries the free, keyless ISRIC SoilGrids REST API for any GPS coordinate in
Pakistan to retrieve real soil pH, clay/sand/silt %, and soil organic carbon,
then generates Punjab-calibrated crop suitability and NPK fertilizer dosages
(Urea, DAP, SOP) per acre.
"""

from __future__ import annotations

from typing import Any, Dict, List

import httpx

SOILGRIDS_URL = "https://rest.isric.org/soilgrids/v2.0/properties/query"


def _classify_texture(clay_pct: float, sand_pct: float, silt_pct: float) -> str:
    if clay_pct >= 40:
        return "Clay (چکنی مٹی)"
    if sand_pct >= 70:
        return "Sandy Loam (ریتلی میرا)"
    if silt_pct >= 50:
        return "Silty Loam (بھاری میرا)"
    return "Loam (میرا زمین — بہترین زرعی مٹی)"


def _recommend_crops_and_fertilizer(ph: float, clay: float, soc: float) -> Dict[str, Any]:
    crops: List[str] = []
    if 6.5 <= ph <= 8.2:
        crops.extend(["Wheat (گندم)", "Cotton (کپاس)", "Sugarcane (گنا)"])
    if clay >= 25:
        crops.append("Basmati Rice (باسمتی دھان)")
    if ph < 7.5:
        crops.extend(["Potato (آلو)", "Maize (مکئی)"])
    if not crops:
        crops = ["Wheat (گندم)", "Barley (جو)", "Mustard (سرسوں)"]

    # Calibrated Punjab NPK baseline adjusted for Soil Organic Carbon (g/kg)
    urea_bags = 2.0 if soc < 8.0 else 1.5
    dap_bags = 1.5 if ph >= 7.8 else 1.0
    sop_bags = 1.0 if clay < 20 else 0.5

    advisory_en = (
        f"Soil pH {ph:.1f} ({'Slightly Alkaline — typical of Indus Basin' if ph > 7.4 else 'Optimal Neutral'}). "
        f"Apply {dap_bags} bag DAP + {sop_bags} bag SOP at sowing, and {urea_bags} bags Urea in 2 splits."
    )
    advisory_ur = (
        f"زمین کی پی ایچ {ph:.1f} ہے۔ بوائی کے وقت {dap_bags} بوری ڈی اے پی اور {sop_bags} بوری ایس او پی ڈالیں، "
        f"جبکہ {urea_bags} بوری یوریا دو قسطوں میں آبپاشی کے ساتھ دیں۔"
    )
    if ph >= 8.3:
        advisory_en += " High alkalinity detected — apply Gypsum (2-4 bags/acre) to reclaim soil."
        advisory_ur += " زمین میں کلر (کھارا پن) زیادہ ہے — اصلاح کے لیے 2 سے 4 بوری جپسم فی ایکڑ ڈالیں۔"

    return {
        "recommended_crops": crops[:4],
        "fertilizer_plan_per_acre": {
            "urea_bags": urea_bags,
            "dap_bags": dap_bags,
            "sop_bags": sop_bags,
            "gypsum_recommended": ph >= 8.3,
        },
        "advisory_en": advisory_en,
        "advisory_ur": advisory_ur,
    }


async def get_live_soil_profile(lat: float = 31.5204, lng: float = 74.3587) -> Dict[str, Any]:
    """Fetch live soil properties from ISRIC SoilGrids with resilient Indus Basin fallback."""
    params = [
        ("lon", f"{lng:.5f}"),
        ("lat", f"{lat:.5f}"),
        ("property", "phh2o"),
        ("property", "clay"),
        ("property", "sand"),
        ("property", "silt"),
        ("property", "soc"),
        ("depth", "0-5cm"),
        ("value", "mean"),
    ]
    source = "ISRIC SoilGrids v2.0 (Live Satellite-Soil API)"
    ph, clay, sand, silt, soc = 7.7, 24.0, 38.0, 38.0, 6.8

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(SOILGRIDS_URL, params=params)
            if resp.status_code == 200:
                payload = resp.json()
                layers = payload.get("properties", {}).get("layers", [])
                extracted: Dict[str, float] = {}
                for layer in layers:
                    name = layer.get("name")
                    depths = layer.get("depths", [])
                    if depths:
                        val = depths[0].get("values", {}).get("mean")
                        if val is not None:
                            extracted[name] = float(val)
                if "phh2o" in extracted:
                    ph = round(extracted["phh2o"] / 10.0, 2)
                if "clay" in extracted:
                    clay = round(extracted["clay"] / 10.0, 1)
                if "sand" in extracted:
                    sand = round(extracted["sand"] / 10.0, 1)
                if "silt" in extracted:
                    silt = round(extracted["silt"] / 10.0, 1)
                if "soc" in extracted:
                    soc = round(extracted["soc"] / 10.0, 2)
            else:
                source = "Punjab Indus Basin Calibrated Baseline (SoilGrids unavailable)"
    except Exception:
        source = "Punjab Indus Basin Calibrated Baseline (Offline fallback)"

    recs = _recommend_crops_and_fertilizer(ph, clay, soc)
    return {
        "success": True,
        "coordinates": {"lat": lat, "lng": lng},
        "source": source,
        "soil_properties": {
            "ph": ph,
            "clay_percent": clay,
            "sand_percent": sand,
            "silt_percent": silt,
            "organic_carbon_g_kg": soc,
            "texture_class": _classify_texture(clay, sand, silt),
        },
        **recs,
    }
