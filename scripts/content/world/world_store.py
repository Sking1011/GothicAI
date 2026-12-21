"""Local snapshots and verified private storage for the Xardas world editor."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import time
import uuid

from world_lock import encode, sha, validate


def digest(path):
    with path.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest()


def safe(name):
    parts = name.split('/')
    if any(part in ('', '.', '..') or '\\' in part or ':' in part or '\0' in part for part in parts):
        raise ValueError(f'Unsafe manifest path {name!r}')
    return name


def object_id(key):
    if not isinstance(key, str) or len(key) != 64 or any(c not in '0123456789abcdef' for c in key):
        raise ValueError('Invalid object identifier')
    return key


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
    Path(tmp.name).replace(path)


def read(path):
    return json.loads(path.read_bytes())


def require_file(path, key, size):
    if (path.is_symlink() or not path.is_file() or path.stat().st_size != size or digest(path) != key):
        raise ValueError(f'Missing or corrupt object {path}')


def install(source, dest, key, size):
    """Only publish a complete file. Never write through a link or patch an existing object."""
    if dest.exists() or dest.is_symlink():
        require_file(dest, key, size)
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.parent.is_symlink():
        raise ValueError(f'Unexpected symlink {dest.parent}')
    tmp = dest.with_name('.'+uuid.uuid4().hex)
    try:
        shutil.copyfile(source, tmp)
        require_file(tmp, key, size)
        tmp.replace(dest)
    finally:
        tmp.unlink(missing_ok=True)


@contextmanager
def exclusive(path, wait=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | (0 if wait else fcntl.LOCK_NB))
        yield


def inventory(folder):
    """Refuse links inside captured data. Preview links are dealt with separately."""
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f'Invalid directory {folder}')
    table = {}
    for here, dirs, names in os.walk(folder, onerror=raise_error):
        for name in dirs + names:
            path = Path(here)/name
            if path.is_symlink():
                raise ValueError(f'Unexpected link {path}')
        for name in names:
            p = Path(here)/name
            if not p.is_file():
                raise ValueError(f'Unsupported file {p}')
            table[safe(p.relative_to(folder).as_posix())] = [digest(p), p.stat().st_size]
    return table


def raise_error(error):
    raise error


def vault_path(home):
    config = read(home/'world-state/storage.json')
    mount = Path(config['mount'])
    if not mount.is_mount() or mount == Path('/') or not mount.is_absolute():
        raise OSError('NAS is not mounted')
    vault = mount/safe(config['folder'])
    if vault.resolve() != vault or not vault.is_dir():
        raise OSError('Private vault unavailable')
    return vault


def materialize(files, objects, dest):
    """Restore a fresh tree or verify an existing offline cache in full."""
    if dest.is_symlink():
        raise ValueError('Unsafe restore destination')
    if dest.exists():
        if inventory(dest) != files:
            raise ValueError(f'Local content differs from pin at {dest}')
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        stage = Path(temp)/'content'
        stage.mkdir()
        def copy(item):
            name, (key, size) = item
            src = objects/object_id(key)
            if src.is_symlink() or not src.is_file():
                raise ValueError(f'Invalid object {src}')
            install(src, stage/safe(name), key, size)
        with ThreadPoolExecutor(5) as pool:
            list(pool.map(copy, files.items()))
        if inventory(stage) != files:
            raise ValueError('Restore did not match the manifest')
        stage.rename(dest)


class WorldStore:
    def __init__(self, home):
        self.home = Path(home).resolve()
        self.project = self.home/'world-edit/Xardas'
        self.previews = self.home/'world-previews/Xardas'
        self.state = self.home/'world-state'
        self.objects = self.state/'objects'
        self.pending = self.state/'pending'
        self.config = read(self.project/'project.json')
        self.content = self.home/'world-assets'/object_id(self.config['input'])

    def remote(self):
        return vault_path(self.home)

    def scan(self):
        """Collect sources and each export's own files plus a recipe for inherited links."""
        files, links = {}, {}
        latest = self.previews/'latest'
        current = latest.resolve(strict=True)
        if current.parent != self.previews or not current.name.startswith('preview-'):
            raise ValueError('Invalid preview pointer')
        for root, prefix in [(self.project, 'project')]+[
                (p, 'previews/'+p.name) for p in self.previews.glob('preview-*')]:
            if root.is_symlink() or not root.is_dir():
                raise ValueError(f'Invalid snapshot directory {root}')
            for here, dirs, names in os.walk(root, onerror=raise_error):
                if Path(here) == self.project and '.codex-live' in dirs:
                    dirs.remove('.codex-live')
                for leaf in dirs[:] + names:
                    p = Path(here)/leaf
                    rel = safe(p.relative_to(root).as_posix())
                    key = prefix+'/'+rel
                    if p.is_symlink():
                        if prefix == 'project' or p.resolve(strict=True) != self.content/rel:
                            raise ValueError(f'Unexpected preview link {p}')
                        links[key] = rel
                        if leaf in dirs:
                            dirs.remove(leaf)
                    elif leaf in names and not leaf.endswith(('.blend1', '.tmp', '.log', '.blend@')):
                        if not p.is_file():
                            raise ValueError(f'Not a regular file {p}')
                        st = p.stat()
                        files[key] = [st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_ino]
        if 'project/world.blend' not in files:
            raise ValueError('Missing world.blend')
        return files, links, current.name

    def capture(self):
        # Local work only. Every save has its own durable manifest, even when offline.
        with exclusive(self.state/'capture.lock'):
            files, links, latest = self.scan()
            index = self.state/'index.json'
            old = read(index) if index.exists() else {}
            if old and old['files'] == files and old['links'] == links and old['latest'] == latest:
                return old['pin']
            input_table = read(self.state/'input.json')
            if sha(encode(input_table)) != self.config['input']:
                raise ValueError('Wrong source layer')
            source = {}
            for name, stats in files.items():
                if stats == old.get('files', {}).get(name):
                    source[name] = old['source'][name]
                    continue
                section, rel = name.split('/', 1)
                path = (self.project if section == 'project' else self.previews)/rel
                h = digest(path)
                install(path, self.objects/h, h, stats[0])
                source[name] = [h, stats[0]]
            if self.scan() != (files, links, latest) or read(self.project/'project.json') != self.config:
                raise ValueError('Project changed during snapshot. Retry.')
            prefix = 'previews/'+latest+'/'
            game = {k[len(prefix):]: v for k,v in source.items() if k.startswith(prefix)}
            for key, rel in links.items():
                if key.startswith(prefix):
                    game.update((p,v) for p,v in input_table.items() if p == rel or p.startswith(rel+'/'))
            if not game or 'enabled.json' not in game:
                raise ValueError('Incomplete preview')
            sources = dict(files=source, links=links, latest=latest, inputs=input_table)
            pin = validate(dict(self.config['tools'], format=1, game=sha(encode(game)), source=sha(encode(sources))))
            record = dict(pin=pin, game=game, sources=sources)
            token = f'{time.time_ns()}-{pin["source"]}.json'
            atomic(self.pending/token, encode(record))
            atomic(index, encode(dict(files=files, links=links, latest=latest, source=source, pin=pin)))
            return pin

    def send(self, vault, item):
        record = read(item)
        pin = verify_record(record)
        sources = record['sources']
        paths = {object_id(h): (self.content/safe(name), n) for name, (h, n) in sources['inputs'].items()}
        paths.update((object_id(h), (self.objects/h, n)) for h, n in sources['files'].values())
        dest = vault/'objects'
        dest.mkdir(exist_ok=True)
        if dest.is_symlink():
            raise ValueError('Invalid object directory')
        cache = self.state/'verified.json'
        verified = read(cache) if cache.exists() else {}
        with os.scandir(dest) as entries:
            known = {e.name: e.stat() for e in entries if e.is_file(follow_symlinks=False)}
        def stamp(h):
            return [known[h].st_mtime_ns, known[h].st_size]

        def upload(row):
            h, (src, size) = row
            if h not in known or known[h].st_size != size or verified.get(h) != stamp(h):
                install(src, dest/h, h, size)
                known[h] = (dest/h).stat()
        with ThreadPoolExecutor(5) as pool:
            list(pool.map(upload, paths.items()))
        atomic(cache, encode({h:stamp(h) for h in paths}))
        target = vault/'snapshots'/(sha(encode(pin))+'.json')
        if target.is_symlink() or target.parent.is_symlink() or (vault/'history').is_symlink():
            raise ValueError('Unsafe snapshot path')
        if not target.exists():
            atomic(target, encode(record))
        if read(target) != record:
            raise ValueError('Snapshot readback failed')
        history = vault/'history'/item.name
        if not history.exists():
            atomic(history, encode(pin))
        if history.is_symlink() or read(history) != pin:
            raise ValueError('History readback failed')
        atomic(vault/'current.json', encode(pin))
        if read(vault/'current.json') != pin:
            raise ValueError('Pointer verification failed')
        item.unlink()

    def sync(self):
        status = self.state/'status.json'
        with exclusive(self.state/'sync.lock', wait=False):
            info = read(status) if status.exists() else {}
            try:
                self.capture()
                vault = self.remote()
                for item in sorted(self.pending.glob('*.json')):
                    self.send(vault, item)
                    info['last'] = int(time.time())
                if time.time()-info.get('drill', 0) >= 30*86400:
                    with tempfile.TemporaryDirectory(dir=self.state) as tmp:
                        restore(vault, read(vault/'current.json'), Path(tmp))
                    info['drill'] = int(time.time())
                info.pop('error', None)
            except Exception as exc:
                info['error'] = str(exc)
                raise
            finally:
                atomic(status, encode(info))


def verify_record(record):
    pin = validate(record['pin'])
    if (sha(encode(record['game'])) != pin['game'] or sha(encode(record['sources'])) != pin['source']):
        raise ValueError('Snapshot checksum mismatch')
    return pin


def restore(vault, pin, home, game_only=False):
    """Use a fresh destination for full recovery. Never change a live project."""
    target = home/'world-assets'/validate(pin)['game']
    snapshot = vault/'snapshots'/(sha(encode(pin))+'.json')
    if snapshot.is_symlink() or snapshot.parent.is_symlink() or target.parent.is_symlink():
        raise ValueError('Unsafe restore path')
    record = read(snapshot)
    if verify_record(record) != pin:
        raise ValueError('Snapshot does not match the requested pin')
    objects = vault/'objects'
    if objects.is_symlink():
        raise ValueError('Invalid object directory')
    materialize(record['game'], objects, target)
    if game_only:
        return target
    source = record['sources']
    if (home/'world-edit').exists() or (home/'world-previews').exists():
        raise FileExistsError('Restore the project into a new directory')
    inputs = source['inputs']
    content = home/'world-assets'/sha(encode(inputs))
    materialize(inputs, objects, content)
    with tempfile.TemporaryDirectory(dir=home) as tmp:
        stage = Path(tmp)/'restore'
        materialize(source['files'], objects, stage)
        for key, rel in source['links'].items():
            if (not key.startswith('previews/preview-') or key.split('/', 2)[-1] != rel
                    or (stage/key).parent.resolve() != (stage/key).parent):
                raise ValueError('Invalid link mapping')
            p = stage/safe(key)
            p.parent.mkdir(parents=True, exist_ok=True)
            src = content/safe(rel)
            if not src.exists():
                raise ValueError('Missing inherited path')
            p.symlink_to(src, target_is_directory=src.is_dir())
        latest = safe(source['latest'])
        if '/' in latest or not latest.startswith('preview-') or not (stage/'previews'/latest).is_dir():
            raise ValueError('Missing active preview')
        (stage/'previews/latest').symlink_to(latest)
        for part, dest in [('project','world-edit'), ('previews','world-previews')]:
            (home/dest).mkdir()
            (stage/part).rename(home/dest/'Xardas')
    atomic(home/'world-state/input.json', encode(inputs))
    return target
