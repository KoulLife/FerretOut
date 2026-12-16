def main() -> None:
    """터미널에서 LLM과 대화한다. 설정은 agent/.env (FERRETOUT_LLM_*)에서 읽는다.

    실행: agent/ 폴더에서 `uv run ferretout-agent`
    """
    # 무거운 import(litellm)는 실행할 때만 한다
    from ferretout_agent.engine.llm import LLMError, LLMSettings, Message, Role
    from ferretout_agent.engine.llm.litellm_provider import LiteLLMProvider

    settings = LLMSettings()
    provider = LiteLLMProvider(settings)
    history: list[Message] = []

    print(f"model: {settings.model}  (빈 줄 또는 exit 로 종료)")
    while True:
        try:
            text = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text or text in ("exit", "quit"):
            break

        history.append(Message(role=Role.USER, content=text))
        try:
            response = provider.chat(history)
        except LLMError as e:
            history.pop()  # 실패한 질문은 기록에서 뺀다
            print(f"[{type(e).__name__}] {e}")
            continue

        history.append(response.message)
        m, u = response.message, response.usage
        print(f"ai> {m.content or m.refusal or '(빈 답)'}")
        print(
            f"    tokens in={u.input_tokens} out={u.output_tokens} "
            f"cache_read={u.cache_read_tokens} cache_write={u.cache_write_tokens} "
            f"finish={response.finish_reason}"
        )
