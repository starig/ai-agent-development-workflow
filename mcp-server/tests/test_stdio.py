import asyncio

from .live_smoke import connect


async def test_client_discovers_tools_and_executes_search() -> None:
    requests: list[bytes] = []

    async def serve(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        requests.append(await reader.readuntil(b"\r\n\r\n"))
        writer.write(
            b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n"
            b'{"items":[],"total":0,"page":1,"page_size":10}'
        )
        await writer.drain()
        writer.close()
        await writer.wait_closed()

    async with asyncio.timeout(30), await asyncio.start_server(serve, "127.0.0.1", 0) as backend:
        port = backend.sockets[0].getsockname()[1]
        async with connect(f"http://127.0.0.1:{port}") as session:
            for tool in (await session.list_tools()).tools:
                assert tool.inputSchema and tool.outputSchema and tool.annotations
                assert tool.annotations.readOnlyHint == tool.name.startswith(
                    ("list", "get", "preview")
                )
                assert tool.annotations.destructiveHint == tool.name.startswith(
                    ("update", "submit", "archive")
                )
            found = await session.call_tool("list_templates", {"language": "en"})
            assert not found.isError
            assert found.structuredContent == {"items": [], "page": 1, "page_size": 10, "total": 0}
            invalid = await session.call_tool("get_template", {"template_id": "private"})
            assert invalid.isError and "private" not in str(invalid.content)
    assert len(requests) == 1
    assert b"language=en" in requests[0]
