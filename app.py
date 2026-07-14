from nicegui import ui

from database import init_database
from modules.material.page import page as material_page
from modules.machine.page import page as machine_page
from modules.operator.page import page as operator_page
from modules.production.page import page as production_page
from modules.production.detail_page import page as production_detail_page
from modules.quality.page import page as quality_page
from modules.reports.dashboards import build_dashboard
from modules.work_order.page import page as work_order_page
from ui.layouts.main_layout import main_layout, page_heading


@ui.page('/')
def dashboard() -> None:
    main_layout('/')
    with ui.column().classes('mes-page w-full'):
        page_heading('Operations center', 'Production at a glance', 'A live view of today’s shop-floor activity, output, and exceptions.')
        build_dashboard()


@ui.page('/machines')
def machines() -> None:
    main_layout('/machines')
    with ui.column().classes('mes-page w-full'):
        machine_page()


@ui.page('/operators')
def operators() -> None:
    main_layout('/operators')
    with ui.column().classes('mes-page w-full'):
        operator_page()


@ui.page('/production')
def production() -> None:
    main_layout('/production')
    with ui.column().classes('mes-page w-full'):
        production_page()


@ui.page('/production/{run_id}')
def production_detail(run_id: int) -> None:
    main_layout('/production')
    with ui.column().classes('mes-page w-full'):
        production_detail_page(run_id)


@ui.page('/planning')
def planning() -> None:
    main_layout('/planning')
    with ui.column().classes('mes-page w-full'):
        work_order_page()


@ui.page('/inventory')
def inventory() -> None:
    main_layout('/inventory')
    with ui.column().classes('mes-page w-full'):
        material_page()


@ui.page('/quality')
def quality() -> None:
    main_layout('/quality')
    with ui.column().classes('mes-page w-full'):
        quality_page()


def placeholder_page(path: str, kicker: str, title: str, description: str, icon: str) -> None:
    @ui.page(path)
    def view() -> None:
        main_layout(path)
        with ui.column().classes('mes-page w-full'):
            page_heading(kicker, title, description)
            with ui.card().classes('section-card w-full mt-7 p-10 items-center text-center'):
                ui.icon(icon, size='42px').classes('text-blue-600')
                ui.label('This workspace is ready for the next workflow.').classes('text-lg font-bold mt-3')
                ui.label('The MES domain model is in place; add its focused form and list view when this area is prioritized.').classes('text-sm text-slate-500 max-w-xl')


placeholder_page('/reports', 'Reporting', 'Reports and analysis', 'Review production, utilization, material, quality, and traceability reports.', 'bar_chart')


def main() -> None:
    init_database()
    ui.run(title='Production MES', favicon='🏭')


if __name__ in {'__main__', '__mp_main__'}:
    main()
