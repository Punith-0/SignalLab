"""Production entrypoint: configure the exact public hostname before importing."""
import os

from server import create_app, load_dotenv, ROOT

load_dotenv(ROOT / '.env')
host = os.environ.get('SIGNALLAB_PUBLIC_HOST', '').strip()
if not host or '://' in host or '/' in host or ':' in host:
    raise RuntimeError('Set SIGNALLAB_PUBLIC_HOST to your exact public hostname (no scheme or path).')

application = create_app({
    'HOST': host,
    'TRUSTED_HOSTS': [host],
    'DEMO_MODE': False,
    'COOKIE_SECURE': True,
    'PYTHONANYWHERE_PROXY': host.lower().endswith('.pythonanywhere.com'),
})
