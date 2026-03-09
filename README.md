
okémon Battle Project (Consola) — OOP + CSV + CRUD + Batallas

## 1) Descripción
Este proyecto implementa una aplicación de consola en Python para simular batallas entre Pokémons
usando Programación Orientada a Objetos (OOP). El sistema:

- Carga Pokémons desde el archivo `data/pokemon.csv` (tarjetas con stats y tipos).
- Permite gestión dinámica de Pokémons (**agregar**, **modificar**, **eliminar**) de forma flexible.
- Simula **batallas por turnos** aplicando reglas claras y ventaja de tipos usando las columnas `against_*` del CSV.
- Es instalable con **PIP** y ejecutable desde consola.

---

## 2) Funcionalidades principales

### ✅ Carga desde CSV
- Lee el archivo `data/pokemon.csv`.
- Construye objetos `Pokemon` con:
  - Identidad: `pokedex_number`, `name`, `generation`, `status`, `species`
  - Tipos: `type_1`, `type_2`
  - Stats: `hp`, `attack`, `defense`, `sp_attack`, `sp_defense`, `speed`
  - Multiplicadores de defensa contra tipos: columnas `against_*` → diccionario `against`.

### ✅ CRUD dinámico (sin modificar el CSV original)
- Agregar Pokémon (custom)
- Modificar Pokémon existente (por ID)
- Eliminar Pokémon (por ID)

📌 **Persistencia de cambios**:
- El CSV original **NO se modifica**.
- Los cambios del usuario se guardan en:
  - `data/pokedex_changes.json`

Esto permite que el proyecto siempre tenga un “catálogo base” intacto y que los cambios sean reproducibles.

### ✅ Batallas entre Pokémons
- Batalla por turnos, inicia quien tenga mayor `speed` (si empatan, aleatorio).
- En cada turno el atacante elige el ataque (físico o especial) según el que cause mayor daño esperado.
- Se aplica ventaja de tipo usando los multiplicadores de `against_*` del Pokémon defensor.
- Incluye:
  - STAB (bonificación si coincide tipo del atacante)
  - Probabilidad de crítico
  - Factor aleatorio de daño
- Devuelve ganador y log de turnos.

---

## 3) Estructura del proyecto

```text
pokemon_battle_project/
├── data/
│   ├── pokemon.csv
│   └── pokedex_changes.json
├── src/
│   └── pokemon_battle/
│       ├── __init__.py
│       ├── models.py      # Clase Pokemon (tarjeta)
│       ├── pokedex.py     # Carga CSV + CRUD + persistencia
│       ├── battle.py      # Motor de batalla
│       └── cli.py         # Menú de consola
├── setup.cfg
├── setup.py
├── pyproject.toml
├── README.md
└── .gitignore
4) Requisitos

Python 3.8+
Linux/Windows/Mac (probado en Ubuntu VM)
5) Instalación (PIP)
Opción recomendada: entorno virtual (venv)
Desde la carpeta del proyecto:
Shellpython3 -m venv venvsource venv/bin/activatepython -m pip install --upgrade pip setuptools wheelMostrar más líneas
Instalar el proyecto:
Shellpython -m pip install .Mostrar más líneas

Nota: durante desarrollo, se recomienda el modo editable:

Shellpython -m pip install -e .``Mostrar más líneas

6) Ejecución
Ejecutar como módulo (si estás en desarrollo)
Shellpython -m pokemon_battle.cliMostrar más líneas
Ejecutar como comando (si instalaste con entry-point)
El proyecto define el comando:
Shellpokemon-battleMostrar más líneas

Si el comando no aparece, usa python -m pokemon_battle.cli.


7) Uso del menú (CLI)
Opciones disponibles:

Listar pokémons (primeros N)
Buscar pokémon (por nombre o ID)
Agregar pokémon (custom)
Modificar pokémon (por ID)
Eliminar pokémon (por ID)
Batalla entre 2 pokémons
Salir


8) Persistencia de cambios (Importante)

data/pokemon.csv → catálogo base (NO se modifica)
data/pokedex_changes.json → cambios del usuario:

added: pokémons creados
updated: modificaciones por ID
deleted: IDs eliminados



Al iniciar, el sistema:

Carga el CSV
Aplica cambios del JSON


9) Reglas de batalla (resumen)

Turnos por speed (si empate → aleatorio).
Daño base calculado desde:

físico: attack vs defense
especial: sp_attack vs sp_defense


Tipo de ataque:

normalmente type_1
si existe type_2, puede usarse ocasionalmente


Multiplicadores:

STAB (bonificación si coincide el tipo del atacante)
Ventaja de tipo usando against_* del defensor
Probabilidad de crítico
Factor aleatorio (variación)




10) Troubleshooting (errores comunes)
“ModuleNotFoundError: No module named 'pokemon_battle'”
✅ Solución:

Asegúrate de estar en venv activo:
Shellsource venv/bin/activateMostrar más líneas

Instala el proyecto:
Shellpython -m pip install -e .Mostrar más líneas


Permisos al instalar
✅ Solución:

Usa venv (no instales en system site-packages).
