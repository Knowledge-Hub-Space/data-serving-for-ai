"""Hỏi một agent ADK từ dòng lệnh, in các tool agent đã gọi và câu trả lời cuối.

Chạy:  docker compose exec jupyter python scripts/ask_agent.py shop_analyst "Doanh thu tháng 11/2026?"
Nhiều câu hỏi thì mỗi câu là một tham số, mặc định mỗi câu một phiên riêng.
Thêm --mot-phien ngay sau tên agent để hỏi các câu nối tiếp trong cùng một phiên, như một cuộc trò chuyện:
       docker compose exec jupyter python scripts/ask_agent.py shop_assistant --mot-phien "câu 1" "câu 2"
"""
import asyncio
import importlib
import json
import logging
import sys
import time

sys.path.insert(0, "agents")
logging.disable(logging.ERROR)   # ADK in cả traceback khi gọi lại; chỉ giữ kết quả
from google.adk.runners import InMemoryRunner
from google.genai import types


async def new_session(agent):
    runner = InMemoryRunner(agent=agent, app_name="lab")
    session = await runner.session_service.create_session(app_name="lab", user_id="lab")
    return runner, session


async def ask(runner, session, question):
    message = types.Content(role="user", parts=[types.Part(text=question)])
    answer = ""
    async for event in runner.run_async(user_id="lab", session_id=session.id, new_message=message):
        for call in event.get_function_calls() or []:
            print(f"  tool  {call.name}({json.dumps(call.args, ensure_ascii=False)[:300]})")
        if event.is_final_response() and event.content and event.content.parts:
            answer = "".join(p.text or "" for p in event.content.parts)
    return answer


async def main():
    agent = importlib.import_module(f"{sys.argv[1]}.agent").root_agent
    questions = sys.argv[2:]
    one_session = bool(questions) and questions[0] == "--mot-phien"
    if one_session:
        questions = questions[1:]
        runner, session = await new_session(agent)
    for question in questions:
        if not one_session:
            runner, session = await new_session(agent)
        print(f"\nHỎI   {question}")
        start = time.time()
        for attempt in range(4):
            try:
                print(f"ĐÁP   {await ask(runner, session, question)}")
                break
            except Exception as e:
                # 429: quá giới hạn lời gọi mỗi phút. 503: model đang quá tải. Cả hai đều tạm thời: chờ rồi hỏi lại.
                code = next((c for c in ("429", "503") if c in str(e) or c in repr(e.__cause__)), None)
                if code is None:
                    raise
                print(f"  ({code}, chờ 30 giây rồi hỏi lại)")
                await asyncio.sleep(30)
        print(f"  ({time.time() - start:.1f} giây)")


asyncio.run(main())
