from dataclasses import dataclass
@dataclass
class Rotta:
    id: int
    id_magazzino1: int
    id_magazzino2: int
    distanza: float
    tipo_strada: str
    durata: int
    anno: int

    def peso_grafo(self)->float:
        fattore_strada = 0.0
        if self.tipo_strada == "autostrada":
            fattore_strada = 1
            fattore_strada = float(fattore_strada)
        if self.tipo_strada == "statale":
            fattore_strada = 1.5
            fattore_strada = float(fattore_strada)
        if self.tipo_strada == "sterrata":
            fattore_strada = 2
            fattore_strada = float(fattore_strada)
        peso=float(self.distanza)*fattore_strada
        return peso
