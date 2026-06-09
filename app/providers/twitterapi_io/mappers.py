from pydantic import AliasChoices, AliasPath, BaseModel, Field, field_validator

from app.domain.models import Account, Tweet


class _AccountPayload(BaseModel):
    id: str = ""
    username: str = Field(
        default="",
        validation_alias=AliasChoices("userName", "screen_name", "username"),
    )
    name: str = ""
    description: str | None = None
    followers: int = Field(
        default=0, validation_alias=AliasChoices("followers", "followers_count")
    )
    following: int = Field(
        default=0, validation_alias=AliasChoices("following", "following_count")
    )
    tweet_count: int = Field(
        default=0,
        validation_alias=AliasChoices("statusesCount", "statuses_count"),
    )
    is_verified: bool = Field(
        default=False,
        validation_alias=AliasChoices("isBlueVerified", "is_verified"),
    )
    profile_picture: str | None = Field(
        default=None,
        validation_alias=AliasChoices("profilePicture", "profile_image_url_https"),
    )
    created_at: str | None = Field(
        default=None,
        validation_alias=AliasChoices("createdAt", "created_at"),
    )

    @field_validator("followers", "following", "tweet_count", mode="before")
    @classmethod
    def _none_to_zero(cls, value):
        return 0 if value is None else value


class _TweetPayload(BaseModel):
    id: str = ""
    text: str = ""
    author_username: str = Field(
        default="",
        validation_alias=AliasChoices(
            AliasPath("author", "userName"),
            AliasPath("author", "screen_name"),
        ),
    )
    author_id: str = Field(default="", validation_alias=AliasPath("author", "id"))
    created_at: str | None = Field(
        default=None,
        validation_alias=AliasChoices("createdAt", "created_at"),
    )
    retweet_count: int = Field(default=0, validation_alias=AliasChoices("retweetCount"))
    reply_count: int = Field(default=0, validation_alias=AliasChoices("replyCount"))
    like_count: int = Field(default=0, validation_alias=AliasChoices("likeCount"))
    quote_count: int = Field(default=0, validation_alias=AliasChoices("quoteCount"))
    view_count: int = Field(default=0, validation_alias=AliasChoices("viewCount"))
    is_reply: bool = Field(default=False, validation_alias=AliasChoices("isReply"))
    in_reply_to_id: str | None = Field(
        default=None,
        validation_alias=AliasChoices("inReplyToId", "in_reply_to_status_id_str"),
    )
    conversation_id: str | None = Field(
        default=None,
        validation_alias=AliasChoices("conversationId", "conversation_id"),
    )
    lang: str | None = None

    @field_validator(
        "retweet_count",
        "reply_count",
        "like_count",
        "quote_count",
        "view_count",
        mode="before",
    )
    @classmethod
    def _none_counts_to_zero(cls, value):
        return 0 if value is None else value


def map_account(data: dict) -> Account:
    payload = _AccountPayload.model_validate(data)
    return Account.model_validate(payload.model_dump())


def map_tweet(data: dict) -> Tweet:
    payload = _TweetPayload.model_validate(data)
    return Tweet.model_validate(payload.model_dump())
