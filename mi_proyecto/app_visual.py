# app_visual.py
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from motor_inferencia import SistemaRutas
from knowledge_base import LINEAS, CONEXIONES

# ─── Colores por línea ───────────────────────────────────────────
COLORES_LINEA = {
    'B': '#4CAF50',
    'A': "#FFFFFF",
    'C': '#FF9800',
    'D': '#9C27B0',
    'E': '#795548',
    'F': '#F44336',
    'G': '#00BCD4',
    'H': '#E91E63',
    'L': '#009688',
    'M': "#673AB7",
    'transbordo': '#9E9E9E',
}

class AppRutas:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema Inteligente de Rutas - TransMilenio Bogotá")
        self.root.geometry("900x650")
        self.root.configure(bg='#1a1a2e')

        self.sistema = SistemaRutas()
        self.estaciones = self.sistema.estaciones_disponibles()
        self._construir_ui()

    def _construir_ui(self):
        # ── Título ──────────────────────────────────────────────
        titulo = tk.Label(
            self.root,
            text="🚌 Sistema Inteligente de Rutas TransMilenio",
            font=("Helvetica", 16, "bold"),
            bg='#1a1a2e', fg='#e94560'
        )
        titulo.pack(pady=15)

        # ── Frame principal ──────────────────────────────────────
        frame_main = tk.Frame(self.root, bg='#16213e', bd=2, relief='groove')
        frame_main.pack(padx=20, pady=5, fill='x')

        # Origen
        tk.Label(frame_main, text="📍 Estación Origen:",
                 font=("Helvetica", 11), bg='#16213e', fg='white').grid(
            row=0, column=0, padx=10, pady=10, sticky='w')

        self.combo_origen = ttk.Combobox(
            frame_main, values=self.estaciones,
            width=35, font=("Helvetica", 10)
        )
        self.combo_origen.grid(row=0, column=1, padx=10, pady=10)
        self.combo_origen.set("Portal Norte")

        # Destino
        tk.Label(frame_main, text="🏁 Estación Destino:",
                 font=("Helvetica", 11), bg='#16213e', fg='white').grid(
            row=1, column=0, padx=10, pady=10, sticky='w')

        self.combo_destino = ttk.Combobox(
            frame_main, values=self.estaciones,
            width=35, font=("Helvetica", 10)
        )
        self.combo_destino.grid(row=1, column=1, padx=10, pady=10)
        self.combo_destino.set("Portal Américas")

        # Algoritmo
        tk.Label(frame_main, text="🧠 Algoritmo:",
                 font=("Helvetica", 11), bg='#16213e', fg='white').grid(
            row=2, column=0, padx=10, pady=10, sticky='w')

        self.var_algo = tk.StringVar(value="A*")
        frame_radio = tk.Frame(frame_main, bg='#16213e')
        frame_radio.grid(row=2, column=1, sticky='w', padx=10)
        for texto, valor in [("A* (Óptimo)", "A*"),
                              ("Dijkstra", "Dijkstra"),
                              ("Menos Paradas", "BFS")]:
            tk.Radiobutton(
                frame_radio, text=texto, variable=self.var_algo,
                value=valor, bg='#16213e', fg='white',
                selectcolor='#e94560', font=("Helvetica", 10)
            ).pack(side='left', padx=8)

        # Botones
        frame_botones = tk.Frame(self.root, bg='#1a1a2e')
        frame_botones.pack(pady=10)

        tk.Button(
            frame_botones, text="🔍 Buscar Ruta",
            command=self.buscar_ruta,
            bg='#e94560', fg='white',
            font=("Helvetica", 12, "bold"),
            padx=20, pady=8, cursor='hand2'
        ).pack(side='left', padx=10)

        tk.Button(
            frame_botones, text="🗺️ Ver Mapa",
            command=self.mostrar_mapa,
            bg='#0f3460', fg='white',
            font=("Helvetica", 12, "bold"),
            padx=20, pady=8, cursor='hand2'
        ).pack(side='left', padx=10)

        tk.Button(
            frame_botones, text="🗑️ Limpiar",
            command=self.limpiar,
            bg='#533483', fg='white',
            font=("Helvetica", 12, "bold"),
            padx=20, pady=8, cursor='hand2'
        ).pack(side='left', padx=10)

        # Área de resultados
        frame_resultado = tk.Frame(self.root, bg='#16213e', bd=2, relief='groove')
        frame_resultado.pack(padx=20, pady=5, fill='both', expand=True)

        tk.Label(frame_resultado, text="📋 Resultado:",
                 font=("Helvetica", 11, "bold"),
                 bg='#16213e', fg='#e94560').pack(anchor='w', padx=10, pady=5)

        self.texto_resultado = tk.Text(
            frame_resultado,
            font=("Courier", 10),
            bg='#0f3460', fg='#00ff88',
            height=15, wrap='word',
            padx=10, pady=10
        )
        scroll = ttk.Scrollbar(frame_resultado, command=self.texto_resultado.yview)
        self.texto_resultado.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        self.texto_resultado.pack(fill='both', expand=True, padx=5, pady=5)

        # Barra de estado
        self.estado = tk.Label(
            self.root, text="✅ Sistema listo. Seleccione origen y destino.",
            bg='#1a1a2e', fg='#aaaaaa', font=("Helvetica", 9)
        )
        self.estado.pack(pady=5)

    def buscar_ruta(self):
        origen = self.combo_origen.get().strip()
        destino = self.combo_destino.get().strip()
        algoritmo = self.var_algo.get()

        if not origen or not destino:
            messagebox.showwarning("Atención", "Seleccione origen y destino.")
            return

        self.estado.config(text=f"⏳ Buscando ruta con {algoritmo}...")
        self.root.update()

        camino = None
        tiempo = None

        if algoritmo == "A*":
            camino, tiempo = self.sistema.buscar_ruta_astar(origen, destino)
            if isinstance(tiempo, str):
                self._mostrar_error(tiempo)
                return
        elif algoritmo == "Dijkstra":
            camino, tiempo = self.sistema.buscar_ruta_dijkstra(origen, destino)
        elif algoritmo == "BFS":
            camino = self.sistema.buscar_ruta_menos_paradas(origen, destino)

        if not camino:
            self._mostrar_error("No se encontró ruta entre las estaciones seleccionadas.")
            return

        analisis = self.sistema.analizar_ruta(camino)
        self._mostrar_resultado(analisis, algoritmo)
        self.ultimo_camino = camino
        self.estado.config(text=f"✅ Ruta encontrada con {algoritmo}: {len(camino)-1} paradas, {analisis['tiempo_total']} min")

    def _mostrar_resultado(self, analisis, algoritmo):
        self.texto_resultado.delete('1.0', tk.END)
        lineas_texto = [
            f"{'='*55}",
            f"  ALGORITMO: {algoritmo}",
            f"  RUTA: {analisis['camino'][0]} → {analisis['camino'][-1]}",
            f"{'='*55}",
            f"  📍 Paradas: {analisis['paradas']}",
            f"  🔄 Transbordos: {len(analisis['transbordos'])}",
            f"  ⏱  Tiempo estimado: {analisis['tiempo_total']} minutos",
            f"{'-'*55}",
            "  DETALLE DEL RECORRIDO:",
            ""
        ]

        linea_actual = None
        for paso in analisis['detalles']:
            linea = paso['linea']
            nombre_linea = LINEAS.get(linea, {}).get('nombre', linea)
            if linea != linea_actual:
                lineas_texto.append(f"\n  🚌 Línea {linea} - {nombre_linea}")
                linea_actual = linea
            lineas_texto.append(f"     ▶ {paso['desde']} → {paso['hasta']} ({paso['tiempo']} min)")

        if analisis['transbordos']:
            lineas_texto.append(f"\n{'-'*55}")
            lineas_texto.append("  🔄 TRANSBORDOS:")
            for t in analisis['transbordos']:
                lineas_texto.append(
                    f"     En '{t['en']}': Línea {t['de_linea']} → Línea {t['a_linea']}"
                )

        lineas_texto.append(f"\n{'='*55}")
        self.texto_resultado.insert(tk.END, "\n".join(lineas_texto))

    def _mostrar_error(self, msg):
        self.texto_resultado.delete('1.0', tk.END)
        self.texto_resultado.insert(tk.END, f"\n  ❌ ERROR: {msg}")
        self.estado.config(text=f"❌ {msg}")

    def limpiar(self):
        self.texto_resultado.delete('1.0', tk.END)
        self.estado.config(text="✅ Listo.")
        self.ultimo_camino = None

    def mostrar_mapa(self):
        """Visualiza el grafo con matplotlib."""
        camino = getattr(self, 'ultimo_camino', None)
        G = self.sistema.grafo

        fig, ax = plt.subplots(figsize=(18, 12))
        fig.patch.set_facecolor('#1a1a2e')
        ax.set_facecolor('#1a1a2e')
        ax.set_title("Mapa de Rutas TransMilenio - Bogotá",
                     color='white', fontsize=14, fontweight='bold')

        # Layout del grafo
        pos = nx.spring_layout(G, seed=42, k=2.5)

        # Dibujar aristas por línea
        for linea, info in LINEAS.items():
            color = COLORES_LINEA.get(linea, '#888888')
            aristas_linea = [
                (u, v) for u, v, d in G.edges(data=True)
                if d.get('linea') == linea
            ]
            nx.draw_networkx_edges(
                G, pos, edgelist=aristas_linea,
                edge_color=color, width=2.0,
                alpha=0.7, ax=ax
            )

        # Aristas de transbordo
        aristas_transbordo = [
            (u, v) for u, v, d in G.edges(data=True)
            if d.get('linea') == 'transbordo'
        ]
        nx.draw_networkx_edges(
            G, pos, edgelist=aristas_transbordo,
            edge_color='#9E9E9E', width=1.5,
            style='dashed', alpha=0.5, ax=ax
        )

        # Resaltar ruta encontrada
        if camino and len(camino) > 1:
            aristas_ruta = list(zip(camino[:-1], camino[1:]))
            nx.draw_networkx_edges(
                G, pos, edgelist=aristas_ruta,
                edge_color='yellow', width=5.0,
                alpha=0.9, ax=ax
            )

        # Nodos
        nodos_ruta = set(camino) if camino else set()
        colores_nodos = [
            '#FFD700' if n in nodos_ruta else '#ffffff'
            for n in G.nodes()
        ]
        tamaños_nodos = [
            300 if n in nodos_ruta else 80
            for n in G.nodes()
        ]
        nx.draw_networkx_nodes(
            G, pos, node_color=colores_nodos,
            node_size=tamaños_nodos, alpha=0.9, ax=ax
        )

        # Etiquetas solo para nodos de la ruta
        if camino:
            labels_ruta = {n: n for n in camino}
            nx.draw_networkx_labels(
                G, pos, labels=labels_ruta,
                font_size=7, font_color='black',
                font_weight='bold', ax=ax,
                bbox=dict(boxstyle='round,pad=0.2',
                          facecolor='yellow', alpha=0.8)
            )

        # Leyenda
        leyenda = [
            mpatches.Patch(color=COLORES_LINEA.get(k, '#888'),
                           label=f"Línea {k} - {v['nombre']}")
            for k, v in LINEAS.items()
        ]
        leyenda.append(mpatches.Patch(color='yellow', label='Ruta seleccionada'))
        ax.legend(handles=leyenda, loc='lower left',
                  fontsize=7, facecolor='#16213e',
                  labelcolor='white', framealpha=0.8)

        plt.tight_layout()
        plt.show()


# ─── Punto de entrada ────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = AppRutas(root)
    root.mainloop()