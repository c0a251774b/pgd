from collections.abc import Hashable, Iterator
from typing import Any, Literal

_MISSING = object()

class IdxDict:
    """
    キーとは別に一意なIDを付与して要素を管理するクラス。
    各要素はIDとキーの両方で識別できる。
    """
    def __init__(self) -> None:
        self.next_id: int = 0
        self.key2id: dict[Hashable, int] = {}  #key->id
        self.id2elem: dict[int, tuple[Hashable, Any]] = {}  #id->(key, value)

    # 特殊メソッド=====================================
    def __repr__(self) -> str:
        items = [f"ID:{i} ({k!r}: {v!r})" for i, (k, v) in self.id2elem.items()]
        return "{" + ", ".join(items) + "}"

    def __len__(self) -> int:
        return len(self.id2elem)

    def __iter__(self) -> Iterator[tuple[int, Hashable, Any]]:
        return ((itemid, key, value) for itemid, (key, value) in self.id2elem.items())

    # =============================================

    def set(self, key: Hashable, value: Any) -> int:
        """
        要素を追加、または既存の要素を更新する。

        指定したキーが既に登録されている場合は、
        既存のIDを維持したまま値を更新する。

        登録されていないキーの場合は、新しいIDを発行する。

        Parameters
        ----------
        key : Any
            要素を識別するためのキー。
            辞書のキーとして使用可能なオブジェクトを指定する。
        value : Any
            登録または更新する値。

        Returns
        -------
        int
            登録または更新された要素のID。

        Notes
        -----
            既存のキーを指定して更新しても、IDは変更されない。
            新しいIDはnext_idを使用して発行される。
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

    def get(self, attr: Hashable, by: Literal["id", "key"]) -> tuple[int, Hashable, Any]:
        """
        iIDまたはキーを指定して要素を取得する。

        Parameters
        ----------
        attr : Hashable
            取得する要素のIDまたはキー。
        by : Literal["id", "key"]
            検索方法。
            "id" の場合はIDで検索し、
            "key" の場合はキーで検索する。

        Returns
        -------
        tuple
            (id, key, value) の形式で要素を返す。

        Raises
        ------
        TypeError
            byにidが指定されているのに、attrがintでない場合
        ValueError
            byに"id"または"key"以外が指定された場合。
        KeyError
            指定されたIDまたはキーが存在しない場合。
        """
        if by == "id":
            if type(attr) is not int:
                raise TypeError

            itemid = attr

        elif by == "key":
            itemid = self.key2id[attr]

        else:
            raise ValueError

        return (itemid, *self.id2elem[itemid])

    def delete(self, attr: Hashable, by: Literal["id", "key"]) -> Any:
        """
        IDまたはキーを指定して要素を削除する。

        要素を削除すると、IDとキーの対応関係も同時に削除する。

        Parameters
        ----------
        attr : Any
            削除する要素のIDまたはキー。
        by : Literal["id", "key"]
            削除方法。
            "id" の場合はIDで指定し、
            "key" の場合はキーで指定する。

        Returns
        -------
        Any
            削除した要素の値。

        Raises
        ------
        TypeError
            byにidが指定されているのに、attrがintでない場合
        ValueError
            byに"id"または"key"以外が指定された場合。
        KeyError
            指定されたIDまたはキーが存在しない場合。

        Notes
        -----
        削除されたIDは再利用されない。
        """
        if by == "id":
            if type(attr) is not int:
                raise TypeError

            key, value = self.id2elem.pop(attr)

        elif by == "key":
            itemid = self.key2id[attr]
            key, value = self.id2elem.pop(itemid)

        else:
            raise ValueError

        del self.key2id[key]
        return value

    def has(self, attr: Hashable, by: Literal["id", "key"]) -> bool:
        """
        IDまたはキーを指定して要素の存在を確認する。

        Parameters
        ----------
        attr : Any
            存在を確認する要素のIDまたはキー。
        by : Literal["id", "key"]
            検索方法。
            "id" の場合はIDで検索し、
            "key" の場合はキーで検索する。

        Returns
        -------
        bool
            要素が存在する場合はTrue、
            存在しない場合はFalse。

        Raises
        ------
        ValueError
            byに"id"または"key"以外が指定された場合。
        """
        if by == "id":
            if type(attr) is not int:
                raise TypeError

            return attr in self.id2elem

        if by == "key":
            return attr in self.key2id

        raise ValueError

    def reset(self) -> None:
        """
        登録された全要素を削除し、ID発行カウンタを0に戻す。
        """
        self.next_id = 0
        self.id2elem.clear()
        self.key2id.clear()

    def clear(self) -> None:
        """
        登録された全要素を削除し、ID発行カウンタは0に戻らない。
        """
        self.id2elem.clear()
        self.key2id.clear()


class CycleList:
    """
    インデックスおよびイテレータがループするデータ構造を持ったオブジェクト
    基本的にインスタンス生成後に値を変更することを想定していません
    また、__getitem__では、スライスを受け付ける仕様にしていません
    """
    # 特殊メソッド
    # ================================
    def __init__(self, *args):
        if not args:
            raise ValueError

        self.items = args
        self.length = len(self.items)

    def __len__(self):
        return self.length

    def __getitem__(self, index: int | slice):
        if isinstance(index, int):
            return self.items[index % self.length]

        # スライスはいったん受け付けない方向性にしました
        # if isinstance(index, slice):
            # # ==================================
            # step = index.step if index.step is not None else 1

            # if step == 0:
            #     raise ValueError

            # start = index.start

            # if start is None:
            #     start = 0 if step > 0 else self.length - 1

            # stop = index.stop

            # if stop is None:
            #     stop = start + (self.length if step > 0 else -self.length)

            # return [self.items[i % self.length] for i in range(start, stop, step)]
            # # ==================================

        raise TypeError("Index must be an integer")

    def __iter__(self):
        while True:
            yield from self.items
    # ================================

    def cycle(self, times: int=-1) -> Iterator[Any]:
        """
        指定回数繰り返したイテレータを返すメソッド
        Parameters
        ----------
        times : int
            繰り返しの回数。-1で無限ループになる

        Yield
        -------
        Any
            登録された要素を順番に返す。

        Exception
        -------
        ValueError
            利用できる値(-1<=timesを満たす整数)でない場合
        """
        if type(times) is not int or times < -1:
            raise ValueError

        count = 0

        while times == -1 or count < times:
            yield from self.items
            count += 1


class MultiDict:
    """
    1つのキーに対して、複数の値を登録できるオブジェクト
    キーの重複不可、値の重複不可
    """
    # 特殊メソッド
    # =================================
    def __init__(self):
        self.data: dict[Hashable, list[Any]] = {}

    def __len__(self) -> int:
        return len(self.data)

    def __contains__(self, key: Hashable) -> bool:
        return key in self.data

    def __setitem__(self, key: Hashable, value: Any):
        valuelst = self.data.setdefault(key, [])

        if any(value is item or value == item for item in valuelst):
            raise ValueError

        valuelst.append(value)

    def __getitem__(self, key: Hashable) -> list[Any]:
        return self.data[key][:]

    def __delitem__(self, key: Hashable):
        del self.data[key]

    def __iter__(self) -> Iterator[Any]:
        return iter(self.data)
    # =================================

    def clear(self):
        """
        全ての要素を削除するメソッド
        """
        self.data.clear()

    def pop(self, key: Hashable) -> Any:
        """
        要素を取り出して削除するメソッド
        Parameters
        ----------
        key : Hashable
            要素のkey

        return
        -------
        Any
            削除した要素
        """
        return self.data.pop(key)

    def get(self, key: Hashable, default: Any = None) -> list[Any] | Any:
        """
        要素を取得するメソッド
        Parameters
        ----------
        key: Hashable
            要素のkey

        default: Any
            keyが存在しなかった場合に返す値

        return
        -------
        list[Any]
            keyが存在する場合、そのkeyに対応する要素を返す

        Any
            keyが存在しなかった場合、引数で設定されたdefaultを返す。defaultのデフォルト値はNone
        """
        value = self.data.get(key)
        return value[:] if value is not None else default

    def remove(self, key: Hashable, value: Any) -> Any:
        """
        指定したkeyの指定した要素を削除
        Parameters
        ----------
        key: Hashable
            削除する要素のkey

        value: Any
            削除する要素

        Return
        -------
        Any
            消した要素を返す

        Exception
        -------
        ValueError
            指定した要素が存在しない場合
        """
        valuelst = self.data[key]

        for i, item in enumerate(valuelst):
            if value is item or value == item:
                result = valuelst.pop(i)

                if not valuelst:
                    del self.data[key]

                return result

        raise ValueError

    def items(self) -> Iterator[tuple[Hashable, list[Any]]]:
        """
        keyとvalueが順番に帰ってくるイテレータを返すメソッド
        Return
        -------
        Iterator[tuple[Hashable, list[Any]]]:
            登録された要素を順番に返すイテレータ
        """
        return ((key, values[:]) for key, values in self.data.items())

    def has(self, key: Hashable, value: Any = _MISSING) -> bool:
        """
        指定した要素が存在するかをbool値で返すメソッド
        Parameters
        ----------
        key: Hashable
            検索するkey

        value: Any
            検索する要素

        Return
        -------
        指定した要素が存在していた True
        指定した要素が存在していなかった False

        keyだけを検索する場合はkeyのみ引数に、valueまで含めて検索する場合は第2引数に要素を入れてください
        """

        if value is _MISSING:
            return key in self.data

        return key in self.data and value in self.data[key]
