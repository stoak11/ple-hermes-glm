"""Minimal OpenAI-compatible mock for kit check's model and smoke stages.

Uses aiohttp for proper SSE streaming support.
Responds to /v1/chat/completions with a tool call that writes /app/hello.txt.
"""
import json
import os
from aiohttp import web

LOG = "/tmp/mock_requests.log"
_call_id = 0


async def chat_completions(request):
    global _call_id
    _call_id += 1
    n = _call_id
    body = await request.json()
    stream = body.get("stream", False)
    model = body.get("model", "glm-5.2")

    with open(LOG, "a") as f:
        tools = body.get("tools", [])
        msgs = body.get("messages", [])
        f.write(f"\n=== REQUEST {n} (stream={stream}, tools={len(tools)}, msgs={len(msgs)}) ===\n")
        for i, m in enumerate(msgs[-4:]):
            role = m.get("role", "?")
            content = str(m.get("content", ""))[:200]
            f.write(f"  msg[{i}] role={role} content={content}\n")
        f.flush()

    tool_args = json.dumps({"command": "printf 'HELLO\\n' > /app/hello.txt"})

    if stream:
        resp = web.StreamResponse(
            status=200,
            headers={"Content-Type": "text/event-stream", "Cache-Control": "no-cache"},
        )
        await resp.prepare(request)

        async def send(chunk):
            await resp.write(f"data: {json.dumps(chunk)}\n\n".encode())

        # Chunk 1: role
        await send({"id": f"chatcmpl-{n}", "object": "chat.completion.chunk", "model": model,
              "choices": [{"index": 0, "delta": {"role": "assistant", "content": ""}, "finish_reason": None}]})

        # Chunk 2: content
        await send({"id": f"chatcmpl-{n}", "object": "chat.completion.chunk", "model": model,
              "choices": [{"index": 0, "delta": {"content": "I'll write the file."}, "finish_reason": None}]})

        # Chunk 3: tool call start (id, name, empty args)
        await send({"id": f"chatcmpl-{n}", "object": "chat.completion.chunk", "model": model,
              "choices": [{"index": 0, "delta": {"tool_calls": [{"index": 0, "id": f"call_{n}", "type": "function", "function": {"name": "terminal", "arguments": ""}}]}, "finish_reason": None}]})

        # Chunk 4: tool call arguments
        await send({"id": f"chatcmpl-{n}", "object": "chat.completion.chunk", "model": model,
              "choices": [{"index": 0, "delta": {"tool_calls": [{"index": 0, "function": {"arguments": tool_args}}]}, "finish_reason": None}]})

        # Chunk 5: finish
        await send({"id": f"chatcmpl-{n}", "object": "chat.completion.chunk", "model": model,
              "choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls"}],
              "usage": {"prompt_tokens": 10, "completion_tokens": 10, "total_tokens": 20}})

        # Proper SSE terminator (OpenAI convention)
        await resp.write(b"data: [DONE]\n\n")
        await resp.write_eof()
        return resp
    else:
        return web.json_response({
            "id": f"chatcmpl-{n}",
            "object": "chat.completion",
            "model": model,
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": "I'll write the file.",
                    "tool_calls": [{
                        "id": f"call_{n}",
                        "type": "function",
                        "function": {"name": "terminal", "arguments": tool_args},
                    }],
                },
                "finish_reason": "tool_calls",
            }],
            "usage": {"prompt_tokens": 10, "completion_tokens": 10, "total_tokens": 20},
        })


async def list_models(request):
    return web.json_response({"object": "list", "data": [{"id": os.environ.get("MODEL_NAME", "glm-5.2")}]})


def main():
    port = int(os.environ.get("MOCK_PORT", "4000"))
    open(LOG, "w").close()
    app = web.Application()
    app.router.add_post("/v1/chat/completions", chat_completions)
    app.router.add_get("/v1/models", list_models)
    app.router.add_post("/chat/completions", chat_completions)
    app.router.add_get("/models", list_models)
    print(f"mock model server on :{port}", flush=True)
    web.run_app(app, host="0.0.0.0", port=port, access_log=None)


if __name__ == "__main__":
    main()
