# motor_inferencia.py
import heapq
import networkx as nx
from knowledge_base import CONEXIONES, LINEAS, REGLAS

class SistemaRutas:
    def __init__(self):
        self.grafo = nx.Graph()
        self.grafo_dirigido = nx.DiGraph()
        self._construir_grafo()

    def _construir_grafo(self):
        """Construye el grafo desde la base de conocimiento."""
        for origen, destino, linea, tiempo in CONEXIONES:
            # Grafo no dirigido (bidireccional)
            self.grafo.add_edge(origen, destino,
                                linea=linea,
                                tiempo=tiempo,
                                weight=tiempo)
            # Grafo dirigido
            self.grafo_dirigido.add_edge(origen, destino,
                                          linea=linea,
                                          tiempo=tiempo,
                                          weight=tiempo)
            self.grafo_dirigido.add_edge(destino, origen,
                                          linea=linea,
                                          tiempo=tiempo,
                                          weight=tiempo)

    def estaciones_disponibles(self):
        """Retorna lista de todas las estaciones."""
        return sorted(list(self.grafo.nodes()))

    def _heuristica(self, nodo, destino):
        """Heurística admisible para A* (tiempo mínimo estimado)."""
        # Heurística simple: 0 (convierte A* en Dijkstra garantizado)
        return 0

    def buscar_ruta_astar(self, origen, destino):
        """Algoritmo A* para encontrar la ruta óptima por tiempo."""
        if origen not in self.grafo:
            return None, f"Estación '{origen}' no encontrada."
        if destino not in self.grafo:
            return None, f"Estación '{destino}' no encontrada."
        if origen == destino:
            return [origen], "Origen y destino son iguales."

        # Cola de prioridad: (costo_total, nodo_actual, camino, linea_actual)
        cola = [(0, origen, [origen], None)]
        visitados = {}

        while cola:
            costo, nodo, camino, linea_actual = heapq.heappop(cola)

            estado = (nodo, linea_actual)
            if estado in visitados and visitados[estado] <= costo:
                continue
            visitados[estado] = costo

            if nodo == destino:
                return camino, costo

            for vecino in self.grafo.neighbors(nodo):
                datos = self.grafo[nodo][vecino]
                linea_vecino = datos['linea']
                tiempo_base = datos['tiempo']

                # Regla lógica: penalizar transbordos
                penalizacion = 0
                if linea_actual and linea_actual != linea_vecino:
                    penalizacion = REGLAS['penalizacion_transbordo']

                nuevo_costo = costo + tiempo_base + penalizacion
                h = self._heuristica(vecino, destino)

                if vecino not in camino:  # evitar ciclos
                    heapq.heappush(cola, (
                        nuevo_costo + h,
                        vecino,
                        camino + [vecino],
                        linea_vecino
                    ))

        return None, "No se encontró ruta entre las estaciones."

    def buscar_ruta_menos_paradas(self, origen, destino):
        """BFS para encontrar la ruta con menos estaciones."""
        if origen not in self.grafo or destino not in self.grafo:
            return None
        try:
            return nx.shortest_path(self.grafo, origen, destino)
        except nx.NetworkXNoPath:
            return None

    def buscar_ruta_dijkstra(self, origen, destino):
        """Dijkstra nativo de NetworkX."""
        if origen not in self.grafo or destino not in self.grafo:
            return None, None
        try:
            longitud, camino = nx.single_source_dijkstra(
                self.grafo, origen, destino, weight='weight'
            )
            return camino, longitud
        except nx.NetworkXNoPath:
            return None, None

    def analizar_ruta(self, camino):
        """Analiza una ruta y retorna detalles: líneas, transbordos, tiempo."""
        if not camino or len(camino) < 2:
            return {}

        detalles = []
        transbordos = []
        tiempo_total = 0
        linea_actual = None

        for i in range(len(camino) - 1):
            origen = camino[i]
            destino = camino[i + 1]
            datos = self.grafo[origen][destino]
            linea = datos['linea']
            tiempo = datos['tiempo']
            tiempo_total += tiempo

            if linea_actual and linea_actual != linea:
                transbordos.append({
                    'en': origen,
                    'de_linea': linea_actual,
                    'a_linea': linea
                })
                tiempo_total += REGLAS['penalizacion_transbordo']

            detalles.append({
                'desde': origen,
                'hasta': destino,
                'linea': linea,
                'tiempo': tiempo
            })
            linea_actual = linea

        return {
            'camino': camino,
            'paradas': len(camino) - 1,
            'transbordos': transbordos,
            'tiempo_total': tiempo_total,
            'detalles': detalles
        }

    def imprimir_ruta(self, analisis):
        """Imprime la ruta de forma legible en consola."""
        if not analisis:
            print("No hay ruta disponible.")
            return

        print("\n" + "="*60)
        print(f"  RUTA: {analisis['camino'][0]} → {analisis['camino'][-1]}")
        print("="*60)
        print(f"  📍 Paradas: {analisis['paradas']}")
        print(f"  🔄 Transbordos: {len(analisis['transbordos'])}")
        print(f"  ⏱  Tiempo estimado: {analisis['tiempo_total']} minutos")
        print("-"*60)

        linea_actual = None
        for paso in analisis['detalles']:
            linea = paso['linea']
            color_linea = LINEAS.get(linea, {}).get('nombre', linea)
            if linea != linea_actual:
                print(f"\n  🚌 Línea {linea} - {color_linea}")
                linea_actual = linea
            print(f"     {paso['desde']} → {paso['hasta']} ({paso['tiempo']} min)")

        if analisis['transbordos']:
            print("\n  🔄 Transbordos:")
            for t in analisis['transbordos']:
                print(f"     En '{t['en']}': Línea {t['de_linea']} → Línea {t['a_linea']}")

        print("="*60)