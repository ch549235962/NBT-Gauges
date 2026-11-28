"""Build the static demo assets for the original ID4 HMI plugin (Pillow 10.1+)."""

import argparse
import base64
import io
import math
import shutil
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageDraw, ImageFont

from vehicle_gauges.id4_preview import gauge_preview


def draw_needle(draw, x, y, radius, dial, color):
    bounds = (x - radius, y - radius, x + radius, y + radius)
    end = 150 + 240 * dial['needle_fraction']
    radians = math.radians(end)
    reach = radius * 0.79
    tip = x + reach * math.cos(radians), y + reach * math.sin(radians)
    draw.arc(bounds, 150, 390, fill='#506174', width=4)
    draw.arc(bounds, 150, end, fill=color, width=4)
    draw.line(((x, y), tip), fill=color, width=2)
    draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=color)


def dial_color(dial):
    return '#ffc06a' if dial['unit'] == 'bar' else '#82d4e4'


def dial_readout(dial):
    precision = '.2f' if dial['unit'] == 'bar' else '.0f'
    return f'{dial["reading"]:{precision}} {dial["unit"]}'


def native_panel_png(dials):
    # The default ID4 RHMI image component clips to 308 px in the wide layout.
    panel = Image.new('RGB', (300, 246), '#131820')
    draw = ImageDraw.Draw(panel)
    label_font = ImageFont.load_default(size=15)
    value_font = ImageFont.load_default(size=24)
    for index, (dial, label) in enumerate(zip(dials, ('Coolant temp.', 'Engine oil temp.', 'Turbo boost'))):
        y = 41 + index * 82
        color = dial_color(dial)
        draw_needle(draw, 42, y, 29, dial, color)
        draw.text((88, y - 12), label, anchor='lm', font=label_font, fill='#c3ceda')
        draw.text((88, y + 14), dial_readout(dial), anchor='lm', font=value_font, fill='#f1f5fa')
        if index < 2:
            draw.line((15, y + 41, 285, y + 41), fill='#364353')
    return png_data(panel)


def png_data(panel):
    result = io.BytesIO()
    panel.save(result, 'PNG')
    return result.getvalue()


def viewer_panel_png(dials):
    width, height = 720, 246
    panel = Image.new('RGB', (width, height), '#131820')
    draw = ImageDraw.Draw(panel)
    strong = ImageFont.load_default(size=30)
    medium = ImageFont.load_default(size=21)
    small = ImageFont.load_default(size=17)
    labels = ('Coolant temp.', 'Engine oil temp.', 'Turbo boost')
    for index, (dial, label) in enumerate(zip(dials, labels)):
        x, y, radius = (index * 2 + 1) * width // 6, 117, 88

        def point(angle, distance):
            angle = math.radians(angle)
            return x + math.cos(angle) * distance, y + math.sin(angle) * distance

        draw_needle(draw, x, y, radius, dial, dial_color(dial))
        for tick in range(9):
            angle = 150 + 30 * tick
            draw.line((point(angle, radius - 7), point(angle, radius - 13)), fill='#bdc7d2', width=2)
            if tick % 2 == 0:
                mark = dial['minimum'] + (dial['maximum'] - dial['minimum']) * tick / 8
                draw.text(point(angle, radius - 28), f'{mark:g}', anchor='mm', font=small, fill='#cbd4df')
        draw.text((x, y + 48), dial_readout(dial), font=strong, fill='#f1f5fa', anchor='mm')
        draw.text((x, 222), label, font=medium, fill='#dde5ef', anchor='mm')
    return png_data(panel)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--viewer-panel', type=Path, help='optional HTML panel for the local simulator viewer')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    source = Path(__file__).resolve().parent
    for name in ('NbtEngineGauges.manifest', 'NbtEngineGauges.xml'):
        shutil.copyfile(source / name, args.output / name)
    dials = gauge_preview('engine', coolant=92, oil=108, boost=0.8)['dials']
    with ZipFile(args.output / 'NbtEngineGauges_ALL_Images.zip', 'w', ZIP_DEFLATED) as images:
        images.writestr('55002.png', native_panel_png(dials))
    with ZipFile(args.output / 'NbtEngineGauges_ALL_Texts.zip', 'w', ZIP_DEFLATED) as texts:
        for language in ('de', 'en-UK', 'en-US', 'es-US', 'es-ES', 'fr-FR', 'fr-CA', 'it', 'pt', 'ru'):
            texts.writestr(f'{language}.txt', f'100000={language}\n1=Engine gauges\n2=Demo values\n')
        texts.writestr('zh-CN.txt', '100000=zh-CN\n1=发动机仪表\n2=模拟数据\n')
    if args.viewer_panel:
        template = (source / 'viewer_panel.html').read_text(encoding='utf-8')
        payload = base64.b64encode(viewer_panel_png(dials)).decode('ascii')
        args.viewer_panel.write_text(template.replace('{{engine_panel_png}}', payload), encoding='utf-8')


if __name__ == '__main__':
    main()
