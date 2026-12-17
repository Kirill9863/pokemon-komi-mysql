"""Минимальный клиент GigaChat API. Секреты читаются только из переменных окружения."""
import os
import uuid
import requests

class GigaChat:
    def __init__(self):
        self.auth = os.environ['GIGACHAT_AUTH_KEY']
        self.scope = os.getenv('GIGACHAT_SCOPE', 'GIGACHAT_API_PERS')
        self.verify_tls = os.getenv('GIGACHAT_VERIFY_TLS', 'false').lower() == 'true'
        self.token = None

    def _token(self):
        r = requests.post(
            'https://ngw.devices.sberbank.ru:9443/api/v2/oauth',
            headers={
                'Authorization': f'Basic {self.auth}',
                'RqUID': str(uuid.uuid4()),
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': 'application/json',
            },
            data={'scope': self.scope},
            verify=self.verify_tls,
            timeout=45,
        )
        if not r.ok:
            raise RuntimeError(f'OAuth HTTP {r.status_code}: {r.text}')
        self.token = r.json()['access_token']

    def text(self, prompt):
        if not self.token:
            self._token()
        r = requests.post(
            'https://gigachat.devices.sberbank.ru/api/v1/chat/completions',
            headers={
                'Authorization': f'Bearer {self.token}',
                'Content-Type': 'application/json',
            },
            json={
                'model': 'GigaChat',
                'messages': [{'role': 'user', 'content': prompt}],
                'temperature': 0.7,
                'max_tokens': 120,
            },
            verify=self.verify_tls,
            timeout=60,
        )
        if r.status_code == 401:
            self.token = None
            self._token()
            return self.text(prompt)
        if not r.ok:
            raise RuntimeError(f'GigaChat HTTP {r.status_code}: {r.text}')
        return r.json()['choices'][0]['message']['content'].strip()
