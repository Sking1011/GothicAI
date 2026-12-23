"""Local mailbox for the Blender world editor. Also the Codex command-line client."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile
import time


def write_json(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False), encoding='utf-8')
    tmp.replace(path)


class Mailbox:
    """One editor per project, one command per main-thread tick."""

    def __init__(self, project):
        self.folder = project/'.codex-live'
        self.folder.mkdir(mode=0o700, exist_ok=True)
        if self.folder.is_symlink():
            raise ValueError('Live directory cannot be a symbolic link')
        fd = os.open(self.folder/'session', os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        self.lock = os.fdopen(fd, 'r+')
        if os.fstat(fd).st_nlink != 1:
            raise ValueError('Expected a private session file')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.lock.close()
            raise RuntimeError(f'Another live editor already owns {project}') from None
        self.session = secrets.token_hex(16)
        self.lock.seek(0)
        self.lock.truncate()
        self.lock.write(self.session)
        self.lock.flush()

    def poll(self, handle):
        for folder in self.folder.glob(self.session+'-*'):
            request = folder/'request.json'
            if not request.is_file() or folder.is_symlink() or request.is_symlink():
                continue
            try:
                claimed = folder/'claimed.json'
                request.rename(claimed)
                try:
                    if claimed.stat().st_size > 8*1024*1024:
                        raise ValueError('Command exceeds 8 MiB')
                    data = json.loads(claimed.read_text(encoding='utf-8'))
                    if not time.monotonic() < data['until']:
                        raise ValueError('Command expired')
                    reply = handle(data['action'], data['body'])
                except Exception as exc:
                    reply = {'error': str(exc) or type(exc).__name__}
                write_json(folder/'reply.json', reply)
            except FileNotFoundError:
                # The client may have exited while Blender was busy.
                pass
            break


def call(project, action, body=None):
    folder = Path(project).expanduser()/'.codex-live'
    if not (folder/'session').is_file():
        raise RuntimeError('No live editor. Start the project with --live.')
    with (folder/'session').open() as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            session = lock.read()
        else:
            raise RuntimeError('No live editor. Start the project with --live.')
    if len(session) != 32 or not all(c in '0123456789abcdef' for c in session):
        raise RuntimeError('Editor is starting. Retry after the scene opens.')
    with tempfile.TemporaryDirectory(prefix=session+'-', dir=folder) as directory:
        path = Path(directory)
        until = time.monotonic()+5.
        write_json(path/'request.json', dict(action=action, body=body, until=until))
        while time.monotonic() < until+5.:
            if (path/'reply.json').is_file():
                reply = json.loads((path/'reply.json').read_text(encoding='utf-8'))
                if 'error' in reply:
                    raise RuntimeError(reply['error'])
                return reply
            time.sleep(.04)
        raise RuntimeError('No reply. Inspect the live scene before retrying an edit.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('project', type=Path, nargs='?', default=Path.home()/'.local/share/gothic-ai/world-edit/Xardas')
    cli.add_argument('action', choices=('status', 'inspect', 'mesh', 'edit'),
                     help='edit takes a JSON object on stdin')
    args = cli.parse_args()
    try:
        body = json.load(sys.stdin) if args.action == 'edit' else None
        print(json.dumps(call(args.project, args.action, body), ensure_ascii=False))
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
