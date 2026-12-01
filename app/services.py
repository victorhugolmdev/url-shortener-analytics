from collections import Counter
import secrets
import string
from sqlalchemy.orm import Session
from app.models import Link

ALPHABET = string.ascii_letters + string.digits


def generate_short_code(db: Session, length: int = 6) -> str:
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(length))
        exists = db.query(Link).filter(Link.code == code).first()
        if not exists:
            return code


def build_link_stats(link: Link) -> dict:
    clicks_by_day: Counter[str] = Counter()
    referrers: Counter[str] = Counter()

    for event in link.clicks:
        day_key = event.clicked_at.strftime("%Y-%m-%d")
        clicks_by_day[day_key] += 1

        source_key = event.referrer.strip() if event.referrer and event.referrer.strip() else "Direto"
        referrers[source_key] += 1

    ordered_days = dict(sorted(clicks_by_day.items()))
    ordered_referrers = dict(referrers.most_common(10))

    return {
        "code": link.code,
        "original_url": link.original_url,
        "total_clicks": link.total_clicks,
        "created_at": link.created_at,
        "clicks_by_day": ordered_days,
        "top_referrers": ordered_referrers,
        "recent_clicks": link.clicks[:20],
    }