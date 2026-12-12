#!/usr/bin/env python3
"""PocketShare: authenticated LAN file sharing server."""
from __future__ import annotations
import hmac, os, re, secrets, tempfile
from pathlib import Path
from threading import RLock
from flask import Flask, jsonify, request, send_file, abort, render_template
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get('POCKETSHARE_DATA_DIR', BASE_DIR / 'shared')).expanduser().resolve()
TOKEN_FILE = Path(os.environ.get('POCKETSHARE_TOKEN_FILE', BASE_DIR / '.access_token')).expanduser()
MAX_MB = max(1, int(os.environ.get('POCKETSHARE_MAX_UPLOAD_MB', '512')))
MAX_BYTES = MAX_MB * 1024 * 1024
LOCK = RLock()

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = MAX_BYTES + 1024 * 1024
DATA_DIR.mkdir(parents=True, exist_ok=True)


def get_token() -> str:
    token = os.environ.get('POCKETSHARE_TOKEN', '').strip()
    if token:
        return token
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not TOKEN_FILE.exists():
        value = secrets.token_urlsafe(32)
        fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w') as f:
            f.write(value + '\n')
    try:
        os.chmod(TOKEN_FILE, 0o600)
    except OSError:
        pass
    return TOKEN_FILE.read_text(encoding='utf-8').strip()

TOKEN = get_token()


def authorized() -> bool:
    supplied = request.headers.get('X-Access-Token', '')
    return bool(TOKEN) and hmac.compare_digest(supplied.encode(), TOKEN.encode())


def require_auth():
    if not authorized():
        return jsonify(error='Unauthorized. Enter your PocketShare access token.'), 401
    return None


def safe_file(name: str) -> Path | None:
    # Only direct children of the shared directory are addressable.
    if not name or name in {'.', '..'} or '/' in name or '\\' in name or '\x00' in name:
        return None
    candidate = DATA_DIR / name
    try:
        if candidate.parent.resolve() != DATA_DIR:
            return None
    except OSError:
        return None
    return candidate


def file_info(path: Path):
    st = path.stat(follow_symlinks=False)
    return {'name': path.name, 'size': st.st_size, 'modified': int(st.st_mtime)}


@app.after_request
def security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Referrer-Policy'] = 'no-referrer'
    response.headers['Content-Security-Policy'] = "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'"
    response.headers['Cache-Control'] = 'no-store'
    return response


@app.get('/')
def index():
    return render_template('index.html')


@app.get('/api/health')
def health():
    return jsonify(status='ok', app='PocketShare', max_upload_mb=MAX_MB)


@app.get('/api/files')
def list_files():
    denied = require_auth()
    if denied: return denied
    items = []
    with LOCK:
        for p in DATA_DIR.iterdir():
            try:
                if p.is_file() and not p.is_symlink():
                    items.append(file_info(p))
            except OSError:
                continue
    items.sort(key=lambda x: x['name'].lower())
    return jsonify(files=items, count=len(items))


@app.post('/api/upload')
def upload():
    denied = require_auth()
    if denied: return denied
    if 'file' not in request.files:
        return jsonify(error='No file field provided.'), 400
    incoming = request.files['file']
    original = incoming.filename or ''
    name = secure_filename(original)
    if not name or name in {'.', '..'}:
        return jsonify(error='Invalid filename.'), 400
    # Avoid silent overwrite; allocate a unique name while holding the lock.
    with LOCK:
        target = DATA_DIR / name
        stem, suffix = os.path.splitext(name)
        counter = 1
        while target.exists() or target.is_symlink():
            target = DATA_DIR / f'{stem}_{counter}{suffix}'
            counter += 1
        tmp_name = None
        try:
            fd, tmp_name = tempfile.mkstemp(prefix='.upload-', dir=DATA_DIR)
            total = 0
            with os.fdopen(fd, 'wb') as out:
                while True:
                    chunk = incoming.stream.read(1024 * 1024)
                    if not chunk: break
                    total += len(chunk)
                    if total > MAX_BYTES:
                        raise ValueError('File exceeds configured upload limit.')
                    out.write(chunk)
                out.flush()
                os.fsync(out.fileno())
            os.replace(tmp_name, target)
            return jsonify(message='Upload complete.', file=file_info(target)), 201
        except ValueError as exc:
            return jsonify(error=str(exc)), 413
        except OSError:
            app.logger.exception('Upload failed')
            return jsonify(error='Could not save uploaded file.'), 500
        finally:
            if tmp_name and os.path.exists(tmp_name):
                try: os.unlink(tmp_name)
                except OSError: pass


@app.get('/api/download/<path:name>')
def download(name):
    denied = require_auth()
    if denied: return denied
    path = safe_file(name)
    if path is None or not path.is_file() or path.is_symlink():
        abort(404)
    return send_file(path, as_attachment=True, download_name=path.name, conditional=True)


@app.delete('/api/files/<path:name>')
def delete(name):
    denied = require_auth()
    if denied: return denied
    path = safe_file(name)
    if path is None:
        abort(404)
    with LOCK:
        try:
            if path.is_symlink() or not path.is_file(): abort(404)
            path.unlink()
        except FileNotFoundError:
            abort(404)
    return jsonify(message='File deleted.', name=name)


@app.errorhandler(413)
def too_large(_error):
    return jsonify(error=f'Upload too large. Limit is {MAX_MB} MB.'), 413


@app.errorhandler(404)
def not_found(_error):
    return jsonify(error='Not found.'), 404


if __name__ == '__main__':
    from waitress import serve
    host = os.environ.get('POCKETSHARE_HOST', '0.0.0.0')
    port = int(os.environ.get('POCKETSHARE_PORT', '8765'))
    print(f'PocketShare listening on {host}:{port}; shared folder: {DATA_DIR}')
    print(f'Access token: {TOKEN}')
    print('Keep this token private. Use only on a trusted local network.')
    serve(app, host=host, port=port, threads=8)
