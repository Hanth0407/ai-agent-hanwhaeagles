def add_number(number, value):
    number += value
    return number
number = 1
number = add_number(number, 1)
number = add_number(number, 1)
print(number)

def total(*args) :
    t=0
    for i in args:
        t += i
    return t
result = total(1, 2, 3, 4, 5, 6, 7)
print(result)

def total2(**kwargs) :  # 딕셔너리
    print(total2())

def 외부함수(숫자1): 
    def 내부함수(숫자2): 
        print(f'{숫자1} 곱하기 {숫자2} = {숫자1* 숫자2}') 
    return 내부함수 

곱하기2함수 = 외부함수(2) 
곱하기2함수(3) #출력값 : 2 곱하기 3 = 6 
곱하기2함수(4) #출력값 : 2곱하기 4 = 8
곱하기3함수 = 외부함수(3)
곱하기3함수(3) #출력값 : 3곱하기 3 = 9
곱하기3함수(4) #출력값 : 3곱하기 4 = 12

def greet(name):
    text = f"안녕하세요. {name}님"
    return lambda: text
g1 = greet("홍길동")
print(g1())
g2 = greet("김철수")
print(g2())
