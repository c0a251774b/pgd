from collections import defaultdict

import pygame as pg


#イベントハンドラ
class Event:
    def __init__(self):
        self.handler = defaultdict(list)

    #ハンドラに登録するデコレータ
    def on(self, event_type: int, **condition):
        def decorator(func):
            self.handler[event_type].append((func, condition))

            return func
        return decorator

    #イベントが起こった際、持っている関数を実行する関数
    def execute(self, event: pg.event.Event):
        for func, condition in self.handler[event]:
            if all(getattr(event, name, None) == value for name, value in condition.items()):
                func()
