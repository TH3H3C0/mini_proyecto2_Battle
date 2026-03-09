
import csv
import json
from pathlib import Path
from typing import Dict, List, Optional

from .models import Pokemon


class Pokedex:
    """
    Carga Pokémons desde CSV (catálogo base) y aplica cambios desde un JSON:
    - added: pokémons creados por el usuario
    - updated: cambios sobre pokémons existentes
    - deleted: ids eliminados (lógicamente) por el usuario

    NO modifica el CSV original.
    """

    def __init__(self, changes_path: Path = Path("data") / "pokedex_changes.json") -> None:
        self.by_id: Dict[int, Pokemon] = {}
        self.by_name: Dict[str, Pokemon] = {}
        self.changes_path = changes_path
        self._changes = {"added": [], "updated": {}, "deleted": []}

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

    @staticmethod
    def _key_name(name: str) -> str:
        return (name or "").strip().lower()

    def _serialize_pokemon(self, p: Pokemon) -> dict:
        """Convierte un Pokemon a dict (para guardar en JSON)."""
        return {
            "pokedex_number": p.pokedex_number,
            "name": p.name,
            "generation": p.generation,
            "status": p.status,
            "species": p.species,
            "type_1": p.type_1,
            "type_2": p.type_2,
            "hp": p.hp,
            "attack": p.attack,
            "defense": p.defense,
            "sp_attack": p.sp_attack,
            "sp_defense": p.sp_defense,
            "speed": p.speed,
            "total_points": p.total_points,
            "against": p.against,
        }

    def _load_changes(self) -> None:
        """Carga el JSON de cambios (si existe)."""
        if self.changes_path.exists():
            with self.changes_path.open("r", encoding="utf-8") as f:
                self._changes = json.load(f)
        else:
            self._changes = {"added": [], "updated": {}, "deleted": []}

        # Normalizar claves mínimas
        self._changes.setdefault("added", [])
        self._changes.setdefault("updated", {})
        self._changes.setdefault("deleted", [])

    def _save_changes(self) -> None:
        """Guarda el JSON de cambios."""
        self.changes_path.parent.mkdir(parents=True, exist_ok=True)
        with self.changes_path.open("w", encoding="utf-8") as f:
            json.dump(self._changes, f, indent=2, ensure_ascii=False)

    def load_from_csv(self, csv_path: Path) -> None:
        """Carga el catálogo base desde CSV y aplica cambios persistidos."""
        if not csv_path.exists():
            raise FileNotFoundError(f"No existe el archivo: {csv_path}")

        self.by_id.clear()
        self.by_name.clear()

        with csv_path.open("r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                raise ValueError("El CSV no tiene encabezados.")

            fieldnames = reader.fieldnames
            against_cols = [c for c in fieldnames if c.startswith("against_")]

            for row in reader:
                pid = self._to_int(row.get("pokedex_number"), default=-1)
                name = (row.get("name") or "").strip()
                if pid == -1 or not name:
                    continue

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

                self.by_id[p.pokedex_number] = p
                self.by_name[self._key_name(p.name)] = p

        # Aplicar cambios persistidos
        self._load_changes()
        self._apply_changes()

    def _apply_changes(self) -> None:
        """Aplica deleted, updated y added sobre el catálogo base."""
        # 1) Deleted
        deleted_ids = set(int(x) for x in self._changes.get("deleted", []))
        for pid in deleted_ids:
            p = self.by_id.pop(pid, None)
            if p:
                self.by_name.pop(self._key_name(p.name), None)

        # 2) Updated
        updated = self._changes.get("updated", {})
        for pid_str, fields in updated.items():
            try:
                pid = int(pid_str)
            except ValueError:
                continue
            p = self.by_id.get(pid)
            if not p:
                continue

            # Actualizar atributos permitidos
            for k, v in fields.items():
                if hasattr(p, k):
                    setattr(p, k, v)

            # Si cambió el nombre, refrescar índice
            self.by_name[self._key_name(p.name)] = p

        # 3) Added
        for item in self._changes.get("added", []):
            try:
                p = Pokemon(**item)
                self.by_id[p.pokedex_number] = p
                self.by_name[self._key_name(p.name)] = p
            except Exception:
                # si algún registro está mal, lo ignoramos para no romper carga
                continue

    def list_all(self) -> List[Pokemon]:
        return [self.by_id[k] for k in sorted(self.by_id.keys())]

    def get_by_id(self, pid: int) -> Optional[Pokemon]:
        return self.by_id.get(pid)

    def get_by_name(self, name: str) -> Optional[Pokemon]:
        return self.by_name.get(self._key_name(name))

    # -------------------------
    # CRUD dinámico
    # -------------------------

    def add_pokemon(self, p: Pokemon) -> None:
        """Agrega un Pokémon nuevo y lo persiste en changes.json."""
        if p.pokedex_number in self.by_id:
            raise ValueError(f"Ya existe un Pokémon con id={p.pokedex_number}")

        self.by_id[p.pokedex_number] = p
        self.by_name[self._key_name(p.name)] = p

        self._changes["added"].append(self._serialize_pokemon(p))
        self._save_changes()

    def update_pokemon(self, pid: int, **fields) -> None:
        """Modifica campos de un Pokémon existente y lo persiste."""
        p = self.get_by_id(pid)
        if not p:
            raise ValueError(f"No existe Pokémon con id={pid}")

        allowed = {
            "name", "type_1", "type_2",
            "hp", "attack", "defense", "sp_attack", "sp_defense", "speed",
            "generation", "status", "species", "total_points"
        }

        updates = {}
        for k, v in fields.items():
            if k in allowed and hasattr(p, k):
                setattr(p, k, v)
                updates[k] = v

        # refrescar índice por nombre
        self.by_name[self._key_name(p.name)] = p

        # persistir
        pid_key = str(pid)
        self._changes["updated"].setdefault(pid_key, {})
        self._changes["updated"][pid_key].update(updates)
        self._save_changes()

    def delete_pokemon(self, pid: int) -> None:
        """Elimina (lógicamente) un Pokémon y lo persiste."""
        p = self.by_id.pop(pid, None)
        if not p:
            raise ValueError(f"No existe Pokémon con id={pid}")

        self.by_name.pop(self._key_name(p.name), None)

        if pid not in self._changes["deleted"]:
            self._changes["deleted"].append(pid)

        # si fue agregado por usuario, removerlo de added también
        self._changes["added"] = [
            item for item in self._changes["added"]
            if int(item.get("pokedex_number", -1)) != pid
        ]

        # y si tenía updates, eliminar
        self._changes["updated"].pop(str(pid), None)

        self._save_changes()
