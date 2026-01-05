# -*- coding: utf-8 -*-
# FILE: main.py
# PURPOSE: IoT-Radar Main Loop (Auto-Configuring)

import threading
import time
import socket
import sys
import random
import os
from concurrent.futures import ThreadPoolExecutor

# --- DEPENDENCY CHECK ---
def auto_install():
    try:
        import nmap
        import colorama
        from iot_config import UI
    except ImportError:
        print("Installing dependencies...")
        os.system("pip install python-nmap colorama requests")
        print("Please restart the script.")
        sys.exit()

auto_install()

from iot_config import *
from iot_core import init_db, RadarEngine, scan_bluetooth, check_tor_connection

# --- UTILS ---
def get_my_lan():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return f"{ip.rsplit('.', 1)[0]}.0/24"
    except: return None

# --- WORKERS ---
def wan_hunter(engine):
    """
    Autonomous Internet Scanner.
    Generates random IPs and scans them using the Engine's configuration (Tor/Direct).
    """
    while True:
        try:
            # Generate Random Public IP (Excluding private ranges ideally)
            ip = f"{random.randint(1,223)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}"
            engine.deep_scan(ip, layer_name="WAN (Public)")
            
            # Sleep slightly to respect Tor bandwidth or CPU
            time.sleep(1 if engine.use_tor else 0.2) 
        except:
            time.sleep(1)

def pan_worker():
    """Bluetooth Scanner"""
    while True:
        scan_bluetooth()
        time.sleep(45)

def lan_monitor(engine):
    """Local Network Monitor"""
    while True:
        try:
            subnet = get_my_lan()
            if subnet:
                # LAN scanning is usually safe to do directly, even if WAN is via Tor
                # But here we use the same engine instance for simplicity
                nm = nmap.PortScanner()
                nm.scan(hosts=subnet, arguments='-sn')
                for host in nm.all_hosts():
                    engine.deep_scan(host, layer_name="LAN (Home)")
        except: pass
        time.sleep(120) # Check LAN every 2 mins

# --- MAIN CONTROLLER ---
def main():
    init_db()
    os.system("clear" if os.name == "posix" else "cls")
    
    print(f"{UI.G}╔═══════════════════════════════════════════════════╗")
    print(f"{UI.G}║        🧅  {DEV_NAME}  🧅         ║")
    print(f"{UI.G}║          {VERSION}           ║")
    print(f"{UI.G}╚═══════════════════════════════════════════════════╝{UI.R}")

    # 1. Auto-Detect Tor
    tor_available = check_tor_connection()
    if tor_available:
        print(f"{UI.C}[+] STATUS: Tor Proxy Detected at {TOR_PROXY_IP}:{TOR_PROXY_PORT}{UI.R}")
        print(f"{UI.C}[+] MODE: Anonymized Scanning (Slower but Safer){UI.R}")
        thread_count = MAX_THREADS_TOR
    else:
        print(f"{UI.E}[!] STATUS: Tor Not Found (Port {TOR_PROXY_PORT} closed){UI.R}")
        print(f"{UI.Y}[!] MODE: Direct Connection (Faster but Visible){UI.R}")
        print(f"{UI.D}[i] Tip: Run 'pkg install tor && tor &' for stealth mode.{UI.R}")
        thread_count = MAX_THREADS_DIRECT

    # Initialize Engine with Tor preference
    engine = RadarEngine(use_tor=tor_available)
    
    # 2. Start Background Threads
    threading.Thread(target=pan_worker, daemon=True).start()
    threading.Thread(target=lan_monitor, args=(engine,), daemon=True).start()

    # 3. Start WAN Hunter (Main Thread Pool)
    print(f"{UI.G}[+] Launching {thread_count} autonomous hunter threads...{UI.R}")
    print(f"{UI.D}-------------------------------------------------------{UI.R}")
    print(f"{UI.W}TARGET IP       | DEVICE TYPE     | OS / DETAILS{UI.R}")
    print(f"{UI.D}-------------------------------------------------------{UI.R}")

    with ThreadPoolExecutor(max_workers=thread_count) as executor:
        for _ in range(thread_count):
            executor.submit(wan_hunter, engine)

    # Keep Main Alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print(f"\n{UI.E}[!] Shutting down IoT-Radar...{UI.R}")

if __name__ == "__main__":
    main()
