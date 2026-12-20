from app.core.http import HttpClient


class TwitterApiIoClient:
    BASE_URL = "https://api.twitterapi.io"

    def __init__(self, api_key: str, *, base_url: str | None = None) -> None:
        self._http = HttpClient(api_key=api_key, base_url=base_url or self.BASE_URL)

    async def get_user_info(self, username: str) -> dict:
        return await self._http.get("/twitter/user/info", params={"userName": username})

    async def search_users(self, query: str, cursor: str = "") -> dict:
        params: dict = {"query": query}
        if cursor:
            params["cursor"] = cursor
        return await self._http.get("/twitter/user/search", params=params)

    async def get_user_last_tweets(
        self, username: str, include_replies: bool = True, cursor: str = ""
    ) -> dict:
        params: dict = {
            "userName": username,
            "includeReplies": str(include_replies).lower(),
        }
        if cursor:
            params["cursor"] = cursor
        data = await self._http.get("/twitter/user/last_tweets", params=params)
        inner = data.get("data") or {}
        return {
            "tweets": inner.get("tweets") or [],
            "has_next_page": data.get("has_next_page", False),
            "next_cursor": data.get("next_cursor") or "",
        }

    async def get_tweets_by_ids(self, tweet_ids: list[str]) -> dict:
        return await self._http.get(
            "/twitter/tweets", params={"tweet_ids": ",".join(tweet_ids)}
        )

    async def advanced_search(
        self, query: str, query_type: str = "Latest", cursor: str = ""
    ) -> dict:
        params: dict = {"query": query, "queryType": query_type}
        if cursor:
            params["cursor"] = cursor
        return await self._http.get("/twitter/tweet/advanced_search", params=params)

    async def get_tweet_replies(self, tweet_id: str, cursor: str = "") -> dict:
        params: dict = {"tweetId": tweet_id}
        if cursor:
            params["cursor"] = cursor
        return await self._http.get("/twitter/tweet/replies", params=params)

    async def aclose(self) -> None:
        await self._http.aclose()
