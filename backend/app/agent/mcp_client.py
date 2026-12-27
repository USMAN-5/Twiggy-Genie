from typing import Any

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from app.config import settings


class TwiggyMCPClient:

    def __init__(self, token: str):
        self.url = settings.MCP_SERVER_URL
        self.headers = {
            "Authorization": f"Bearer {token}"
        }

    async def list_tools(self) -> list[dict[str, Any]]:

        async with streamablehttp_client(
            self.url,
            headers=self.headers
        ) as (read, write, _):

            async with ClientSession(read, write) as session:

                await session.initialize()

                result = await session.list_tools()

                return [
                    {
                        "name": tool.name,
                        "description": tool.description or "",
                        "input_schema": tool.inputSchema
                    }
                    for tool in result.tools
                ]

    async def call_tool(
        self,
        name: str,
        arguments: dict[str, Any] | None = None
    ) -> dict[str, Any]:

        async with streamablehttp_client(
            self.url,
            headers=self.headers
        ) as (read, write, _):

            async with ClientSession(read, write) as session:

                await session.initialize()

                result = await session.call_tool(
                    name,
                    arguments=arguments or {}
                )

                return result.model_dump(
                    mode="json",
                    by_alias=True,
                    exclude_none=True
                )
