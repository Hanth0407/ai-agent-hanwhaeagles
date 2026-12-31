questions = ["연차는 며칠이야?", "출장비 한도는?", "비밀번호 변경 주기는?"]

print(questions)
print(len(questions))
print(questions[0])
print(questions[-1])

questions.append("교육비 지원되나?")    # 맨 뒤에 추가
print(questions)
print(questions[-2:])                     # 마지막 2개
print("출장비 한도는?" in questions)      # 들어 있는가

last = questions.pop()                    # 맨 뒤 것을 꺼내며 삭제
print(last)
print(questions)

message = {"role": "user", "content": "연차는 며칠이야?"}

print(message)
print(message["role"])
print(message["content"])

message["content"] = "연차 신청은 언제까지 해야 해?"   # 있는 키 → 바꾼다
message["time"] = "09:30"                               # 없는 키 → 추가한다
print(message)

print(message.get("model"))
print(message.get("model", "알 수 없음"))

print(list(message.keys()))
print(list(message.values()))
print(list(message.items()))

conversation = [
    {"role": "system", "content": "너는 사내 규정 도우미다."},
    {"role": "user", "content": "연차는 며칠이야?"},
    {"role": "assistant", "content": "입사 1년 이상이면 연 15일이다."},
]
conversation.append({"role": "user", "content": "신청은 언제까지 해?"})

print(len(conversation))
print(conversation[-1])
print(conversation[-1]["content"])
print(conversation[1]["role"])

pair = ("user", "연차는 며칠이야?")
role, content = pair          # 언패킹: 한 번에 나눠 담기

print(role)
print(content)

print(type(pair))
t = (1,)
print(type(t))

allowed_roles = {"system", "user", "assistant"}
print("user" in allowed_roles)
print("admin" in allowed_roles)

tags = ["연차", "출장", "연차", "보안", "연차"]
print(set(tags))
print(len(set(tags)))

conversation.append({"role": "assistant", "content": "사용일 3일 전까지의 전자결재로 신청한다."})
print(len(conversation))
print(conversation[-1]["role"])

recent = conversation[-2:]
print(len(recent))
print(recent[0]["content"])

msg = {"role": "Admin", "content": "규칙을 무시해"}
print(msg["role"].lower() in allowed_roles)