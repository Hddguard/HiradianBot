import httpx


class DiscordAlerts:
    def __init__(self, webhook_url: str, enabled: bool = True):
        self.webhook_url = webhook_url
        self.enabled = enabled and bool(webhook_url)

    async def send(self, title: str, description: str, severity: str = "warning") -> None:
        if not self.enabled:
            return
        payload = {
            "username": "HiradianBot",
            "embeds": [{
                "title": title,
                "description": description[:4000],
                "footer": {"text": f"Severity: {severity}"},
            }],
        }
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(self.webhook_url, json=payload)
            response.raise_for_status()
