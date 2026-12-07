from collections import defaultdict
from collections.abc import Callable, Hashable
from dataclasses import dataclass
from typing import Any

import pygame as pg


class IdxDict:
    """辞書にキーとは別の一意なIDを追加して管理するクラス。"""
    def __init__(self):
        self.next_id: int = 0
        self.key2id: dict[Hashable, int] = {}  #key->id
        self.id2elem: dict[int, tuple[Any, Any]] = {}  #id->(key, value)

    def __repr__(self):
        items = [f"ID:{i} ({k!r}: {v!r})" for i, (k, v) in self.id2elem.items()]
        return "{" + ", ".join(items) + "}"

    def add(self, key: Any, value: Any) -> int:
        """
        要素を追加、または既存の要素を更新する。

        指定したキーが既に登録されている場合は、
        IDを維持したまま値を更新する。

        登録されていないキーの場合は、新しいIDを発行する。

        引数
        key:
            要素を識別するためのキー。重複不可。

        value:
            登録する値。

        戻り値:
            登録または更新された要素のID。
        """
        #既に登録されている場合
        if key in self.key2id:
            itemid = self.key2id[key]
            self.id2elem[itemid] = (key, value)

            return itemid

        #登録されていない場合
        itemid = self.next_id
        self.next_id += 1

        self.key2id[key] = itemid
        self.id2elem[itemid] = (key, value)

        return itemid

    def get_by_id(self, itemid: int, needkey: bool=True) -> tuple[Any, Any] | Any:
        """
        IDを指定して要素を取得する。

        引数
        itemid:
            取得する要素のID。

        needkey: bool
            Trueの場合は(key, value)を返す。
            Falseの場合はvalueのみを返す。
            デフォルトはTrue。

        戻り値:
            needkeyの指定に応じた要素。
        """
        elem = self.id2elem[itemid]

        if needkey:
            return elem

        return elem[1]

    def get_by_key(self, key: int, needid: bool=True) -> tuple[Any, Any] | Any:
        """
        キーを指定して要素を取得する。

        引数
        key:
            取得する要素のキー。

        needid: bool
            Trueの場合は(id, (key, value))を返す。
            Falseの場合は(key, value)を返す。
            デフォルトはTrue。

        戻り値:
            needidの指定に応じた要素。
        """
        itemid = self.key2id[key]
        value = self.id2elem[itemid]

        if needid:
            return (itemid, value)

        return value

    def del_by_id(self, itemid: int) -> Any:
        """
        IDを指定して要素を削除する。削除した要素のキーとIDの対応関係も同時に削除する。
        引数
        itemid:
            削除する要素のID。

        戻り値:
            削除した要素のvalue。
        """
        key, value = self.id2elem.pop(itemid)
        del self.key2id[key]
        return value

    def del_by_key(self, key: Any) -> Any:
        """
        Keyを指定して要素を削除する。削除した要素のキーとIDの対応関係も同時に削除する。
        引数
        key:
            削除する要素のKey。

        戻り値:
            削除した要素のvalue。
        """
        itemid = self.key2id[key]
        return self.del_by_id(itemid)

@dataclass
class EventHandler:
    func: Callable[[pg.event.Event], None]
    condition: dict[str, Any]

#イベントハンドラ
class Event:
    def __init__(self):
        self.handler: defaultdict[int, list] = defaultdict(list)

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
