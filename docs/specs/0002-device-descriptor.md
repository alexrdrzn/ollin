# 0002 · Descriptores de dispositivo

- **Estado:** Borrador (sin preguntas abiertas)
- **Esquema:** [`schemas/device.schema.json`](../../schemas/device.schema.json)
- **Ejemplos para probar el esquema:** [`schemas/examples/`](../../schemas/examples/)
- **Descriptores de producto:** viven en el repositorio de cada producto (`ollin-plc/devices/`, `ollin-module-sdk/devices/`, `ollin-runtime/devices/`)

## 1. Propósito

Un descriptor es un archivo YAML que dice **qué es un dispositivo y qué puede hacer**. Con él, Ollin Studio:
- lo muestra en el catálogo;
- valida las direcciones, el consumo y los parámetros;
- genera los formularios de configuración;
- compara el rack real contra el proyecto.

Cualquiera puede escribir un descriptor para su propio hardware.

## 2. Tipos (`kind`)

| `kind` | Qué es |
|---|---|
| `cpu` | CPU que ejecuta Ollin Runtime. Puede tener E/S integradas (`integrated_io`) y bus de expansión (`bus.slots_max`) |
| `module` | Módulo de expansión para OllinBus |
| `vplc` | PLC virtual; sus recursos se configuran en el proyecto en vez de ser fijos |
| `coupler` | *(Reservado)* Cabecera de E/S remotas |

## 3. Identidad y versiones

```yaml
schema: ollin-device/1.0
kind: module
id: oubliq.di16-24v          # <fabricante>.<producto>, en minúsculas
version: 1.0.0               # versión semver del descriptor
vendor: Oubliq
vendor_id: 0x0001
product_id: 0x0101
name: "DI16 24VDC"
```

- **`id`** es la clave estable que usa el proyecto (`device: oubliq.di16-24v@^1.0`).
- **`vendor_id` + `product_id`** son lo que el módulo reporta por el bus. Con ellos la CPU y el IDE asocian el hardware físico con su descriptor.
- **Registro de `vendor_id`:** el archivo [`registry/vendors.yaml`](../../registry/vendors.yaml) de este repositorio; se asignan por PR. `0x0000` es inválido, `0x0001` es Oubliq y `0xFFF0`–`0xFFFF` quedan para pruebas y prototipos.
- **`hardware.revisions`:** lista de revisiones de hardware cubiertas por el descriptor.
- **`compatible_with`:** IDs de productos que este puede reemplazar (sustitución en la comparación rack ↔ proyecto).

### 3.1 Imágenes (opcional, D22)

```yaml
images:
  icon: di16-24v.icon.svg      # catálogo y explorador (cuadrado, SVG)
  front: di16-24v.front.svg    # vista frontal en el rack (SVG o PNG)
```

- Rutas **relativas al archivo del descriptor**; los archivos se distribuyen junto a él.
- `icon` debe ser SVG; `front` puede ser SVG o PNG.
- Si falta alguna, el IDE dibuja una genérica según `kind` y los grupos de E/S.

## 4. CPU

```yaml
runtime:
  engine: wasm
  target: esp32s3            # informativo
  abi: ">=1.0 <2.0"          # versiones de la ABI 0003 soportadas
resources:
  areas: { I: 256, Q: 256, M: 4096 }    # bytes
  program_kb: 256
  data_kb: 64
  retain_bytes: 1024
  min_cycle_ms: 1
  max_tasks: 4
capabilities:
  languages: [st, ld, fbd, sfc]
  float64: soft              # none | soft (emulada, lenta) | hard
interfaces:
  - { type: ethernet, protocols: [ollin-link] }
  - { type: wifi,     protocols: [ollin-link] }
  - { type: usb,      protocols: [ollin-link] }
bus:                         # solo si acepta módulos
  protocol: ollinbus/1
  slots_max: 8
  power_budget_mA: 1500
```

## 5. Grupos de E/S

Tanto `integrated_io` (CPU) como `io` (módulo) son listas de grupos:

```yaml
io:
  - group: DI                # nombre del grupo, único en el dispositivo
    kind: digital_in         # digital_in | digital_out | analog_in | analog_out | counter | pwm
    channels: 16
    data_type: BOOL          # tipo de cada canal
    area: I                  # área donde se direcciona
    default_address: I2.0    # opcional; si falta, primer hueco libre
    electrical: "24 VDC, tipo 1"
```

**Tamaño en la imagen de proceso:**
- `BOOL`: 1 bit por canal, empaquetados a partir de la dirección de inicio.
- El resto: el tamaño de su tipo por canal, consecutivos.

## 6. Parámetros

```yaml
parameters:
  - name: filter_ms
    label: "Filtro de entrada"
    type: enum
    values: [0.1, 1, 3, 10]
    default: 3
    unit: ms
    scope: module            # module | channel
```

Tipos: `bool`, `int`, `real` (con `min` y `max`) y `enum`. El IDE genera el formulario a partir de esta lista y la CPU envía los valores al módulo al arrancar.

## 7. Módulos: bus y valores de sustitución

```yaml
bus:
  protocol: ollinbus/1
  current_mA: 40             # consumo del bus; el IDE lo suma contra power_budget_mA
fallback:                    # solo módulos con salidas
  on_bus_loss: hold_last | zero | substitute
  watchdog_ms: 50
```

## 8. vPLC

En un `vplc`, los `resources` son **valores máximos y por defecto**; el proyecto los ajusta. Sus E/S llegan por drivers de red, no por `integrated_io`.

## 9. Validación

- Cada descriptor debe validar contra el JSON Schema.
- Además, el IDE verifica reglas que el esquema no puede expresar:
  - nombres de grupo únicos;
  - `default_address` dentro del área y del tamaño del CPU;
  - `default` de cada parámetro dentro de `values` o del rango.

## 10. Preguntas resueltas

| Pregunta | Resolución |
|---|---|
| ¿Imágenes del dispositivo junto al YAML? | **Sí, opcionales** (D22), ver §3.1 |
| ¿Diagnóstico declarado en el descriptor? | **Pospuesto a la fase de hardware**: se definirá junto con OllinBus (0005), porque los códigos de diagnóstico dependen del bus. Se agregará como campo opcional sin romper descriptores existentes |

No quedan preguntas abiertas.
