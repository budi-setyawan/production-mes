from nicegui import ui

from ui.theme import apply_theme


NAVIGATION = [
    ('Dashboard', '/', 'dashboard'),
    ('Machines', '/machines', 'precision_manufacturing'),
    ('Operators', '/operators', 'badge'),
    ('Production runs', '/production', 'play_circle'),
    ('Work orders', '/planning', 'calendar_month'),
    ('Inventory & lots', '/inventory', 'inventory_2'),
    ('Quality', '/quality', 'fact_check'),
    ('Reports', '/reports', 'bar_chart'),
]


def main_layout(active_path: str = '/') -> None:
    apply_theme()
    with ui.header(elevated=False).classes('bg-white text-slate-800 border-b border-slate-200 h-16 items-center'):
        with ui.row().classes('w-full items-center justify-between px-6'):
            with ui.row().classes('items-center gap-3'):
                ui.icon('memory', size='26px').classes('text-blue-600')
                ui.label('Production MES').classes('text-lg font-bold tracking-tight')
                ui.badge('LIVE').props('outline color=positive').classes('text-[10px]')
            with ui.row().classes('items-center gap-3 text-slate-500'):
                ui.icon('notifications_none')
                with ui.avatar().classes('bg-slate-900 text-white text-xs'):
                    ui.label('OP')
    with ui.left_drawer(value=True, bordered=False).classes('bg-slate-950 text-slate-200 pt-4'):
        ui.label('OPERATIONS').classes('px-5 pb-2 text-[10px] font-bold tracking-[.16em] text-slate-500')
        for label, path, icon in NAVIGATION:
            classes = 'nav-link mx-3 ' + ('bg-blue-600 text-white' if path == active_path else '')
            with ui.link(target=path).classes(classes):
                with ui.row().classes('items-center gap-3 no-wrap'):
                    ui.icon(icon, size='19px')
                    ui.label(label)
        ui.space()
        with ui.column().classes('m-4 p-4 rounded-xl bg-slate-900 gap-1'):
            ui.label('Shift A · 06:00–14:00').classes('text-xs font-semibold')
            ui.label('Operator workspace').classes('text-xs text-slate-400')


def page_heading(kicker: str, title: str, subtitle: str) -> None:
    ui.label(kicker).classes('mes-kicker')
    ui.label(title).classes('mes-title')
    ui.label(subtitle).classes('mes-subtitle')
