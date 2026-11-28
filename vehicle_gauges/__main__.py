"""Computer-side identification, provisioning, and offline instrument checks."""
import argparse
import json
from pathlib import Path
from .id4_preview import PAGES, gauge_preview
from .identify import IdentificationReader
from .provision import plan
from .storage import private_json


def main():
    parser = argparse.ArgumentParser(description='NBT 仪表电脑端识别与配置准备（开发版）')
    sub = parser.add_subparsers(dest='action', required=True)
    sub.add_parser('gui', help='打开独立电脑端窗口，不连接车辆')
    sub.add_parser('id4-window', help='打开可切换表盘的电脑端模拟窗口')
    preview = sub.add_parser('id4-preview', help='在电脑上计算 ID4 双表盘的模拟输入')
    preview.add_argument('--page', choices=PAGES, default='temperature', help='选择温度页或涡轮压力页')
    preview.add_argument('--coolant', type=float, help='示例水温（°C）')
    preview.add_argument('--oil', type=float, help='示例油温（°C）')
    preview.add_argument('--boost', type=float, help='示例涡轮表压（bar）')
    identify = sub.add_parser('identify', help='仅通过 ENET 读取 ECU 身份，不写车辆')
    identify.add_argument('--gateway', required=True)
    identify.add_argument('--ecu', type=lambda s: int(s, 16), default=0x12)
    identify.add_argument('--output', type=Path, required=True)
    offline = sub.add_parser('plan', help='在电脑上匹配已有身份报告')
    offline.add_argument('--report', type=Path, required=True)
    offline.add_argument('--vin', default='')
    offline.add_argument('--vehicle', default='2014 F20 N13')
    offline.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.action == 'id4-window':
        import tkinter as tk
        from .id4_window import ID4PreviewWindow

        window = tk.Tk()
        ID4PreviewWindow(window)
        window.mainloop()
        return
    if args.action == 'id4-preview':
        try:
            result = gauge_preview(args.page, args.coolant, args.oil, args.boost)
        except ValueError as error:
            preview.error(str(error))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    if args.action == 'gui':
        import tkinter as tk
        from .gui import GaugeWindow
        window = tk.Tk(); GaugeWindow(window); window.mainloop()
        return
    if args.action == 'identify':
        value = IdentificationReader(args.gateway, args.ecu).collect()
    else:
        if args.report.stat().st_size > 65536:
            parser.error('报告过大')
        value = plan(json.loads(args.report.read_text('utf-8')), args.vin, args.vehicle)
    private_json(args.output, value)
    print('已保存；原始身份报告含 VIN，请保留在本机。' if args.action == 'identify' else
          '匹配状态：' + value['status'] + '；可部署：' + str(value['deployable']))


if __name__ == '__main__':
    main()
