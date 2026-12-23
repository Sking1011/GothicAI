"""Public, data-free world pin and release verification. Standard library only."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

LOCK = 'data/content/world.lock.json'
FIELDS = {'format', 'game', 'source', 'base', 'base_format', 'converter', 'engine', 'blender'}


def encode(data):
    return (json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)+'\n').encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def validate(lock):
    if (not isinstance(lock, dict) or set(lock) != FIELDS or type(lock['format']) != int or lock['format'] != 1
            or not all(isinstance(lock[k], str) for k in FIELDS-{'format'})
            or not re.fullmatch(r'\d+\.\d+\.\d+', lock['blender'])
            or not all(re.fullmatch('[a-f0-9]{64}', lock[k]) for k in FIELDS-{'format', 'blender'})):
        raise ValueError('Invalid world lock')
    return lock


def revision(ref):
    commit = subprocess.check_output(['git', 'rev-parse', '--verify', '--end-of-options', ref+'^{commit}'],
                                     text=True).strip()
    result = subprocess.run(['git', 'show', commit+':'+LOCK], capture_output=True)
    if result.returncode:
        raise ValueError(f'{commit} has no world lock. No implicit fallback.')
    lock = validate(json.loads(result.stdout))
    if result.stdout != encode(lock):
        raise ValueError('Non-canonical world lock')
    return commit, lock


def statement(commit, lock):
    return encode(dict(commit=commit, lock=sha(encode(validate(lock))), game=lock['game'], verified=True))


def check_build(header, lock):
    """Compare the format compiled into this platform's converter and engine."""
    expected = f'inline constexpr char BaseFormatSha256[] = "{lock["base_format"]}";'
    if expected not in header.read_text(encoding='utf-8').splitlines():
        raise ValueError('The built engine uses a different base format')


def release(commit, lock, tag, platforms, proof, signers):
    if not platforms or any(p.read_bytes() != encode(lock) for p in platforms):
        raise ValueError('Platform world lock mismatch')
    if not proof or not signers:
        raise ValueError('A signed private restore check is required')
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path/'signers').write_text(signers+'\n')
        (path/'proof').write_bytes(base64.b64decode(proof, validate=True))
        subprocess.run(['ssh-keygen', '-Y', 'verify', '-f', str(path/'signers'), '-I', 'world',
                        '-n', 'gothic-world', '-s', str(path/'proof')], input=statement(commit, lock), check=True)
    return encode(dict(commit=commit, tag=tag, lock_sha256=sha(encode(lock)), world=lock))


if __name__ == '__main__':
    import os
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('revision')
    parser.add_argument('--tag')
    parser.add_argument('--platform', type=Path, action='append')
    parser.add_argument('--build-format', type=Path)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    commit, lock = revision(args.revision)
    if args.build_format:
        check_build(args.build_format, lock)
    payload = encode(lock)
    if args.tag:
        payload = release(commit, lock, args.tag, args.platform,
                          os.environ.get('WORLD_PROOF'), os.environ.get('WORLD_SIGNERS'))
    if args.out:
        args.out.write_bytes(payload)
    print(commit, lock['game'])
