"""
第二课：数据结构与推导式
重点：list / dict / set / tuple + 让 Go 开发者眼前一亮的推导式
"""

# ============================================
# 1. list — 动态数组，Go 的切片 on steroids
# ============================================
# Go:  s := []int{1, 2, 3}
nums = [1, 2, 3, 4, 5]

# 异构 — Go 做不到（除非 []any）
mixed = [1, "hello", 3.14, True, None]
print(f"异构列表: {mixed}")

# 索引和切片 — 比 Go 丰富得多
print(f"nums[0] = {nums[0]}")         # 1
print(f"nums[-1] = {nums[-1]}")       # 5（倒数第一个，Go 是 nums[len(nums)-1]）
print(f"nums[1:3] = {nums[1:3]}")     # [2, 3]（半开区间 [1,3)）
print(f"nums[:3] = {nums[:3]}")       # [1, 2, 3]
print(f"nums[::2] = {nums[::2]}")     # [1, 3, 5]（步长为2）
print(f"nums[::-1] = {nums[::-1]}")   # [5, 4, 3, 2, 1]（反转！）

# 常用方法
stack = []
stack.append(1)        # push
stack.append(2)
top = stack.pop()      # pop — 可以当栈用
print(f"pop: {top}, stack: {stack}")

from collections import deque
queue = deque(["a", "b"])
queue.append("c")
first = queue.popleft()  # 队列出队 O(1)
print(f"popleft: {first}, queue: {list(queue)}")

# ============================================
# 2. tuple — 不可变列表，类似 Go 的多返回值
# ============================================
# Go:  func divide(a, b int) (int, int) { return a/b, a%b }
# Python: 多返回值实际返回的是 tuple
def divide(a: int, b: int) -> tuple[int, int]:
    return a // b, a % b  # 其实返回 (3, 1)

q, r = divide(10, 3)
print(f"10/3: 商={q}, 余数={r}")

# tuple 不可变
point = (3, 4)
# point[0] = 5  # ❌ TypeError

# 元组解包 — 像 Go 的多返回值一样用
person = ("海飞", 31, "北京")
name, age, city = person
print(f"{name}, {age}岁, {city}")

# _ 忽略值，就像 Go 的 _
a, _, c = (1, 2, 3)
print(f"a={a}, c={c}")  # 忽略 2

# ============================================
# 3. dict — 相当于 Go 的 map
# ============================================
# Go:  m := map[string]int{"a": 1}
scores: dict[str, int] = {"张三": 90, "李四": 85, "王五": 95}

# 安全取值 — 相当于 Go 的 v, ok := m["key"]
zhang_score = scores.get("张三")         # 有则返回值
zhao_score = scores.get("赵六")          # 无则返回 None
zhao_default = scores.get("赵六", 0)     # 无则返回默认值
print(f"张三: {zhang_score}, 赵六: {zhao_score}, 赵六默认: {zhao_default}")

# 遍历 — Go: for k, v := range m
for name, score in scores.items():
    print(f"{name}: {score}")

# 合并字典（3.9+）
dict1 = {"a": 1, "b": 2}
dict2 = {"c": 3, "b": 99}  # b 会覆盖 dict1 的 b
merged = dict1 | dict2      # 类似 js 的 {...dict1, ...dict2}
print(f"合并: {merged}")

# 缺省值字典
from collections import defaultdict
word_counts = defaultdict(int)  # 不存在的 key 默认 0
for word in ["apple", "banana", "apple", "orange", "apple"]:
    word_counts[word] += 1
print(f"词频: {dict(word_counts)}")

# ============================================
# 4. set — 集合，Go 没有原生 set
# ============================================
# Go 通常用 map[T]struct{} 模拟
fruits = {"苹果", "香蕉", "橘子", "苹果"}  # 重复被去重
print(f"set: {fruits}")

# 集合运算
a: set[int] = {1, 2, 3, 4}
b: set[int] = {3, 4, 5, 6}

print(f"并集: {a | b}")     # {1,2,3,4,5,6}
print(f"交集: {a & b}")     # {3,4}
print(f"差集: {a - b}")     # {1,2}
print(f"对称差: {a ^ b}")   # {1,2,5,6}

# 快速去重
nums_with_dup = [1, 2, 2, 3, 3, 3, 4]
unique = list(set(nums_with_dup))
print(f"去重: {unique}")

# ============================================
# 5. ⭐ 推导式（Comprehensions）— Python 最香特性
# ============================================
# Go: var squares []int
#      for _, n := range nums { squares = append(squares, n*n) }

# 列表推导式：一行搞定
numbers = [1, 2, 3, 4, 5, 6, 7, 8]

# [表达式 for 变量 in 可迭代对象 if 条件]
squares = [n * n for n in numbers]
print(f"平方: {squares}")

evens = [n for n in numbers if n % 2 == 0]
print(f"偶数: {evens}")

# 相当于 Go 的：需要 6 行代码
# var evens []int
# for _, n := range numbers {
#     if n%2 == 0 {
#         evens = append(evens, n*n)
#     }
# }
even_squares = [n * n for n in numbers if n % 2 == 0]
print(f"偶数的平方: {even_squares}")

# 多层循环 — 笛卡尔积
colors = ["红", "蓝"]
sizes = ["S", "M", "L"]
products = [f"{c}{s}" for c in colors for s in sizes]
print(f"笛卡尔积: {products}")

# 字典推导式
word_len = {word: len(word) for word in ["hello", "python", "推导式"]}
print(f"单词长度: {word_len}")

# 集合推导式
unique_lengths = {len(word) for word in ["hello", "world", "python", "hi"]}
print(f"唯一长度: {unique_lengths}")

# ============================================
# 6. enumerate 和 zip — Go 没有的实用工具
# ============================================
# enumerate：同时获取索引和值
names = ["张三", "李四", "王五"]
for i, name in enumerate(names):
    print(f"第{i+1}名: {name}")

# zip：并行遍历多个序列
students = ["张三", "李四", "王五"]
scores_list = [90, 85, 95]
grades = ["A", "B", "A"]

for student, score, grade in zip(students, scores_list, grades):
    print(f"{student}: {score}分, 等级{grade}")

# zip 转 dict
name_to_score = dict(zip(students, scores_list))
print(f"zip转dict: {name_to_score}")

# ============================================
# 作业：
# 1. 用列表推导式生成 1-20 中能被 3 整除的数的平方
# 2. 用字典推导式反转一个 dict（{value: key}）
# 3. 用集合运算找出两个列表的共同元素
# ============================================

if __name__ == "__main__":
    print("\n=== 数据结构演示完成 ===")
    print("提示：自行修改代码来完成作业")
