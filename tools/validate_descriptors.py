#!/usr/bin/env python3
"""Valida descriptores de dispositivo contra schemas/device.schema.json.

Uso: python3 tools/validate_descriptors.py <schema.json> <carpeta> [<carpeta> ...]
Recorre recursivamente cada carpeta buscando *.yaml. Sale con código 1 si alguno falla.
"""
import glob
import json
import sys

import jsonschema
import yaml


def main() -> int:
    schema = json.load(open(sys.argv[1]))
    jsonschema.Draft202012Validator.check_schema(schema)
    validator = jsonschema.Draft202012Validator(schema)
    ok = True
    for folder in sys.argv[2:]:
        for path in sorted(glob.glob(folder + "/**/*.yaml", recursive=True)):
            errors = list(validator.iter_errors(yaml.safe_load(open(path))))
            print(("OK  " if not errors else "ERR ") + path)
            for e in errors:
                print("     ", list(e.path), e.message)
                ok = False

    # Prueba negativa: un módulo no puede declarar runtime.
    bad = {
        "schema": "ollin-device/1.0", "kind": "module", "id": "x.y", "version": "1.0.0",
        "vendor": "X", "vendor_id": 0xFFF0, "product_id": 1, "name": "x",
        "bus": {"protocol": "ollinbus/1"}, "io": [],
        "runtime": {"engine": "wasm", "abi": "1"},
    }
    if not list(validator.iter_errors(bad)):
        print("ERR prueba negativa: el esquema aceptó un módulo con runtime")
        ok = False
    else:
        print("OK  prueba negativa")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
