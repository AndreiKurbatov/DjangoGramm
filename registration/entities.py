from dataclasses import dataclass
from typing import Optional

from django.contrib.auth.models import User


@dataclass(frozen=True)
class ActivationResult:
    ok: bool
    user: Optional[User] = None
    error: Optional[str] = None