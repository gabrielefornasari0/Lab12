import networkx as nx
from database.dao import DAO
from model import magazzino


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()
        # Istanza del DAO per interrogare il database
        self._dao = DAO()
        # Attributi d'appoggio (non utilizzati direttamente nella logica attuale)
        self._nodes = None
        self._edges = None
        self._lista_magazzini = []
        # Mappa {id_stazione: oggetto Stazione} caricata all'avvio per evitare query ripetute
        self._dict_magazzini = self._dao.read_all_magazzini()

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        nodi_set=set()
        tratte_dict=self._dao.read_all_rotte_filtrate(year)
        for el in tratte_dict.values():
            m1=self._dict_magazzini.get(el.id_magazzino1)
            m2=self._dict_magazzini.get(el.id_magazzino2)
            if m1 is not None and m2 is not None:
                nodi_set.add(m1)
                nodi_set.add(m2)
                self.G.add_edge(m1,m2,weight=el.peso_grafo())

        self.G.add_nodes_from(nodi_set)



    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        pesi=[]
        for u,v in self.G.edges():
            peso=self.G[u][v]['weight']
            pesi.append(peso)
        min_peso=min(pesi)
        max_peso=max(pesi)
        return min_peso,max_peso

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori=0
        maggiori=0
        for el in self.G.edges():
            peso=self.G[el[0]][el[1]]['weight']
            if peso < soglia:
                minori+=1
            if peso > soglia:
                maggiori+=1
        return minori,maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    def cammino_minimo_dijkstra(self, soglia):
        grafo_filtrato = nx.Graph()  # Grafo d'appoggio con soli archi validi rispetto alla soglia
        for u, v in self.G.edges():
            peso = self.G[u][v].get("weight")
            if peso < soglia:
                pass
            else:
                grafo_filtrato.add_edge(u, v, weight=peso)  # Esclude archi sotto soglia; attenzione se `nodo` non ha archi validi in Dijkstra
        best_path = []
        best_cost = float("inf")  # Inizializzato a +inf così il primo cammino valido aggiorna il minimo
        for nodo in self.G.nodes():
            costi, paths = nx.single_source_dijkstra(grafo_filtrato, nodo, weight="weight")

            for target, path in paths.items():
                if target == nodo:
                    continue

                if len(path) < 3:  # Impone il vincolo di almeno 3 nodi (almeno 2 archi)
                    continue
                else:
                    cost = costi[target]
                    if cost < best_cost:
                        best_cost = cost
                        best_path = path

        return best_path

    def cammino_minimo_ricorsione(self, soglia):
        def _ricorsione(curr, path, visited, curr_cost):
            best_path = []
            best_cost = float("inf")
            if len(path) >= 3:  # Cammino valido solo con almeno 3 nodi
                best_cost = curr_cost
                best_path = path.copy()  # Copia per non perderlo quando path.pop() fa backtracking
            for neighbor in self.G.neighbors(curr):
                if neighbor in visited:
                    continue
                peso = self.G[curr][neighbor].get("weight")
                if peso < soglia:
                    continue
                visited.add(neighbor)
                path.append(neighbor)
                sub_cost, sub_path = _ricorsione(neighbor, path, visited, curr_cost + peso)  # Ordine allineato a return (best_cost, best_path)
                path.pop()  # Ripristina lo stato del cammino prima del prossimo vicino
                visited.remove(neighbor)
                if sub_cost < best_cost:
                    best_cost = sub_cost
                    best_path = sub_path

            return best_cost, best_path

        cammino_finale = []  # Tiene traccia del cammino minimo migliore trovato su tutti i punti di partenza
        costo_finale = float("inf")  # Inizializzato a +inf così il primo cammino valido aggiorna il minimo
        for start in self.G.nodes():  # Prova ogni nodo del grafo come possibile origine del cammino
            costo, cammino = _ricorsione(start, [start], {start}, 0)  # Parte da `start` con costo iniziale 0
            if cammino and costo < costo_finale:  # Aggiorna il record globale solo se c'è un cammino valido più economico
                costo_finale = costo
                cammino_finale = cammino

        return cammino_finale  # Restituisce [] se nessun cammino rispetta i vincoli






