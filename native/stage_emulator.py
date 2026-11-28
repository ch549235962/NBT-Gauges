"""Add the engine page to a separate, compatible BMW NBT Emulator image."""

import argparse
import mmap
from pathlib import Path
import struct
import sys
import tempfile


PLUGIN = 'NbtEngineGauges'
FILES = (f'lib{PLUGIN}.so', f'{PLUGIN}.manifest', f'{PLUGIN}.xml',
         f'{PLUGIN}_ALL_Texts.zip', f'{PLUGIN}_ALL_Images.zip')
STAGING = '/boot/engine-gauges'
DESTINATION = f'/var/opt/hmi/data/rw/Plugins/{PLUGIN}'
HMI_START = b'echo HMI_ORIGINAL_RUN_TEST; '


def install_step(startup):
    """Insert a staging copy after the emulator has mounted its temporary disk."""
    command = (f'/boot/bin/mkdir -p {DESTINATION} && '
               f'/boot/bin/cp {STAGING}/* {DESTINATION}/ && '
               f'echo NBT_ENGINE_PAGE_STAGED; ').encode('ascii')
    position = 0
    updated = bytearray()
    inserted = False
    while position + 4 <= len(startup):
        size = struct.unpack_from('<H', startup, position)[0]
        if size == 0 and inserted:
            return bytes(updated) + startup[position:]
        if size < 4 or position + size > len(startup):
            break
        record = startup[position:position + size]
        if HMI_START in record:
            if inserted or record.count(HMI_START) != 1 or DESTINATION.encode() in record:
                break
            record = record.replace(HMI_START, command + HMI_START)
            record += b'\0' * (-len(record) % 4)
            record = struct.pack('<H', len(record)) + record[2:]
            inserted = True
        updated.extend(record)
        position += size
    raise ValueError('Unsupported emulator startup script')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='existing emulator IFS')
    parser.add_argument('package', type=Path, help='directory with plugin library and resources')
    parser.add_argument('output', type=Path, help='new IFS path')
    parser.add_argument('--emulator-tools', type=Path, required=True, help='BMW-NBT-Emulator tools directory')
    args = parser.parse_args()
    sys.path.insert(0, str(args.emulator_tools.resolve(strict=True)))
    from inspect_nbt_ifs import find_imagefs
    from repack_nbt_ifs import repack

    startup_path = 'proc/boot/.startupscript'
    additions = {f'{STAGING[1:]}/{name}': args.package / name for name in FILES}
    with args.source.open('rb') as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
        entry = next(entry for entry in find_imagefs(data)['entries'] if entry['path'] == startup_path)
        offset = entry['absolute_offset']
        startup = install_step(data[offset:offset + entry['size']])
    with tempfile.TemporaryDirectory() as directory:
        staged = Path(directory) / 'startup.bin'
        staged.write_bytes(startup)
        result = repack(args.source, args.output, {startup_path: staged}, additions)
    print(f'{args.output}: {result["output_sha256"]}')


if __name__ == '__main__':
    main()
