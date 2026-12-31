# 도전 — step01/parrot.py
from app.conversation import Conversation, ConversationError

conv = Conversation.load("me")
print(f"이전 대화 {len(conv)}개를 불러왔다.")

while True:
    user_input = input("👤 ")
    if user_input.strip() == "종료":
        break
    try:
        conv.add("user", user_input)
    except ConversationError as e:
        print(f"🤖 {e}")
        continue
    reply = f"'{user_input.strip()}'라고 하셨네요."
    conv.add("assistant", reply)
    conv.save()
    print(f"🤖 {reply}")