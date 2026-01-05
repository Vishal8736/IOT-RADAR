# -*- coding: utf-8 -*-
# FILE: iot_core.py
# PURPOSE: Intelligent Engine with Tor & Deep Fingerprinting

import sqlite3
import time
import threading
import subprocess
import platform
import datetime
import socket
import os
import nmap
from iot_config import *

print_lock = threading.Lock()
db_lock = threading.Lock() 

# --- DATABASE MANAGER ---
def init_db():
    try:
        with sqlite3.connect(DB_NAME) as conn:
            # Table update: Added 'os_info' column
            conn.execute('''CREATE TABLE IF NOT EXISTS intel
                            (target TEXT, layer TEXT, device_type TEXT, 
                            details TEXT, os_info TEXT, last_seen TEXT, 
                            PRIMARY KEY(target))''')
    except Exception as e:
        with print_lock:
            print(f"{UI.E}[!] DB Error: {e}{UI.R}")

def is_already_scanned(target):
    try:
        with sqlite3.connect(DB_NAME, timeout=10) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT last_seen FROM intel WHERE target=?", (target,))
            row = cursor.fetchone()
            if row:
                last_seen = datetime.datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S")
                # Agar scan purana hai, to dubara scan karo
                if (datetime.datetime.now() - last_seen).total_seconds() < (RESCAN_HOURS * 3600):
                    return True
    except: return False
    return False

def save_intel(target, layer, dev_type, details, os_info="Unknown"):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    try:
        with db_lock:
            with sqlite3.connect(DB_NAME, timeout=15) as conn:
                conn.execute("INSERT OR REPLACE INTO intel VALUES (?,?,?,?,?,?)", 
                             (target, layer, dev_type, details, os_info, ts))
        
        with print_lock:
            # Visual Feedback
            icon = "🧅" if "Onion" in layer else "📡"
            print(f"{UI.G}[+] {icon} {target.ljust(15)} {UI.D}| {UI.Y}{dev_type.ljust(15)} {UI.D}| {UI.C}{os_info[:20]}{UI.R}")
    except Exception as e: 
        pass

def identify_category(raw_data):
    raw_data = raw_data.lower()
    for category, keywords in SIGNATURES.items():
        for k in keywords:
            if k in raw_data:
                return category
    return "❓ Unidentified"

# --- TOR CHECKER ---
def check_tor_connection():
    """Checks if Tor SOCKS proxy is active and working"""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.settimeout(2) 
        result = s.connect_ex((TOR_PROXY_IP, TOR_PROXY_PORT))
        s.close()
        return result == 0
    except:
        return False

# --- STEALTH ENGINE ---
class RadarEngine:
    def __init__(self, use_tor=False):
        self.use_tor = use_tor
        if self.use_tor:
            with print_lock:
                print(f"{UI.Y}[*] Tor Mode Enabled. Routing traffic through Onion Network...{UI.R}")

    def deep_scan(self, ip, layer_name="WAN"):
        if is_already_scanned(ip): return 

        try:
            nm = nmap.PortScanner()
            
            # Select Arguments based on Mode and Root status
            if self.use_tor:
                args = NMAP_TOR_ARGS
                final_layer = "🧅 Tor-WAN"
            else:
                # Root is needed for OS detection (-O)
                if os.geteuid() == 0: 
                    args = NMAP_DIRECT_ARGS
                else:
                    # Non-root fallback (Safe mode)
                    args = "-sV --version-light -T4 --min-rate 100"
                final_layer = layer_name

            # Perform Scan
            nm.scan(ip, arguments=args)
            
            if ip in nm.all_hosts():
                full_data = ""
                os_guess = "Unknown OS"

                # 1. Vendor/MAC Info
                try:
                    addresses = nm[ip].get('addresses', {})
                    if 'mac' in addresses:
                        full_data += nm[ip]['vendor'].get(addresses['mac'], "") + " "
                except: pass
                
                # 2. Port & Service Info
                try:
                    for proto in nm[ip].all_protocols():
                        for port in nm[ip][proto]:
                            svc = nm[ip][proto][port]
                            full_data += f"{svc.get('name','')} {svc.get('product','')} {svc.get('version','')} "
                except: pass

                # 3. OS Detection (Advanced)
                try:
                    if 'osmatch' in nm[ip] and nm[ip]['osmatch']:
                        # Get the highest accuracy match
                        os_guess = nm[ip]['osmatch'][0]['name']
                        full_data += os_guess
                except: pass

                dev_type = identify_category(full_data)
                
                # Save richer data
                save_intel(ip, final_layer, dev_type, full_data[:150], os_guess)

        except Exception as e:
            # Errors are silent in threads to keep UI clean
            pass 

# --- BLUETOOTH SCANNER ---
def scan_bluetooth():
    if platform.system() == "Windows": return
    try:
        cmd = "hcitool scan"
        process = subprocess.Popen(cmd.split(), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out, _ = process.communicate(timeout=10)
        decoded = out.decode()
        for line in decoded.split('\n'):
            if ":" in line and "Scanning" not in line:
                parts = line.split(maxsplit=1)
                if len(parts) == 2:
                    mac = parts[0]
                    name = parts[1]
                    if not is_already_scanned(mac):
                        dtype = identify_category(name)
                        save_intel(mac, "Bluetooth", dtype, name, "n/a")
    except: pass
