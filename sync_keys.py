"""Keep the two typed hash tables in sync without nested generic calls."""
from pathlib import Path
import re

SOURCES = Path(__file__).resolve().parent / 'Generics' / 'Sources'
BEGIN = "    ' BEGIN shared key routines\n"
END = "    ' END shared key routines\n"


def check_keys(write=False):
    source = (SOURCES / 'Dictionary.twin').read_text()
    blocks = re.findall(re.escape(BEGIN) + '(.*?)' + re.escape(END), source, re.S)
    target = SOURCES / 'Set.twin'
    current = target.read_text()
    if len(blocks) != 2 or current.count(BEGIN) != 1 or current.count(END) != 1:
        raise ValueError('Check the shared key routine markers')
    shared = re.sub(r'\bK\b', 'T', '\n'.join(blocks)).replace('Generics.Dictionary', 'Generics.Set')
    updated = current.split(BEGIN)[0] + BEGIN + shared + END + current.split(END)[1]
    if current != updated:
        if not write:
            raise ValueError('Run python sync_keys.py after editing Dictionary key routines')
        target.write_text(updated)


if __name__ == '__main__':
    check_keys(write=True)
