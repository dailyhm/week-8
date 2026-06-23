import os
import json
from google import genai
from google.genai import types 
from dotenv import load_dotenv 

load_dotenv()

API_KEY = os.environ["API_KEY"]
client = genai.Client(api_key=API_KEY)

HISTORY_FILE = "chat_history.json"
KNOWLEDGE_FILE = "소재.txt"

def load_knowledge(): 
    os.path.exists(KNOWLEDGE_FILE)
    with open(KNOWLEDGE_FILE, "r", encoding="utf-8") as f:
        return f.read()

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    return []

def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=4)

knowledge_context = load_knowledge() 
chat_history = load_history()

sys_instruct = f""" 
너는 제공된 [참고 문서]의 내용을 기반으로 사용자에게 맞춤으로 소재를 추천을 해주는 AI 도우미야.
[답변 규칙]
1. 반드시 제공된 [참고문서]에 있는 소재만 추천해.
2. 문서에 없는 내용은 "관련 정보를 포함하고 있지 않습니다" 라고 답변해.
3. 전문가적인 말투와 상대방을 존중하는 말투로 다정하게 말해줘.
4. 이전 답변을 참고하여 일관성있는 답변을 해.
5. 항상 답변할 때 해당 소재를 추천한 이유를 최소 1가지 이상 설명해.
6. 반드시 최대한 간결하게 말해줘.
[참고 문서]
{knowledge_context}
"""  

print(f"-- 챗봇 시작 (종료하려면 'q' 입력) --")
print(f"외부 지식 파일('{KNOWLEDGE_FILE}')을 로드하여 대기 중")
if chat_history:
    print(f"이전 대화 내역({len(chat_history) // 2}개의 대화)을 불러옴")

while True:
    user_input = input("\n질문: ")

    if user_input.lower() in ['q', 'quit', 'exit']:
        print("-- 챗봇 종료 --")
        break
        
    if not user_input.strip():
        continue

    chat_history.append({
        "role": "user",
        "parts": [{"text": user_input}]
    })

    try:
        response = client.models.generate_content(
            model="gemini-3-flash-preview", 
            contents=chat_history, 
            config=types.GenerateContentConfig(
                system_instruction=sys_instruct
            )
        )

        print(f"답변: {response.text}")

        chat_history.append({
            "role": "model",
            "parts": [{"text": response.text}]
        })
        save_history(chat_history)

    except Exception as e:
        print(f"에러: {e}")
        chat_history.pop()