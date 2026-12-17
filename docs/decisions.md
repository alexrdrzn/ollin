# Registro de decisiones

Decisiones de arquitectura tomadas. Cada una indica su estado:
**Aceptada**, **Provisional** (se confirma con una prueba) o **Reemplazada**.

| # | Decisión | Estado |
|---|---|---|
| D01 | El proyecto es open source con doble licencia MIT/Apache-2.0. Se evitan dependencias GPL | Aceptada |
| D02 | El núcleo (compilador, runtime, simulador, protocolos) se escribe en Rust | Aceptada |
| D03 | IDE: Tauri 2 + React + TypeScript + Tailwind. Primero escritorio (Windows, Linux, macOS); la web reutiliza el núcleo compilado a WASM y se compila en CI desde el día 1 | Aceptada |
| D04 | Los programas compilan a **WebAssembly**. Runtime en MCU: wasmi (plan B: WAMR AOT; plan C: backend nativo desde el IR) | Provisional (Prueba A) |
| D05 | Lenguajes del MVP: LD, FBD, SFC y ST. Después: C y Rust (vía WASM). Python **no** se ejecuta en el PLC; se considera para scripting de pruebas en la plataforma | Aceptada |
| D06 | Direccionamiento con tags y direcciones estilo `I/Q/M` + `B/W/D` (`M4.3`, `MW20`, `IW64`). Las E/S las define el usuario; el resto se asigna automáticamente, se puede ver y se puede cambiar | Aceptada |
| D07 | Orden de bytes **big-endian** en las áreas I, Q y M (`MW4` = `MB4` alto, `MB5` bajo) | Aceptada |
| D08 | El núcleo tiene una sola API, que consumen el IDE, la CLI y el servidor MCP | Aceptada |
| D09 | Comunicación con el PLC: ollin-link sobre WebSocket (Ethernet/WiFi) y sobre USB-CDC con tramas COBS | Aceptada |
| D10 | MCU del MVP: ESP32-S3 + W5500 (Ethernet por SPI). Firmware inicial sobre ESP-IDF con `esp-idf-svc` | Aceptada |
| D11 | Bus de expansión: CAN-FD con protocolo propio **OllinBus**; posición en el rack por línea de habilitación encadenada | Aceptada (detalle en la fase de hardware) |
| D12 | La HMI es su propio servidor (HMI Runtime) y se conecta 1:1 con cada fuente de datos; cada conexión tiene su propio conjunto de tags | Aceptada |
| D13 | Los protocolos son drivers autodescriptivos y extensibles; la misma librería la usan la HMI y el vPLC | Aceptada |
| D14 | vPLC: mismo runtime con wasmtime, como servicio; Linux PREEMPT_RT como plataforma de tiempo real | Aceptada |
| D15 | Formato de proyecto en texto, apto para Git; los lenguajes gráficos tienen una forma textual canónica | Aceptada |
| D16 | Nombres: plataforma **Ollin**, IDE **Ollin Studio**, fabricante de referencia **Oubliq** (`vendor_id` 0x0001) | Aceptada |
| D17 | Las especificaciones se escriben en español; el código y los identificadores, en inglés | Provisional |
| D18 | Un repositorio por componente: `ollin` (arquitectura y contratos, fuente de verdad), `ollin-studio`, `ollin-link`, `ollin-runtime`, `ollin-plc`, `ollin-module-sdk`. Los contratos entre repositorios se cambian primero en su especificación | Aceptada |
| D19 | Todo tag global tiene dirección I, Q o M; no hay tags globales "optimizados" en el MVP | Aceptada |
| D20 | Alineación máxima de 2 bytes (estilo S7): miembros de 16 bits o más en UDTs, y direcciones manuales de W/D/L/STRING/UDT, empiezan en byte par | Aceptada |
| D21 | Los POU viven en `pous/` con subcarpetas libres del usuario; los nombres son únicos por estación y el tipo de POU va dentro del archivo | Aceptada |
| D22 | Los descriptores pueden incluir imágenes opcionales (`icon` SVG, `front` SVG/PNG) con rutas relativas; el diagnóstico en descriptores se pospone a OllinBus (0005) | Aceptada |
| D23 | Puerto TCP por defecto de ollin-link: **7417** (configurable por estación) | Aceptada |
| D24 | `notify` de ollin-link envía solo los valores que cambiaron (primer envío y resincronización completos, con número de secuencia) desde la v1 | Aceptada |
| D25 | USB: en el MVP, puerto serie integrado del ESP32-S3 (303A:1001) con sondeo por `hello`; en hardware Oubliq, USB CDC "Ollin PLC" con PID propio bajo el VID de Espressif | Aceptada |
| D26 | Nombres de paquetes: crates de Rust `ollin` y `ollin-*` en crates.io (`ollin` 0.0.1 publicado como reserva); paquetes JavaScript bajo el scope **`@ollinjs`** en npm, porque `@ollin` y `@oubliq` pertenecen a terceros. `@oubliqmx` queda como reserva defensiva y no se usa para publicar | Aceptada |
