"""Offline dial inputs for the ID4 instrument prototype."""

import math

DIALS = {
    'coolant_temperature': ('水温', '°C', 40, 140),
    'oil_temperature': ('油温', '°C', 40, 160),
    'boost_pressure': ('涡轮压力', 'bar', 0, 2),
}
PAGES = {
    'engine': ('coolant_temperature', 'oil_temperature', 'boost_pressure'),
    'temperature': ('coolant_temperature', 'oil_temperature'),
    'boost': ('boost_pressure', 'coolant_temperature'),
}


def _dial(slot, signal, reading):
    label, unit, minimum, maximum = DIALS[signal]
    position = None
    if reading is not None:
        if not math.isfinite(reading):
            raise ValueError(f'{label}必须是有限数值')
        position = (reading - minimum) / (maximum - minimum)
        position = min(1.0, max(0.0, position))
    return {
        'slot': slot,
        'signal': signal,
        'label': label,
        'unit': unit,
        'minimum': minimum,
        'maximum': maximum,
        'reading': reading,
        'needle_fraction': position,
    }


def gauge_preview(page, coolant=None, oil=None, boost=None):
    """Model the dials for the selected page with illustrative ranges.

    Keep the reported value separate from the clamped needle position. Missing
    input leaves both fields empty, rather than moving the needle to zero.
    """
    if page not in PAGES:
        raise ValueError(f'未知仪表页：{page}')
    readings = dict(coolant_temperature=coolant, oil_temperature=oil, boost_pressure=boost)
    signals = PAGES[page]
    slots = ('left', 'center', 'right') if len(signals) == 3 else ('left', 'right')
    return {
        'simulated': True,
        'dials': [
            _dial(slot, signal, readings[signal])
            for slot, signal in zip(slots, signals)
        ],
    }


def temperature_preview(coolant=None, oil=None):
    return gauge_preview('temperature', coolant=coolant, oil=oil)
