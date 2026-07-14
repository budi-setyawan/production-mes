from collections.abc import Callable
from nicegui import ui

def machine_form(on_submit: Callable[[dict[str, str]], None]) -> None:
    fields: dict[str, ui.input] = {}
    with ui.card().classes('section-card w-full p-5'):
        ui.label('Register machine').classes('text-base font-bold')
        ui.label('Create a master record for production execution.').classes('text-sm text-slate-500 mb-2')
        with ui.grid(columns=2).classes('w-full'):
            fields['machine_code'] = ui.input('Machine code').props('required')
            fields['machine_name'] = ui.input('Machine name').props('required')
            fields['machine_type'] = ui.input('Machine type')
            fields['location'] = ui.input('Location')
            fields['status'] = ui.select(['ACTIVE', 'INACTIVE', 'MAINTENANCE'], value='ACTIVE', label='Status')
        fields['description'] = ui.textarea('Description').classes('w-full')
        def submit() -> None:
            on_submit({name: field.value or '' for name, field in fields.items()})
        ui.button('Save machine', icon='save', on_click=submit).classes('w-full mt-2')
