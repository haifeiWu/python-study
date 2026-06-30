"""
第一课：Hello Python — Go 开发者视角
运行：python3 01-syntax/01_hello_python.py
"""

# ============================================
# 1. 基本输出 — print 替代 fmt.Println
# ============================================
print("Hello, Python!")                # 自动换行
print("Hello", "World", sep=", ")      # Hello, World
print("No newline", end="")            # 不换行
print()                                # 只换行

# f-string — 相当于 Go 的 fmt.Sprintf / 模板字符串
name = "海飞"
age = 31
print(f"我叫{name}, 今年{age}岁")       # 推荐，3.6+
print("我叫{}, 今年{}岁".format(name, age))  # 旧式
print("我叫%s, 今年%d岁" % (name, age))      # C风格，少用

# ============================================
# 2. 变量与类型 — 动态类型，不需要声明
# ============================================
# Go:  var x int = 42
#      x := 42
x = 42           # int
print(type(x))   # <class 'int'>

x = "hello"      # 同一个变量可以赋不同类型（动态类型）
print(type(x))   # <class 'str'>

# Type hints（仅提示，不强制）
def add(a: int, b: int) -> int:
    return a + b

# 但传入字符串也不会报错（运行时还是动态的）
print(add("hello", " world"))  # "hello world" — 类型提示被忽略

# ============================================
# 3. 条件语句 — 没有括号，没有 else if
# ============================================
score = 85

# Go:  if score >= 90 { ... } else if score >= 60 { ... } else { ... }
if score >= 90:
    grade = "A"
elif score >= 80:
    grade = "B"
elif score >= 60:
    grade = "C"
else:
    grade = "D"

print(f"成绩: {grade}")

# Python 特有的链式比较
if 80 <= score < 90:           # Go: score >= 80 && score < 90
    print("优秀")

# 真值判断 — Python 的 Truthy/Falsy
# Go:  if len(s) > 0 { ... }
# Python: 直接判断
s = ""
if s:                # 空字符串、0、None、空列表 都是 False
    print("非空")
else:
    print("空字符串")  # 走到这里

# ============================================
# 4. 循环 — Python 只有 foreach
# ============================================
# range(stop) — 类似 Go 的 for i := 0; i < n; i++
print("range(5):", list(range(5)))     # [0, 1, 2, 3, 4]
print("range(2, 5):", list(range(2, 5)))  # [2, 3, 4]
print("range(0, 10, 2):", list(range(0, 10, 2)))  # [0, 2, 4, 6, 8]

# for i in range
for i in range(3):
    print(f"第{i}次循环")

# for i, item in enumerate — 类似 for i, v := range slice
fruits = ["苹果", "香蕉", "橘子"]
for idx, fruit in enumerate(fruits):
    print(f"{idx}: {fruit}")

# 只遍历值
for fruit in fruits:
    print(fruit)

# 遍历字典
person = {"name": "海飞", "age": 31, "city": "北京"}
for k, v in person.items():  # Go: for k, v := range person
    print(f"{k} = {v}")

# while 循环 — Go 没有 for 只有 while
countdown = 3
while countdown > 0:
    print(f"倒计时: {countdown}")
    countdown -= 1

# ============================================
# 5. None 与空值 — 相当于 Go 的 nil
# ============================================
result = None
if result is None:       # 注意用 is 而不是 ==（身份比较）
    print("结果是空")
if result is not None:
    print("结果非空")

# ============================================
# 6. 导入 — import 替代 go 的 import
# ============================================
import os
import sys
from datetime import datetime, timedelta

# import 后直接用
print(os.getcwd())

# from ... import 后直接短路调用
print(datetime.now())

# ============================================
# 作业：运行这段代码，观察输出
# 然后修改程序，打印你的名字和当前时间
# ============================================

if __name__ == "__main__":
    print("\n=== 程序入口 ===")
    # __name__ == "__main__" 相当于 Go 的 func main()
    # 在 Python 中，脚本可以直接运行，也可以作为模块导入
    print(f"当前时间: {datetime.now()}")
