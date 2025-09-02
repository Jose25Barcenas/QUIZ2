import tkinter as tk
from tkinter import messagebox
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt

# ============================
# Definir variables difusas
# ============================
presupuesto = ctrl.Antecedent(np.arange(0, 101, 1), 'presupuesto')
exigencia   = ctrl.Antecedent(np.arange(0, 11, 1), 'exigencia')
nivel_equipo = ctrl.Consequent(np.arange(0, 101, 1), 'nivel_equipo')

# Funciones de membresía
presupuesto['bajo']  = fuzz.trapmf(presupuesto.universe, [0, 0, 25, 45])
presupuesto['medio'] = fuzz.trapmf(presupuesto.universe, [30, 45, 65, 80])
presupuesto['alto']  = fuzz.trapmf(presupuesto.universe, [70, 85, 100, 100])

exigencia['baja']  = fuzz.trapmf(exigencia.universe, [0, 0, 2, 4])
exigencia['media'] = fuzz.trapmf(exigencia.universe, [3, 5, 6.5, 8])
exigencia['alta']  = fuzz.trapmf(exigencia.universe, [7, 8.5, 10, 10])

nivel_equipo['basico']     = fuzz.trimf(nivel_equipo.universe, [0, 0, 40])
nivel_equipo['intermedio'] = fuzz.trimf(nivel_equipo.universe, [30, 50, 70])
nivel_equipo['avanzado']   = fuzz.trimf(nivel_equipo.universe, [60, 100, 100])

# ============================
# Reglas difusas
# ============================
rule1 = ctrl.Rule(presupuesto['alto'] & exigencia['alta'], nivel_equipo['avanzado'])
rule2 = ctrl.Rule(presupuesto['medio'] & exigencia['alta'], nivel_equipo['avanzado'])
rule3 = ctrl.Rule(presupuesto['bajo'] & exigencia['alta'], nivel_equipo['intermedio'])
rule4 = ctrl.Rule(presupuesto['medio'] & exigencia['media'], nivel_equipo['intermedio'])
rule5 = ctrl.Rule(presupuesto['bajo'] & exigencia['baja'], nivel_equipo['basico'])
rule6 = ctrl.Rule(presupuesto['alto'] & exigencia['baja'], nivel_equipo['intermedio'])

sistema_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5, rule6])
simulador = ctrl.ControlSystemSimulation(sistema_ctrl)

# ============================
# Función de cálculo
# ============================
def calcular():
    try:
        p = float(entry_presupuesto.get())
        e = float(entry_exigencia.get())

        if not (0 <= p <= 100 and 0 <= e <= 10):
            messagebox.showwarning("Valores inválidos", "Presupuesto debe estar entre 0-100 y Exigencia entre 0-10")
            return

        simulador.input['presupuesto'] = p
        simulador.input['exigencia'] = e
        simulador.compute()

        resultado = simulador.output['nivel_equipo']

        # Determinar categoría
        if resultado < 40:
            categoria = "BÁSICO"
        elif resultado < 70:
            categoria = "INTERMEDIO"
        else:
            categoria = "AVANZADO"

        salida_text.delete("1.0", tk.END)
        salida_text.insert(tk.END, f"Presupuesto: {p}\n")
        salida_text.insert(tk.END, f"Exigencia: {e}\n")
        salida_text.insert(tk.END, f"Resultado crisp: {resultado:.2f}\n")
        salida_text.insert(tk.END, f"Categoría recomendada: {categoria}")

        # Mostrar gráfica de salida con Matplotlib
        nivel_equipo.view(sim=simulador)
        plt.show()

    except Exception as ex:
        messagebox.showerror("Error", str(ex))

# ============================
# Interfaz gráfica (Tkinter)
# ============================
ventana = tk.Tk()
ventana.title("Sistema Difuso - Recomendador de Equipos")
ventana.geometry("420x360")
ventana.configure(bg="#2c3e50")

tk.Label(ventana, text="Recomendador Difuso de Equipos", bg="#2c3e50", fg="white", font=("Segoe UI", 14, "bold")).pack(pady=10)

# Entradas de texto
tk.Label(ventana, text="Presupuesto (0-100):", bg="#2c3e50", fg="white").pack()
entry_presupuesto = tk.Entry(ventana, justify="center")
entry_presupuesto.insert(0, "50")  # valor por defecto
entry_presupuesto.pack(pady=5)

tk.Label(ventana, text="Exigencia (0-10):", bg="#2c3e50", fg="white").pack()
entry_exigencia = tk.Entry(ventana, justify="center")
entry_exigencia.insert(0, "5")  # valor por defecto
entry_exigencia.pack(pady=5)

# Botón
btn = tk.Button(ventana, text="Calcular Recomendación", command=calcular, bg="#27ae60", fg="white", font=("Segoe UI", 11, "bold"))
btn.pack(pady=15)

# Cuadro de salida
salida_text = tk.Text(ventana, height=7, width=50, bg="white", fg="black")
salida_text.pack(pady=10)

ventana.mainloop()
