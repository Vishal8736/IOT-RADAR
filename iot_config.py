# -*- coding: utf-8 -*-
# FILE: iot_config.py
# PURPOSE: Advanced Configuration for IoT-Radar

from colorama import Fore, Style

# --- 📡 PROJECT INFO 📡 ---
DEV_NAME = "IoT-Radar (Autonomous)"
VERSION = "v2.0 Stealth-Onion Edition"

# --- UI COLORS ---
class UI:
    G = Fore.GREEN + Style.BRIGHT
    C = Fore.CYAN + Style.BRIGHT
    W = Fore.WHITE + Style.BRIGHT
    Y = Fore.YELLOW + Style.BRIGHT
    E = Fore.RED + Style.BRIGHT
    D = Fore.LIGHTBLACK_EX + Style.DIM
    R = Style.RESET_ALL

# --- SCANNING SETTINGS ---
DB_NAME = "iot_radar_intel.sqlite"

# Threads automatically adjust in main.py based on Tor availability
# Direct Mode: 25 threads | Tor Mode: 10 threads (Tor needs lower concurrency)
MAX_THREADS_DIRECT = 25
MAX_THREADS_TOR = 10

RESCAN_HOURS = 24     

# --- TOR CONFIG ---
TOR_PROXY_IP = "127.0.0.1"
TOR_PROXY_PORT = 9050

# --- NMAP ADVANCED FLAGS ---
# [INFO] Humne speed kam ki hai lekin accuracy badha di hai (-A, -O).
# -sV: Version Detection
# -O: OS Detection (Requires Root)
# --version-intensity 5: Deep inspection
NMAP_DIRECT_ARGS = "-sV -O --version-intensity 5 -T3 --max-retries 2"

# Tor ke liye -sT (Connect Scan) zaroori hai, SYN scan Tor par nahi chalta.
NMAP_TOR_ARGS = "-sT -Pn -n --open -sV --version-light --proxy socks4://127.0.0.1:9050"

# --- DEVICE SIGNATURES (Enhanced) ---
SIGNATURES = {
    "📱 Mobile": ["android", "iphone", "ipad", "samsung", "pixel", "realme", "miui", "qualcomm"],
    "💻 PC/Workstation": ["windows", "ubuntu", "mac os", "dell", "hp", "lenovo", "thinkpad", "intel", "amd"],
    "🌐 Infrastructure": ["cisco", "huawei", "mikrotik", "tp-link", "ubiquiti", "netgear", "zyxel", "juniper"],
    "🧅 Dark/Tor Node": ["tor", "onion", "relay", "guard", "hidden service"],
    "🛡️ Security": ["fortinet", "palo alto", "openvpn", "wireguard", "firewall"],
    "🚁 IoT/Smart": ["dji", "esp32", "esp8266", "alexa", "camera", "dvr", "nvr", "hikvision", "tuya"],
    "📺 Media": ["jbl", "sony", "bose", "airpods", "smart tv", "roku", "chromecast"],
    "🏭 Industrial": ["siemens", "schneider", "plc", "scada", "modbus"]
}
