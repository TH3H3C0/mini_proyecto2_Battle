
from pathlib import Path

from pokemon_battle.pokedex import Pokedex
from pokemon_battle.models import Pokemon
from pokemon_battle.battle import Battle


CSV_PATH = Path("data") / "pokemon.csv"


def _input_int(msg: str, default: int | None = None) -> int:
    while True:
        s = input(msg).strip()
        if s == "" and default is not None:
            return default
        try:
            return int(s)
        except ValueError:
            print("❌ Ingresa un número entero válido.")


def _input_str(msg: str, default: str | None = None) -> str:
    s = input(msg).strip()
    if s == "" and default is not None:
        return default
    return s


def _print_pokemon(p: Pokemon) -> None:
    print(str(p))


def _menu() -> None:
    print("\n===== POKÉMON BATTLE (Consola) =====")
    print("1) Listar pokémons (primeros N)")
    print("2) Buscar pokémon (por nombre o ID)")
    print("3) Agregar pokémon (custom)")
    print("4) Modificar pokémon (por ID)")
    print("5) Eliminar pokémon (por ID)")
    print("6) Batalla entre 2 pokémons")
    print("0) Salir")


def opcion_listar(pokedex: Pokedex) -> None:
    n = _input_int("¿Cuántos quieres listar? (ej 10): ", default=10)
    lst = pokedex.list_all()[:n]
    print(f"\n📋 Mostrando {len(lst)} pokémons:")
    for p in lst:
        _print_pokemon(p)


def opcion_buscar(pokedex: Pokedex) -> None:
    q = _input_str("Ingresa nombre o ID: ")
    if q.isdigit():
        p = pokedex.get_by_id(int(q))
    else:
        p = pokedex.get_by_name(q)

    if not p:
        print("🔎 No encontrado.")
        return

    print("✅ Encontrado:")
    _print_pokemon(p)


def opcion_agregar(pokedex: Pokedex) -> None:
    print("\n➕ Agregar Pokémon (custom)")
    pid = _input_int("ID (pokedex_number) (ej 9999): ")
    name = _input_str("Nombre: ")
    type_1 = _input_str("Tipo 1 (ej fire, water, grass): ").lower()
    type_2 = _input_str("Tipo 2 (opcional, Enter para ninguno): ", default="").lower()
    type_2 = type_2 if type_2 else None

    hp = _input_int("HP (ej 100): ", default=100)
    attack = _input_int("Attack (ej 80): ", default=80)
    defense = _input_int("Defense (ej 70): ", default=70)
    sp_attack = _input_int("Sp. Attack (ej 80): ", default=80)
    sp_defense = _input_int("Sp. Defense (ej 70): ", default=70)
    speed = _input_int("Speed (ej 60): ", default=60)

    gen = _input_int("Generation (ej 9): ", default=9)
    status = _input_str("Status (ej custom): ", default="custom")
    species = _input_str("Species (ej Custom): ", default="Custom")

    total = hp + attack + defense + sp_attack + sp_defense + speed

    # Diccionario 'against' mínimo: por defecto 1.0 (sin ventajas). Se puede mejorar después.
    against = {}

    p = Pokemon(
        pokedex_number=pid,
        name=name,
        generation=gen,
        status=status,
        species=species,
        type_1=type_1,
        type_2=type_2,
        hp=hp,
        attack=attack,
        defense=defense,
        sp_attack=sp_attack,
        sp_defense=sp_defense,
        speed=speed,
        total_points=total,
        against=against,
    )

    try:
        pokedex.add_pokemon(p)
        print("✅ Pokémon agregado y persistido en data/pokedex_changes.json")
    except Exception as e:
        print("❌ No se pudo agregar:", e)


def opcion_modificar(pokedex: Pokedex) -> None:
    print("\n✏️ Modificar Pokémon")
    pid = _input_int("ID del pokémon a modificar: ")
    p = pokedex.get_by_id(pid)
    if not p:
        print("❌ No existe ese ID.")
        return

    print("Actual:")
    _print_pokemon(p)
    print("Deja en blanco para mantener el valor actual.")

    name = _input_str(f"Nombre [{p.name}]: ", default=p.name)
    type_1 = _input_str(f"Tipo 1 [{p.type_1}]: ", default=p.type_1).lower()
    type_2_in = _input_str(f"Tipo 2 [{p.type_2 or ''}]: ", default=(p.type_2 or ""))
    type_2 = type_2_in.strip().lower() or None

    hp = _input_int(f"HP [{p.hp}]: ", default=p.hp)
    attack = _input_int(f"Attack [{p.attack}]: ", default=p.attack)
    defense = _input_int(f"Defense [{p.defense}]: ", default=p.defense)
    sp_attack = _input_int(f"Sp. Attack [{p.sp_attack}]: ", default=p.sp_attack)
    sp_defense = _input_int(f"Sp. Defense [{p.sp_defense}]: ", default=p.sp_defense)
    speed = _input_int(f"Speed [{p.speed}]: ", default=p.speed)

    updates = {
        "name": name,
        "type_1": type_1,
        "type_2": type_2,
        "hp": hp,
        "attack": attack,
        "defense": defense,
        "sp_attack": sp_attack,
        "sp_defense": sp_defense,
        "speed": speed,
        "total_points": hp + attack + defense + sp_attack + sp_defense + speed,
    }

    try:
        pokedex.update_pokemon(pid, **updates)
        print("✅ Pokémon actualizado y persistido.")
        print("Nuevo:")
        _print_pokemon(pokedex.get_by_id(pid))
    except Exception as e:
        print("❌ No se pudo modificar:", e)


def opcion_eliminar(pokedex: Pokedex) -> None:
    print("\n🗑️ Eliminar Pokémon")
    pid = _input_int("ID del pokémon a eliminar: ")
    try:
        pokedex.delete_pokemon(pid)
        print("✅ Pokémon eliminado (lógicamente) y persistido.")
    except Exception as e:
        print("❌ No se pudo eliminar:", e)


def opcion_batalla(pokedex: Pokedex) -> None:
    print("\n⚔️ Batalla entre 2 Pokémons")
    a = _input_str("Nombre o ID del Pokémon 1: ")
    b = _input_str("Nombre o ID del Pokémon 2: ")

    p1 = pokedex.get_by_id(int(a)) if a.isdigit() else pokedex.get_by_name(a)
    p2 = pokedex.get_by_id(int(b)) if b.isdigit() else pokedex.get_by_name(b)

    if not p1 or not p2:
        print("❌ Uno o ambos pokémons no existen.")
        return

    seed = _input_int("Seed (Enter para aleatorio, ej 7): ", default=None)  # type: ignore[arg-type]
    battle = Battle(seed=seed)
    result = battle.fight(p1, p2)

    print("\n".join(result.log[:12]))
    if len(result.log) > 12:
        print("...")
        print(result.log[-1])


def main() -> None:
    print("📦 Cargando Pokedex desde CSV + cambios persistidos...")
    pokedex = Pokedex()
    pokedex.load_from_csv(CSV_PATH)
    print(f"✅ Pokémons cargados: {len(pokedex.list_all())}")

    while True:
        _menu()
        op = input("Selecciona una opción: ").strip()

        if op == "1":
            opcion_listar(pokedex)
        elif op == "2":
            opcion_buscar(pokedex)
        elif op == "3":
            opcion_agregar(pokedex)
        elif op == "4":
            opcion_modificar(pokedex)
        elif op == "5":
            opcion_eliminar(pokedex)
        elif op == "6":
            opcion_batalla(pokedex)
        elif op == "0":
            print("👋 Saliendo...")
            break
        else:
            print("❌ Opción no válida.")


if __name__ == "__main__":
    main()
