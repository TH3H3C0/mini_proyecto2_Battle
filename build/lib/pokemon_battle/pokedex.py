
import csv
from pathlib import Path
from typing import Dict, List, Optional

from .models import Pokemon


class Pokedex:
    """
    Carga y administra un conjunto de Pokémons desde un CSV.
    Permite búsquedas por nombre y por pokedex_number.
    """

    def __init__(self) -> None:
        self.by_id: Dict[int, Pokemon] = {}
        self.by_name: Dict[str, Pokemon] = {}

    @staticmethod
    def _to_int(value, default: int = 0) -> int:
        try:
            if value is None or value == "":
                return default
            return int(float(value))
        except Exception:
            return default

    @staticmethod
    def _to_float(value, default: float = 0.0) -> float:
        try:
            if value is None or value == "":
                return default
            return float(value)
        except Exception:
            return default

    def load_from_csv(self, csv_path: Path) -> None:
        if not csv_path.exists():
            raise FileNotFoundError(f"No existe el archivo: {csv_path}")

        with csv_path.open("r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                raise ValueError("El CSV no tiene encabezados.")

            fieldnames = reader.fieldnames
            against_cols = [c for c in fieldnames if c.startswith("against_")]

            for row in reader:
                # Campos mínimos (según tu CSV)
                pid = self._to_int(row.get("pokedex_number"), default=-1)
                name = (row.get("name") or "").strip()
                if pid == -1 or not name:
                    # si viene fila rara, la ignoramos
                    continue

                # Diccionario against_* => clave sin prefijo (ej: fire, water, grass)
                against: Dict[str, float] = {}
                for c in against_cols:
                    t = c.replace("against_", "").strip().lower()
                    against[t] = self._to_float(row.get(c), default=1.0)

                p = Pokemon(
                    pokedex_number=pid,
                    name=name,
                    generation=self._to_int(row.get("generation"), default=0),
                    status=(row.get("status") or "").strip(),
                    species=(row.get("species") or "").strip(),
                    type_1=(row.get("type_1") or "").strip(),
                    type_2=(row.get("type_2") or "").strip() or None,
                    hp=self._to_int(row.get("hp"), default=1),
                    attack=self._to_int(row.get("attack"), default=1),
                    defense=self._to_int(row.get("defense"), default=1),
                    sp_attack=self._to_int(row.get("sp_attack"), default=1),
                    sp_defense=self._to_int(row.get("sp_defense"), default=1),
                    speed=self._to_int(row.get("speed"), default=1),
                    total_points=self._to_int(row.get("total_points"), default=0),
                    against=against,
                )

                # Guardar en índices
                self.by_id[p.pokedex_number] = p
                self.by_name[p.name.strip().lower()] = p

    def list_all(self) -> List[Pokemon]:
        return [self.by_id[k] for k in sorted(self.by_id.keys())]

    def get_by_id(self, pid: int) -> Optional[Pokemon]:
        return self.by_id.get(pid)

    def get_by_name(self, name: str) -> Optional[Pokemon]:
        return self.by_name.get((name or "").strip().lower())
