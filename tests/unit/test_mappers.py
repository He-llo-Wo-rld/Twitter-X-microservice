from app.providers.twitterapi_io.mappers import map_account, map_tweet


def test_map_account_full():
    raw = {
        "id": "44196397",
        "userName": "elonmusk",
        "name": "Elon Musk",
        "description": "CEO of Tesla",
        "followers": 200_000_000,
        "following": 500,
        "statusesCount": 50_000,
        "isBlueVerified": True,
        "profilePicture": "https://example.com/pic.jpg",
        "createdAt": "2009-06-02T20:12:29.000Z",
    }
    account = map_account(raw)
    assert account.id == "44196397"
    assert account.username == "elonmusk"
    assert account.name == "Elon Musk"
    assert account.followers == 200_000_000
    assert account.is_verified is True
    assert account.profile_picture == "https://example.com/pic.jpg"


def test_map_account_missing_optional_fields():
    raw = {"id": "1", "userName": "test", "name": "Test"}
    account = map_account(raw)
    assert account.description is None
    assert account.followers is None
    assert account.following is None
    assert account.is_verified is False


def test_map_account_null_numeric_fields():
    raw = {
        "id": "1",
        "userName": "x",
        "name": "X",
        "followers": None,
        "following": None,
    }
    account = map_account(raw)
    assert account.followers is None
    assert account.following is None


def test_map_account_search_schema():
    raw = {
        "id": "11348282",
        "screen_name": "NASA",
        "username": None,
        "name": "NASA",
        "followers_count": 92_104_032,
        "following_count": 119,
        "statuses_count": 74_072,
        "isBlueVerified": True,
        "profile_image_url_https": "https://example.com/nasa.jpg",
        "created_at": "Wed Dec 19 20:20:32 +0000 2007",
    }
    account = map_account(raw)
    assert account.username == "NASA"
    assert account.followers == 92_104_032
    assert account.following == 119
    assert account.tweet_count == 74_072
    assert account.is_verified is True
    assert account.profile_picture == "https://example.com/nasa.jpg"
    assert account.created_at == "Wed Dec 19 20:20:32 +0000 2007"


def test_map_tweet_full():
    raw = {
        "id": "1846987139428634858",
        "text": "Hello world!",
        "author": {"id": "44196397", "userName": "elonmusk"},
        "createdAt": "2024-10-17T20:00:00.000Z",
        "retweetCount": 1000,
        "replyCount": 500,
        "likeCount": 50_000,
        "quoteCount": 200,
        "viewCount": 5_000_000,
        "isReply": False,
        "lang": "en",
    }
    tweet = map_tweet(raw)
    assert tweet.id == "1846987139428634858"
    assert tweet.text == "Hello world!"
    assert tweet.author_username == "elonmusk"
    assert tweet.author_id == "44196397"
    assert tweet.like_count == 50_000
    assert tweet.is_reply is False
    assert tweet.lang == "en"


def test_map_tweet_reply():
    raw = {
        "id": "999",
        "text": "@user great point",
        "author": {"id": "123", "userName": "someone"},
        "isReply": True,
        "inReplyToId": "888",
        "conversationId": "777",
    }
    tweet = map_tweet(raw)
    assert tweet.is_reply is True
    assert tweet.in_reply_to_id == "888"
    assert tweet.conversation_id == "777"


def test_map_tweet_null_author():
    raw = {"id": "1", "text": "test", "author": None}
    tweet = map_tweet(raw)
    assert tweet.author_username == ""
    assert tweet.author_id == ""
