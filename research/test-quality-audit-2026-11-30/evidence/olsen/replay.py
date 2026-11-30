"""Run Olsen's tests and index/export real local JPEGs in a scratch catalog."""
import argparse
import contextlib
import io
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tempfile

from PIL import Image, ImageOps, __version__ as pillow_version


VALUES = [25, 65, 105, 145, 185, 225]


def patches(img):
    cols, rows = (3, 2) if img.width > img.height else (2, 3)
    lum = img.convert('L')
    letters = []
    for y in range(rows):
        row = ''
        for x in range(cols):
            measured = lum.getpixel(((2*x+1)*img.width//(2*cols), (2*y+1)*img.height//(2*rows)))
            i = min(range(len(VALUES)), key=lambda j: abs(VALUES[j]-measured))
            if abs(VALUES[i]-measured) > 12:
                raise ValueError(f'unrecognized grayscale patch {measured}')
            row += 'ABCDEF'[i]
        letters.append(row)
    return '/'.join(letters)


def make_photo(path, block_size, orientation, quality):
    grid = Image.frombytes('L', (3, 2), bytes(VALUES))
    pixels = grid.resize((3*block_size, 2*block_size), Image.Resampling.NEAREST).convert('RGB')
    exif = Image.Exif()
    exif[274] = orientation
    pixels.save(path, quality=quality, exif=exif)


def edit(path, old, new):
    contents = path.read_text()
    if contents.count(old) != 1:
        raise RuntimeError(f'Unexpected source around {old!r} in {path}')
    path.write_text(contents.replace(old, new))


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument('sources', type=Path)
    parser.add_argument('variant', choices=['pinned', 'repaired', 'fault', 'allowed'])
    args = parser.parse_args()
    env = dict(os.environ, GOTOOLCHAIN='local', GOFLAGS='-buildvcs=false', GOPROXY='off', GOSUMDB='off', CGO_ENABLED='1',
               GOMODCACHE='/tmp/olsen-current-audit/gopath/pkg/mod',
               PATH='/tmp/test-audit-toolchain/go/bin:'+os.environ['PATH'], THUMB_QA_DISABLE_ARTIFACTS='1')
    print(f'variant={args.variant} Pillow={pillow_version}', flush=True)
    with tempfile.TemporaryDirectory(prefix='olsen-orientation-') as temp:
        work = Path(temp)
        env['GOCACHE'] = str(work / 'compiler-cache')
        repo = work / 'repo'
        shutil.copytree(args.sources.resolve(), repo)
        photos = work/'photos'
        photos.mkdir()
        sql = work/'catalog.db'
        binary = work/'olsen'
        if args.variant != 'pinned':
            orient = repo/'internal/quality/orientation.go'
            edit(orient, 'result.Set(y, width-1-x, img.At(x, y))', 'result.Set(y, x, img.At(x, y)) /* tag 5 */')
            edit(orient, 'result.Set(y, x, img.At(x, y))\n', 'result.Set(y, width-1-x, img.At(x, y))\n')
            edit(repo/'internal/indexer/indexer.go', 'if err := jpeg.Encode(&buf, img, &jpeg.Options{Quality: 85});',
                 'oriented, _ := quality.ApplyOrientation(img, imgMeta.Orientation)\n\t\tif err := jpeg.Encode(&buf, oriented, &jpeg.Options{Quality: 85});')
            edit(repo/'cmd/olsen/commands.go', 'SELECT thumbnail_data', 'SELECT data')
        if args.variant == 'fault':
            edit(repo/'internal/quality/orientation.go', 'result.Set(height-1-y, x, img.At(x, y))',
                 'result.Set(y, x, img.At(x, y))')
        for argv in (['go','test','-mod=readonly','./internal/quality','-count=1'],
                     ['go','test','-mod=readonly','./cmd/olsen','-run','^TestThumbnailCommand_Exists$','-count=1'],
                     ['go','build','-mod=readonly','-o',str(binary),'./cmd/olsen']):
            command = subprocess.run(argv, cwd=repo, env=env, capture_output=True, text=True)
            print(' '.join(argv), 'exit', command.returncode, command.stdout.strip(), command.stderr.strip(), flush=True)
            command.check_returncode()
        quality = 72 if args.variant == 'allowed' else 96
        inputs = [(f'large-{i}', 128, i) for i in range(1,9)] + [('small-1', 16, 1), ('small-6', 16, 6)]
        for name, block, tag in inputs:
            make_photo(photos/(name+'.jpg'), block, tag, quality)
        index = subprocess.run([str(binary),'index',str(photos),'--db',str(sql),'-w','1'], cwd=work, env=env,
                               capture_output=True, text=True)
        print('olsen index photos --db catalog.db -w 1 exit', index.returncode,
              [line.strip() for line in index.stdout.splitlines() if 'Processed:' in line],flush=True)
        index.check_returncode()
        bad = 0
        with contextlib.closing(sqlite3.connect(sql)) as db:
            for name, block, tag in inputs:
                path = photos/(name+'.jpg')
                orientation, blob = db.execute('SELECT p.orientation, t.data FROM photos p JOIN thumbnails t ON t.photo_id=p.id WHERE p.file_path=? AND t.size=?', (str(path),'64')).fetchone()
                assert orientation == tag, (name, orientation, tag)
                with Image.open(path) as src, Image.open(io.BytesIO(blob)) as actual:
                    expected = ImageOps.exif_transpose(src)
                    ew, eh = expected.size
                    if max(ew, eh) > 64:
                        ew, eh = [round(d * 64 / max(ew,eh)) for d in (ew,eh)]
                    got, want = patches(actual), patches(expected)
                    ok = got == want and actual.size == (ew, eh)
                    print(f'{name} actual={actual.size} {got} expected={(ew,eh)} {want} {"PASS" if ok else "FAIL"}')
                    bad += int(not ok)
            photoid, stored = db.execute('SELECT p.id,t.data FROM photos p JOIN thumbnails t ON t.photo_id=p.id WHERE p.file_path=? AND t.size=?', (str(photos/'large-6.jpg'),'256')).fetchone()
            out = work/'export.jpg'
            argv = ['thumbnail', str(photoid), '-s', '256', '--db', str(sql), '-o', str(out)]
            if args.variant == 'allowed':
                argv = ['thumbnail','-s','256','--db',str(sql),'-o',str(out),str(photoid)]
            export = subprocess.run([str(binary),*argv],cwd=work,env=env,capture_output=True,text=True)
            exists = out.exists()
            same = exists and out.read_bytes() == stored
            print(f'export large-6 size 256 (stored={len(stored)} bytes) exit={export.returncode} output_exists={exists} matches_stored={same} {export.stderr.strip()}')
            bad += int(not (export.returncode == 0 and same))
        print(f'contract failures={bad}',flush=True)
        return int(bad != 0)


if __name__ == '__main__':
    raise SystemExit(run())
