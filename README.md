pygame Event Handler
pygame のイベントをデコレータで登録し、イベント発生時に対応する関数を実行するためのシンプルなイベントハンドラです。
特徴
- @events.on(...) でイベントハンドラを登録できる
- key=pg.K_SPACE などの条件を指定できる
- off() で登録済みの関数を解除できる
- ハンドラ関数には引数を渡さずに実行する
実装
from collections import defaultdict
from typing import Callable

import pygame as pg


class Event:
    def __init__(self):
        # {イベントタイプ: [(関数, 条件), ...]}
        self.handler = defaultdict(list)

    # ハンドラに登録するデコレータ
    def on(self, event_type: int, **condition):
        def decorator(func: Callable[[], None]):
            self.handler[event_type].append((func, condition))
            return func

        return decorator

    # ハンドラから関数を削除するメソッド
    def off(self, event_type: int, *funcs: Callable[[], None]) -> list:
        funclst = self.handler.get(event_type)

        if funclst is None:
            return []

        removed = []

        for func in funcs:
            # コピーを走査することで、削除によるインデックスのずれを防ぐ
            for handler in funclst[:]:
                if handler[0] is func:
                    funclst.remove(handler)
                    removed.append(func)
                    break

        # 登録がなくなったイベントタイプは辞書から削除
        if not funclst:
            del self.handler[event_type]

        return removed

    # イベントが発生した際、対応する関数を実行する
    def execute(self, event: pg.event.Event) -> None:
        for func, condition in self.handler.get(event.type, []):
            if all(
                getattr(event, name, None) == value
                for name, value in condition.items()
            ):
                func()
使い方
1. インスタンスを作成する
events = Event()
2. デコレータでイベントを登録する
@events.on(pg.KEYDOWN, key=pg.K_SPACE)
def jump():
    print("ジャンプ！")


@events.on(pg.KEYDOWN, key=pg.K_ESCAPE)
def quit_game():
    pg.quit()
    raise SystemExit
@events.on() の第1引数にはイベントタイプを指定します。key=... のようなキーワード引数は、イベントオブジェクトが持つ属性と照合する条件です。

条件を複数指定した場合は、すべての条件が一致したときに関数が実行されます。
3. メインループでイベントを渡す
pg.init()
screen = pg.display.set_mode((640, 480))
clock = pg.time.Clock()

events = Event()

@events.on(pg.KEYDOWN, key=pg.K_SPACE)
def jump():
    print("ジャンプ！")

running = True
while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

        events.execute(event)

    screen.fill((30, 30, 30))
    pg.display.flip()
    clock.tick(60)

pg.quit()
execute() には pg.KEYDOWN のような定数ではなく、pg.event.get() から取得したイベントオブジェクトを渡します。
4. 登録した関数を解除する
@events.on(pg.KEYDOWN, key=pg.K_SPACE)
def jump():
    print("ジャンプ！")

# 登録解除
removed = events.off(pg.KEYDOWN, jump)
off(event_type, *funcs) は、指定したイベントタイプに登録されている関数を解除します。解除できた関数をリストで返し、該当する登録がなければ空のリストを返します。

同じ関数を同じイベントタイプに複数回登録している場合、off() は引数に指定された関数1つにつき登録を1件解除します。複数件解除したい場合は、同じ関数を複数回渡します。
処理の仕組み
on()
デコレータが呼び出されたとき、次の情報をイベントタイプごとに保存します。
(func, condition)
- func: 実行する関数
- condition: イベント属性に対する条件を格納した辞書
execute()
1. event.type を使って該当するハンドラ一覧を取得する
2. 各ハンドラの条件をイベントオブジェクトの属性と比較する
3. すべて一致した場合に関数を実行する
条件判定には all() を使っています。条件が空のときは all() が True になるため、条件を指定せずに登録した関数は、そのイベントタイプが発生するたびに実行されます。
off()
1. 指定されたイベントタイプのハンドラ一覧を取得する
2. 登録関数と指定関数が同一かどうかを is で比較する
3. 一致した登録を削除する
4. ハンドラが空になったイベントタイプを辞書から削除する
注意点・今後の拡張
- この実装はイベント発生時の処理を対象にしています。キーの押しっぱなし処理は pg.key.get_pressed() などで別途管理する必要があります。
- off() は関数オブジェクトの同一性で登録を判定します。デコレータで登録した元の関数を解除時にも指定してください。
- ハンドラ内で例外が発生した場合、この実装では例外を捕捉せず、通常どおり呼び出し元へ伝播します。
- 必要に応じて、登録を1回だけ実行する once() や、全登録を解除する clear() などを追加できます。
