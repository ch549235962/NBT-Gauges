"""Offline dial inputs for evaluating the stock ID4 two-dial layout."""

import math


def _dial(slot, signal, label, minimum, maximum, reading):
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
        'unit': '°C',
        'minimum': minimum,
        'maximum': maximum,
        'reading': reading,
        'needle_fraction': position,
    }


def temperature_preview(coolant=None, oil=None):
    """Model the left and right dials with illustrative temperature ranges.

    Keep the reported value separate from the clamped needle position. Missing
    input leaves both fields empty, rather than moving the needle to zero.
    """
    return {
        'simulated': True,
        'dials': [
            _dial('left', 'coolant_temperature', '水温', 40, 140, coolant),
            _dial('right', 'oil_temperature', '油温', 40, 160, oil),
        ],
    }
