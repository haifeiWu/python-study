# Go → Python 快速对照表（后端开发者版）

## 基本语法对照

```go
// Go
var name string = "Alice"
name := "Alice"
```

```python
# Python — 无类型声明，动态类型
name = "Alice"
# Type hints（3.6+, 仅提示，不强制）
name: str = "Alice"
```

---

```go
// Go 条件
if x > 0 {
    fmt.Println("positive")
} else if x == 0 {
    fmt.Println("zero")
} else {
    fmt.Println("negative")
}
```

```python
# Python — 条件
if x > 0:
    print("positive")
elif x == 0:
    print("zero")
else:
    print("negative")
# 注意：Python 用缩进代替 {}，没括号，elif 不是 else if
```

---

```go
// Go for循环
for i := 0; i < 10; i++ { }
for _, item := range items { }
for i := 0; i < len(items); i++ { }
```

```python
# Python for循环 — 实质是 foreach
for i in range(10):           # 0..9
for i, item in enumerate(items):
for item in items:
```

---

```go
// Go 没有 while 关键字
for x > 0 { x-- }
```

```python
# Python while
while x > 0:
    x -= 1
```

## 数据结构对照

| Go | Python | 说明 |
|----|--------|------|
| `[]T` | `list` | 动态数组，异构（可混装不同类型） |
| `map[K]V` | `dict` | 哈希表 |
| `struct` | `class` / `dataclass` | 结构体 vs 类 |
| `struct{}{}` | `set` | 空结构体 ≈ set |
| `nil` | `None` | 空值 |
| `iota` 枚举 | `Enum` | 枚举类 |

## 错误处理对照

```go
// Go：if err != nil
f, err := os.Open("file.txt")
if err != nil {
    return fmt.Errorf("open file: %w", err)
}
defer f.Close()
```

```python
# Python：try/except
try:
    f = open("file.txt")
except FileNotFoundError as e:
    raise RuntimeError("open file") from e
finally:
    f.close()  # 更常用 with 语句

# 推荐写法
with open("file.txt") as f:
    data = f.read()  # 自动 close，无论是否异常
```

## 函数特性对比

```go
// Go：多返回值
func divide(a, b int) (int, error) {
    if b == 0 { return 0, errors.New("div by zero") }
    return a / b, nil
}
```

```python
# Python：多返回值实际是 tuple 解包
def divide(a: int, b: int) -> tuple[int, int]:
    if b == 0:
        raise ValueError("div by zero")
    return a // b, a % b

quotient, remainder = divide(10, 3)
# 函数可以有默认参数、关键字参数、*args、**kwargs
def connect(host: str, port: int = 8080, *, timeout: int = 30): ...
connect("localhost")                    # port=8080, timeout=30
connect("localhost", 9090, timeout=60)  # 关键字参数必须在 * 之后
```

## Python 独有特性（Go/Java 没有的）

1. **列表/字典/集合推导式** — `[x*2 for x in range(10) if x % 2 == 0]`
2. **生成器** — `yield` 关键字，惰性求值
3. **装饰器** — `@decorator` 语法，AOP 的 Python 方式
4. **上下文管理器** — `with` 语句，资源管理
5. **魔术方法** — `__init__`, `__str__`, `__enter__`, `__exit__` 等
6. **鸭子类型** — "如果它走路像鸭子，叫起来像鸭子，那它就是鸭子"
7. **一切皆对象** — 函数、类、模块都是一等公民

## 类型系统对比

| 维度 | Go | Java | Python |
|------|----|------|--------|
| 类型系统 | 静态强类型 | 静态强类型 | 动态强类型 |
| 泛型 | 1.18+ | 原生 | 无（鸭子类型） |
| 接口 | 隐式实现 | `implements` | ABC / 协议 |
| 继承 | 无（组合） | 单继承 | 多继承 |
| 空安全 | 指针判 nil | Optional | Optional typing |

> **核心差异一句话**：Go 是"显式优于隐式"，Python 是"简洁优于复杂"。你会感觉 Python 写起来快很多，但运行时错误也更多（因为没有编译期类型检查）。
