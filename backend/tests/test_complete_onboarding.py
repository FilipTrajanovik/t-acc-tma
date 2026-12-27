import pytest

from app.application.use_cases.complete_onboarding import CompleteOnboarding, OnboardingSubmission
from app.domain.entities.invite import Invite, InviteStatus
from app.domain.exceptions import InvalidInviteError
from tests.fakes import InMemoryClientRepository, InMemoryInviteRepository, InMemoryUserRepository


def _submission(token: str) -> OnboardingSubmission:
    return OnboardingSubmission(
        invite_token=token,
        telegram_id=999,
        display_name="Jane Doe",
        phone="+389700000000",
        email="jane@example.com",
    )


def test_onboarding_creates_client_linked_to_inviting_admin():
    invites = InMemoryInviteRepository()
    invite = invites.save(Invite(id=None, token="abc", admin_id=42, status=InviteStatus.PENDING))
    users = InMemoryUserRepository()
    clients = InMemoryClientRepository()
    use_case = CompleteOnboarding(invites, users, clients)

    client = use_case.execute(_submission(invite.token))

    assert client.admin_id == 42
    assert clients.get_by_id(client.id) is not None
    assert invites.get_by_token("abc").status is InviteStatus.USED


def test_onboarding_rejects_reused_invite():
    invites = InMemoryInviteRepository()
    invite = invites.save(Invite(id=None, token="abc", admin_id=42, status=InviteStatus.PENDING))
    use_case = CompleteOnboarding(invites, InMemoryUserRepository(), InMemoryClientRepository())
    use_case.execute(_submission(invite.token))

    with pytest.raises(InvalidInviteError):
        use_case.execute(_submission(invite.token))
