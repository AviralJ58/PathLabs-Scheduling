from enum import Enum


class ScanType(str, Enum):
    XRAY = "XRAY"
    CTSCAN = "CTSCAN"
    USG = "USG"

