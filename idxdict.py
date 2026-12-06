class IdxDict:
    """辞書にキーとは別の一意なIDを追加して管理するクラス。"""
    def __init__(self):
        self.next_id = 0
        self.key2id = {}  #key->id
        self.id2elem = {}  #id->(key, value)

    # 特殊メソッド=====================================
    def __repr__(self):
        items = [f"ID:{i} ({k!r}: {v!r})" for i, (k, v) in self.id2elem.items()]
        return "{" + ", ".join(items) + "}"

    def __len__(self):
        return len(self.id2elem)

    def __iter__(self):
        return ((itemid, key, value) for itemid, (key, value) in self.id2elem.items())

    # =============================================

    def add(self, key, value):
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

    def get_by_id(self, itemid, needkey=True):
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

    def get_by_key(self, key, needid=True):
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

    def del_by_id(self, itemid):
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

    def del_by_key(self, key):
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
