from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from app.domain.entities.client import Client
from app.domain.entities.invite import InviteStatus
from app.domain.entities.user import User
from app.domain.exceptions import InvalidInviteError
from app.domain.repositories.client_repository import ClientRepository
from app.domain.repositories.invite_repository import InviteRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.value_objects.money import Money
from app.domain.value_objects.role import Role


@dataclass(frozen=True)
class OnboardingSubmission:
    invite_token: str
    telegram_id: int
    display_name: str
    phone: str
    email: str


class CompleteOnboarding:
    """Turns an invited Telegram contact into an active client linked to the inviting admin."""

    def __init__(
        self,
        invite_repository: InviteRepository,
        user_repository: UserRepository,
        client_repository: ClientRepository,
    ) -> None:
        self._invites = invite_repository
        self._users = user_repository
        self._clients = client_repository

    def execute(self, submission: OnboardingSubmission) -> Client:
        invite = self._invites.get_by_token(submission.invite_token)
        if invite is None or invite.status is not InviteStatus.PENDING:
            raise InvalidInviteError("This invite link is invalid or has already been used.")

        user = self._users.get_by_telegram_id(submission.telegram_id)
        if user is None:
            user = User(
                id=None,
                telegram_id=submission.telegram_id,
                role=Role.CLIENT,
                display_name=submission.display_name,
                email=submission.email,
                phone=submission.phone,
            )
        else:
            user.email = submission.email
            user.phone = submission.phone
        user = self._users.save(user)

        client = self._clients.save(
            Client(
                id=None,
                user_id=user.id,
                admin_id=invite.admin_id,
                balance=Money.zero(),
                fee=Money.zero(),
                fee_paid=False,
            )
        )

        invite.mark_used(datetime.now(timezone.utc))
        self._invites.save(invite)

        return client
