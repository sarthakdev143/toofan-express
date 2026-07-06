"""Hardcoded print spec values (from PPSS - Physical Print Specification Sheet).

These values MUST be reviewed and signed off by the press operator before
Week 5 (shadow mode). Any changes here require a re-calibration test.
"""
from __future__ import annotations


class PrintSpec:
    # PDF standard
    PDF_STANDARD = "PDF/X-1a:2003"

    # Trim size (broadsheet)
    TRIM_WIDTH_MM = 580
    TRIM_HEIGHT_MM = 380
    TRIM_WIDTH_PT = 580 * 2.83465   # = 1644.097
    TRIM_HEIGHT_PT = 380 * 2.83465  # = 1077.167

    # Bleed
    BLEED_MM = 3
    BLEED_PT = 3 * 2.83465  # = 8.504

    # Safety margin
    SAFETY_MARGIN_MM = 10
    SAFETY_MARGIN_PT = 10 * 2.83465  # = 28.347

    # Color
    COLOR_MODEL = "CMYK"
    TARGET_ICC_PROFILE = "ISO Coated v2 300% (ECI)"
    OUTPUT_INTENT = "Fogra39"
    MAX_TOTAL_INK_COVERAGE = 320  # Warning threshold

    # Images
    MIN_DPI = 300
    OPTIMAL_DPI = 450
    MAX_DPI = 600
    MIN_IMAGE_WIDTH_PX = 600

    # Fonts
    FONT_WHITELIST = [
        "Times New Roman", "Times", "Helvetica", "Arial",
        "Georgia", "Roboto", "Noto Sans", "Noto Serif",
    ]
    BANNED_FONTS = ["Comic Sans", "Papyrus"]
    FALLBACK_FONT = "Noto Sans"
    MIN_FONT_SIZE_PT = 6

    # CTP / Platesetter
    DEVICE_RESOLUTION_DPI = 2400
    SCREEN_LPI = 150
    DOT_SHAPE = "elliptical"

    # Hotfolder
    HOTFOLDER_PATH = "/mnt/ctp/hotfolder"
    HOTFOLDER_PROTOCOL = "SMB"
    HOTFOLDER_RETRY_COUNT = 3
    HOTFOLDER_RETRY_BACKOFF = [1, 2, 4]  # seconds

    # File naming
    FILE_NAME_TEMPLATE = "{edition_name}_{date}_{page_number}.pdf"
