#!/usr/bin/env python3
"""Rename all ECLIPSE Dungeons Forge IDs without touching the ECLIPSE Core module.

Minecraft .nbt strings include two-byte lengths: decode and re-encode before writing.
This patch operates on a temporary extracted source tree during GitHub Actions.
"""
from pathlib import Path
import sys

OLD = 'eclipse'
NEW = 'eclipse_dungeons'

def change(path, original, updated):
    s = path.read_text(encoding='utf-8')
    if original not in s:
        raise RuntimeError(f'{path}: original marker missing {original!r}')
    path.write_text(s.replace(original, updated), encoding='utf-8')

def main(root):
    root = root.resolve()
    resources = root/'src/main/resources'
    data = resources/'data'
    assets = resources/'assets'
    if not (data/OLD/'structures').is_dir() or not (assets/OLD).is_dir():
        raise RuntimeError('Original ECLIPSE resources missing or already migrated')

    change(root/'src/main/java/com/eclipse/EclipseMod.java',
           'MODID = "eclipse"', 'MODID = "eclipse_dungeons"')
    change(root/'src/main/java/com/eclipse/progress/PlayerProgress.java',
           'ROOT = "EclipseProgress"', 'ROOT = "EclipseDungeonsProgress"')
    metadata = resources/'META-INF/mods.toml'
    change(metadata,'modId="eclipse"','modId="eclipse_dungeons"')
    change(metadata,'[[dependencies.eclipse]]','[[dependencies.eclipse_dungeons]]')
    change(metadata,'version="0.7.0-alpha"','version="0.7.1-alpha"')

    gradle = root/'build.gradle'
    change(gradle,"archivesName = 'eclipse'","archivesName = 'eclipse_dungeons'")
    change(gradle,"version = '0.7.0-alpha'","version = '0.7.1-alpha'")
    change(gradle,'mods { eclipse { source sourceSets.main } }',
           'mods { eclipse_dungeons { source sourceSets.main } }')
    change(gradle,"args '--mod', 'eclipse'","args '--mod', 'eclipse_dungeons'")
    change(root/'settings.gradle',
           "rootProject.name = 'ECLIPSE-Dungeons'",
           "rootProject.name = 'ECLIPSE-Dungeons-Standalone'")

    sys.path.insert(0,str(root/'tools'))
    import nbt_codec
    nbt_references = 0
    nbt_files = 0

    def patch_tag(tag):
        nonlocal nbt_references
        if tag.type == 8:
            revised = tag.value.replace('eclipse:', 'eclipse_dungeons:')
            if revised != tag.value:
                nbt_references += 1
                tag.value = revised
        elif tag.type == 10:
            for child in tag.value.values():
                patch_tag(child)
            if any('eclipse:' in key for key in tag.value):
                tag.value = {
                    key.replace('eclipse:', 'eclipse_dungeons:'): child
                    for key,child in tag.value.items()
                }
        elif tag.type == 9:
            subtype, items = tag.value
            for index,item in enumerate(items):
                child = nbt_codec.T(subtype,item)
                patch_tag(child)
                items[index] = child.value

    for file in (data/OLD/'structures').rglob('*.nbt'):
        title,tag = nbt_codec.read(file)
        patch_tag(tag)
        nbt_codec.write(file,title,tag)
        nbt_files += 1

    for file in resources.rglob('*'):
        if not file.is_file() or file.suffix not in {'.json','.mcmeta'}:
            continue
        raw = file.read_text(encoding='utf-8')
        new = raw.replace('eclipse:', 'eclipse_dungeons:').replace(
            '.eclipse.', '.eclipse_dungeons.')
        if new != raw:
            file.write_text(new,encoding='utf-8')

    for file in (root/'tools').rglob('*.py'):
        raw = file.read_text(encoding='utf-8')
        new = (raw.replace('data/eclipse','data/eclipse_dungeons')
               .replace('assets/eclipse','assets/eclipse_dungeons')
               .replace('eclipse:','eclipse_dungeons:')
               .replace('.eclipse.','.eclipse_dungeons.'))
        if new != raw:
            file.write_text(new,encoding='utf-8')

    (data/OLD).rename(data/NEW)
    (assets/OLD).rename(assets/NEW)
    if nbt_files != 284:
        raise RuntimeError(f'Expected 284 NBT templates, found {nbt_files}')
    for file in resources.rglob('*'):
        if file.is_file() and file.suffix in {'.json','.toml','.mcmeta'}:
            s = file.read_text(encoding='utf-8')
            if 'eclipse:' in s or '.eclipse.' in s or 'modId="eclipse"' in s:
                raise RuntimeError(f'Old namespace reference in {file}')
    from gzip import decompress
    for file in (data/NEW/'structures').rglob('*.nbt'):
        if b'eclipse:' in decompress(file.read_bytes()):
            raise RuntimeError(f'Old namespace still inside NBT: {file}')

    print(f'RENAMED: eclipse -> eclipse_dungeons; {nbt_files} NBT files, '
          f'{nbt_references} NBT references migrated')
    print('JAVA, mods.toml, loot, jigsaw, block IDs, models, lang, sound IDs updated')

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: rename_namespace.py <extracted-source-directory>')
    main(Path(sys.argv[1]))
