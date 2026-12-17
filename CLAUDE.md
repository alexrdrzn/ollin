# CLAUDE.md · ollin

Este repositorio es la **fuente de verdad de la arquitectura** del ecosistema Ollin. Aquí no hay código de producto: hay visión, roadmap, decisiones, compatibilidad y especificaciones compartidas.

## Ecosistema Ollin

Ollin es una plataforma abierta para programar PLCs: IDE, runtime, simulador, vPLC, HMI y hardware modular. Está repartida en varios repositorios:

| Repositorio | Contenido |
|---|---|
| [`ollin`](https://github.com/alexrdrzn/ollin) | **Fuente de verdad**: visión, roadmap, decisiones, matriz de compatibilidad y especificaciones compartidas |
| [`ollin-studio`](https://github.com/alexrdrzn/ollin-studio) | IDE (Tauri, escritorio y web): editores PLC (LD, FBD, SFC, ST), HMI, variadores y servos; compilador; simulador; MCP |
| [`ollin-link`](https://github.com/alexrdrzn/ollin-link) | Protocolo entre clientes (Studio, HMI, MCP) y dispositivos (PLC, vPLC, simulador): especificación y librería |
| [`ollin-runtime`](https://github.com/alexrdrzn/ollin-runtime) | Motor de ejecución WASM, ciclo de scan, forzado y watchdog; sin hardware. Incluye el vPLC |
| [`ollin-plc`](https://github.com/alexrdrzn/ollin-plc) | Firmware del PLC (ESP32-S3), OllinBus del lado CPU, hardware y descriptores de las CPUs Oubliq |
| [`ollin-module-sdk`](https://github.com/alexrdrzn/ollin-module-sdk) | SDK de módulos de expansión, OllinBus del lado módulo, firmwares de ejemplo, herramienta de conformidad |

## Reglas para trabajar en el ecosistema

1. **`ollin` es la fuente de verdad.** Antes de implementar algo que toque un contrato entre repositorios (formato de proyecto, descriptores, ABI, ollin-link, OllinBus), lee la especificación vigente en [`ollin/docs/specs`](https://github.com/alexrdrzn/ollin/tree/main/docs/specs). Si la sesión no tiene `ollin` conectado y hace falta, conéctalo en modo solo lectura en vez de suponer.
2. **Primero la especificación, después el código.** Si un cambio altera un contrato, primero se actualiza la especificación (en `ollin` o en el repositorio dueño de esa especificación) y se registra la decisión en `ollin/docs/decisions.md`.
3. **No duplicar documentación entre repositorios.** Se enlaza a la especificación; no se copia.
4. **Idioma:** documentación y especificaciones en español; código, identificadores, nombres de crates y mensajes de commit en inglés.
5. **Licencia:** MIT/Apache-2.0. No agregar dependencias GPL o AGPL.
6. **Ramas:** el trabajo va en ramas y se integra a `main` por pull request.

## Qué hay aquí

| Ruta | Contenido |
|---|---|
| `docs/roadmap.md` | Fases y estado actual |
| `docs/decisions.md` | Registro de decisiones (D01, D02…). Toda decisión de arquitectura nueva se agrega aquí |
| `docs/compatibility.md` | Qué versión de cada especificación implementa cada componente |
| `docs/specs/` | Especificaciones compartidas e índice global (`docs/specs/README.md`) |
| `schemas/` | JSON Schema de descriptores y ejemplos para probarlo |
| `registry/vendors.yaml` | Registro abierto de `vendor_id` |
| `tools/validate_descriptors.py` | Validador de descriptores (lo usa CI) |

## Nombres de paquetes (D26)

- **Rust (crates.io):** `ollin` y `ollin-*`. El crate `ollin` 0.0.1 está publicado como reserva del nombre.
- **JavaScript (npm):** scope **`@ollinjs`** (p. ej. `@ollinjs/hmi`). `@ollin` y `@oubliq` pertenecen a terceros; `@oubliqmx` es una reserva defensiva y no se usa.

## Al trabajar en este repositorio

- **Una especificación nueva:** toma el siguiente número en `docs/specs/README.md` y regístrala ahí en el mismo PR.
- **Un cambio de contrato:** actualiza la especificación, sube su versión si rompe compatibilidad, registra la decisión y actualiza `docs/compatibility.md`.
- **Cambios al esquema de descriptores:** ejecuta `python3 tools/validate_descriptors.py schemas/device.schema.json schemas/examples` (requiere `jsonschema` y `pyyaml`).
