#!/usr/bin/env python3
"""Build the Bambu Studio project (3MF) from the STLs.

Usage:  python3 models/source/make_3mf.py TAG        e.g. v2
Uses the STLs tagged -TAG (made by make_models.sh TAG) and writes
models/mini-book-ornament-TAG.3mf. Never overwrites an existing file.
Mac with Bambu Studio installed. Set up for a P1S with a 0.4 nozzle, Textured PEI
plate and Bambu PLA Matte (Bone White books, Charcoal washers).
Open the result in Bambu Studio, check the plates, Slice all and save before sharing.
"""
import glob, json, os, shutil, subprocess, sys, tempfile

APP = '/Applications/BambuStudio.app/Contents'
PROFILES = f'{APP}/Resources/profiles/BBL'
MODELS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if len(sys.argv) != 2:
    sys.exit(__doc__)
tag = sys.argv[1]
out = f'{MODELS}/mini-book-ornament-{tag}.3mf'
if os.path.exists(out):
    sys.exit(f'{out} already exists. Pick a new TAG.')

def flat(kind, name):
    """Merge a Bambu preset with everything it inherits from."""
    index = {os.path.basename(p)[:-5]: p for p in glob.glob(f'{PROFILES}/{kind}/**/*.json', recursive=True)}
    def load(n):
        d = json.load(open(index[n]))
        merged = load(d['inherits']) if d.get('inherits') else {}
        for inc in d.get('include', []):
            merged.update(load(inc))
        merged.update(d)
        return merged
    d = load(name)
    d.pop('inherits', None)
    d.pop('include', None)
    d['from'] = 'system'
    return d

def part(path, count=1, filament=1):
    stl = f'{MODELS}/{path}-{tag}.stl'
    if not os.path.exists(stl):
        sys.exit(f'Missing {stl}. Run make_models.sh {tag} first.')
    return dict(path=stl, count=count, filaments=[filament] * count)

plates = [
    ('Stack books', [part('stacked/mini-book-stacked-regular'), part('stacked/mini-book-stacked-thin')]),
    ('Ribbon washers', [part('stacked/ribbon-washer', 2, 2)]),
    ('Hanging books', [part('hanging/mini-book-hanging-regular'), part('hanging/mini-book-hanging-thin')]),
]

with tempfile.TemporaryDirectory() as tmp:
    process = flat('process', '0.20mm Standard @BBL X1C')  # the P1S shares this preset
    process.update(wall_loops='3', sparse_infill_density='15%', enable_support='0',
                   curr_bed_type='Textured PEI Plate')
    presets = {'machine': flat('machine', 'Bambu Lab P1S 0.4 nozzle'), 'process': process}
    for name, colour in (('books', '#CBC6B8'), ('washers', '#000000')):
        presets[name] = flat('filament', 'Bambu PLA Matte @BBL P1S 0.4 nozzle')
        presets[name]['filament_colour'] = [colour]
    presets['assembly'] = {'plates': [dict(plate_name=n, need_arrange=True, objects=o) for n, o in plates]}
    for name, data in presets.items():
        json.dump(data, open(f'{tmp}/{name}.json', 'w'))
    run = subprocess.run(
        [f'{APP}/MacOS/BambuStudio',
         '--load-settings', 'machine.json;process.json',
         '--load-filaments', 'books.json;washers.json',
         '--curr-bed-type', 'Textured PEI Plate',
         '--load-assemble-list', 'assembly.json',
         '--slice', '0', '--outputdir', tmp, '--export-3mf', 'project.3mf'],
        cwd=tmp, capture_output=True, text=True, timeout=600)
    if run.returncode or not os.path.exists(f'{tmp}/project.3mf'):
        sys.exit(f'Bambu Studio failed ({run.returncode}):\n{run.stdout[-2000:]}{run.stderr[-2000:]}')
    shutil.copy(f'{tmp}/project.3mf', out)
print(f'Wrote {out}')
