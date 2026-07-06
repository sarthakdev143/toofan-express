"""Print spec values (mirrored from PPSS)."""
from __future__ import annotations


class PrintSpec:
    HOTFOLDER_PATH = "/mnt/ctp/hotfolder"
    HOTFOLDER_PROTOCOL = "SMB"
    HOTFOLDER_RETRY_COUNT = 3
    HOTFOLDER_RETRY_BACKOFF = [1, 2, 4]
    FILE_NAME_TEMPLATE = "{edition_name}_{date}_{page_number}.pdf"
