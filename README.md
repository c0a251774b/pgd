# pgd

**Python utility classes for data structures and Pygame.**

`pgd` は、Pythonでの開発を補助するユーティリティクラスをまとめたライブラリです。

独自のデータ構造やPygameのイベント処理、アニメーション管理などを、シンプルなコードで扱えるようにします。

## Features

| Class | Description |
|:--|:--|
| `IdxDict` | IDとキーの両方で要素を管理できる辞書 |
| `CycleList` | インデックスやイテレーションで要素を循環できるリスト |
| `MultiDict` | 1つのキーに複数の値を登録できる辞書 |
| `Event` | Pygameのイベントと関数を紐づけるイベントハンドラ |
| `Animation` | 経過時間に応じてアニメーションフレームを切り替えるクラス |

## Installation

### Requirements

- Python 3.12.7（確認済み環境）
- Pygame 2.6.1

### Setup

```bash
git clone https://github.com/c0a251774b/pgd.git
cd pgd

python -m venv .venv
```

仮想環境を有効化します。

**Windows**
```bash
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

依存ライブラリをインストールします。

```bash
python -m pip install -r requirements.txt
```

## Usage

### IdxDict

キーとは別に一意なIDを割り当て、IDとキーのどちらからでも要素を取得できる辞書です。

```python
from containers import IdxDict

data = IdxDict()

# 要素の登録
id1 = data.set("apple", 100)
id2 = data.set("banana", 200)

print(id1)  # 0
print(id2)  # 1

# IDによる取得
print(data.get(id1, by="id"))
# (0, 'apple', 100)

# キーによる取得
print(data.get("banana", by="key"))
# (1, 'banana', 200)

# 既存要素の更新
data.set("apple", 150)

print(data.get("apple", by="key"))
# (0, 'apple', 150)

# 要素の削除
value = data.delete("banana", by="key")
print(value)  # 200
```

**API**

| Method | Description |
|:--|:--|
| `set(key, value)` | 要素の追加・更新。IDを返す |
| `get(attr, by)` | IDまたはキーで要素を取得 |
| `delete(attr, by)` | IDまたはキーで要素を削除。値を返す |
| `has(attr, by)` | 要素の存在確認 |
| `clear()` | 全要素を削除。IDカウンタは維持 |
| `reset()` | 全要素を削除し、IDカウンタをリセット |

要素は `(ID, key, value)` の形式で管理されます。

- 新しい要素には自動的にIDが割り当てられます。
- 既存のキーを指定すると、IDを維持したまま値を更新します。
- 削除されたIDは再利用されません。
- `clear()` と `reset()` ではIDカウンタの扱いが異なります。

`IdxDict` は `len()` とイテレーションにも対応しています。

### CycleList

要素を循環して取得できるリストです。

通常のリストと異なり、要素数を超えるインデックスを指定しても、先頭に戻って取得できます。

```python
from containers import CycleList

cycle = CycleList("A", "B", "C")

print(cycle[0])   # A
print(cycle[1])   # B
print(cycle[2])   # C
print(cycle[3])   # A
print(cycle[4])   # B

# 負のインデックスにも対応
print(cycle[-1])  # C
print(cycle[-2])  # B
```

**API**

| Method | Description |
|:--|:--|
| `len(cycle)` | 要素数を取得 |
| `cycle[index]` | 循環するインデックスで要素を取得 |
| `iter(cycle)` | 要素を無限に繰り返すイテレータ |
| `cycle.cycle(times)` | 指定回数だけ要素を繰り返すイテレータ |

**有限回のイテレーション**

```python
cycle = CycleList("A", "B", "C")

for item in cycle.cycle(2):
    print(item)
```

出力：

```text
A
B
C
A
B
C
```

`times` の指定：

| Value | Behavior |
|:--|:--|
| `0` | 0回 |
| `1` | 1回 |
| `2` | 2回 |
| `-1` | 無限に繰り返す |

引数を省略した場合は `-1` となります。

**Notes**

- 空の状態では生成できません。
- インデックスには整数を指定してください。
- スライスには対応していません。
- インスタンス生成後に要素を変更することは想定していません。

### MultiDict

1つのキーに対して複数の値を登録できる辞書です。

同じキーに対する値の重複登録はできません。

```python
from containers import MultiDict

data = MultiDict()

# 値の登録
data["fruit"] = "apple"
data["fruit"] = "banana"
data["fruit"] = "orange"

# 値の取得
print(data["fruit"])
# ['apple', 'banana', 'orange']

# 存在確認
print(data.has("fruit"))          # True
print(data.has("fruit", "apple")) # True

# 値の削除
data.remove("fruit", "banana")

print(data["fruit"])
# ['apple', 'orange']
```

**API**

| Method | Description |
|:--|:--|
| `data[key] = value` | キーに値を追加 |
| `data[key]` | キーに対応する値のリストを取得 |
| `get(key, default=None)` | 値を取得。存在しない場合はdefaultを返す |
| `remove(key, value)` | 指定した値を削除 |
| `pop(key)` | キーとその値をまとめて削除 |
| `has(key)` | キーの存在確認 |
| `has(key, value)` | キーに対応する値の存在確認 |
| `items()` | キーと値の組を順番に取得 |
| `clear()` | 全要素を削除 |

**Notes**

- 同一キーに同じ値を登録すると `ValueError` が発生します。
- `__getitem__()` と `get()` は内部のリストの浅いコピーを返します。
- `items()` も値のリストの浅いコピーを返します。
- 最後の値を削除すると、そのキーも自動的に削除されます。

### Event

Pygameのイベントと関数を紐づけて管理するイベントハンドラです。

デコレータを使ってイベントに対応する関数を登録できます。

また、イベントの属性を条件として指定することで、特定の条件を満たした場合のみ関数を実行できます。

```python
import pygame as pg
from pgd import Event

pg.init()

screen = pg.display.set_mode((640, 480))
clock = pg.time.Clock()

event_handler = Event()

# 終了イベント
@event_handler.on(pg.QUIT)
def quit_game(event):
    pg.quit()
    raise SystemExit

# スペースキーが押された場合
@event_handler.on(pg.KEYDOWN, key=pg.K_SPACE)
def jump(event):
    print("Jump!")

running = True

while running:
    for event in pg.event.get():
        event_handler.execute(event)

    pg.display.flip()
    clock.tick(60)
```

**API**

| Method | Description |
|:--|:--|
| `on(event_type, **condition)` | イベントハンドラを登録するデコレータ |
| `off(event_type, func, **condition)` | 登録済みのイベントハンドラを削除 |
| `execute(event)` | イベントに対応するハンドラを実行 |

**条件の指定**

イベントが持つ属性をキーワード引数で指定できます。

```python
@event_handler.on(
    pg.MOUSEBUTTONDOWN,
    button=1
)
def left_click(event):
    print("Left click!")
```

複数の条件を指定することもできます。

```python
@event_handler.on(
    pg.MOUSEBUTTONDOWN,
    button=1,
    pos=(100, 100)
)
def click_position(event):
    print("Clicked at (100, 100)!")
```

指定したすべての条件に一致した場合に、対応する関数が実行されます。

**ハンドラの削除**

```python
def jump(event):
    print("Jump!")

# 登録
event_handler.on(pg.KEYDOWN, key=pg.K_SPACE)(jump)

# 削除
removed = event_handler.off(
    pg.KEYDOWN,
    jump,
    key=pg.K_SPACE
)
```

削除に成功した場合は、削除された `EventHandler` が返されます。対象が存在しない場合は `None` が返されます。

### Animation

経過時間に応じて、アニメーションのフレームを切り替えるクラスです。

`CycleList` と組み合わせることで、フレームを自動的に循環させることができます。

```python
import pygame as pg
from containers import CycleList
from pgd import Animation

pg.init()

screen = pg.display.set_mode((640, 480))
clock = pg.time.Clock()

# アニメーション用画像
images = [
    pg.image.load("frame1.png").convert_alpha(),
    pg.image.load("frame2.png").convert_alpha(),
    pg.image.load("frame3.png").convert_alpha(),
]

frames = CycleList(*images)

# 10 FPSのアニメーション
animation = Animation(frames, fps=10)

running = True

while running:
    dt = clock.tick(60) / 1000

    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

    animation.update(dt)

    screen.fill((0, 0, 0))
    screen.blit(animation.get_img(), (100, 100))

    pg.display.flip()

pg.quit()
```

**API**

| Method | Description |
|:--|:--|
| `Animation(frames, fps)` | アニメーションを生成 |
| `update(dt)` | 経過時間を加算し、必要に応じてフレームを進める |
| `get_img()` | 現在のフレーム画像を取得 |

**Parameters**

| Parameter | Description |
|:--|:--|
| `frames` | フレーム画像を格納した `CycleList` |
| `fps` | アニメーションのフレームレート |
| `dt` | 前回の更新からの経過時間（秒） |

## Project Structure

```text
pgd/
├── containers.py     # IdxDict, CycleList, MultiDict
├── pgd.py            # Event, EventHandler, Animation
├── requirements.txt  # Dependencies
└── README.md
```

## Exceptions

各クラスでは、不正な操作に応じて例外が発生します。

| Class | Exception | Condition |
|:--|:--|:--|
| `IdxDict` | `KeyError` | 存在しないID
