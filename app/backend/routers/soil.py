"""Live GPS Soil & Fertilizer Advisory Router."""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.backend.services.soil_service import get_live_soil_profile

router = APIRouter(prefix="/soil", tags=["soil"])


@router.get("/profile")
async def soil_profile(
    lat: float = Query(31.5204, description="Farm latitude (default: Lahore)"),
    lng: float = Query(74.3587, description="Farm longitude (default: Lahore)"),
):
    """Returns real GPS soil pH, texture, organic carbon, and crop/fertilizer plan."""
    return await get_live_soil_profile(lat=lat, lng=lng)
