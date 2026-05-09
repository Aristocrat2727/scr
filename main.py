import os
import time
import requests
import threading
import feedparser
from flask import Flask

URLS = os.environ['URLS'].split(',')
TOKEN = os.environ['TOKEN']
CHAT = os.environ['CHAT']

last_ids = set()
app = Flask(__name__)

def send(text):
    requests.post(f'https://api.telegram.org/bot{TOKEN}/sendMessage', json={'chat_id': CHAT, 'text': text})

def check():
    global last_ids
    for url in URLS:
        feed = feedparser.parse(url.strip())
        for entry in feed.entries[:5]:
            if entry.id in last_ids:
                continue
            if 'testflight.apple.com/join/' in entry.description:
                send(f'Link from {url}:\n{entry.link}')
            last_ids.add(entry.id)
    last_ids = set(list(last_ids)[-50:])

def loop():
    while True:
        try:
            check()
        except:
            pass
        time.sleep(10)

@app.route('/')
def health():
    return 'ok'

if __name__ == '__main__':
    threading.Thread(target=loop, daemon=True).start()
    app.run(host='0.0.0.0', port=8080)
