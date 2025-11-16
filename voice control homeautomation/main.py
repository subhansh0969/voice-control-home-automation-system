import tkinter as tk
import speech_recognition as sr
import threading
import random
import pyttsx3
import time


class SmartHomeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Voice Home Automation")
        self.root.geometry("850x550")
        self.root.config(bg="#121212")

        # Device states
        self.devices = {"bulb": False, "tv": False}

        # Initialize speech engine
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 170)

        # Title
        tk.Label(
            self.root, text="🏠 Smart Home Automation System",
            font=("Segoe UI", 22, "bold"), bg="#121212", fg="#00eaff"
        ).pack(pady=20)

        # Canvas for devices
        self.canvas = tk.Canvas(self.root, width=750, height=320, bg="#1e1e2f", highlightthickness=0)
        self.canvas.pack(pady=10)

        # --- Bulb Design ---
        self.canvas.create_text(220, 70, text="💡", font=("Segoe UI Emoji", 100))
        self.bulb_light = self.canvas.create_oval(190, 150, 250, 210, fill="grey", outline="")
        self.bulb_label = self.canvas.create_text(220, 240, text="Bulb: OFF", fill="white", font=("Segoe UI", 14, "bold"))

        # --- TV Design ---
        self.tv_frame = self.canvas.create_rectangle(500, 100, 700, 200, fill="black", outline="#00eaff", width=3)
        self.canvas.create_rectangle(570, 200, 630, 210, fill="#1e1e2f", outline="#00eaff")
        self.tv_label = self.canvas.create_text(600, 240, text="TV: OFF", fill="white", font=("Segoe UI", 14, "bold"))

        # --- Control Buttons ---
        button_frame = tk.Frame(self.root, bg="#121212")
        button_frame.pack(pady=20)

        self.bulb_btn = tk.Button(
            button_frame, text="Toggle Bulb 💡", command=lambda: self.toggle_device("bulb"),
            bg="#00eaff", fg="black", font=("Segoe UI", 12, "bold"),
            activebackground="#00cce0", activeforeground="white", relief="flat", width=15
        )
        self.bulb_btn.grid(row=0, column=0, padx=30, pady=10)

        self.tv_btn = tk.Button(
            button_frame, text="Toggle TV 📺", command=lambda: self.toggle_device("tv"),
            bg="#00eaff", fg="black", font=("Segoe UI", 12, "bold"),
            activebackground="#00cce0", activeforeground="white", relief="flat", width=15
        )
        self.tv_btn.grid(row=0, column=1, padx=30, pady=10)

        # Info label
        self.status_label = tk.Label(
            self.root, text="🎙 Say 'Bulb On/Off' or 'TV On/Off' to control devices.",
            bg="#121212", fg="#aaaaaa", font=("Segoe UI", 11)
        )
        self.status_label.pack(pady=5)

        # Start animations
        self.animate_bulb()
        self.animate_tv()

        # Start voice recognition in background thread
        threading.Thread(target=self.continuous_voice_control, daemon=True).start()

    # --- Toggle Device ---
    def toggle_device(self, device, state=None):
        if state is None:
            self.devices[device] = not self.devices[device]
        else:
            self.devices[device] = state

        # Update visuals
        if device == "bulb":
            if self.devices["bulb"]:
                self.canvas.itemconfig(self.bulb_light, fill="#ffff00")
                self.canvas.itemconfig(self.bulb_label, text="Bulb: ON", fill="#00ff88")
                self.speak("Bulb turned on")
            else:
                self.canvas.itemconfig(self.bulb_light, fill="grey")
                self.canvas.itemconfig(self.bulb_label, text="Bulb: OFF", fill="white")
                self.speak("Bulb turned off")

        elif device == "tv":
            if self.devices["tv"]:
                self.canvas.itemconfig(self.tv_frame, fill="#0033ff")
                self.canvas.itemconfig(self.tv_label, text="TV: ON", fill="#00ff88")
                self.speak("TV turned on")
            else:
                self.canvas.itemconfig(self.tv_frame, fill="black")
                self.canvas.itemconfig(self.tv_label, text="TV: OFF", fill="white")
                self.speak("TV turned off")

    # --- Text-to-Speech ---
    def speak(self, text):
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except:
            pass  # Avoid blocking in case of engine error

    # --- Bulb Animation ---
    def animate_bulb(self):
        if self.devices["bulb"]:
            color_val = 200 + int(55 * random.random())
            color = f"#{color_val:02x}{color_val:02x}00"
            self.canvas.itemconfig(self.bulb_light, fill=color)
        else:
            self.canvas.itemconfig(self.bulb_light, fill="grey")
        self.root.after(100, self.animate_bulb)

    # --- TV Flicker Animation ---
    def animate_tv(self):
        if self.devices["tv"]:
            flicker_colors = ["#0011ff", "#2200ff", "#3300aa", "#4444ff", "#8888ff", "#ffffff"]
            color = random.choice(flicker_colors)
            self.canvas.itemconfig(self.tv_frame, fill=color)
        else:
            self.canvas.itemconfig(self.tv_frame, fill="black")
        self.root.after(150, self.animate_tv)

    # --- Continuous Voice Listening ---
    def continuous_voice_control(self):
        recognizer = sr.Recognizer()
        mic = sr.Microphone()

        while True:
            try:
                with mic as source:
                    print("🎤 Listening for command...")
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)

                command = recognizer.recognize_google(audio, language='en-IN').lower()
                print("✅ Command detected:", command)

                if "bulb on" in command:
                    self.toggle_device("bulb", True)
                elif "bulb off" in command:
                    self.toggle_device("bulb", False)
                elif "tv on" in command:
                    self.toggle_device("tv", True)
                elif "tv off" in command:
                    self.toggle_device("tv", False)
                else:
                    print("❌ Unrecognized command:", command)

            except sr.WaitTimeoutError:
                print("⌛ No speech detected...")
                continue
            except sr.UnknownValueError:
                print("🤔 Could not understand...")
                continue
            except sr.RequestError:
                print("🌐 Internet connection error")
                time.sleep(3)
            except Exception as e:
                print("⚠️ Error:", e)
                time.sleep(1)


# --- Run the App ---
if __name__ == "__main__":
    root = tk.Tk()
    app = SmartHomeApp(root)
    root.mainloop()
