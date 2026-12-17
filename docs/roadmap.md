# Roadmap

Fases por hitos, sin fechas. Cada fase busca dejar algo funcionando de punta a punta.

## MVP

### Fase 0: Fundamentos y pruebas de riesgo ← *actual*
- [x] Estructura de repositorios y documentación compartida (D18)
- [x] Especificación 0001 (borrador): formato de proyecto, tags y direcciones
- [x] Especificación 0002 (borrador): descriptores de dispositivo y JSON Schema
- [x] Especificación 0003 (borrador): ABI programa ↔ runtime
- [x] Especificación 0004 (borrador): protocolo ollin-link *(en `ollin-link`)*
- [ ] Revisión y cierre de las preguntas abiertas de 0001–0004
- [ ] **Prueba A:** wasmi en ESP32-S3 + W5500 (tiempo de ciclo, jitter, memoria) *(en `ollin-plc`)*
- [ ] **Prueba B:** prototipo del editor LD con edición por teclado
- [x] Reserva de nombres: crate `ollin` en crates.io; scope `@ollinjs` en npm (D26)
- [ ] CI por repositorio (escritorio y web en `ollin-studio`)

### Fase 1: "Hola PLC" (corte vertical en ST)
- Compilador de un subconjunto de ST a WASM, tags, runtime y simulador por CLI
- Firmware ESP32-S3 que aloja el programa, con ollin-link básico (Ethernet, WiFi, USB)
- 🎯 Un LED parpadea con un programa en ST, descargado y monitoreado desde la PC

### Fase 2: IDE base
- Tauri: explorador, tags (direcciones, referencias cruzadas, ocupación), editor ST con LSP
- Simulador integrado con E/S virtuales, monitoreo y forzado; el simulador habla ollin-link en localhost
- Descubrimiento por mDNS y USB, autenticación, estación y rack (con bus virtual)
- 🎯 Ciclo completo en ST: crear, programar, simular, descargar y monitorear

### Fase 3: Editores gráficos
- LD, FBD y SFC con forma textual canónica y monitoreo sobre el diagrama
- 🎯 El mismo programa en los 4 lenguajes da resultados idénticos

### Fase 4: Cierre del MVP
- Librería estándar del MVP, UDTs, retain, watchdog, diagnóstico
- MCP v1 (proyecto, compilación y simulación; PLC real solo con confirmación humana)
- Descriptor de un PLC ESP32 de terceros funcionando
- Documentación básica

## Después del MVP

| Fase | Contenido |
|---|---|
| 5 | Comunicaciones del PLC: Modbus TCP/RTU, mapa Modbus desde los tags |
| 6 | Ollin HMI: conexiones 1:1, drivers (ollin-link, Modbus TCP, MQTT, EtherNet/IP), editor, RT en kiosco, MCP de HMI |
| 7 | Ollin vPLC: servicio para Linux con RT y Docker, wasmtime, E/S remotas |
| 8 | Hardware Oubliq modular: CPU ESP32-S3 + MCP2518FD + W5500, OllinBus, módulos STM32G0, SDK de módulos |
| 9 | Bloques de función en C y Rust (WASM) |
| 10 | Variadores y servos: PLCopen Motion, CiA 402, EtherNet/IP del lado del PLC |
| 11 | OPC UA, drivers WASM de terceros, web pulida, STM32, acoplador Ethernet, cambios en línea |

## Juego de instrucciones del MVP

- **Tipos de datos:** BOOL, BYTE, WORD, DWORD, SINT, INT, DINT, USINT, UINT, UDINT, REAL, TIME, STRING; UDT y ARRAY
- **LD:** contacto NA y NC, flancos P y N, bobina, bobina negada, S y R
- **Lógica:** AND, OR, XOR, NOT
- **Temporizadores y contadores:** TON, TOF, TP, CTU, CTD, CTUD
- **Flancos y biestables:** R_TRIG, F_TRIG, SR, RS
- **Comparación y aritmética:** EQ, NE, GT, GE, LT, LE, ADD, SUB, MUL, DIV, MOD
- **Selección:** MOVE, SEL, MAX, MIN, LIMIT
- **Conversión:** `*_TO_*` entre los tipos numéricos
- **SFC:** pasos, transiciones, divergencias simple y paralela, acciones N, S, R, P; variables `.X` y `.T`
