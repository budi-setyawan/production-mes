from nicegui import ui
from sqlalchemy import select

from database import SessionLocal
from modules.product.entity import Product
from modules.work_order.entity import WorkOrder
from ui.layouts.main_layout import page_heading


def _products() -> dict[int, str]:
    with SessionLocal() as session:
        return {p.id: f'{p.product_code} — {p.product_name}' for p in session.scalars(select(Product).order_by(Product.product_code))}


def page() -> None:
    page_heading('Planning', 'Products and work orders', 'Create the planning records that provide production runs with product and delivery context.')
    product_table = ui.table(columns=[
        {'name': 'product_code', 'label': 'Code', 'field': 'product_code'},
        {'name': 'product_name', 'label': 'Product', 'field': 'product_name'},
        {'name': 'customer', 'label': 'Customer', 'field': 'customer'},
    ], rows=[], row_key='id').classes('w-full')
    order_table = ui.table(columns=[
        {'name': 'number', 'label': 'Work order', 'field': 'number'},
        {'name': 'product', 'label': 'Product', 'field': 'product'},
        {'name': 'target', 'label': 'Target length', 'field': 'target'},
        {'name': 'status', 'label': 'Status', 'field': 'status'},
    ], rows=[], row_key='id').classes('w-full')

    def refresh() -> None:
        with SessionLocal() as session:
            products = list(session.scalars(select(Product).order_by(Product.product_code)))
            orders = list(session.scalars(select(WorkOrder).join(WorkOrder.product).order_by(WorkOrder.work_order_number)))
            product_table.rows = [{'id': p.id, 'product_code': p.product_code, 'product_name': p.product_name, 'customer': p.customer or '—'} for p in products]
            order_table.rows = [{'id': o.id, 'number': o.work_order_number, 'product': o.product.product_code, 'target': o.target_length or '—', 'status': o.status} for o in orders]
        product_table.update(); order_table.update()

    with ui.row().classes('w-full gap-6 mt-7 items-start'):
        with ui.column().classes('w-96 shrink-0 gap-5'):
            with ui.card().classes('section-card w-full p-5'):
                ui.label('Create product').classes('text-base font-bold')
                product_code = ui.input('Product code').classes('w-full')
                product_name = ui.input('Product name').classes('w-full')
                customer = ui.input('Customer').classes('w-full')
                def save_product() -> None:
                    if not (product_code.value or '').strip() or not (product_name.value or '').strip():
                        ui.notify('Product code and name are required.', type='negative'); return
                    with SessionLocal() as session:
                        if session.scalar(select(Product).where(Product.product_code == product_code.value.strip().upper())):
                            ui.notify('Product code already exists.', type='negative'); return
                        session.add(Product(product_code=product_code.value.strip().upper(), product_name=product_name.value.strip(), customer=(customer.value or '').strip()))
                        session.commit()
                    product_id.options = _products()
                    product_id.update()
                    ui.notify('Product saved', type='positive'); refresh()
                ui.button('Save product', icon='save', on_click=save_product).classes('w-full mt-3')
            with ui.card().classes('section-card w-full p-5'):
                ui.label('Create work order').classes('text-base font-bold')
                number = ui.input('Work order number').classes('w-full')
                product_id = ui.select(_products(), label='Product').classes('w-full')
                target_length = ui.number('Target length', value=0, min=0).classes('w-full')
                def save_order() -> None:
                    if not (number.value or '').strip() or product_id.value is None:
                        ui.notify('Work order number and product are required.', type='negative'); return
                    with SessionLocal() as session:
                        if session.scalar(select(WorkOrder).where(WorkOrder.work_order_number == number.value.strip().upper())):
                            ui.notify('Work order number already exists.', type='negative'); return
                        session.add(WorkOrder(work_order_number=number.value.strip().upper(), product_id=int(product_id.value), target_length=float(target_length.value or 0), status='RELEASED'))
                        session.commit()
                    ui.notify('Work order released', type='positive'); refresh()
                ui.button('Release work order', icon='event_available', on_click=save_order).classes('w-full mt-3')
        with ui.column().classes('grow gap-5'):
            with ui.card().classes('section-card table-card w-full p-5'):
                ui.label('Products').classes('text-base font-bold mb-3'); product_table
            with ui.card().classes('section-card table-card w-full p-5'):
                with ui.row().classes('w-full justify-between items-center mb-3'):
                    ui.label('Released work orders').classes('text-base font-bold')
                    ui.button('Refresh', icon='refresh', on_click=refresh).props('flat dense')
                order_table
    refresh()
