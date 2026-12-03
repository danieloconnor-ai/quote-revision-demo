"""A fictional contractor's quote acceptance policy."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Quote:
    revision: int
    amount_pence: int


def review_acceptance(current: Quote, submitted: Quote) -> str:
    if submitted != current:
        return "Hold for office review"
    return "Ready to book"


if __name__ == "__main__":
    current = Quote(2, 125000)
    for submitted in [Quote(1, 110000), current]:
        print(f"Accepted revision {submitted.revision}: {review_acceptance(current, submitted)}")
