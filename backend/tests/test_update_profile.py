from __future__ import annotations

from app.application.use_cases.update_profile import UpdateProfile
from app.domain.entities.user import User
from app.domain.value_objects.role import Role
from tests.fakes import InMemoryUserRepository


def test_update_profile_changes_display_name_email_and_phone() -> None:
    users = InMemoryUserRepository()
    user = users.save(User(id=None, telegram_id=1, role=Role.CLIENT, display_name="Old Name", email=None, phone=None))

    updated = UpdateProfile(users).execute(user.id, "New Name", "new@example.com", "+1555")

    assert updated.display_name == "New Name"
    assert updated.email == "new@example.com"
    assert updated.phone == "+1555"
    assert users.get_by_id(user.id).display_name == "New Name"
