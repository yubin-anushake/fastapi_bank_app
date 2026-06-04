from db.redis import redis_client


def blacklist_token(token: str, expire_seconds: int):

    redis_client.setex(
        token,
        expire_seconds,
        "blacklisted"
    )

def is_blacklisted(token: str):

    return redis_client.exists(token) == 1