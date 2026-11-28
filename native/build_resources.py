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


def panel_png():
    width, height = 720, 246
    panel = Image.new('RGB', (width, height), '#131820')
    draw = ImageDraw.Draw(panel)
    strong = ImageFont.load_default(size=30)
    medium = ImageFont.load_default(size=21)
    small = ImageFont.load_default(size=17)
    labels = ('Coolant temp.', 'Engine oil temp.', 'Turbo boost')
    data = gauge_preview('engine', coolant=92, oil=108, boost=0.8)
    for index, (dial, label) in enumerate(zip(data['dials'], labels)):
        x, y, radius = (index * 2 + 1) * width // 6, 117, 88
        color = '#ffc06a' if dial['unit'] == 'bar' else '#82d4e4'
        bounds = (x - radius, y - radius, x + radius, y + radius)

        def point(angle, distance):
            angle = math.radians(angle)
            return x + math.cos(angle) * distance, y + math.sin(angle) * distance

        draw.arc(bounds, 150, 390, fill='#506174', width=5)
        end = 150 + 240 * dial['needle_fraction']
        draw.arc(bounds, 150, end, fill=color, width=5)
        for tick in range(9):
            angle = 150 + 30 * tick
            draw.line((point(angle, radius - 7), point(angle, radius - 13)), fill='#bdc7d2', width=2)
            if tick % 2 == 0:
                mark = dial['minimum'] + (dial['maximum'] - dial['minimum']) * tick / 8
                draw.text(point(angle, radius - 28), f'{mark:g}', anchor='mm', font=small, fill='#cbd4df')
        draw.line(((x, y), point(end, radius - 16)), fill=color, width=3)
        draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=color)
        reading = dial['reading']
        value = f'{reading:.2f}' if dial['unit'] == 'bar' else f'{reading:.0f}'
        draw.text((x, y + 48), f'{value} {dial["unit"]}', font=strong, fill='#f1f5fa', anchor='mm')
        draw.text((x, 222), label, font=medium, fill='#dde5ef', anchor='mm')

    result = io.BytesIO()
    panel.save(result, 'PNG')
    return result.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--viewer-panel', type=Path, help='optional HTML panel for the local simulator viewer')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    source = Path(__file__).resolve().parent
    for name in ('NbtEngineGauges.manifest', 'NbtEngineGauges.xml'):
        shutil.copyfile(source / name, args.output / name)
    panel = panel_png()
    with ZipFile(args.output / 'NbtEngineGauges_ALL_Images.zip', 'w', ZIP_DEFLATED) as images:
        images.writestr('55002.png', panel)
    with ZipFile(args.output / 'NbtEngineGauges_ALL_Texts.zip', 'w', ZIP_DEFLATED) as texts:
        for language in ('de', 'en-UK', 'en-US', 'es-US', 'es-ES', 'fr-FR', 'fr-CA', 'it', 'pt', 'ru'):
            texts.writestr(f'{language}.txt', f'100000={language}\n1=Engine gauges\n2=Demo values\n')
        texts.writestr('zh-CN.txt', '100000=zh-CN\n1=发动机仪表\n2=模拟数据\n')
    if args.viewer_panel:
        template = (source / 'viewer_panel.html').read_text(encoding='utf-8')
        payload = base64.b64encode(panel).decode('ascii')
        args.viewer_panel.write_text(template.replace('{{engine_panel_png}}', payload), encoding='utf-8')


if __name__ == '__main__':
    main()
