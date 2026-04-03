import serial
import time
import random

# Konfiguration
PORT = '/dev/ttyUSB0'
BAUD = 9600

def generate_kaco_string(addr):
    # Simuliere realistische Werte
    state = 4  # MPP-Regler
    gen_v = round(random.uniform(350, 420), 1)
    gen_c = round(random.uniform(2.0, 8.0), 2)
    gen_p = int(gen_v * gen_c)
    grid_v = round(random.uniform(228, 232), 1)
    grid_p = int(gen_p * 0.96) # 96% Effizienz
    grid_c = round(grid_p / grid_v, 2)
    temp = round(random.uniform(35, 50), 1)
    daily_e = 12000 + random.randint(0, 500) # Simulierter Tagesertrag
    
    # Inverter 4 ist ein 2500xi, die anderen 4000xi
    model_name = "2500xi" if addr == "040" else "4000xi"
    
    # Format: *ADDR STATE GEN_V GEN_C GEN_P GRID_V GRID_C GRID_P TEMP DAILY_E PARITY MODEL
    s = f"*{addr} {state} {gen_v} {gen_c} {gen_p} {grid_v} {grid_c} {grid_p} {temp} {daily_e} 0 KACO-{model_name}\r\n"
    return s

try:
    # Wir öffnen den Port mit einem Timeout, damit das Skript reaktionsfähig bleibt
    ser = serial.Serial(PORT, BAUD, timeout=0.1)
    print(f"Intelligente Simulation gestartet auf {PORT}...")
    print("Warte auf Anfragen vom ESP (z.B. #010)...")
    print("Drücke Strg+C zum Beenden.")
    
    buffer = ""
    
    while True:
        # Lese verfügbare Daten vom ESP
        if ser.in_waiting > 0:
            char = ser.read().decode('ascii', errors='ignore')
            buffer += char
            
            # Wenn ein Carriage Return (\r) empfangen wurde, ist die Anfrage komplett
            if char == '\r':
                request = buffer.strip()
                print(f"Empfangen vom ESP: {request}")
                
                # Prüfen, ob es eine gültige Anfrage ist (z.B. #010)
                if request.startswith("#") and len(request) == 4:
                    addr = request[1:] # Schneide das # ab
                    response = generate_kaco_string(addr)
                    
                    # Kurze Verzögerung simulieren (wie ein echter WR)
                    time.sleep(0.1) 
                    
                    print(f"Sende Antwort für {addr}: {response.strip()}")
                    ser.write(response.encode('ascii'))
                
                # Buffer für die nächste Anfrage leeren
                buffer = ""

except serial.SerialException as e:
    print(f"Fehler: Konnte Port {PORT} nicht öffnen ({e}).")
except KeyboardInterrupt:
    print("\nSimulation beendet.")
    ser.close()
