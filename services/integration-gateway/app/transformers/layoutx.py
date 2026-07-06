"""LayOutX -> Toofan Express internal ad transformer."""
from __future__ import annotations

from toofan_shared.models.ad import BookingStatus

BOOKING_STATUS_MAP = {
    "CONFIRMED": BookingStatus.CONFIRMED,
    "CHANGED": BookingStatus.CHANGED,
    "CANCELLED": BookingStatus.CANCELLED,
}


def transform_layoutx_ad(ad: dict) -> dict:
    """Map a LayOutX ad object to internal Ad fields."""
    return {
        "external_id": ad.get("ad_id"),
        "page_number": ad.get("page_number", 1),
        "zone": ad.get("zone"),
        "advertiser": ad.get("advertiser"),
        "width": float(ad.get("width", 0)),
        "height": float(ad.get("height", 0)),
        "x": float(ad.get("x_offset", 0)),
        "y": float(ad.get("y_offset", 0)),
        "booking_status": BOOKING_STATUS_MAP.get(
            ad.get("booking_status"), BookingStatus.CONFIRMED
        ),
        "is_classified": ad.get("is_classified", False),
    }
