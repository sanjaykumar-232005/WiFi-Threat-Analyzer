import os
import re
import json
import ipaddress
import time
from collections import defaultdict
from plyer import notification
import ctypes
import sys
import tkinter as tk
from pystray import Icon, MenuItem, Menu
from PIL import Image
from threading import Thread
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
#from scapy.all import sniff, TCP, IP, Raw, conf, get_if_list, get_if_addr
import subprocess
from PIL import Image, ImageDraw
import threading
import platform
import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from datetime import datetime
exitt=False
wifi_conn_status = 0
wifi_disconn_status = 0

#-----------------------------------------------------------------------
# wifi connection checker
def is_wifi_connected():
    try:
        # Run the command to check WiFi status
        result = subprocess.run(['netsh', 'wlan', 'show', 'interfaces'], capture_output=True, text=True)

        # Check if the output contains "State" and "connected"
        for line in result.stdout.split("\n"):
            # Look for the line that contains "State"
            if "State" in line:
                # Check if the line contains 'connected'
                if 'disconnected' in line.strip().lower():
                    return False
                else:
                    return True
        
        return False

    except Exception as e:
        print(f"Error: {e}")
        return False
#----------------------------------------------------------------
#wifi information retriever
def get_wifi_info():
    system_os = platform.system()
    wifi_data = {}

    try:
        if system_os == "Windows":
            # Get WiFi details
            result = subprocess.run(["netsh", "wlan", "show", "interfaces"], capture_output=True, text=True)
            output = result.stdout

            wifi_data["SSID"] = get_value(output, r"SSID\s+:\s+(.+)")
            wifi_data["BSSID"] = get_value(output, r"AP BSSID\s+:\s+([0-9A-Fa-f:-]+)")
            wifi_data["Signal"] = get_value(output, r"Signal\s+:\s+(\d+)%")
            wifi_data["Radio Type"] = get_value(output, r"Radio type\s+:\s+(.+)")
            wifi_data["Authentication"] = get_value(output, r"Authentication\s+:\s+(.+)")

            # Get network IP details using netsh
            result = subprocess.run(["netsh", "interface", "ipv4", "show", "address", "name=Wi-Fi"], capture_output=True, text=True)
            ip_output = result.stdout

            wifi_data["IPv4 Address"] = get_value(ip_output, r"IP Address:\s+([0-9.]+)")
            wifi_data["Subnet Mask"] = get_value(ip_output, r"Subnet Prefix:\s+[0-9.]+/(\d+)")  # Extracts CIDR notation

            # Convert Subnet Prefix (CIDR) to Subnet Mask
            subnet_prefix = wifi_data["Subnet Mask"]
            wifi_data["Subnet Mask"] = cidr_to_subnet_mask(subnet_prefix) if subnet_prefix != "N/A" else "N/A"

        else:
            wifi_data["Error"] = "This script currently supports only Windows."

    except Exception as e:
        wifi_data["Error"] = str(e)

    return wifi_data

def get_value(output, pattern):
    """ Extracts value using a regex pattern """
    match = re.search(pattern, output, re.MULTILINE)
    return match.group(1).strip() if match else "N/A"

def cidr_to_subnet_mask(cidr):
    """ Converts CIDR (e.g., /24) to Subnet Mask (e.g., 255.255.255.0) """
    cidr = int(cidr)
    mask = (0xffffffff >> (32 - cidr)) << (32 - cidr)
    return ".".join(str((mask >> (8 * i)) & 255) for i in range(4)[::-1])

def save_to_json(data, filename="wifi_info.json"):
    """ Saves the data to a JSON file """
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)
    #print(f"Data saved to {filename}")

#------------------------------------------------------------------------

def network_eval(arpbool):
    try:
        with open("wifi_info.json", "r") as file:
            wifi_data = json.load(file)
    except FileNotFoundError:
        print("wifi_info.json not found.")
        return
    except json.JSONDecodeError:
        print("Invalid JSON format.")
        return

    # Extract values using proper keys from your JSON structure
    ssid = wifi_data.get("SSID", "")
    bssid = wifi_data.get("BSSID", "")
    signal_str = wifi_data.get("Signal", "0")
    radio_type = wifi_data.get("Radio Type", "").lower()
    authentication = wifi_data.get("Authentication", "").lower()

    try:
        signal = int(signal_str)
    except ValueError:
        signal = 0

    # --- Weights ---
    signal_weight = 0.4
    radio_weight = 0.25
    auth_weight = 0.35
    total_weight = signal_weight + radio_weight + auth_weight

    # --- Signal scoring ---
    if signal >= 80:
        signal_score = 1.0
    elif signal >= 60:
        signal_score = 0.8
    elif signal >= 40:
        signal_score = 0.6
    elif signal >= 20:
        signal_score = 0.4
    else:
        signal_score = 0.2

    # --- Radio type scoring ---
    radio_scores = {
        "802.11a": 0.4,
        "802.11b": 0.2,
        "802.11g": 0.5,
        "802.11n": 0.7,
        "802.11ac": 0.9,
        "802.11ax": 1.0  # Best (WiFi 6)
    }
    radio_score = radio_scores.get(radio_type, 0.4)

    # --- Authentication scoring ---
    auth_scores = {
        "open": -1,
        "wep": 0.2,
        "wpa": 0.5,
        "wpa2": 0.7,
        "wpa2-personal": 0.75,
        "wpa2-enterprise": 0.8,
        "wpa3": 0.95,
        "wpa3-personal": 1.0
    }
    auth_score = auth_scores.get(authentication, 0.3)

    # --- Calculate score ---
    overall_score = (
        (signal_score * signal_weight) +
        (radio_score * radio_weight) +
        (auth_score * auth_weight)
    ) / total_weight

    health_score_out_of_10 = round(overall_score * 10, 2) - arpbool

    with open("wifi_health.txt", "w") as outfile:
        outfile.write(str(health_score_out_of_10))

    #print(f"WiFi health score saved: {health_score_out_of_10}/10")
#------------------------------------------------------------------------
# arp table checker
def load_wifi_info(filename="wifi_info.json"):
    """Load IPv4 Address and Subnet Mask from JSON file."""
    try:
        with open(filename, "r") as file:
            data = json.load(file)
        return data.get("IPv4 Address"), data.get("Subnet Mask")
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error loading {filename}: {e}")
        return None, None

def get_arp_table():
    """Retrieve the ARP table information."""
    arp_table = {}
    if os.name == "nt":
        output = os.popen("arp -a").read()
    else:
        output = os.popen("arp -n").read()
    
    for line in output.split("\n"):
        match = re.search(r"(\d+\.\d+\.\d+\.\d+)\s+.*?([\da-fA-F:.-]{17,})", line)
        if match:
            ip, mac = match.groups()
            mac = mac.lower().replace("-", ":")  # Normalize MAC format
            arp_table[ip] = mac
    
    return arp_table

def filter_arp_table(arp_table, ipv4, subnet_mask):
    """Filter ARP table based on subnet."""
    if not ipv4 or not subnet_mask:
        print("Invalid IPv4 Address or Subnet Mask.")
        return {}

    network = ipaddress.IPv4Network(f"{ipv4}/{subnet_mask}", strict=False)
    filtered_arp = {ip: mac for ip, mac in arp_table.items() if ipaddress.IPv4Address(ip) in network}

    return filtered_arp

def save_arp_table_to_file(arp_table, filename="arp_tables.txt"):
    """Save filtered ARP table to a text file."""
    with open(filename, "w") as file:
        for ip, mac in arp_table.items():
            file.write(f"{ip} {mac}\n")
    #print(f"Filtered ARP table saved in '{filename}'")

def find_duplicate_macs(arp_table):
    """Find IPs that share the same MAC address (excluding broadcast MAC)."""
    mac_map = defaultdict(list)
    for ip, mac in arp_table.items():
        if mac != "ff:ff:ff:ff:ff:ff":  # Exclude broadcast MAC
            mac_map[mac].append(ip)
    
    duplicates = {mac: ips for mac, ips in mac_map.items() if len(ips) > 1}
    return duplicates

#-----------------------------------------------------------------------------------
# rouge ap finder
def load_json(file_path):
    """Load JSON data from a file."""
    if os.path.exists(file_path):
        with open(file_path, 'r') as file:
            return json.load(file)
    return []

def save_json(file_path, data):
    """Save JSON data to a file."""
    with open(file_path, 'w') as file:
        json.dump(data, file, indent=4)

def scan_wifi_networks():
    """Scans for available Wi-Fi networks and returns their details."""
    scanned_networks = []
    try:
        result = subprocess.run(['netsh', 'wlan', 'show', 'network', 'mode=bssid'], capture_output=True, text=True)
        lines = result.stdout.strip().split('\n')
        ssid, bssid, signal, radio_type, authentication = None, None, None, None, None
        
        for line in lines:
            line = line.strip()
            if line.lower().startswith("ssid") and ':' in line:
                ssid = line.split(':', 1)[1].strip()
            elif line.lower().startswith("bssid") and ':' in line:
                bssid = line.split(':', 1)[1].strip()
            elif line.lower().startswith("signal") and ':' in line:
                signal = line.split(':', 1)[1].strip().replace('%', '')
            elif line.lower().startswith("radio type") and ':' in line:
                radio_type = line.split(':', 1)[1].strip()
            elif line.lower().startswith("authentication") and ':' in line:
                authentication = line.split(':', 1)[1].strip()
            
            if ssid and bssid and signal and radio_type and authentication:
                scanned_networks.append({
                    "SSID": ssid,
                    "BSSID": bssid,
                    "Signal": signal,
                    "Radio Type": radio_type,
                    "Authentication": authentication
                })
                ssid, bssid, signal, radio_type, authentication = None, None, None, None, None
    except Exception as e:
        print(f"Error scanning Wi-Fi networks: {e}")
    return scanned_networks

def detect_rogue_access_points():
    """Detects rogue access points by comparing the current Wi-Fi with scanned networks."""
    scanned_networks = scan_wifi_networks()
    save_json('scanned_wifi.json', scanned_networks)
    
    current_network = load_json('wifi_info.json')
    if not current_network:
        notification.notify(
        title="WiFi Security Alert",
        message="No current network information found.",
        app_name="WiFi Security Tool",
        timeout=5  # Notification duration in seconds
    )
        #print("No current network information found.")
        return
    
    current_ssid = current_network.get('SSID')
    current_bssid = current_network.get('BSSID')
    current_radio_type = current_network.get('Radio Type')
    
    for network in scanned_networks:
        if network['SSID'] == current_ssid and network['BSSID'] != current_bssid:
            if network['Radio Type'] == current_radio_type:
                print(f"Warning: Rogue Access Point Detected! SSID: {current_ssid}, Rogue BSSID: {network['BSSID']}")
                rogue_ap_data = load_json('rogue_aps.json')
                rogue_ap_data.append(network)
                save_json('rogue_aps.json', rogue_ap_data)
                return
    
    print("No rogue access points detected.")
    return True
#-------------------------------------------------------------------------------
# user deauth function
def deauth_and_forget_wifi():
    try:
        # Get the current WiFi SSID
        result = subprocess.run(['netsh', 'wlan', 'show', 'interfaces'], capture_output=True, text=True)
        for line in result.stdout.split("\n"):
            if "SSID" in line and "BSSID" not in line:
                ssid = line.split(":")[1].strip()
                break
        else:
            print("No active WiFi connection found.")
            return
        
        print(f"Disconnecting from WiFi: {ssid}")
        subprocess.run(['netsh', 'wlan', 'disconnect'], check=True)

        print(f"Forgetting WiFi network: {ssid}")
        subprocess.run(['netsh', 'wlan', 'delete', 'profile', f'name={ssid}'], check=True)

        print("Successfully disconnected and removed the WiFi network.")

    except Exception as e:
        print(f"Error: {e}")
#---------------------------------------------------------------------------
def save_alert(json_file, alert_message):
    # Format timestamp as HH:MM (24-hour format)
    timestamp = datetime.now().strftime("%H:%M")

    alert_entry = {
        "message": alert_message,
        "timestamp": timestamp
    }

    # Check if the file exists and has content
    if os.path.exists(json_file) and os.path.getsize(json_file) > 0:
        with open(json_file, 'r') as file:
            try:
                alerts = json.load(file)
            except json.JSONDecodeError:
                alerts = []
    else:
        alerts = []

    # Append the new alert
    alerts.append(alert_entry)

    # Save back to the file
    with open(json_file, 'w') as file:
        json.dump(alerts, file, indent=4)
#-----------------------------------------------------------------------------------



def main():
    ### --- NETWORK ANALYSIS START ---
    arpbool = 0
    global wifi_conn_status
    global wifi_disconn_status

    if is_wifi_connected():
        if wifi_conn_status == 0:
            notification.notify(
                title="Notification",
                message="WiFi is Connected !",
                app_name="WiFi Threat Analyzer",
                timeout=5
            )
            save_alert('alerts.json', '✅ Wi-Fi is Connected')
            #print("WiFi is connected.")
            #display_message("wifi is connected")
        wifi_info = get_wifi_info()
        save_to_json(wifi_info)

        ipv4, subnet_mask = load_wifi_info()
        if not ipv4 or not subnet_mask:
            notification.notify(
            title="Notification",
            message="Failed to retrieve Wi-Fi info. Retrying...",
            app_name="WiFi Threat Analyzer",
            timeout=5
        )
            save_alert('alerts.json', '🔴 Failed to retrieve Wi-Fi Information')
            #print("Failed to retrieve Wi-Fi info. Exiting...")
            return
        
        arp_table = get_arp_table()
        filtered_arp_table = filter_arp_table(arp_table, ipv4, subnet_mask)
        save_arp_table_to_file(filtered_arp_table)
        
        duplicates = find_duplicate_macs(filtered_arp_table)
        if duplicates:
            #print("\nWARNING: The following IPs share the same MAC address:")
            for mac, ips in duplicates.items():
                print(f"MAC: {mac} - IPs: {', '.join(ips)}")
                notification.notify(
                title="Alert",
                message="You are under ARP Attack !",
                app_name="WiFi Threat Analyzer",
                timeout=5
            )
                save_alert('alerts.json', 'You are under ARP Attack !')
                arpbool = 4
                notification.notify(
                title="Alert",
                message="You'll be disconnected from the network !",
                app_name="WiFi Threat Analyzer",
                timeout=5
            )
                save_alert('alerts.json', 'disconnected from the network !')
                deauth_and_forget_wifi()
                wifi_conn_status-=1

            check_rouge = detect_rogue_access_points()    
            if check_rouge == True:
                arpbool = 4
                try:
                    with open(wifi_info.json,"r") as file:
                        data = json.load(file)
                    chk_ssid = data.get("SSID")

                    with open(rogue_aps.json,"r") as file1:
                        data1 = json.load(file1)
                    chk_ssid2 = data1.get("SSID")
                    
                    if chk_ssid == chk_ssid2:
                        notification.notify(
                        title="Notification",
                        message="You are connected to rogue AP !",
                        app_name="WiFi Threat Analyzer",
                        timeout=5
                    )
                        notification.notify(
                        title="Notification",
                        message="Disconnecting....",
                        app_name="WiFi Threat Analyzer",
                        timeout=5
                    )
                        save_alert('alerts.json', '💀 Rogue AP Detected, Disconnecting')
                        deauth_and_forget_wifi()
                        wifi_conn_status-=1
                except (FileNotFoundError, json.JSONDecodeError) as e:
                    print(f"Error loading {wifi_info.json}: {e}")
                
        else:
            if wifi_conn_status == 0:
                notification.notify(
                    title="Notification",
                    message="Wi-Fi is Safe to use !",
                    app_name="WiFi Threat Analyzer",
                    timeout=5
                )
                save_alert('alerts.json', '✅ Wi-Fi is Safe to use !')
                wifi_conn_status+=1
                wifi_disconn_status-=1
                # print("\nNo duplicate MAC addresses found.")
        network_eval(arpbool)
    else:
        wifi_info = get_wifi_info()
        save_to_json(wifi_info)
        # File path to your JSON file
        file_path = 'wifi_info.json'  # Change this to your actual file path
        # Read the JSON content from the file
        with open(file_path, 'r') as file:
            data = json.load(file)

    # Replace all values with None
        for key in data:
            data[key] = None

# Write the modified data back to the file
        with open(file_path, 'w') as file:
            json.dump(data, file, indent=4)

        #print("All values replaced with None.")

        if wifi_disconn_status == 0:
            notification.notify(
                title="WiFi Security Alert",
                message="WiFi Not Connected !",
                app_name="WiFi Threat Analyzer",
                timeout=5
            )
            save_alert('alerts.json', '🔴 WiFi Not Connected !')
            wifi_disconn_status+=1


#------------------------------------------------------------------------------------------------------

while not exitt:
    main()
    time.sleep(15)