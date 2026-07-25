import threading
import tkinter as tk
from pystray import Icon, MenuItem, Menu
from PIL import Image
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import json

class WifiDashboardApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Wi-Fi Analysis Dashboard")
        self.geometry("1100x700")
        self.configure(bg="#f0f4f7")

        self.pie_chart_frame = None
        self.pie_chart_canvas = None
        self.health_bar = None
        self.info_frame = None

        self.create_widgets()

    def create_widgets(self):
        # LEFT PANEL (PIE CHART)
        self.pie_chart_frame = tk.Frame(self, bg="#ffffff", width=300)
        self.pie_chart_frame.pack(side="left", fill="y")

        tk.Label(self.pie_chart_frame, text="Network Health", font=("Segoe UI", 14, "bold"), bg="#ffffff").pack(pady=10)
        self.draw_pie_chart(85)  # default

        # RIGHT PANEL (DASHBOARD)
        right_frame = tk.Frame(self, bg="#f0f4f7")
        right_frame.pack(side="right", expand=True, fill="both")

        # Title
        tk.Label(right_frame, text="Wi-Fi Dashboard", font=("Segoe UI", 18, "bold"), bg="#f0f4f7").pack(pady=15)

        # Dashboard Info Section
        self.info_frame = tk.Frame(right_frame, bg="#f0f4f7")
        self.info_frame.pack(pady=10, padx=20, fill="x")

        self.update_info_cards()

        self.info_frame.grid_columnconfigure(0, weight=1)
        self.info_frame.grid_columnconfigure(1, weight=1)

        # Wi-Fi Health Bar
        health_frame = tk.Frame(right_frame, bg="#f0f4f7")
        health_frame.pack(pady=20, padx=40, fill="x")

        tk.Label(health_frame, text="Wi-Fi Health", font=("Segoe UI", 12, "bold"), bg="#f0f4f7", anchor="w").pack(fill="x")
        self.health_bar = ttk.Progressbar(health_frame, orient="horizontal", length=400, mode="determinate")
        self.health_bar.pack(pady=8)
        self.health_bar["value"] = 85

        # Action Buttons
        btn_frame = tk.Frame(right_frame, bg="#f0f4f7")
        btn_frame.pack(pady=30)

        run_btn = tk.Button(btn_frame, text="Run Analysis", font=("Segoe UI", 12, "bold"), bg="#4caf50", fg="white", padx=20, pady=10, command=self.run_analysis)
        run_btn.pack(side="left", padx=15)

        help_btn = tk.Button(btn_frame, text="Help", font=("Segoe UI", 12, "bold"), bg="#2196f3", fg="white", padx=20, pady=10, command=self.open_help_window)
        help_btn.pack(side="left", padx=15)

        exit_btn = tk.Button(btn_frame, text="Exit", font=("Segoe UI", 12, "bold"), bg="#f44336", fg="white", padx=20, pady=10, command=self.quit)
        exit_btn.pack(side="left", padx=15)

    def update_info_cards(self):
        for widget in self.info_frame.winfo_children():
            widget.destroy()

        wifi_info = {
            "SSID": "None",
            "BSSID": "None",
            "Signal": "None",
            "Radio Type": "None",
            "Authentication": "None",
            "IPv4 Address": "None",
            "Subnet Mask": "None"
        }

        try:
            with open("wifi_info.json") as f:
                loaded_info = json.load(f)
                wifi_info.update(loaded_info)
        except (FileNotFoundError, json.JSONDecodeError):
            pass

        try:
            with open("arp_tables.txt") as f:
                connected_devices = len([line for line in f if line.strip()])
        except (FileNotFoundError, IOError):
            connected_devices = "None"

        info_data = [
            ("Wi-Fi Name", wifi_info.get("SSID", "None")),
            ("BSSID", wifi_info.get("BSSID", "None")),
            ("Signal Strength", wifi_info.get("Signal", "None")),
            ("Radio Type", wifi_info.get("Radio Type", "None")),
            ("Authentication", wifi_info.get("Authentication", "None")),
            ("IPv4 Address", wifi_info.get("IPv4 Address", "None")),
            ("Subnet Mask", wifi_info.get("Subnet Mask", "None")),
            ("Connected Devices", str(connected_devices)),
        ]

        for i, (title, value) in enumerate(info_data):
            card = self.create_card(self.info_frame, title, value)
            card.grid(row=i // 2, column=i % 2, padx=10, pady=10, sticky="ew")

    def create_card(self, parent, title, value):
        card = tk.Frame(parent, bg="#ffffff", bd=1, relief="solid", padx=15, pady=10)
        tk.Label(card, text=title, font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#444").pack(anchor="w")
        tk.Label(card, text=value, font=("Segoe UI", 14), bg="#ffffff", fg="#111").pack(anchor="w")
        return card

    def draw_pie_chart(self, health):
        if self.pie_chart_canvas:
            self.pie_chart_canvas.get_tk_widget().destroy()

        stable = int((health / 100) * 100)
        weak = int((100 - stable) * 0.6)
        threats = 100 - stable - weak

        labels = ['Stable', 'Weak Signal', 'Threats']
        sizes = [stable, weak, threats]
        colors = ['#4caf50', '#ff9800', '#f44336']

        fig, ax = plt.subplots(figsize=(3, 3), dpi=100)
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140, colors=colors, textprops=dict(color="white"))
        ax.axis('equal')

        self.pie_chart_canvas = FigureCanvasTkAgg(fig, master=self.pie_chart_frame)
        self.pie_chart_canvas.draw()
        self.pie_chart_canvas.get_tk_widget().pack(pady=10)

    def run_analysis(self):
        try:
            with open("wifi_health.txt") as f:
                health_value = float(f.read().strip())

            percentage = int((health_value / 10.0) * 100)
            self.health_bar["value"] = percentage
            self.draw_pie_chart(percentage)
        except Exception as e:
            print(f"Error reading health data: {e}")

        self.update_info_cards()

    def open_help_window(self):
        help_win = tk.Toplevel(self)
        help_win.title("Wi-Fi Dashboard Help")
        help_win.geometry("500x400")
        help_win.configure(bg="#ffffff")

        tk.Label(help_win, text="Frequently Asked Questions", font=("Segoe UI", 14, "bold"), bg="#ffffff").pack(pady=15)

        faqs = [
            ("Q: How can I improve my Wi-Fi speed?", "A: Move closer to the router, reduce the number of connected devices, or switch to 5GHz."),
            ("Q: What does Network Quality mean?", "A: It's based on signal strength, stability, and speed. Green is good, red means weak."),
            ("Q: Is this network secure?", "A: If you're connected using WPA2 or WPA3, your connection is encrypted and relatively secure."),
            ("Q: What does the health bar show?", "A: It’s an overall score calculated using speed, stability, and security status."),
        ]

        for question, answer in faqs:
            tk.Label(help_win, text=question, font=("Segoe UI", 10, "bold"), bg="#ffffff", anchor="w", wraplength=450, justify="left").pack(fill="x", padx=20, pady=(10, 0))
            tk.Label(help_win, text=answer, font=("Segoe UI", 10), bg="#ffffff", anchor="w", wraplength=450, justify="left").pack(fill="x", padx=20, pady=(0, 10))


def open_alerts_window():
    def load_alerts():
        try:
            with open("alerts.json", "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print("Error loading alerts:", e)
            return []

    def display_alerts(alerts):
        for alert in alerts:
            message = alert.get("message", "No message")
            timestamp = alert.get("timestamp", "")
            full_msg = f"[{timestamp}] {message}" if timestamp else message

            message_frame = tk.Frame(text_frame, bg="#dbe6f4", bd=2, relief="solid", padx=10, pady=5)
            message_frame.pack(fill=tk.X, pady=5)

            message_label = tk.Label(message_frame, text=full_msg, font=("Arial", 12),bg="#dbe6f4", fg="#333", wraplength=350, justify="left")
            message_label.pack(fill=tk.X, padx=5, pady=5)

    msgbox = tk.Tk()
    msgbox.title("Alerts")
    msgbox.geometry("450x400")
    msgbox.configure(bg="#f4f4f4")

    frame = tk.Frame(msgbox, bg="#f4f4f4")
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    canvas = tk.Canvas(frame, yscrollcommand=scrollbar.set, bg="#f4f4f4")
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    text_frame = tk.Frame(canvas, bg="#f4f4f4")
    canvas.create_window((0, 0), window=text_frame, anchor="nw")

    scrollbar.config(command=canvas.yview)

    def on_mouse_wheel(event):
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    canvas.bind_all("<MouseWheel>", on_mouse_wheel)

    # Load and display alerts from JSON
    alerts_data = load_alerts()
    display_alerts(alerts_data)

    msgbox.mainloop()



def open_analysis_window():
    app = WifiDashboardApp()
    app.mainloop()


def create_image():
    return Image.open("your_image.jpg")


def run_tray():
    icon = Icon("Wi-Fi Threat Analyzer", icon=create_image(), title="Wi-Fi Threat Analyzer")
    menu = Menu(
        MenuItem("Alerts", lambda: threading.Thread(target=open_alerts_window).start()),
        MenuItem("Analysis", lambda: threading.Thread(target=open_analysis_window).start()),
        MenuItem("Exit", lambda icon, item: icon.stop())
    )
    icon.menu = menu
    icon.run()

if __name__ == "__main__":
    tray_thread = threading.Thread(target=run_tray)
    tray_thread.start()