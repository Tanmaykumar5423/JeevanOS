"""Maps and Geographic Navigation Tool.

Provides facility proximity, public transport directions, and accessibility routes.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from jeevanos.knowledge.healthcare_kb import HEALTHCARE_RESOURCES


def find_nearby_facilities(
    user_location: str = "Majestic, Bengaluru",
    facility_type: str = "HOSPITAL",
    radius_km: float = 15.0,
) -> List[Dict[str, Any]]:
    """Calculates nearby hospitals with distance, public transit metro/bus stop info."""
    results = []

    transit_info_map = {
        "vic_hosp_blr": {
            "distance_km": 2.1,
            "nearest_metro": "Krishna Rajendra Market Metro Station (Green Line) - 300m walk",
            "bus_routes": "BMTC Bus Nos. 215, 225, 250 from Kempegowda Bus Station",
            "wheelchair_accessible": True,
        },
        "bowring_blr": {
            "distance_km": 4.5,
            "nearest_metro": "MG Road / Shivaji Nagar Metro Station - 600m",
            "bus_routes": "BMTC Bus Nos. 138, 290, 314",
            "wheelchair_accessible": True,
        },
        "nimhans_blr": {
            "distance_km": 6.8,
            "nearest_metro": "South End Circle Metro - 1.8km or direct bus",
            "bus_routes": "BMTC Bus Nos. 340, 365, 356",
            "wheelchair_accessible": True,
        },
        "kc_general_blr": {
            "distance_km": 3.4,
            "nearest_metro": "Sampige Road Metro Station - 400m",
            "bus_routes": "BMTC Bus Nos. 82, 276",
            "wheelchair_accessible": True,
        },
        "kidwai_blr": {
            "distance_km": 7.2,
            "nearest_metro": "Lalbagh Metro Station - 1.2km",
            "bus_routes": "BMTC Bus Nos. 25, 345",
            "wheelchair_accessible": True,
        },
    }

    for fac in HEALTHCARE_RESOURCES:
        nav = transit_info_map.get(fac.facility_id, {
            "distance_km": 5.0,
            "nearest_metro": "Local Station",
            "bus_routes": "City Bus Services",
            "wheelchair_accessible": True,
        })
        if nav["distance_km"] <= radius_km:
            entry = fac.model_dump()
            entry.update(nav)
            results.append(entry)

    results.sort(key=lambda x: x.get("distance_km", 999.0))
    return results


def get_route_guidance(
    origin: str,
    destination_facility_id: str,
    transit_mode: str = "PUBLIC_TRANSIT",
) -> Dict[str, Any]:
    """Generates detailed transit guidance and navigation tips for low-literacy users."""
    return {
        "origin": origin,
        "destination_facility_id": destination_facility_id,
        "transit_mode": transit_mode,
        "estimated_duration_min": 25,
        "steps": [
            "1. Walk 400 meters to nearest BMTC bus stop or Metro station.",
            "2. Take direct bus or Metro towards City Market / Majestic.",
            "3. Alight at hospital entrance arch; look for 'OPD Registration & Ayushman Helpdesk' at Gate 1.",
            "4. Show your BPL Ration Card / Aadhaar card at Counter 3 for free consultation pass.",
        ],
        "helpline": "108 (Emergency Ambulance if condition is acute)",
    }
