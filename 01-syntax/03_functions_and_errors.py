"""
第三课：函数与异常处理
重点：Python 的函数特性 + try/except 替代 if err != nil
"""

# ============================================
# 1. 函数定义 — 对比 Go func
# ============================================
# Go:  func add(a, b int) int { return a + b }
def add(a: int, b: int) -> int:
    return a + b

# 多返回值 — 实际返回 tuple（解包赋值）
# Go:  func divide(a, b int) (int, error) { ... }
def divide(a: int, b: int) -> tuple[int, float]:
    """除法：返回商和精确结果"""
    return a // b, a / b

q, exact = divide(10, 3)
print(f"商={q}, 精确={exact:.2f}")

# 如果要表达"可能失败"，Python 惯例是抛异常而不是返回 error
# Go 风格                                Python 风格
# -----------------------------------------------
# v, err := doSomething()                try:
# if err != nil {                          v = do_something()
#     return err                          except SomeError:
# }                                          handle_error()

# ============================================
# 2. 参数类型 — Python 丰富得多
# ============================================

# 默认参数（Go 不支持）
def greet(name: str, greeting: str = "你好") -> str:
    return f"{greeting}，{name}！"

print(greet("海飞"))           # 你好，海飞！
print(greet("海飞", "早上好"))  # 早上好，海飞！

# ⚠️ 默认参数的陷阱：可变对象只初始化一次
def append_to(item, target=[]):  # ❌ 默认列表是共享的
    target.append(item)
    return target

print(append_to(1))  # [1]
print(append_to(2))  # [1, 2] — 不是 [2]！

# 正确做法
def append_to_safe(item, target=None):
    if target is None:
        target = []
    target.append(item)
    return target

# 关键字参数 — 调用时指名，可以不按顺序
def create_user(name: str, age: int = 0, city: str = "未知"):
    return f"{name}({age}岁)@{city}"

# Go 风格：createUser("张三", 31, "北京") — 必须按顺序
print(create_user("海飞", city="北京", age=31))  # 关键字参数，乱序

# *args — 任意数量位置参数（类似 Go 的 ...T）
def sum_all(*numbers: int) -> int:
    """累加所有传入的参数"""
    total = 0
    for n in numbers:
        total += n
    return total

print(f"sum_all(1,2,3,4,5) = {sum_all(1, 2, 3, 4, 5)}")

# **kwargs — 任意数量关键字参数（类似 Go 的 map 传参）
def print_config(**kwargs):
    for k, v in kwargs.items():
        print(f"  {k} = {v}")

print_config(host="localhost", port=8080, debug=True)

# 组合使用：位置参数 *args **kwargs
def complex_func(a, b, *args, option=True, **kwargs):
    """a, b 是必选；*args 捕获额外位置参数；option 是关键字参数；**kwargs 捕获额外关键字"""
    print(f"a={a}, b={b}, args={args}, option={option}, kwargs={kwargs}")

complex_func(1, 2, 3, 4, 5, option=False, debug=True, env="prod")
# a=1, b=2, args=(3,4,5), option=False, kwargs={'debug': True, 'env': 'prod'}

# ============================================
# 3. 作用域与闭包 — Go 也支持，但 Python 更灵活
# ============================================

# 嵌套函数
def outer(x: int):
    def inner(y: int) -> int:
        return x + y  # 捕获外部变量 x
    return inner      # 返回函数（一等公民）

add_five = outer(5)  # add_five 是一个函数
print(f"add_five(3) = {add_five(3)}")  # 8

# 函数作为参数 — 类似 Go 的 func 作为参数
def apply_twice(func, value):
    """将 func 应用两次"""
    return func(func(value))

def double(x: int) -> int:
    return x * 2

print(f"apply_twice(double, 5) = {apply_twice(double, 5)}")  # 20
# double(5) = 10, double(10) = 20

# ============================================
# 4. lambda — 匿名函数（Go 也有 func literal）
# ============================================
# Go:  func(x int) int { return x * 2 }
# Python lambda 只能写单行表达式
double_lambda = lambda x: x * 2
print(f"lambda double(10) = {double_lambda(10)}")

# lambda 常用于排序等场景
students = [("张三", 90), ("李四", 85), ("王五", 95)]
students_sorted = sorted(students, key=lambda s: s[1], reverse=True)
print(f"按分数排序: {students_sorted}")

# map/filter/reduce（有列表推导式时通常不用它们）
nums = [1, 2, 3, 4, 5]
squares = list(map(lambda x: x * x, nums))
evens = list(filter(lambda x: x % 2 == 0, nums))
print(f"map平方: {squares}")
print(f"filter偶数: {evens}")

# ============================================
# 5. ⭐ 异常处理 — 替代 Go 的 if err != nil
# ============================================

# Go 风格                          Python 风格
# -----------------------------------------------
# f, err := os.Open("file")        try:
# if err != nil {                      f = open("file")
#     return fmt.Errorf(...)       except FileNotFoundError as e:
# }                                     处理异常
# defer f.close()                 finally:
#                                       f.close()
# 或更简洁：
#                                  with open("file") as f:
#                                      ...

# try/except/else/finally
def safe_divide(a: float, b: float) -> float:
    try:
        result = a / b
    except ZeroDivisionError:
        print(f"错误：不能除以 0")
        return float("inf")  # 返回一个合理默认值
    except TypeError as e:
        print(f"类型错误：{e}")
        raise  # 再次抛出，交给上层处理
    else:
        # 没有异常时执行（Go 没有）
        print("计算成功")
        return result
    finally:
        # 无论是否异常都会执行（≈ Go 的 defer，但 finally 在 return 之前执行）
        print("safe_divide 结束")

print(f"结果: {safe_divide(10, 2)}")
print(f"结果: {safe_divide(10, 0)}")

# 自定义异常
class ValidationError(Exception):
    """业务验证错误"""
    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"[{field}] {message}")

def validate_user(name: str, age: int):
    if not name or not name.strip():
        raise ValidationError("name", "用户名不能为空")
    if age < 0 or age > 150:
        raise ValidationError("age", f"年龄不合法: {age}")
    return True

# 使用自定义异常
try:
    validate_user("", -1)
except ValidationError as e:
    print(f"验证失败: {e.field} -> {e.message}")

# ============================================
# 6. 类型别名与新类型
# ============================================
# Go:  type UserID string
# Python: 用 TypeAlias（3.10+）或 NewType

from typing import TypeAlias, NewType

UserID: TypeAlias = str  # 只是别名，类型检查时视为 str
UserId_New = NewType("UserId_New", str)  # 新类型，类型检查时区分

def get_user(uid: UserID): ...

def get_user_new(uid: UserId_New): ...

# Pyright 会区分：
get_user("abc")      # OK
get_user_new("abc")  # ❌ type checker 会警告，要求显式 UserId_New("abc")

# ============================================
# 7. 对比总结：Go vs Python 函数
# ============================================
# Go                             Python
# -----------------------------------------------------
# func add(a, b int) int         def add(a: int, b: int) -> int:
# 多返回值 (T, error)               tuple 解包，异常代替 error
# 默认参数 ❌                        支持
# 关键字参数 ❌                      支持（尤其适合配置参数）
# 可变参数 ...T                    *args
# 键值对可变参数 ❌                  **kwargs
# 函数作为参数 func(T)R           函数是一等公民
# defer                           finally / with 语句


if __name__ == "__main__":
    print("\n=== 函数与异常处理完成 ===")
