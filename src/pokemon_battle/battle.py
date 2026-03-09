
import random
from dataclasses import dataclass
from typing import List, Optional, Tuple

from .models import Pokemon


@dataclass
class BattleResult:
    winner: Pokemon
    loser: Pokemon
    turns: int
    log: List[str]


class Battle:
    """
    Simulador de batalla por turnos entre dos Pokémons.

    Reglas (simples pero completas):
    - Inicia el primero con mayor speed (si empate, aleatorio).
    - Cada turno, el atacante usa ataque físico o especial, el que haga más daño esperado.
    - El tipo del ataque se toma del type_1 del atacante (si tiene type_2, a veces lo usa).
    - Daño considera:
        base (según stats) * STAB * ventaja de tipo (against_*) * crítico * aleatoriedad.
    - Gana el que deja al otro en 0 HP.
    """

    def __init__(self, seed: Optional[int] = None) -> None:
        if seed is not None:
            random.seed(seed)

    def _choose_attack_type(self, attacker: Pokemon) -> str:
        # Si tiene type_2, 25% de probabilidad de atacar con type_2
        if attacker.type_2 and random.random() < 0.25:
            return attacker.type_2
        return attacker.type_1

    def _calc_base_damage(self, attacker: Pokemon, defender: Pokemon) -> Tuple[float, str]:
        """
        Calcula daño base (sin multiplicadores de tipo) y retorna (damage, 'physical'/'special').
        Usa el mayor entre:
        - físico: attacker.attack vs defender.defense
        - especial: attacker.sp_attack vs defender.sp_defense
        """
        physical = max(1.0, attacker.attack * 1.2 - defender.defense * 0.6)
        special = max(1.0, attacker.sp_attack * 1.2 - defender.sp_defense * 0.6)

        if special > physical:
            return special, "special"
        return physical, "physical"

    def _apply_multipliers(self, dmg: float, attack_type: str, attacker: Pokemon, defender: Pokemon) -> Tuple[int, float, bool]:
        """
        Aplica multiplicadores:
        - STAB (Same Type Attack Bonus): 1.2 si el tipo de ataque coincide con type_1 o type_2 del atacante
        - Ventaja de tipo: defender.damage_multiplier_against(attack_type) basado en against_*
        - Crítico: 10% prob, x1.8
        - Random factor: 0.85 a 1.00
        """
        # STAB
        stab = 1.0
        if attack_type == attacker.type_1 or (attacker.type_2 and attack_type == attacker.type_2):
            stab = 1.2

        type_mult = defender.damage_multiplier_against(attack_type)

        critical = False
        crit_mult = 1.0
        if random.random() < 0.10:
            critical = True
            crit_mult = 1.8

        rand_mult = random.uniform(0.85, 1.00)

        final = dmg * stab * type_mult * crit_mult * rand_mult
        return max(1, int(round(final))), type_mult, critical

    def _first_attacker(self, p1: Pokemon, p2: Pokemon) -> Tuple[Pokemon, Pokemon]:
        if p1.speed > p2.speed:
            return p1, p2
        if p2.speed > p1.speed:
            return p2, p1
        # empate: aleatorio
        return (p1, p2) if random.random() < 0.5 else (p2, p1)

    def fight(self, p1: Pokemon, p2: Pokemon, reset_hp: bool = True, max_turns: int = 200) -> BattleResult:
        # Clonar “estado de batalla” (usamos los mismos objetos pero reiniciamos HP)
        if reset_hp:
            p1.reset_hp()
            p2.reset_hp()

        log: List[str] = []
        log.append(f"🏁 Batalla inicia: {p1.name} vs {p2.name}")

        attacker, defender = self._first_attacker(p1, p2)
        log.append(f"⚡ Inicia atacando: {attacker.name} (SPD {attacker.speed})")

        turns = 0
        while not attacker.is_fainted() and not defender.is_fainted() and turns < max_turns:
            turns += 1

            attack_type = self._choose_attack_type(attacker)
            base_dmg, mode = self._calc_base_damage(attacker, defender)
            dmg, type_mult, critical = self._apply_multipliers(base_dmg, attack_type, attacker, defender)

            applied = defender.take_damage(dmg)

            crit_txt = " 🔥CRIT" if critical else ""
            eff_txt = ""
            if type_mult >= 1.5:
                eff_txt = " (¡Súper efectivo!)"
            elif 0 < type_mult <= 0.75:
                eff_txt = " (No muy efectivo...)"

            log.append(
                f"Turno {turns}: {attacker.name} usa {mode.upper()} [{attack_type}] → "
                f"{applied} dmg{crit_txt}{eff_txt} | {defender.name} HP {defender.current_hp}/{defender.hp}"
            )

            if defender.is_fainted():
                log.append(f"🏆 Ganador: {attacker.name} en {turns} turnos")
                return BattleResult(winner=attacker, loser=defender, turns=turns, log=log)

            # intercambiar turnos
            attacker, defender = defender, attacker

        # Si se alcanza max_turns, gana el que tenga más HP (o empate aleatorio)
        if turns >= max_turns:
            log.append("⏱️ Límite de turnos alcanzado. Decisión por HP restante.")
            if p1.current_hp > p2.current_hp:
                winner, loser = p1, p2
            elif p2.current_hp > p1.current_hp:
                winner, loser = p2, p1
            else:
                winner, loser = (p1, p2) if random.random() < 0.5 else (p2, p1)
            log.append(f"🏆 Ganador por decisión: {winner.name}")
            return BattleResult(winner=winner, loser=loser, turns=turns, log=log)

        # fallback (no debería ocurrir)
        winner, loser = (p1, p2) if not p1.is_fainted() else (p2, p1)
        log.append(f"🏆 Ganador: {winner.name}")
        return BattleResult(winner=winner, loser=loser, turns=turns, log=log)
