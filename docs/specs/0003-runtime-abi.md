# 0003 · ABI programa ↔ runtime (v1)

- **Estado:** Borrador (la Prueba A puede cambiarlo)
- **Decisiones relacionadas:** D04, D07

Define el contrato entre el **módulo WASM** que genera el compilador y el **host** que lo ejecuta (Ollin Runtime en MCU, vPLC o simulador). Mientras se respete este contrato, cualquier compilador o lenguaje puede generar programas ejecutables.

## 1. Principios

1. **Mínimas llamadas al host.** Programa y host se comunican sobre todo a través de **regiones de memoria** (imagen de E/S, área M, región de sistema), no con funciones importadas. Es más rápido y más simple de monitorear.
2. **El compilador conoce el mapa de memoria y lo publica** en una sección de metadatos. El host no necesita entender el programa para monitorearlo ni forzarlo.
3. **Determinismo.** Durante la ejecución de una tarea no hay E/S, reloj ni red: todo se toma de la memoria preparada por el host antes de la tarea.

## 2. Memoria lineal

El módulo **exporta** su memoria como `memory`. Disposición (las posiciones exactas las da la sección de metadatos):

```
offset 0      ┌──────────────────────────┐
              │ cabecera   (64 B)        │ magic "OLLN", versión de la ABI, hash del programa
              ├──────────────────────────┤
              │ SYS        (256 B)       │ región de sistema (ver §4)
              ├──────────────────────────┤
              │ I          (areas.I)     │ imagen de entradas   ─┐
              ├──────────────────────────┤                       │ big-endian
              │ Q          (areas.Q)     │ imagen de salidas     │ (D07)
              ├──────────────────────────┤                       │
              │ M          (areas.M)     │ marcas               ─┘
              ├──────────────────────────┤
              │ STATIC                   │ variables de POUs e instancias de FB (little-endian nativo)
              ├──────────────────────────┤
              │ STACK                    │ pila para tipos compuestos temporales
              └──────────────────────────┘
```

- **I, Q y M son big-endian.** WASM no tiene instrucción de intercambio de bytes, así que el compilador genera cargas byte a byte y desplazamientos al leer o escribir W, D y L en esas áreas.
- **STATIC** (variables locales e instancias de FB, donde ocurre la mayor parte del cálculo) usa little-endian nativo, sin costo extra.
- **Optimización futura:** el compilador puede guardar en una variable local de WASM un tag leído varias veces en la misma tarea, y escribirlo una sola vez al final.
- La Prueba A mide el costo real de este acceso big-endian.

## 3. Exportaciones e importaciones

### 3.1 El módulo exporta

| Nombre | Firma | Descripción |
|---|---|---|
| `memory` | memoria | La memoria lineal |
| `ollin_init` | `(mode: i32) -> i32` | Inicializa variables. `mode`: 0 = arranque en frío (valores iniciales en todo), 1 = arranque en caliente (conserva retain). Devuelve 0 si todo está bien |
| `ollin_run_task` | `(task: i32) -> i32` | Ejecuta los programas de la tarea `task` (índice de la tabla de tareas). Devuelve 0 si todo está bien; otro valor es un código de error |

### 3.2 El módulo importa (módulo `ollin`)

Nada es obligatorio en la v1. Reservados:

| Nombre | Firma | Uso |
|---|---|---|
| `log` | `(ptr: i32, len: i32)` | Mensaje de depuración (solo en simulador o con depuración activa) |
| `fault` | `(code: i32, pou: i32, loc: i32)` | Error de ejecución; el host pasa a STOP (ver §6) |

Los bloques de comunicación (Modbus, etc.) se agregarán como importaciones en versiones futuras de la ABI.

## 4. Región SYS

El host la escribe antes de cada tarea; el programa la lee. Toda la región es little-endian.

| Offset | Tipo | Campo |
|---|---|---|
| 0 | u64 | `now_us`: tiempo monotónico al inicio de la tarea, en µs |
| 8 | u64 | `cycle_count` de la tarea |
| 16 | u32 | `last_cycle_us`: duración de la última ejecución |
| 20 | u32 | `flags`: bit 0 = primer ciclo tras arranque, bit 1 = arranque en frío |
| 24 | u64 | `rtc_unix_ms`: hora de reloj si está disponible, 0 si no |
| 32 | u32 | `diag_count`: errores no fatales del programa (lo incrementa el programa) |
| 36 | u32 | `last_diag`: código del último error no fatal |
| 40–255 | — | Reservado |

**Temporizadores.** TON, TOF y TP usan `now_us` de la tarea, no el reloj en el instante exacto de la llamada. Esto los hace deterministas y reproducibles en el simulador.

## 5. Ciclo de una tarea (lado del host)

```
1. Esperar a que venza el intervalo de la tarea
2. Leer entradas físicas (HAL / OllinBus) → copiar a I
3. Aplicar forzados de I
4. Escribir SYS (now_us, cycle_count, flags)
5. Aplicar modificaciones de M
6. ollin_run_task(task)  (vigilado por el watchdog)
7. Aplicar forzados de Q
8. Copiar Q → salidas físicas
9. Publicar una instantánea para monitoreo (consistente con el ciclo)
```

### 5.1 Forzado y modificación

| Área | Mecanismo | Semántica |
|---|---|---|
| I | **Forzado** | El valor forzado reemplaza la entrada física en cada ciclo (paso 3); el programa nunca ve la entrada real |
| Q | **Forzado** | El valor forzado sobrescribe Q al final de cada ciclo (paso 7); la salida física y el monitoreo muestran el valor forzado |
| M | **Modificación persistente** | Se escribe al inicio de cada ciclo (paso 5); el programa puede cambiarlo durante ese ciclo |
| Variables locales | Escritura única | Escritura puntual desde ollin-link entre ciclos |

El forzado verdadero de M (que bloquee las escrituras del programa) requiere instrumentación del compilador y queda para después. El PLC indica que hay forzados activos con un LED y un bit de estado.

### 5.2 Watchdog

Si `ollin_run_task` supera el `watchdog` de la tarea, el host la aborta y pasa a STOP. Mecanismo por motor:
- **wasmi:** *fuel metering*. Su costo se mide en la Prueba A.
- **wasmtime:** *epoch interruption*.
- **Respaldo:** el watchdog de hardware del MCU.

## 6. Errores en tiempo de ejecución

| Situación | Comportamiento |
|---|---|
| División entera por cero | El resultado es 0, `ENO = FALSE` (si aplica) y se registra en `diag_count` y `last_diag`. **La CPU no se detiene.** El compilador inserta la verificación para evitar el *trap* de WASM |
| Índice de arreglo fuera de rango | `fault()` → **STOP** con diagnóstico (POU y ubicación) |
| Trap de WASM inesperado | **STOP** con diagnóstico |
| Watchdog | **STOP** con diagnóstico |

En STOP, las salidas van a su estado seguro: Q en cero, y los módulos según su `fallback`.

## 7. Sección de metadatos `ollin.meta`

Sección personalizada del módulo WASM, codificada en **CBOR**:

```
{
  abi: "1.0",
  program_hash: bytes(32),            # SHA-256 del módulo sin esta sección
  station_hash: bytes(32),            # hash de la configuración de hardware esperada
  device: "oubliq.devkit-s3@0.1.0",
  layout: { sys: off, I: [off, len], Q: [off, len], M: [off, len], static: [off, len] },
  tasks: [ { name, interval_us, priority, watchdog_us, programs: [..] } ],
  tags:  [ { name, type, address?, offset, size, retain, hmi } ],
  vars:  [ { path: "Main.T1.ET", type, offset } ],     # variables locales monitoreables
  retain: [ [off, len], ... ],                          # rangos a conservar
  types: { ... },                                       # UDTs, para decodificar valores
  debug: { pous: [ { name, source_map } ] }             # opcional
}
```

Con esto el host (y ollin-link) puede:
- leer y escribir tags por nombre o por dirección;
- decodificar UDTs;
- saber qué guardar como retain;
- verificar que el programa corresponde al hardware real (`station_hash`).

## 8. Aceptación de un programa por el host

Antes de cargar un programa descargado, el host verifica:
1. Que la versión de la ABI sea compatible.
2. Que `layout` quepa en los recursos del descriptor.
3. Que el rack real corresponda a `station_hash` o que las diferencias sean opcionales o compatibles.
4. Que el módulo pase la validación de WASM.

Si algo falla, el programa se rechaza y el anterior sigue intacto.

## 9. Preguntas abiertas

1. ¿Una instancia de WASM por tarea, con memoria compartida, para permitir preemption? Depende del soporte del motor.
2. ¿Tamaño de la pila STACK? Lo calcula el compilador cuando no hay recursión, porque IEC no la permite.
