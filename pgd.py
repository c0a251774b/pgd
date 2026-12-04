from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass

import pygame as pg


class IdxDict:
    """辞書にキーとは別のIDを追加したもの"""
    def __init__(self):
        self.next_id = 0
        self.key2id = {}  #key->id
        self.id2elem = {}  #id->(key, value)

    def __repr__(self):
        items = [f"ID:{i} ({k!r}: {v!r})" for i, (k, v) in self.id2elem.items()]
        return "{" + ", ".join(items) + "}"

    def add(self, key, value):
        """重複不可、追加と更新どちらも行います。"""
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

    def get_by_id(self, itemid):
        return self.id2elem[itemid]

    def get_by_key(self, key):
        return self.id2elem[self.key2id[key]]

    def del_by_id(self, itemid):
        key, value = self.id2elem.pop(itemid)
        del self.key2id[key]
        return value

    def del_by_key(self, key):
        itemid = self.key2id[key]
        return self.del_by_id(itemid)

@dataclass
class EventHandler:
    func: Callable
    condition: dict

#イベントハンドラ
class Event:
    def __init__(self):
        self.handler = defaultdict(list)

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
            self.handler[event_type].append(EventHandler(func, condition))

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
            if all(getattr(event, name, None) == value for name, value in handler.condition.items()):
                handler.func(event)
