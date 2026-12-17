# 0001 · Formato de proyecto, tags y direcciones

- **Estado:** Borrador (sin preguntas abiertas)
- **Decisiones relacionadas:** D06, D07, D15, D19, D20, D21

## 1. Objetivos

1. **Apto para Git.** Todo es texto, un objeto por archivo y una serialización determinista, para que las diferencias sean mínimas y legibles.
2. **Legible y editable por humanos y por IA (MCP).** Ningún dato importante vive en binarios.
3. **Una sola fuente de verdad.** Programas, HMI, Modbus y monitoreo comparten los mismos tags.

## 2. Estructura de carpetas

```
mi-proyecto/
├── ollin.toml                  # manifiesto del proyecto
├── types/                      # UDTs compartidos entre estaciones
│   └── Motor.type.yaml
├── stations/
│   └── linea1/                 # una carpeta por PLC (estación)
│       ├── station.yaml        # CPU, rack, módulos, direcciones de E/S, red
│       ├── tags.yaml           # tags globales de la estación
│       ├── tasks.yaml          # tareas y programas asignados
│       └── pous/               # programas, bloques de función y funciones
│           ├── Main.st
│           ├── Secuencia.sfc.yaml
│           ├── Transportadores/  # subcarpetas libres del usuario
│           │   └── Arranque.ld.yaml
│           └── Mezcla/
│               └── Mezcla.fbd.yaml
└── .ollin/                     # caché local (no se versiona)
```

**Convenciones:**
- **Extensión = lenguaje:** `.st`, `.ld.yaml`, `.fbd.yaml`, `.sfc.yaml`, `.type.yaml`.
- **Nombre de archivo = nombre del POU o tipo.** El IDE renombra ambos a la vez.
- **Subcarpetas de `pous/` (D21):** son libres; el usuario las crea para organizar por área de máquina (como los grupos de otros IDEs). No afectan la compilación: el tipo de POU (programa, FB, función) se declara dentro del archivo, y los nombres de POU son **únicos en toda la estación**, sin importar la subcarpeta. El explorador del IDE puede mostrar los POU por carpeta o agrupados por tipo.
- **Formato de los YAML:** subconjunto estricto de YAML 1.2 (sin anclas, sin etiquetas, sin conversiones implícitas). El IDE los escribe siempre con el mismo orden de claves e indentación de 2 espacios.
- **Orden de claves:** las que el IDE no reconoce se conservan al reescribir el archivo.

### 2.1 `ollin.toml`

```toml
[project]
name = "Planta Norte"
format = "1.0"              # versión de este formato
studio = ">=0.1"            # versión mínima de Ollin Studio

[dependencies]              # librerías (fase posterior)
```

## 3. Áreas de memoria y direcciones

### 3.1 Áreas

| Área | Significado | Quién asigna las direcciones |
|---|---|---|
| `I` | Imagen de entradas | El usuario (con valor por defecto según el slot o canal) |
| `Q` | Imagen de salidas | El usuario (con valor por defecto según el slot o canal) |
| `M` | Marcas (memoria global) | Automática, editable |

El tamaño de cada área viene del descriptor de la CPU (`resources.areas`).

### 3.2 Sintaxis de dirección

```
direccion  = area ( bit | tamaño byte )
area       = "I" | "Q" | "M"
bit        = byte "." [0-7]            ; M4.3   → bit 3 del byte 4
tamaño     = "B" | "W" | "D" | "L"     ; 8, 16, 32 y 64 bits
byte       = entero decimal ≥ 0
```

| Ejemplo | Tamaño | Ocupa |
|---|---|---|
| `I0.3` | 1 bit | bit 3 de `IB0` |
| `MB10` | 8 bits | `MB10` |
| `MW20` | 16 bits | `MB20`–`MB21` |
| `MD40` | 32 bits | `MB40`–`MB43` |
| `ML48` | 64 bits | `MB48`–`MB55` |

- **Alias IEC aceptados en la entrada:** `%IX0.3`, `%MW20`, `%QD4`, etc. El IDE los convierte a la notación corta y siempre muestra la notación corta.
- **`L` (64 bits)** es una extensión nuestra para LINT, LREAL y LTIME.

### 3.3 Orden de bytes (D07)

Todas las áreas I, Q y M son **big-endian**: en `MW4`, `MB4` es el byte alto y `MB5` el bajo; por lo tanto `M4.0` es el bit 8 de `MW4`. El orden de bits dentro de un byte es el natural: `.0` es el bit menos significativo.

### 3.4 Tamaño de cada tipo

| Tamaño | Tipos |
|---|---|
| bit | BOOL |
| B | BYTE, SINT, USINT, CHAR |
| W | WORD, INT, UINT |
| D | DWORD, DINT, UDINT, REAL, TIME |
| L | LWORD, LINT, ULINT, LREAL, LTIME |
| rango | STRING[n] (n + 2 bytes: longitud máxima y longitud actual), UDT, ARRAY |

**TIME** es de 32 bits con signo, en milisegundos (±24,8 días). **LTIME** es de 64 bits, en nanosegundos.

### 3.5 Tipos compuestos (UDT y ARRAY)

- Ocupan un **rango contiguo**: `Bomba1 : Motor` → `MB100..MB109` (el UDT `Motor` de §8 ocupa 10 bytes).
- Los miembros se pueden consultar por dirección (el IDE los muestra) y por nombre (`Bomba1.Marcha`).
- **Disposición de miembros:**
  - Van en orden de declaración.
  - Los BOOL consecutivos se empaquetan en bits del mismo byte.
  - Los miembros de 16 bits o más (WORD, INT, DINT, REAL, STRING, UDT anidados, ARRAY…) empiezan en **byte par** (alineación máxima de 2 bytes, estilo S7; D20).
  - Un UDT siempre empieza en byte par y su tamaño total se redondea a un número par de bytes.
  - Ejemplo: `Marcha: BOOL; Falla: BOOL; Velocidad: REAL; Horas: UDINT` → `Marcha` = +0.0, `Falla` = +0.1, `Velocidad` = +2 (relleno en +1), `Horas` = +6; tamaño 10 bytes.

## 4. Tags

### 4.1 `tags.yaml`

```yaml
tags:
  - name: Marcha
    type: BOOL
    address: I0.3
    comment: "Pulsador de marcha, tablero principal"

  - name: Paro
    type: BOOL
    address: I0.4

  - name: Motor1
    type: BOOL
    address: Q0.0

  - name: NivelTanque
    type: INT
    address: IW64
    unit: "%"
    hmi: read

  - name: CicloActivo
    type: BOOL
    address: M4.3            # asignada automáticamente

  - name: Contador
    type: INT
    address: MW20
    lock: true               # fijada por el usuario
    retain: true

  - name: Bomba1
    type: Motor              # UDT definida en types/Motor.type.yaml
    address: MB100
```

| Campo | Obligatorio | Descripción |
|---|---|---|
| `name` | sí | Identificador IEC, único en la estación; no distingue mayúsculas y minúsculas |
| `type` | sí | Tipo elemental, UDT o `ARRAY[a..b] OF T` |
| `address` | sí en I y Q; en M lo escribe el asignador | Dirección en notación corta |
| `lock` | no (`false`) | Si es `true`, el asignador nunca cambia la dirección |
| `overlap` | no | Lista de tags con los que se permite solapar a propósito |
| `retain` | no (`false`) | El valor se conserva tras un corte de energía |
| `hmi` | no (`none`) | `none`, `read` o `readwrite`: visibilidad para la HMI y ollin-link |
| `comment` | no | Texto libre |
| `unit` | no | Unidad de ingeniería, solo informativa |
| `initial` | no | Valor inicial en arranque en frío |

### 4.2 Reglas de asignación (área M)

1. **Estabilidad.** Cuando un tag recibe dirección, esa dirección se escribe en `tags.yaml`. Agregar o borrar otros tags **nunca** mueve direcciones existentes.
2. **Tags nuevos.** Reciben el primer hueco libre (*first fit*). Los BOOL ocupan el primer bit libre; un B, cualquier byte; un W, byte par; un D o L, múltiplo de 4 (por legibilidad: `MD0`, `MD4`, `MD8`…).
   - **Direcciones manuales:** Un W, D, L, STRING o UDT colocado a mano debe empezar en **byte par** (D20); el asignador no impone múltiplo de 4.
3. **Cambio de tipo.** Si el nuevo tamaño cabe en su lugar, la dirección se conserva. Si no cabe y el tag no tiene `lock`, se reubica y el IDE avisa. Si tiene `lock`, es un error que el usuario debe resolver.
4. **Solapes.** Que dos tags compartan bytes es **error**, salvo que ambos lo declaren en `overlap`. En ese caso es un aviso informativo.
5. **Fuera de rango.** Una dirección más allá del tamaño del área, según el descriptor, es un error.

### 4.3 Uso por dirección en los programas

En cualquier lenguaje se puede escribir la dirección en lugar del nombre (`M4.3`, `IW64`):
- Si existe un tag en esa dirección exacta, la referencia se vincula a ese tag.
- Si no existe, el IDE **ofrece crearlo** con un nombre sugerido. Sin tag, la dirección funciona como acceso directo y aparece con un aviso.

### 4.4 Variables locales

Las variables declaradas dentro de un POU (`VAR`, `VAR_TEMP`, instancias de FB) **no tienen dirección**. El compilador las ubica en una región interna. Se pueden monitorear por ruta (`Main.Arranque.T1.ET`), pero no por dirección.

### 4.5 Herramientas del IDE sobre los tags

- **Referencias cruzadas:** dónde se lee y dónde se escribe cada tag o dirección.
- **Lista de ocupación:** mapa visual de bytes y bits usados en I, Q y M.
- **Vista de E/S:** canal físico, dirección, tag y valor en vivo.

## 5. Estación (`station.yaml`)

```yaml
station: linea1
cpu:
  device: oubliq.devkit-s3@^0.1
  integrated_io:
    DI: { address: I0.0 }
    DO: { address: Q0.0 }
modules:
  - slot: 1
    device: oubliq.di16-24v@^1.0
    io:
      DI: { address: I2.0 }
    parameters:
      filter_ms: 3
    optional: false
network:
  hostname: plc-linea1
  ethernet: { mode: dhcp }
  wifi: { enabled: false }
```

- `device` referencia un descriptor por `id@rango-semver`.
- **Asignación de direcciones de un grupo de E/S:** la `address` es el inicio y los canales son consecutivos.
  - Digitales: un bit por canal (`I2.0`…`I3.7` para 16 canales).
  - Analógicas: una palabra por canal (`IW64`, `IW66`…).
- **Direcciones por defecto al agregar un módulo:** primer rango libre del área. Insertar un módulo **no mueve** las direcciones de los demás.
- `optional: true` permite que el módulo falte sin impedir el paso a RUN.
- Los parámetros se validan contra el descriptor del módulo.

**Tags de E/S:** cada canal genera un tag automático (`Slot1_DI0`…) que el usuario renombra. Renombrar no cambia la dirección.

## 6. Tareas (`tasks.yaml`)

```yaml
tasks:
  - name: Principal
    kind: cyclic
    interval: 10ms
    priority: 1          # 0 = máxima
    watchdog: 50ms
    programs: [Main, Secuencia]
```

- **MVP:** solo tareas cíclicas.
- **Sin preemption entre tareas:** el planificador las ejecuta en orden de prioridad al vencer su intervalo. La preemption real queda para después de la Prueba A.

## 7. POUs

### 7.1 ST (`.st`)

Texto IEC 61131-3 estándar: un POU por archivo.

```iecst
PROGRAM Main
VAR
    T1 : TON;
END_VAR
    Motor1 := (Marcha OR Motor1) AND NOT Paro;
    T1(IN := Motor1, PT := T#5s);
    CicloActivo := T1.Q;
END_PROGRAM
```

### 7.2 LD (`.ld.yaml`)

Cada rung es un **árbol serie/paralelo**. No se permiten redes "puente": son las que no se pueden expresar en serie y paralelo, y los editores modernos tampoco las aceptan.

Con esta forma, **el dibujo se deriva por completo del árbol y no hace falta guardar coordenadas.**

```yaml
pou: Arranque
kind: program
vars:
  - { name: T1, type: TON }
rungs:
  - comment: "Autorretención del motor"
    logic:
      series:
        - parallel:
            - { contact: Marcha }
            - { contact: Motor1 }
        - { contact: Paro, negated: true }
    outputs:
      - { coil: Motor1 }

  - comment: "Temporizador de arranque"
    logic:
      series:
        - { contact: Motor1 }
        - block: TON
          instance: T1
          inputs: { PT: "T#5s" }      # IN se toma de la línea de potencia
          outputs: { Q: null }        # Q continúa la línea de potencia
    outputs:
      - { coil: CicloActivo }
```

**Elementos:**
- `contact` (con `negated`, y `edge: rising` o `edge: falling` opcionales)
- `coil` (con `negated`, y `mode: set` o `mode: reset` opcionales)
- `block` (FB o función con EN/ENO, o con la primera entrada y salida booleanas conectadas a la línea de potencia)
- `series` y `parallel`

### 7.3 FBD (`.fbd.yaml`)

Un grafo de bloques y conexiones. El orden de ejecución es topológico salvo que se fije `order`. La posición `pos` es **opcional**: si falta, el IDE acomoda el diagrama automáticamente (elkjs).

```yaml
pou: Mezcla
kind: program
networks:
  - comment: "Habilitación"
    blocks:
      - { id: b1, type: AND, pos: [120, 40] }
      - { id: b2, type: TON, instance: T2 }
    inputs:
      - { id: i1, expr: Marcha }
      - { id: i2, expr: "NivelTanque > 50" }
      - { id: i3, expr: "T#2s" }
    outputs:
      - { id: o1, target: Mezclador }
    wires:
      - [i1, b1.IN1]
      - [i2, b1.IN2]
      - [b1.OUT, b2.IN]
      - [i3, b2.PT]
      - [b2.Q, o1]
```

### 7.4 SFC (`.sfc.yaml`)

```yaml
pou: Secuencia
kind: program
steps:
  - { name: Reposo, initial: true }
  - name: Llenado
    actions:
      - { qualifier: N, target: ValvulaEntrada }
  - name: Mezcla
    actions:
      - { qualifier: S, target: Mezclador }
  - name: Vaciado
    actions:
      - { qualifier: R, target: Mezclador }
      - { qualifier: N, target: ValvulaSalida }
transitions:
  - { from: [Reposo],  to: [Llenado], condition: "Marcha" }
  - { from: [Llenado], to: [Mezcla],  condition: "NivelTanque >= 80" }
  - { from: [Mezcla],  to: [Vaciado], condition: "Mezcla.T >= T#30s" }
  - { from: [Vaciado], to: [Reposo],  condition: "NivelTanque <= 5" }
```

- **Divergencia simple:** varias transiciones salen del mismo paso.
- **Divergencia paralela:** una transición con varios pasos en `to`. **Convergencia paralela:** varios pasos en `from`.
- **`condition`:** una expresión ST o `{ pou: NombreLD }` para una transición escrita en LD o FBD.
- **Acción:** su `target` es una variable BOOL o un POU de acción (`{ pou: AccionLlenado }`).
- **Calificadores del MVP:** N, S, R y P.

## 8. UDT (`.type.yaml`)

```yaml
type: Motor
kind: struct
members:
  - { name: Marcha,    type: BOOL }
  - { name: Falla,     type: BOOL }
  - { name: Velocidad, type: REAL, unit: rpm }
  - { name: Horas,     type: UDINT }
```

## 9. Preguntas resueltas

| Pregunta | Resolución |
|---|---|
| ¿Tags globales sin dirección ("optimizados")? | **No en el MVP** (D19). Todo tag global tiene dirección I, Q o M. El campo `address` podrá volverse opcional en una versión futura del formato sin romper proyectos existentes |
| Alineación de miembros en UDTs | **Máximo 2 bytes, estilo S7** (D20), ver §3.5 |
| Organización de los POU | **`pous/` con subcarpetas libres** (D21), ver §2 |

No quedan preguntas abiertas.
