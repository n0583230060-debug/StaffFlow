"""An Israeli identity number (12). Personal data: it never shows when the object is printed."""

import re
from dataclasses import dataclass, field
from typing import Self

from app.domain.errors import AppError, ErrorCode, ErrorKind

LENGTH = 9
_DIGITS = re.compile(rf"[0-9]{{1,{LENGTH}}}")
_FULL = re.compile(rf"[0-9]{{{LENGTH}}}")


def _check_digit_is_right(digits: str) -> bool:
    total = 0
    for i, digit in enumerate(digits):
        # every second digit counts twice, and a two-digit result is the sum of its digits
        n = int(digit) * (1 + i % 2)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


@dataclass(frozen=True)
class IdentityNumber:
    """Always valid. Text that a person typed goes through parse."""

    value: str = field(repr=False)

    def __post_init__(self) -> None:
        # nine zeros pass the check digit, but no one has that number
        if (
            not _FULL.fullmatch(self.value)
            or not int(self.value)
            or not _check_digit_is_right(self.value)
        ):
            raise AppError(ErrorCode.IDENTITY_NUMBER_INVALID, ErrorKind.VALIDATION)

    @classmethod
    def parse(cls, text: str) -> Self:
        """Adds the missing zeros on the left."""
        digits = text.strip()
        return cls(digits.zfill(LENGTH) if _DIGITS.fullmatch(digits) else "")
