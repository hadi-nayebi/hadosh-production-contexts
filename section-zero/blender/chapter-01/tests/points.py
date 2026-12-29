"""Check the complete unedited clean-arrow delivery. Optionally include the raw map cache."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import media
import review_cut
from timeline import Production, digest, load, valid

POSES = '666f70de82946a7ad90e82ec3a05229eee95497a3faadefbcbf3aabe423fdf93'


def inspect(book, raw=False):
    folder = review_cut.check(book)
    if review_cut.changes(book)[0]:
        raise ValueError('Use an unedited copy for the baseline check')
    movie = book.out / 'Chapter-1.mp4'
    if not valid(movie) or load(movie.with_suffix('.revision'))['source'] != book.revision():
        raise ValueError('Stale movie or damaged receipt')
    media.confirm(movie, book.length, book)
    _, sound = media.info(movie)
    if (sound['codec_name'], sound['channels'], int(sound['sample_rate'])) != ('aac', 2, 48000):
        raise ValueError('Invalid audio format')
    mix = book.root / book.data['aac']
    if (media.audio_hash(movie), media.audio_clock(movie)) != (media.audio_hash(mix), media.audio_clock(mix)):
        raise ValueError('Audio data or packet timing changed')
    actual = review_cut.video_hashes(movie)
    reference = review_cut.frame_list(folder / 'picture.framehash')
    if len(actual) != book.length or actual != reference:
        raise ValueError('Decoded picture differs from the clean-arrow baseline')
    result = dict(decoded=len(actual), same_file=digest(movie) == review_cut.FILM,
                  matching_aac_and_timing=True, source=book.revision())
    if raw:
        from PIL import Image
        from hashlib import sha256
        path = book.root / 'evidence/current/poses.json'
        if digest(path) != POSES:
            raise ValueError('Unexpected pose ledger')
        audit = load(path)
        count = 0
        for i in (3, 4):
            for layer, f, picture in book.tasks(i, book.controls(i)):
                if layer != 'picture' or not valid(picture):
                    raise ValueError(f'Missing or invalid pose in Unit {i} at {f}')
                with Image.open(picture) as im:
                    rgb = sha256(im.convert('RGB').tobytes()).hexdigest()
                if rgb != audit[str(i)][str(f)]['rgb']:
                    raise ValueError(f'Changed raw picture in Unit {i} at {f}')
                count += 1
        if count != 2924:
            raise ValueError('Unexpected map cadence')
        result['raw_map_poses'] = count
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--poses', action='store_true', help='Requires a complete local Blender pose cache')
    print(json.dumps(inspect(Production(), parser.parse_args().poses), indent=2))
