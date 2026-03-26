"""
Carport – nur Berechnung
========================
Oeffnet das gespeicherte Modell und berechnet den gewuenschten Lastfall.
Voraussetzung: Carport_erstellen.py wurde mindestens einmal ausgefuehrt.
"""

from dlubal.api import rfem

API_KEY = "YOUR_API_KEY_HERE"

with rfem.Application(api_key_value=API_KEY) as rfem_app:
    model_id = rfem_app.get_active_model()

    result = rfem_app.calculate_all(skip_warnings=True)
    print("Berechnung abgeschlossen:")
    print("  LC1 – Eigengewicht")
    print("  LC2 – Wind X  (Chemnitz WZ1, q_p=0.50 kN/m²)")
    print("  LC3 – Schnee  (Chemnitz SZ2, s=0.68 kN/m², A<1000m)")
    print(f"Status: {result}")
