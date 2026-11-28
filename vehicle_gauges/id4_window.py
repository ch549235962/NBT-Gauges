"""Interactive desktop fixture for testing the two-dial telemetry pages."""

import math
import tkinter as tk
from tkinter import ttk

from .id4_preview import DIALS, gauge_preview


class ID4PreviewWindow:
    def __init__(self, window):
        window.title('NBT 仪表 · 电脑模拟台')
        window.geometry('840x500')
        window.minsize(660, 440)
        container = ttk.Frame(window, padding=16)
        container.pack(fill='both', expand=True)

        navigation = ttk.Frame(container)
        navigation.pack(fill='x', pady=(0, 10))
        self.page = tk.StringVar(window, value='temperature')
        for value, label in (('temperature', '水温／油温'), ('boost', '涡轮压力／水温')):
            ttk.Radiobutton(navigation, text=label, value=value, variable=self.page,
                            command=self.draw).pack(side='left', padx=(0, 14))
        ttk.Label(navigation, text='模拟数据').pack(side='right')

        self.canvas = tk.Canvas(container, bg='#171f28', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True)
        self.canvas.bind('<Configure>', self.draw)

        controls = ttk.Frame(container, padding=(0, 10, 0, 0))
        controls.pack(fill='x')
        self.readings = {}
        self.available = {}
        for column, (signal, start) in enumerate(zip(DIALS, (92, 108, 0.8))):
            label, unit, minimum, maximum = DIALS[signal]
            controls.columnconfigure(column, weight=1, uniform='signal')
            self.readings[signal] = tk.DoubleVar(window, value=start)
            self.available[signal] = tk.BooleanVar(window, value=True)
            ttk.Checkbutton(controls, text=f'{label} ({unit})', variable=self.available[signal],
                            command=self.draw).grid(row=0, column=column, sticky='w')
            ttk.Scale(controls, from_=minimum, to=maximum, variable=self.readings[signal],
                      command=self.draw).grid(row=1, column=column, sticky='ew', padx=(0, 12))

    def draw(self, _event=None):
        readings = [self.readings[signal].get() if self.available[signal].get() else None
                    for signal in DIALS]
        dials = gauge_preview(self.page.get(), *readings)['dials']
        canvas = self.canvas
        width, height = canvas.winfo_width(), canvas.winfo_height()
        canvas.delete('all')
        radius = min(width * 0.165, height * 0.36)
        for center, dial in zip((width * 0.27, width * 0.73), dials):
            self._draw_dial(center, height * 0.46, radius, dial)

    def _draw_dial(self, x, y, radius, dial):
        canvas = self.canvas
        accent = '#ffb55d' if dial['signal'] == 'boost_pressure' else '#75d9eb'
        bounds = (x - radius, y - radius, x + radius, y + radius)
        canvas.create_arc(*bounds, start=-30, extent=240, style='arc', outline='#4f6374', width=5)

        def point(angle, distance):
            radians = math.radians(angle)
            return x + distance * math.cos(radians), y - distance * math.sin(radians)

        for tick in range(9):
            angle = 210 - 30 * tick
            inner = radius - (12 if tick % 2 == 0 else 6)
            canvas.create_line(*point(angle, radius - 4), *point(angle, inner - 4), fill='#a5b7c5')
            if tick % 2 == 0:
                value = dial['minimum'] + (dial['maximum'] - dial['minimum']) * tick / 8
                canvas.create_text(*point(angle, radius - 28), text=f'{value:g}',
                                   fill='#c9d5dd', font=('TkDefaultFont', 11))

        reading = dial['reading']
        if reading is None:
            display = '—'
        else:
            angle = 210 - 240 * dial['needle_fraction']
            canvas.create_line(x, y, *point(angle, radius - 16), fill=accent, width=3)
            canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=accent, outline='')
            display = f'{reading:.2f}' if dial['unit'] == 'bar' else f'{reading:.0f}'
        canvas.create_text(x, y + radius * 0.43, text=f'{display} {dial["unit"]}',
                           fill='#f2f6f8', font=('TkDefaultFont', 23, 'bold'))
        canvas.create_text(x, y + radius * 0.87, text=dial['label'],
                           fill='#d3e1e9', font=('TkDefaultFont', 15))
