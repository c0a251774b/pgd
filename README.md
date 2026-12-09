## 環境構築

### 動作環境

- OS: Windows 11
- Python: 3.12.7

### 1. リポジトリのクローン

```bash
git clone <repository-url>
cd <repository-name>
```

### 2. 仮想環境の作成

```bash
python -m venv .venv
```

### 3. 仮想環境の有効化

```bash
.venv\Scripts\activate
```

### 4. 依存ライブラリのインストール

`requirements.txt` に記載されたライブラリをインストールします。

```bash
pip install -r requirements.txt
```

### 5. 環境の確認

```bash
python --version
pip list
```

以上で環境構築は完了です。


# Python Utility Classes

Pythonでの開発を補助するユーティリティクラスをまとめたリポジトリです。

現在、以下の機能を実装しています。

- **IdxDict**：キーとは別に一意なIDを付与して要素を管理するクラス
- **CycleList**：要素を繰り返し取得できる循環リスト
- **Event**：Pygameのイベントを関数に紐づけて管理するイベントハンドラ

---

## 動作環境

| 項目 | バージョン |
|---|---|
| OS | Windows 11 |
| Python | 3.12.7 |
| pygame | 2.6.1 |

## インストール

本リポジトリを使用するには、Python 3.12.7が必要です。

Pygameを使用する場合は、以下のコマンドでインストールしてください。

```bash
pip install pygame==2.6.1
```

なお、`IdxDict` および `CycleList` はPython標準機能のみで動作するため、追加ライブラリは必要ありません。

---

# 1. IdxDict

## 概要

`IdxDict` は、通常の辞書とは異なり、キーとは別に一意なIDを付与して要素を管理するクラスです。

各要素は **ID・キー・値** の3つの情報で管理され、IDまたはキーのどちらからでも要素を取得・削除できます。

キーが既に登録されている場合は既存のIDを維持したまま値を更新します。

## 主な機能

| メソッド | 説明 |
|---|---|
| `set(key, value)` | 要素の追加・更新 |
| `get(attr, by)` | IDまたはキーによる要素の取得 |
| `delete(attr, by)` | IDまたはキーによる要素の削除 |
| `has(attr, by)` | IDまたはキーによる要素の存在確認 |
| `reset()` | 全要素を削除し、IDを0に戻す |
| `clear()` | 全要素を削除する（IDカウンタは維持） |

その他、以下の特殊メソッドに対応しています。

- `len()`：登録されている要素数を取得
- `iter()`：登録されている要素を順番に取得
- `repr()`：登録されている要素を文字列として表示

## 使用例

```python
from idxdict import IdxDict

data = IdxDict()

# 要素の追加
id1 = data.set("apple", 100)
id2 = data.set("banana", 200)

# 要素の取得
print(data.get(id1, by="id"))
# (0, 'apple', 100)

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

## IDの管理について

IDは要素を新規登録する際に自動で発行されます。

- 新しい要素には `next_id` の値が割り当てられる。
- 既存のキーを指定して更新した場合、IDは変更されない。
- 要素を削除しても、そのIDは再利用されない。
- `clear()` はIDカウンタを維持する。
- `reset()` はIDカウンタを0に戻す。

---

# 2. CycleList

## 概要

`CycleList` は、登録された要素を繰り返し取得できる循環リストです。

通常のリストとは異なり、インデックスが要素数を超えた場合でも、先頭に戻って要素を取得できます。

`CycleList` は `IdxDict` クラスの内部クラスとして定義されています。

そのため、以下のようにインスタンスを生成します。

```python
cycle = IdxDict.CycleList(1, 2, 3)
```

## 主な機能

| メソッド | 説明 |
|---|---|
| `len()` | 要素数を取得 |
| `getitem` | インデックスを指定して要素を取得 |
| `iter()` | 要素を無限に繰り返し取得 |
| `cycle(times)` | 指定した回数だけ要素を繰り返し取得 |

## 使用例

```python
from idxdict import IdxDict

CycleList = IdxDict.CycleList

cycle = CycleList("A", "B", "C")

# 要素数
print(len(cycle))
# 3

# インデックスによる取得
print(cycle[0])
# A

print(cycle[3])
# A

print(cycle[4])
# B

# 指定回数だけ繰り返す
for item in cycle.cycle(2):
    print(item)

# A
# B
# C
# A
# B
# C
```

## 無限イテレーション

`CycleList` はイテレータとして使用すると、要素を無限に繰り返します。

```python
cycle = CycleList(1, 2, 3)

for item in cycle:
    print(item)
```

この場合、ループは終了しません。

必要に応じて `break` などでループを終了してください。

## cycle() の引数

`cycle(times)` では繰り返し回数を指定できます。

- `times = 2`：2回繰り返す
- `times = 3`：3回繰り返す
- `times = -1`：無限に繰り返す
- `times = 0`：何も出力しない

引数を省略した場合は `-1` が指定され、無限に繰り返します。

---

# 3. Event

## 概要

`Event` は、Pygameのイベントと任意の関数を紐づけて管理するイベントハンドラクラスです。

デコレータを使用してイベントに対応する関数を登録でき、イベント発生時には登録された条件に一致する関数だけを実行します。

Pygame標準のイベント処理を整理し、イベントごとの処理を管理しやすくすることを目的としています。

## 主な機能

| メソッド | 説明 |
|---|---|
| `on(event_type, **condition)` | イベントハンドラを登録するデコレータ |
| `off(event_type, *funcs)` | 登録済みのイベントハンドラを削除 |
| `execute(event)` | イベントに対応するハンドラを実行 |

## 使用例

### 1. イベントハンドラの登録

`on()` デコレータを使用して、イベントに対応する関数を登録します。

```python
import pygame as pg
from event import Event

event_handler = Event()

@event_handler.on(pg.QUIT)
def quit_game(event):
    pg.quit()
    raise SystemExit

@event_handler.on(pg.KEYDOWN, key=pg.K_SPACE)
def jump(event):
    print("Jump!")
```

`on()` の引数にはイベントの種類を指定します。

また、キーワード引数を指定することで、イベントが持つ属性に応じた実行条件を設定できます。

例えば、

```python
@event_handler.on(pg.KEYDOWN, key=pg.K_SPACE)
def jump(event):
    print("Jump!")
```

の場合、`KEYDOWN` イベントのうち、スペースキーが押された場合のみ関数が実行されます。

### 2. イベントの実行

Pygameのイベントループ内で `execute()` を呼び出します。

```python
while True:
    for event in pg.event.get():
        event_handler.execute(event)

    # その他のゲーム処理
```

発生したイベントに対応するハンドラが検索され、条件に一致する関数が実行されます。

### 3. イベントハンドラの削除

`off()` を使用すると、登録したイベントハンドラを削除できます。

```python
def jump(event):
    print("Jump!")

event_handler.on(pg.KEYDOWN, key=pg.K_SPACE)(jump)

# ハンドラの削除
removed = event_handler.off(pg.KEYDOWN, jump)

print(removed)
# [<function jump at ...>]
```

複数の関数を同時に削除することもできます。

```python
event_handler.off(pg.KEYDOWN, jump, attack)
```

削除に成功した関数はリストとして返されます。

### 4. 条件の指定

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

## イベント処理中の登録・削除について

`execute()` は、イベント処理開始時点のハンドラ一覧をコピーして使用します。

そのため、イベント処理中にハンドラの登録・削除が行われた場合、変更は次回以降のイベント処理から反映されます。

これにより、イベント処理中にリストが変更されることによる予期しない動作を防いでいます。

---

# ライセンス

ライセンスについては、必要に応じて別途設定してください。
