#!/usr/bin/env python3
"""Lossless transport for one large private file. No external dependencies.

    python3 volumes09.py split movie.mp4 private-volumes
    python3 volumes09.py verify private-volumes
    python3 volumes09.py join private-volumes restored-folder

Keep all numbered ZIPs together. The first contains this script and the file
manifest. Each ZIP is an independent archive. Do not concatenate ZIP files.
The default part size leaves at least one MiB for transport metadata within a
100 MiB limit. For larger private storage, set --mib appropriately on split.
Use the independently recorded SHA256 of the movie when verifying transfers.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import tempfile
import zipfile

CHUNK = 1 << 20
MANIFEST = 'master09.json'


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def read_parts(folder, out=None, expected=None):
    first, = folder.glob('*-01-of-*.zip')
    with zipfile.ZipFile(first) as z:
        manifest = json.loads(z.read(MANIFEST))
    name, checksum = manifest['name'], manifest['sha256']
    check(name and name==Path(name).name and name not in ('.','..'), 'Invalid movie name')
    check(not expected or checksum==expected, 'Unexpected full-file hash')
    result = hashlib.sha256()
    size = 0
    for part in manifest['parts']:
        archive = part['zip']
        check(archive==Path(archive).name, 'Invalid archive name')
        remaining = part['bytes']
        with zipfile.ZipFile(folder/archive) as z, z.open(part['member']) as stream:
            while data:=stream.read(CHUNK):
                remaining -= len(data)
                check(remaining>=0, 'Long member in '+archive)
                result.update(data)
                size += len(data)
                if out is not None:
                    out.write(data)
        check(remaining==0, 'Short member in '+archive)
    check(size==manifest['bytes'] and result.hexdigest()==checksum, 'Reassembly mismatch')
    return manifest


def split(src, dst, mib):
    check(src.is_file() and not dst.exists(), 'Choose a file and a new folder')
    check(mib>0, 'Part size must be positive')
    size = src.stat().st_size
    count = math.ceil(size/(mib*CHUNK))
    check(1<=count<=99, 'Choose a nonempty file and at most 99 archives')
    width = math.ceil(size/count)
    parts = [dict(zip=f'{src.stem}-Master-{i+1:02}-of-{count:02}.zip',
                  member=f'{src.name}.{i+1:03}', bytes=min(width,size-i*width))
             for i in range(count)]
    manifest = dict(name=src.name, sha256=digest(src), bytes=size, parts=parts)
    dst.mkdir(parents=True)
    hashes = {}
    with src.open('rb') as stream:
        for i, part in enumerate(parts):
            path = dst/part['zip']
            with zipfile.ZipFile(path,'x') as z:
                if i==0:
                    z.writestr(zipfile.ZipInfo(MANIFEST), json.dumps(manifest, indent=2)+'\n')
                    z.writestr(zipfile.ZipInfo('volumes09.py'), Path(__file__).read_bytes())
                with z.open(zipfile.ZipInfo(part['member']), 'w') as member:
                    left = part['bytes']
                    while left:
                        data = stream.read(min(CHUNK,left))
                        check(data, 'Short input')
                        member.write(data)
                        left -= len(data)
            check(path.stat().st_size<(mib+1)*CHUNK, 'Too much archive overhead')
            hashes[path.name] = digest(path)
        check(not stream.read(1), 'Source changed')
    check(read_parts(dst,expected=manifest['sha256'])==manifest, 'Volume mismatch')
    (dst/'SHA256SUMS').write_text(''.join(f'{h}  {p}\n' for p,h in hashes.items()))
    return manifest


def join(src, dst, expected):
    dst.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dst) as temp:
        path = Path(temp)/'movie'
        with path.open('xb') as out:
            manifest = read_parts(src,out,expected)
        dest = dst/manifest['name']
        check(not dest.exists(), 'Output already exists')
        path.rename(dest)
    return manifest


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    jobs = cli.add_subparsers(dest='job', required=True)
    for job in ('split','verify','join'):
        p = jobs.add_parser(job)
        p.add_argument('source', type=Path)
        if job!='verify':
            p.add_argument('destination', type=Path)
        if job=='split':
            p.add_argument('--mib', type=int, default=99)
        else:
            p.add_argument('--sha256')
    args = cli.parse_args()
    if args.job=='split':
        result = split(args.source,args.destination,args.mib)
    elif args.job=='verify':
        result = read_parts(args.source,expected=args.sha256)
    else:
        result = join(args.source,args.destination,args.sha256)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
