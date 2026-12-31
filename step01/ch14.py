# step01/chapter14.py
import requests
import functools
import time


url = "https://jsonplaceholder.typicode.com/posts/1"
response = requests.get(url, timeout=10)

print(response)
print(response.status_code)
print(response.headers["Content-Type"])

data = response.json()
print(type(data))
print(data["id"], data["userId"])
print(data["title"])

print("--------------------")

response = requests.get(
    "https://jsonplaceholder.typicode.com/comments",
    params={"postId": 1},
    timeout=10,
)
print(response.url)

comments = response.json()
print(type(comments), len(comments))
print(comments[0]["email"])

print("------------------")

new_post = {
    "title": "연차 신청 질문",
    "body": "연차는 며칠 전까지 신청해야 하나요?",
    "userId": 1,
}
response = requests.post(
    "https://jsonplaceholder.typicode.com/posts",
    json=new_post,
    timeout=10,
)
print(response.status_code)
print(response.json())

print("------------------")

try:
    requests.get("http://127.0.0.1:9999", timeout=3)  # Local Host
except requests.ConnectionError as e:
    print("연결 실패:", type(e).__name__)

print("------------------------")

user = requests.get("https://jsonplaceholder.typicode.com/users/1", timeout=10).json()
print(user["name"], "/", user["company"]["name"])

todos = requests.get("https://jsonplaceholder.typicode.com/todos",
                      params={"userId": 1}, timeout=10).json()
done = [t for t in todos if t["completed"]]
print(len(todos), len(done))

print("----------------")

# 도전

def retry(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        for attempt in range(1, 4):
            try:
                return func(*args, **kwargs)
            except (requests.ConnectionError, requests.Timeout) as e:
                print(f"[retry] {attempt}번째 실패: {type(e).__name__}")
                if attempt == 3:
                    raise
                time.sleep(1)
    return wrapper

# @retry
# def fetch_post(post_id: int) -> dict | None:
#     url = f"http://127.0.0.1:9999/{post_id}"
#     response = requests.get(url, timeout=10)
#     response.raise_for_status()             # 4xx, 5xx이면 예외를 일으킨다
#     return response.json()

# print(fetch_post(1)["id"])
# print(fetch_post(999))

print("-------------------------------------")

# 네이버 검색 API 예제 - 블로그 검색
import os
import sys
import urllib.request
import json
client_id = "5ZVSY6k06TO2UNTdua0g"
client_secret = "qDGN8j9CQl"
encText = urllib.parse.quote("여자친구(GFRIEND)")
url = "https://openapi.naver.com/v1/search/blog?query=" + encText # JSON 결과
# url = "https://openapi.naver.com/v1/search/blog.xml?query=" + encText # XML 결과
request = urllib.request.Request(url)
request.add_header("X-Naver-Client-Id",client_id)
request.add_header("X-Naver-Client-Secret",client_secret)
response = urllib.request.urlopen(request)
rescode = response.getcode()
if(rescode==200):
    response_body = response.read()
    x = [m['title'] for m in json.loads(response_body.decode('utf-8'))['items']]   
    for i in range(len(x)): print(str(i+1) + ") " + x[i])
else:
    print("Error Code:" + rescode)

