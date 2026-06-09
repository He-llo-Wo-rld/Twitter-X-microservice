from app.domain.models import Account, Tweet


def map_account(data: dict) -> Account:
    return Account(
        id=data.get("id", ""),
        username=data.get("userName") or data.get("screen_name") or "",
        name=data.get("name", ""),
        description=data.get("description"),
        followers=data.get("followers") or data.get("followers_count") or 0,
        following=data.get("following") or data.get("following_count") or 0,
        tweet_count=data.get("statusesCount") or data.get("statuses_count") or 0,
        is_verified=bool(data.get("isBlueVerified")),
        profile_picture=(
            data.get("profilePicture") or data.get("profile_image_url_https")
        ),
        created_at=data.get("createdAt") or data.get("created_at"),
    )


def map_tweet(data: dict) -> Tweet:
    author = data.get("author") or {}
    return Tweet(
        id=data.get("id", ""),
        text=data.get("text", ""),
        author_username=author.get("userName", ""),
        author_id=author.get("id", ""),
        created_at=data.get("createdAt"),
        retweet_count=data.get("retweetCount") or 0,
        reply_count=data.get("replyCount") or 0,
        like_count=data.get("likeCount") or 0,
        quote_count=data.get("quoteCount") or 0,
        view_count=data.get("viewCount") or 0,
        is_reply=bool(data.get("isReply")),
        in_reply_to_id=data.get("inReplyToId"),
        conversation_id=data.get("conversationId"),
        lang=data.get("lang"),
    )
