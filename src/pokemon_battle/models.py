from dataclasses import dataclass, field
from typing import Dict, Optional
import math


class OperationError(Exception):
    """Errores controlados del dominio (si se requieren en batalla)."""
    pass


@dataclass
class Pokemon:
    # Identidad
    pokedex_number: int
    name: str
    generation: int
    status: str
    species: str

    # Tipos
    type_1: str
    type_2: Optional[str] = None

    # Stats base
    hp: int = 1
    attack: int = 1
    defense: int = 1
    sp_attack: int = 1
    sp_defense: int = 1
    speed: int = 1
    total_points: int = 0

    # Multiplicadores de daño recibidos contra tipos (from CSV columns against_*)
    against: Dict[str, float] = field(default_factory=dict)

    # Estado en batalla
    current_hp: int = field(init=False)

    def __post_init__(self) -> None:
        self.name = (self.name or "").strip()
        self.type_1 = (self.type_1 or "").strip().lower()
        self.type_2 = (self.type_2 or "").strip().lower() or None
        self.current_hp = int(self.hp)

    def reset_hp(self) -> None:
        self.current_hp = int(self.hp)

    def is_fainted(self) -> bool:
        return self.current_hp <= 0

    def take_damage(self, dmg: int) -> int:
        dmg = max(0, int(dmg))
        self.current_hp = max(0, self.current_hp - dmg)
        return dmg

    def damage_multiplier_against(self, attack_type: str) -> float:
        key = (attack_type or "").strip().lower()
        return float(self.against.get(key, 1.0))

    def __str__(self) -> str:
        t2 = f"/{self.type_2}" if self.type_2 else ""
        return (
            f"#{self.pokedex_number} {self.name} ({self.type_1}{t2}) | "
            f"HP {self.current_hp}/{self.hp} | ATK {self.attack} DEF {self.defense} "
            f"SPATK {self.sp_attack} SPDEF {self.sp_defense} SPD {self.speed}"
        )


def is_close(a: float, b: float, tol: float = 1e-9) -> bool:
    """Comparación numérica con tolerancia (útil en cálculos)."""
    return math.isclose(a, b, rel_tol=tol, abs_tol=tol)
