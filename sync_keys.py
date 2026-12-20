"""Keep shared collection routines in sync without nested generic calls."""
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
    shared = shared.replace('modify the dictionary inside a key rule', 'modify the set during comparison')
    updated = current.split(BEGIN)[0] + BEGIN + shared + END + current.split(END)[1]
    ordering = block((SOURCES / 'List.twin').read_text(), 'ordering')
    updated = replace_block(updated, 'ordering', ordering.replace('List.Sort', 'Set.SortedItems').replace('object list', 'object set'))
    save(target, updated, write)

    tree = SOURCES / 'SortedSet.twin'
    shared = block(updated, 'algebra').replace('Set(Of T)', 'SortedSet(Of T)')
    shared = shared.replace('retaining the first occurrence', 'in comparison order')
    updated = replace_block(tree.read_text(), 'algebra', shared)
    updated = replace_block(updated, 'ordering', ordering.replace('List.Sort', 'SortedSet').replace('object list', 'object set'))
    save(tree, updated, write)

    target = SOURCES / 'SortedDictionary.twin'
    mapping = target.read_text()
    for name in ('ordering', 'comparison', 'balance', 'deletion'):
        routines = re.sub(r'\bT\b', 'K', block(updated, name))
        routines = routines.replace('SortedSet', 'SortedDictionary').replace('object set', 'object key')
        mapping = replace_block(mapping, name, routines)
    save(target, mapping, write)
    index = SOURCES / 'TextIndex.twin'
    rotations = block(updated, 'balance').split('    Private Function InsertAt(')[0].rstrip() + '\n'
    updated_index = replace_block(index.read_text(), 'rotations', rotations)
    updated_index = replace_block(updated_index, 'rebuild', block(mapping, 'rebuild'))
    save(index, updated_index, write)
    check_tuples(write)


def check_tuples(write):
    # Each item can independently be a reference. Keep CompileIf inside the
    # declaring class because nested package helpers can lose their type.
    path = SOURCES / 'Tuple.twin'
    text = path.read_text()
    for n in range(1, 8):
        start = text.index(f'Public Class TupleOf{n}(')
        end = text.index('End Class', start)
        body = text[start:end]
        helpers = []
        for i in range(1, n + 1):
            for test, put in [('', 'Set '), ('Not ', '')]:
                helpers.append(f"""    [CompileIf({test}IsObject(Of T{i}))]
    Private Sub Init{i}(ByRef src As T{i})
        {put}_item{i} = src
    End Sub
""")
        body = replace_block(body, 'tuple storage', '\n'.join(helpers))
        text = text[:start] + body + text[end:]
    save(path, text, write)


def bounds(text, name):
    start = f"    ' BEGIN shared {name}\n"
    end = f"    ' END shared {name}\n"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f'Check the shared {name} markers')
    i = text.index(start) + len(start)
    return i, text.index(end, i)


def block(text, name):
    i, j = bounds(text, name)
    return text[i:j]


def replace_block(text, name, content):
    i, j = bounds(text, name)
    return text[:i] + content + text[j:]


def save(path, updated, write):
    if path.read_text() != updated:
        if not write:
            raise ValueError(f'Run python sync_keys.py to refresh {path.name}')
        path.write_text(updated)


if __name__ == '__main__':
    check_keys(write=True)
