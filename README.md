# Ollin

Plataforma abierta para programar PLCs: IDE, runtime, simulador, vPLC, HMI y hardware modular, con una experiencia de usuario limpia y moderna.

> **Ollin** (náhuatl): *movimiento*.

Este repositorio es la **fuente de verdad de la arquitectura**: visión, roadmap, decisiones, compatibilidad entre componentes y especificaciones compartidas. El código vive en los repositorios de cada componente.

**Estado:** Fase 0 (especificaciones y pruebas de riesgo).

## Repositorios

| Repositorio | Contenido |
|---|---|
| [`ollin`](https://github.com/alexrdrzn/ollin) | **Fuente de verdad**: visión, roadmap, decisiones, matriz de compatibilidad y especificaciones compartidas |
| [`ollin-studio`](https://github.com/alexrdrzn/ollin-studio) | IDE (Tauri, escritorio y web): editores PLC (LD, FBD, SFC, ST), HMI, variadores y servos; compilador; simulador; MCP |
| [`ollin-link`](https://github.com/alexrdrzn/ollin-link) | Protocolo entre clientes (Studio, HMI, MCP) y dispositivos (PLC, vPLC, simulador): especificación y librería |
| [`ollin-runtime`](https://github.com/alexrdrzn/ollin-runtime) | Motor de ejecución WASM, ciclo de scan, forzado y watchdog; sin hardware. Incluye el vPLC |
| [`ollin-plc`](https://github.com/alexrdrzn/ollin-plc) | Firmware del PLC (ESP32-S3), OllinBus del lado CPU, hardware y descriptores de las CPUs Oubliq |
| [`ollin-module-sdk`](https://github.com/alexrdrzn/ollin-module-sdk) | SDK de módulos de expansión, OllinBus del lado módulo, firmwares de ejemplo, herramienta de conformidad |

El hardware de referencia lo fabrica **Oubliq**.

## Documentación

- [Roadmap](docs/roadmap.md)
- [Registro de decisiones](docs/decisions.md)
- [Matriz de compatibilidad](docs/compatibility.md)
- [Índice de especificaciones](docs/specs/README.md)
- [Registro de fabricantes (`vendor_id`)](registry/vendors.yaml)

## Licencia

Doble licencia, a elección del usuario: [MIT](LICENSE-MIT) o [Apache-2.0](LICENSE-APACHE).
