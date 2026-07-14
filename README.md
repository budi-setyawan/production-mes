# Production MES

Python 3.13 MES baseline built with NiceGUI and SQLAlchemy 2.x.

## Run

```bash
uv sync
uv run python app.py
```

The application creates `production_mes.db` on first launch. The initial UI provides Dashboard and Machine master-data pages.

## Implemented domain coverage

- Master data: machines, machine parameter definitions, operators, products, materials, material lots, and tools.
- Planning: bill of material/BOM items, routings, and work orders.
- Execution: production runs, material/tool use, actual parameters, inspections, abnormal reports, attachments, and event timeline.
- Traceability: material lots connect to usage records, production runs, and work orders/products.

`ProductionRunService` provides validated start, material consumption, and finish workflows. Other entities are ready for corresponding repositories, services, and UI pages.
