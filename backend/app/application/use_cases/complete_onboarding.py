from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from app.domain.entities.client import Client
from app.domain.entities.invite import Invite, InviteStatus
from app.domain.entities.user import User
from app.domain.exceptions import InvalidInviteError
from app.domain.repositories.client_repository import ClientRepository
from app.domain.repositories.invite_repository import InviteRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.value_objects.money import Money
from app.domain.value_objects.role import Role


@dataclass(frozen=True)
class InviteClaim:
    invite_token: str
    telegram_id: int
    display_name: str
    email: str


class ClaimInvite:
    """The invitee opens the Mini App and gives their email; phone confirmation is still pending."""

    def __init__(self, invite_repository: InviteRepository) -> None:
        self._invites = invite_repository

    def execute(self, claim: InviteClaim) -> Invite:
        invite = self._invites.get_by_token(claim.invite_token)
        if invite is None or invite.status is not InviteStatus.PENDING:
            raise InvalidInviteError("This invite link is invalid or has already been used.")

        invite.claim(claim.telegram_id, claim.display_name, claim.email)
        return self._invites.save(invite)


@dataclass(frozen=True)
class PhoneConfirmation:
    telegram_id: int
    phone: str


class ConfirmPhoneAndActivateClient:
    """Called only from the Telegram bot webhook once the invitee's own contact message arrives.

    This is the sole path that creates the client record — without it, nobody can use the app.
    """

    def __init__(
        self,
        invite_repository: InviteRepository,
        user_repository: UserRepository,
        client_repository: ClientRepository,
    ) -> None:
        self._invites = invite_repository
        self._users = user_repository
        self._clients = client_repository

    def execute(self, confirmation: PhoneConfirmation) -> Client | None:
        invite = self._find_claimed_invite(confirmation.telegram_id)
        if invite is None:
            return None

        user = self._users.get_by_telegram_id(confirmation.telegram_id)
        if user is None:
            user = User(
                id=None,
                telegram_id=confirmation.telegram_id,
                role=Role.CLIENT,
                display_name=invite.display_name or f"User {confirmation.telegram_id}",
                email=invite.email,
                phone=confirmation.phone,
            )
        else:
            user.email = invite.email
            user.phone = confirmation.phone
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

    def _find_claimed_invite(self, telegram_id: int) -> Invite | None:
        invite = self._invites.get_by_telegram_id_and_status(telegram_id, InviteStatus.CLAIMED)
        return invite
