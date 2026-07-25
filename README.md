# Wi-Fi Threat Analyzer

Wi-Fi Threat Analyzer is a desktop application built to help users identify potential security risks while connected to Wi-Fi networks, especially public or untrusted ones.

Public Wi-Fi has become part of everyday life, whether it's at coffee shops, airports, hotels, libraries, or college campuses. While these networks provide convenience, they also make it easier for attackers to perform network-based attacks such as ARP spoofing and Man-in-the-Middle (MITM) attacks. Most users have no visibility into what's happening on the network and often continue browsing without realizing they're exposed.

This project was developed to provide a simple way to monitor the current Wi-Fi connection, identify suspicious activity, and warn the user before sensitive information can be compromised.

---

## Why I Built This

Most people assume that if they are connected to Wi-Fi, everything is secure. In reality, many attacks happen silently without any visible signs to the victim.

The goal of this project was not to build a full-scale Intrusion Detection System, but rather to explore how a lightweight desktop application can continuously monitor a wireless network, detect common attack indicators, and provide meaningful feedback to the user.

The project also helped me gain practical experience with Python networking libraries, packet analysis, Windows networking utilities, GUI development, and background system applications.

---

## What the Application Does

The application runs quietly in the background as a system tray utility and continuously checks the status of the connected Wi-Fi network.

During execution it:

- Detects whether the system is connected to Wi-Fi
- Collects network information such as SSID, IP address and subnet details
- Monitors ARP table changes for suspicious activity
- Identifies possible ARP spoofing attempts
- Looks for indicators commonly associated with Man-in-the-Middle attacks
- Assigns a risk level based on the observations
- Displays desktop notifications when threats are detected
- Presents the current network health through a graphical dashboard
- Automatically disconnects from the network if the calculated risk exceeds a predefined threshold
- Maintains logs of detected events for later review

The application is designed to remain lightweight so that monitoring happens continuously without interrupting normal system usage.

---

## Scope of the Project

This project focuses on endpoint-side monitoring rather than enterprise-level network monitoring.

Instead of analyzing traffic from routers or dedicated security appliances, the application performs local analysis on the connected machine to identify signs of suspicious network behavior.

The project primarily targets common attacks encountered on public Wi-Fi networks, including:

- ARP Spoofing
- Man-in-the-Middle (MITM) attacks
- Suspicious ARP table modifications
- Duplicate MAC address detection

Although it is not intended to replace professional network security solutions, it demonstrates how endpoint monitoring can provide an additional layer of protection for everyday users.

The architecture is modular, allowing additional detection techniques or threat intelligence sources to be integrated in future versions.

---

## Where This Can Be Useful

The application is particularly useful in situations where users frequently connect to unfamiliar wireless networks.

Examples include:

- Public Wi-Fi in cafés and restaurants
- Airport and railway station Wi-Fi
- Hotels and guest networks
- College and university campuses
- Co-working spaces
- Conferences and public events

In these environments, users often have little knowledge of who else is connected to the same network. The application provides an extra level of visibility that typical operating systems do not offer.

---

## Technologies Used

- Python
- Tkinter
- PyStray
- Matplotlib
- Pillow
- Psutil
- Plyer
- Windows Networking Utilities (netsh)

---

## Requirements

- Windows 10 / Windows 11
- Python 3.8 or later

Install the required Python packages:

```bash
pip install matplotlib pystray pillow plyer psutil
```

> **Note:** If you plan to enable the Scapy-based packet analysis in the future, install it separately using:
>
> ```bash
> pip install scapy
> ```

---

## Installation & Running

1. Clone or download this repository.

2. Install the required packages:

```bash
pip install matplotlib pystray pillow plyer psutil
```
> **Important:** Keep `main.py`, `script_runner.py`, `tray_standalone.py`, and `wifi.ico` in the **same folder**. The application depends on these files being together to run correctly.

3. Run the application by **double-clicking** `script_runner.py`.

Alternatively, you can launch it from the terminal:

```bash
python script_runner.py
```

### Project Files

```
main.py
```

Contains the core application logic, network analysis, dashboard, and threat detection functionality.

```
tray_standalone.py
```

Handles the system tray integration, notifications, and background execution.

```
script_runner.py
```

This is the **main entry point** of the application. It starts all required components automatically and should be used to launch the project.

> **Always run `script_runner.py`.** There is no need to execute `main.py` or `tray_standalone.py` individually.

---

## Screenshots

### Dashboard

![Dashboard](screenshots/dashboard.png)

### System Tray

![System Tray](screenshots/system-tray.png)

### Notification Alerts

![Alert](screenshots/alert.png)

## Help Window

![Help](screenshots/help.png)

---

## Current Limitations

Like any security tool, this project has its limitations.

- Currently developed and tested primarily on Windows.
- Detection is based on known indicators and rule-based analysis.
- The accuracy depends on the available network information and the capabilities of the wireless adapter.
- It is intended as an educational and research project rather than a replacement for enterprise IDS/IPS solutions.

---

## Future Improvements

Some enhancements I would like to explore include:

- Machine learning based anomaly detection
- Rogue Access Point detection
- Integration with threat intelligence feeds
- VPN integration for automatic protection
- Cross-platform support for Linux and macOS
- Exportable security reports
- Improved visualization and attack history

---

## Disclaimer

This project was developed for educational purposes as part of my undergraduate coursework in Cyber Security.

It should only be used on networks that you own or have explicit authorization to analyze.

---

## Copyright

© 2026 R S Sanjay Kumar. All rights reserved.

This project is shared for educational and portfolio purposes only. Unauthorized copying, redistribution, or commercial use is not permitted without permission.
