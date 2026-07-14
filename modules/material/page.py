from nicegui import ui
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from core.exceptions import DomainError
from database import SessionLocal
from modules.material.entity import Material, MaterialLot
from modules.material.repository import MaterialRepository
from modules.material.service import MaterialService
from ui.layouts.main_layout import page_heading


def page() -> None:
    page_heading('Inventory', 'Materials and lots', 'Register material master data and track usable reel lots for complete consumption traceability.')
    materials = ui.table(columns=[
        {'name': 'code', 'label': 'Code', 'field': 'code'}, {'name': 'name', 'label': 'Material', 'field': 'name'},
        {'name': 'category', 'label': 'Category', 'field': 'category'}, {'name': 'unit', 'label': 'Unit', 'field': 'unit'},
    ], rows=[], row_key='id').classes('w-full')
    lots = ui.table(columns=[
        {'name': 'lot', 'label': 'Lot', 'field': 'lot'}, {'name': 'identifier', 'label': 'Identifier', 'field': 'identifier'},
        {'name': 'material', 'label': 'Material', 'field': 'material'}, {'name': 'remaining', 'label': 'Remaining', 'field': 'remaining'},
        {'name': 'status', 'label': 'Status', 'field': 'status'},
    ], rows=[], row_key='id').classes('w-full')

    def refresh() -> None:
        with SessionLocal() as session:
            all_materials = list(session.scalars(select(Material).order_by(Material.material_code)))
            all_lots = list(session.scalars(select(MaterialLot).options(joinedload(MaterialLot.material)).order_by(MaterialLot.lot_number)))
            materials.rows = [{'id': m.id, 'code': m.material_code, 'name': m.material_name, 'category': m.category or '—', 'unit': m.unit} for m in all_materials]
            lots.rows = [{'id': lot.id, 'lot': lot.lot_number, 'identifier': lot.identifier, 'material': lot.material.material_code, 'remaining': f'{lot.remaining_length:g} {lot.material.unit}', 'status': lot.status} for lot in all_lots]
        materials.update(); lots.update()

    def material_options() -> dict[int, str]:
        with SessionLocal() as session:
            return {m.id: f'{m.material_code} — {m.material_name}' for m in session.scalars(select(Material).order_by(Material.material_code))}

    with ui.row().classes('w-full gap-6 mt-7 items-start'):
        with ui.column().classes('w-96 shrink-0 gap-5'):
            with ui.card().classes('section-card w-full p-5'):
                ui.label('Register material').classes('text-base font-bold')
                code, name = ui.input('Material code').classes('w-full'), ui.input('Material name').classes('w-full')
                category = ui.input('Category').classes('w-full'); unit = ui.input('Unit', value='M').classes('w-full')
                def save_material() -> None:
                    with SessionLocal() as session:
                        try:
                            MaterialService(MaterialRepository(session)).create_material(material_code=code.value or '', material_name=name.value or '', category=category.value or '', unit=unit.value or 'M')
                            session.commit()
                        except DomainError as error:
                            session.rollback(); ui.notify(str(error), type='negative'); return
                    lot_material.options = material_options(); lot_material.update(); refresh(); ui.notify('Material saved', type='positive')
                ui.button('Save material', icon='save', on_click=save_material).classes('w-full mt-3')
            with ui.card().classes('section-card w-full p-5'):
                ui.label('Register material lot').classes('text-base font-bold')
                lot_material = ui.select(material_options(), label='Material').classes('w-full')
                lot_number = ui.input('Lot number').classes('w-full'); identifier = ui.input('Reel / identifier').classes('w-full')
                reel = ui.input('Reel number').classes('w-full'); remaining = ui.number('Remaining length', value=0, min=0).classes('w-full')
                def save_lot() -> None:
                    if lot_material.value is None:
                        ui.notify('Select a material first.', type='negative'); return
                    with SessionLocal() as session:
                        try:
                            MaterialService(MaterialRepository(session)).create_lot(material_id=int(lot_material.value), lot_number=lot_number.value or '', identifier=identifier.value or '', reel_number=reel.value or '', remaining_length=float(remaining.value or 0))
                            session.commit()
                        except DomainError as error:
                            session.rollback(); ui.notify(str(error), type='negative'); return
                    refresh(); ui.notify('Material lot saved', type='positive')
                ui.button('Save lot', icon='save', on_click=save_lot).classes('w-full mt-3')
        with ui.column().classes('grow gap-5'):
            with ui.card().classes('section-card table-card w-full p-5'):
                ui.label('Material master data').classes('text-base font-bold mb-3'); materials
            with ui.card().classes('section-card table-card w-full p-5'):
                with ui.row().classes('w-full justify-between items-center mb-3'):
                    ui.label('Material lots').classes('text-base font-bold')
                    ui.button('Refresh', icon='refresh', on_click=refresh).props('flat dense')
                lots
    refresh()
