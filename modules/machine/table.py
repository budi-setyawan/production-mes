from nicegui import ui

MACHINE_COLUMNS = [
    {'name': 'machine_code', 'label': 'Code', 'field': 'machine_code', 'sortable': True},
    {'name': 'machine_name', 'label': 'Name', 'field': 'machine_name', 'sortable': True},
    {'name': 'machine_type', 'label': 'Type', 'field': 'machine_type'},
    {'name': 'status', 'label': 'Status', 'field': 'status'},
    {'name': 'location', 'label': 'Location', 'field': 'location'},
]

def machine_table(rows: list[dict] | None = None) -> ui.table:
    return ui.table(columns=MACHINE_COLUMNS, rows=rows or [], row_key='id').classes('w-full')
