# Python Utility Classes

Pythonでの開発を補助するユーティリティクラスをまとめたリポジトリです。

標準機能だけでは少し扱いにくいデータ管理や、Pygameのイベント処理などを簡潔に記述できるようにすることを目的としています。

## Features

現在、以下のクラスを実装しています。

| クラス | 概要 |
|---|---|
| `IdxDict` | キーとは別に一意なIDを付与して要素を管理する辞書 |
| `CycleList` | インデックスやイテレーションで要素を循環して取得できるリスト |
| `MultiDict` | 1つのキーに複数の値を登録できる辞書 |
| `Event` | Pygameのイベントと関数を紐づけて管理するイベントハンドラ |

---

# 1. 環境構築

## 動作環境

| 項目 | バージョン |
|---|---|
| OS | Windows 11 |
| Python | 3.12.7 |
| pygame | 2.6.1 |

## 1.1 リポジトリのクローン

Gitを使用してリポジトリをクローンします。

```bash
git clone https://github.com/c0a251774b/pgd.git
cd pgd
```

## 1.2 仮想環境の作成

Pythonの仮想環境を作成します。

```bash
python -m venv .venv
```

## 1.3 仮想環境の有効化

Windowsの場合：

```powershell
.venv\Scripts\activate
```

macOS / Linuxの場合：

```bash
source .venv/bin/activate
```

仮想環境が有効になると、ターミナルの先頭に `(.venv)` と表示されます。

## 1.4 依存ライブラリのインストール

以下のコマンドで必要なライブラリをインストールします。

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

`requirements.txt` には、Pygameが含まれています。

## 1.5 インストールの確認

```bash
python --version
python -m pip list
```

Pygameが正しくインストールされているか確認する場合：

```bash
python -c "import pygame; print(pygame.version.ver)"
```

以上で環境構築は完了です。

---

# 2. プロジェクト構成

```text
pgd/
├── containers.py    # IdxDict、CycleList、MultiDict
├── pgd.py           # Event、EventHandler
├── requirements.txt # 依存ライブラリ
└── README.md
```

データ構造に関するクラスは `containers.py`、イベント処理に関するクラスは `pgd.py` に定義されています。

---

# 3. IdxDict

## 概要

`IdxDict` は、通常の辞書とは異なり、キーとは別に一意なIDを付与して要素を管理するクラスです。

各要素は以下の3つの情報で管理されます。

- ID
- キー
- 値

IDまたはキーのどちらからでも要素を取得・削除できます。

また、既に登録されているキーを指定した場合は、新しい要素を作成せず、既存の値を更新します。

## 主なメソッド

| メソッド | 説明 |
|---|---|
| `set(key, value)` | 要素の追加・更新 |
| `get(attr, by)` | IDまたはキーによる要素の取得 |
| `delete(attr, by)` | IDまたはキーによる要素の削除 |
| `has(attr, by)` | IDまたはキーによる存在確認 |
| `clear()` | 全要素を削除する |
| `reset()` | 全要素を削除し、IDを0に戻す |

## 使用例

```python
from containers import IdxDict

data = IdxDict()

# 要素の追加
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

# 要素の存在確認
print(data.has("apple", by="key"))
# True

# 要素の削除
value = data.delete(id2, by="id")
print(value)
# 200

# 要素数
print(len(data))
# 1

# 全要素の取得
for item_id, key, value in data:
    print(item_id, key, value)
```

## IDの管理

IDは要素を新規登録する際に自動で発行されます。

- 新しい要素には `next_id` の値が割り当てられます。
- 既存のキーを指定して値を更新した場合、IDは変更されません。
- 要素を削除しても、そのIDは再利用されません。
- `clear()` はIDの発行カウンタを維持します。
- `reset()` はIDの発行カウンタを0に戻します。

---

# 4. CycleList

## 概要

`CycleList` は、登録された要素を循環して取得できるリストです。

通常のリストでは、存在する範囲を超えたインデックスを指定すると `IndexError` が発生します。

一方、`CycleList` ではインデックスが要素数を超えても、先頭に戻って要素を取得できます。

負のインデックスにも対応しています。

なお、`CycleList` はインスタンス生成後に要素を変更することを想定していません。

## 主な機能

| 機能 | 説明 |
|---|---|
| `len()` | 要素数を取得 |
| `getitem` | インデックスによる要素の取得 |
| `iter()` | 要素を無限に繰り返し取得 |
| `cycle(times)` | 指定回数だけ要素を繰り返し取得 |

**スライスには対応していません。** 要素の取得は整数インデックスで行います。

## 使用例

```python
from containers import CycleList

cycle = CycleList("A", "B", "C")

# 要素数
print(len(cycle))
# 3

# 通常のインデックス
print(cycle[0])
# A

print(cycle[1])
# B

# 要素数を超えるインデックス
print(cycle[3])
# A

print(cycle[4])
# B

# 負のインデックス
print(cycle[-1])
# C

print(cycle[-2])
# B
```

## 無限イテレーション

`CycleList` はイテレータとして使用すると、要素を無限に繰り返します。

```python
cycle = CycleList(1, 2, 3)

for item in cycle:
    print(item)
```

この場合、ループは終了しません。

必要に応じて `break` などを使用してループを終了してください。

## cycle() メソッド

`cycle(times)` を使用すると、指定した回数だけ要素を繰り返し取得できます。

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

### 引数

| `times` | 動作 |
|---|---|
| `2` | 2回繰り返す |
| `3` | 3回繰り返す |
| `1` | 1回繰り返す |
| `0` | 何も出力しない |
| `-1` | 無限に繰り返す |

引数を省略した場合は `-1` が指定され、無限に繰り返します。

`times` には整数を指定してください。`-1` より小さい値は指定できません。

---

# 5. MultiDict

## 概要

`MultiDict` は、1つのキーに対して複数の値を登録できる辞書です。

通常の辞書では、同じキーに値を登録すると以前の値が上書きされます。

`MultiDict` では、同じキーに複数の値を保持できます。

また、同じキーに対して同一の値を重複して登録することはできません。

## 主なメソッド

| メソッド | 説明 |
|---|---|
| `dict[key] = value` | キーに値を追加 |
| `dict[key]` | キーに登録された値のリストを取得 |
| `get(key, default)` | キーに対応する値を取得 |
| `remove(key, value)` | 指定した値を削除 |
| `pop(key)` | キーと登録された値をまとめて削除 |
| `has(key, value)` | キーまたは値の存在確認 |
| `items()` | キーと値のリストを順番に取得 |

## 使用例

```python
from containers import MultiDict

data = MultiDict()

# 値の登録
data["fruit"] = "apple"
data["fruit"] = "banana"
data["fruit"] = "orange"

# 同じキーに複数の値を保持
print(data["fruit"])
# ['apple', 'banana', 'orange']

# 値の取得
print(data.get("fruit"))
# ['apple', 'banana', 'orange']

# キーの存在確認
print(data.has("fruit"))
# True

# 値の存在確認
print(data.has("fruit", "apple"))
# True

# 値の削除
data.remove("fruit", "banana")

print(data["fruit"])
# ['apple', 'orange']

# キーと値の一覧
for key, values in data.items():
    print(key, values)
```

## 重複登録について

同じキーに同一の値を登録しようとすると、`ValueError` が発生します。

```python
data = MultiDict()

data["fruit"] = "apple"
data["fruit"] = "apple"  # ValueError
```

## リストのコピーについて

`MultiDict` の `__getitem__()` や `get()` は、内部で保持しているリストそのものではなく、浅いコピーを返します。

そのため、取得したリストを変更しても、`MultiDict` 内部のリスト構造には影響しません。

```python
data = MultiDict()

data["number"] = 1
data["number"] = 2

values = data["number"]
values.append(3)

print(values)
# [1, 2, 3]

print(data["number"])
# [1, 2]
```

ただし、浅いコピーであるため、リストに格納されているオブジェクト自体は共有されます。

---

# 6. Event

## 概要

`Event` は、Pygameのイベントと任意の関数を紐づけて管理するイベントハンドラです。

デコレータを使用してイベントに対応する関数を登録できます。

また、イベントが持つ属性を条件として指定することで、条件に一致した場合のみ関数を実行できます。

## 主なメソッド

| メソッド | 説明 |
|---|---|
| `on(event_type, **condition)` | イベントハンドラを登録するデコレータ |
| `off(event_type, func, **condition)` | 登録済みのイベントハンドラを削除 |
| `execute(event)` | イベントに対応するハンドラを実行 |

## 6.1 イベントハンドラの登録

`on()` デコレータを使用して、イベントに対応する関数を登録します。

```python
import pygame as pg
from pgd import Event

event_handler = Event()

@event_handler.on(pg.QUIT)
def quit_game(event):
    pg.quit()
    raise SystemExit

@event_handler.on(pg.KEYDOWN, key=pg.K_SPACE)
def jump(event):
    print("Jump!")
```

`on()` の最初の引数にはイベントの種類を指定します。

キーワード引数を指定すると、イベントが持つ属性に応じた実行条件を設定できます。

例えば、

```python
@event_handler.on(pg.KEYDOWN, key=pg.K_SPACE)
def jump(event):
    print("Jump!")
```

の場合、`KEYDOWN` イベントのうち、スペースキーが押された場合のみ関数が実行されます。

## 6.2 イベントの実行

Pygameのイベントループ内で `execute()` を呼び出します。

```python
import pygame as pg
from pgd import Event

pg.init()

screen = pg.display.set_mode((640, 480))
event_handler = Event()

@event_handler.on(pg.QUIT)
def quit_game(event):
    pg.quit()
    raise SystemExit

@event_handler.on(pg.KEYDOWN, key=pg.K_SPACE)
def jump(event):
    print("Jump!")

running = True

while running:
    for event in pg.event.get():
        event_handler.execute(event)

    # その他のゲーム処理
    pg.display.flip()
```

発生したイベントに対応するハンドラが検索され、指定された条件に一致する関数が実行されます。

## 6.3 イベントハンドラの削除

`off()` を使用すると、登録したイベントハンドラを削除できます。

```python
import pygame as pg
from pgd import Event

event_handler = Event()

def jump(event):
    print("Jump!")

# ハンドラの登録
event_handler.on(pg.KEYDOWN, key=pg.K_SPACE)(jump)

# ハンドラの削除
removed = event_handler.off(
    pg.KEYDOWN,
    jump,
    key=pg.K_SPACE
)
```

削除対象は、イベントの種類・登録した関数・登録時の条件によって指定します。

該当するハンドラが存在しない場合は `None` が返されます。

削除に成功した場合は、削除された `EventHandler` が返されます。

## 6.4 条件の指定

イベントが持つ属性を条件として指定できます。

```python
@event_handler.on(
    pg.MOUSEBUTTONDOWN,
    button=1
)
def left_click(event):
    print("Left click!")
```

この場合、マウスの左ボタンが押されたときのみ関数が実行されます。

複数の条件を指定することも可能です。

```python
@event_handler.on(
    pg.MOUSEBUTTONDOWN,
    button=1,
    pos=(100, 100)
)
def click_position(event):
    print("指定位置でクリックされました")
```

指定したすべての条件が一致した場合に関数が実行されます。

## 6.5 イベント処理中の登録・削除について

`execute()` は、イベント処理開始時点のハンドラ一覧のコピーを使用します。

そのため、イベント処理中にハンドラの登録・削除が行われても、現在処理中のハンドラ一覧には影響しません。

変更は次回以降のイベント処理から反映されます。

これにより、イベント処理中にリストが変更されることによる予期しない動作を防いでいます。

---

# 7. 例外について

各クラスでは、不正な操作や重複登録などが発生した場合に例外を送出します。

| クラス | 例外 | 発生する状況 |
|---|---|---|
| `IdxDict` | `KeyError` | 存在しないIDまたはキーを指定した場合 |
| `IdxDict` | `TypeError` | IDによる検索・削除などで不適切な型を指定した場合 |
| `CycleList` | `ValueError` | 要素を指定せずに生成した場合、または不正な繰り返し回数を指定した場合 |
| `CycleList` | `TypeError` | 整数以外のインデックスを指定した場合 |
| `MultiDict` | `ValueError` | 同じキーに同一の値を重複登録した場合 |
| `MultiDict` | `KeyError` | 存在しないキーを指定した場合 |
| `Event` | `ValueError` | 同じイベント・条件でハンドラを重複登録した場合 |

---

# License

ライセンスについては、リポジトリ内のライセンスファイルを確認してください。
