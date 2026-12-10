from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import pygame as pg

from containers import MultiDict


@dataclass
class EventHandler:
    func: Callable[[pg.event.Event], None]
    condition: dict[str, Any]

    def __eq__(self, other):
        if not isinstance(other, EventHandler):
            return NotImplemented

        return self.func is other.func and self.condition == other.condition

#イベントハンドラ
class Event:
    def __init__(self):
        self.handler: defaultdict[int, list[EventHandler]] = defaultdict(list)

    #ハンドラに登録するデコレータ
    def on(self, event_type: int, **condition):
        """
        イベントを登録するデコレータ
        引数
        event_type: int
            対象とするイベントの種類。(pygame.QUITなど)

        **condition:
            イベントが持つ情報を使った実行条件。
            指定した情報が、指定した値と一致した場合のみ関数を実行する。
            例：eventがKEYDOWNだった時、key=pg.K_SPACE と指定すると、スペースキーが押された場合のみ実行する。

        登録する関数は、eventオブジェクトを受け取れる形にしてください
        """
        def decorator(func):
            handlers = self.handler[event_type]

            #重複の削除
            if any(handler.func is func for handler in handlers):
                raise ValueError(f"{func.__name__}は既に登録されています。 イベントの種類:{event_type}")

            handlers.append(EventHandler(func, condition))

            return func
        return decorator

    #ハンドラから関数を削除するメソッド
    def off(self, event_type: int, *funcs) -> list:
        """
        イベントと紐づいている関数を削除するメソッド
        引数
        event_type: int
            対象とするイベントの種類。(pygame.QUITなど)

        *funcs:
            削除したい関数。複数受け取りが可能

        戻り値
        　　　　削除した関数のリスト

        イベントの実行中に登録・削除を行った場合、変更は次回以降のイベント処理から反映されます。
        """
        handlerlst = self.handler.get(event_type)
        result = []

        if handlerlst is None:
            return result

        for func in funcs:
            for handler in handlerlst[:]: #ループ時にlistを弄るとインデックスがズレるため、コピーを使用
                if handler.func is func:
                    handlerlst.remove(handler)
                    result.append(func)
                    break

        if not handlerlst:
            del self.handler[event_type]

        return result

    #イベントが起こった際、持っている関数を実行する関数
    def execute(self, event: pg.event.Event):
        """
        発生したイベントに対応するハンドラを実行する。

        引数
        event: pg.event.Event
            発生したpygameのイベントオブジェクト。登録時に指定された条件と一致する関数のみ実行する。
        """
        for handler in self.handler.get(event.type, [])[:]:
            if all(hasattr(event, name) and getattr(event, name, None) == value for name, value in handler.condition.items()):
                handler.func(event)
