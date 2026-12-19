"""Observe database visibility at the ASGI response boundary, not after cleanup."""
import uuid
from fastapi.testclient import TestClient
from sqlalchemy import select, func
from app.main import create_app
from app.config import Settings
from app.db import User, connect


def test_committed_before_success_response():
    email = f'commit-{uuid.uuid4()}@example.test'
    engine, _ = connect(Settings().database_url)
    observed = []
    app = create_app()

    async def observe(scope, receive, send):
        async def checked_send(message):
            if scope['type'] == 'http' and message['type'] == 'http.response.start' and message['status'] == 201:
                with engine.connect() as conn:
                    observed.append(conn.scalar(select(func.count()).select_from(User).where(User.email == email)))
            await send(message)
        await app(scope, receive, checked_send)

    with TestClient(observe) as client:
        result = client.post('/api/v1/auth/register', json={'email': email, 'password': 'Synthetic-commit-test-123'})
        assert result.status_code == 201
    engine.dispose()
    assert observed == [1], 'Success was sent before the transaction became visible on another connection'
