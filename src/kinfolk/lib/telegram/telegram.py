import httpx

API = "https://api.telegram.org"


class Telegram:
    """Sends messages through a Telegram bot. The token is a secret: it is part of every request
    address, so never log those addresses."""

    def __init__(self, token: str, *, client: httpx.Client | None = None):
        self._base = f"{API}/bot{token}"
        self.client = client or httpx.Client(timeout=20)

    def send(self, chat_id: str, text: str) -> None:
        """Sends `text` as Telegram HTML: any <, > or & that is not markup must be escaped."""
        response = self.client.post(
            f"{self._base}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "HTML",
                "link_preview_options": {"is_disabled": True},
            },
        )
        response.raise_for_status()

    def chat_ids(self) -> dict[str, str]:
        """The chats that have messaged the bot recently, as id to name. Used once, to find yours."""
        response = self.client.get(f"{self._base}/getUpdates")
        response.raise_for_status()
        chats = {}

        for update in response.json().get("result", []):
            chat = (update.get("message") or {}).get("chat")

            if chat:
                chats[str(chat["id"])] = chat.get("username") or chat.get("first_name") or ""

        return chats
