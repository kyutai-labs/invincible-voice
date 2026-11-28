import datetime as dt
import uuid

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.routes.user import get_current_user
from backend.storage import UserData
from backend.typing import Conversation, SpeakerMessage, UserSettings


@pytest.mark.parametrize("conversation_id", [-1, 3])
def test_delete_conversation_with_out_of_range_index_returns_404(
    conversation_id: int,
) -> None:
    start = dt.datetime(2026, 9, 7, 10, 0, tzinfo=dt.timezone.utc)
    conversations = [
        Conversation(
            messages=[SpeakerMessage(speaker="speaker", content=content)],
            start_time=start + dt.timedelta(days=i),
        )
        for i, content in enumerate(["oldest", "middle", "newest"])
    ]
    user = UserData(
        user_id=uuid.uuid4(),
        email="user@example.com",
        hashed_password="hashed-password",
        google_sub=None,
        user_settings=UserSettings(
            name="Ada", prompt="", additional_keywords=[], friends=[]
        ),
        conversations=list(conversations),
    )
    app.dependency_overrides[get_current_user] = lambda: user
    try:
        # No context manager: we don't want the lifespan (redis metrics) to start.
        response = TestClient(app).delete(f"/v1/user/conversations/{conversation_id}")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 404
    assert user.conversations == conversations
