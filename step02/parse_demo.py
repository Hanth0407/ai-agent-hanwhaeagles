# step02/parse_demo.py
from openai import OpenAI

from app.config import MODEL_NAME, REASONING_EFFORT, SYSTEM_PROMPT
from app.schemas import ChatAnswer

client = OpenAI()

input1 = ["회사 근처 맛집 추천해 줘", "점심시간은 몇 시부터야?", "How many vacation days do I get?"]

for i in range(3):   
    response = client.responses.parse(
        model=MODEL_NAME,
        instructions=SYSTEM_PROMPT,
        input=input1[i],
        text_format=ChatAnswer,       # 매우 중요한 문구
        reasoning={"effort": REASONING_EFFORT},
    )
    answer = response.output_parsed    # type이 ChatAnswer
    print(type(answer).__name__)
    print(answer.answer)
    print(answer.category, answer.found_in_rules, answer.sources)
    print(response.output_text)
    print("-"*20)