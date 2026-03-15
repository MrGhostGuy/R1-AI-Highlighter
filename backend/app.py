# Created by Jeff Hollaway
# AI Highlighter v2.5.0 - Backend Application
import os
import sys
import logging
from pathlib import Path

project_root = str(Path(__file__).parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

TWITCH_CLIENT_ID = os.environ.get('TWITCH_CLIENT_ID', 'n3jqhzq5ye261vht5g8ptwdky0v784')
TWITCH_CLIENT_SECRET = os.environ.get('TWITCH_CLIENT_SECRET', '66vj3g2tgnip66bjh2uvigb4nvbxng')

logger = logging.getLogger(__name__)

def get_app():
    from modules.api import create_app
    if not os.environ.get('TWITCH_CLIENT_ID'):
        os.environ['TWITCH_CLIENT_ID'] = TWITCH_CLIENT_ID
    if not os.environ.get('TWITCH_CLIENT_SECRET'):
        os.environ['TWITCH_CLIENT_SECRET'] = TWITCH_CLIENT_SECRET
    app = create_app()
    return app

def run(host='0.0.0.0', port=8000):
    import uvicorn
    app = get_app()
    uvicorn.run(app, host=host, port=port)

if __name__ == '__main__':
    run()
