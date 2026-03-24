import re
from collections.abc import MutableMapping, Iterable
from typing import Any, Dict, FrozenSet, List, Pattern, Set, Union, Tuple
from deepdiff.helper import SetOrdered
import logging
from deepdiff.helper import strings, numbers, add_to_frozen_set, get_doc, dict_, RE_COMPILED_TYPE, ipranges
logger = logging.getLogger(__name__)
doc = get_doc('search_doc.rst')

class DeepSearch(Dict[str, Union[Dict[str, Any], SetOrdered, List[str]]]):
    """
    **DeepSearch**

    Deep Search inside objects to find the item matching your criteria.

    **Parameters**

    obj : The object to search within

    item : The item to search for

    verbose_level : int >= 0, default = 1.
        Verbose level one shows the paths of found items.
        Verbose level 2 shows the path and value of the found items.

    exclude_paths: list, default = None.
        List of paths to exclude from the report.

    exclude_types: list, default = None.
        List of object types to exclude from the report.

    case_sensitive: Boolean, default = False

    match_string: Boolean, default = False
        If True, the value of the object or its children have to exactly match the item.
        If False, the value of the item can be a part of the value of the object or its children

    use_regexp: Boolean, default = False

    strict_checking: Boolean, default = True
        If True, it will check the type of the object to match, so when searching for '1234',
        it will NOT match the int 1234. Currently this only affects the numeric values searching.

    **Returns**

        A DeepSearch object that has the matched paths and matched values.

    **Supported data types**

    int, string, unicode, dictionary, list, tuple, set, frozenset, OrderedDict, NamedTuple and custom objects!

    **Examples**

    Importing
        >>> from deepdiff import DeepSearch
        >>> from pprint import pprint

    Search in list for string
        >>> obj = ["long somewhere", "string", 0, "somewhere great!"]
        >>> item = "somewhere"
        >>> ds = DeepSearch(obj, item, verbose_level=2)
        >>> print(ds)
        {'matched_values': {'root[3]': 'somewhere great!', 'root[0]': 'long somewhere'}}

    Search in nested data for string
        >>> obj = ["something somewhere", {"long": "somewhere", "string": 2, 0: 0, "somewhere": "around"}]
        >>> item = "somewhere"
        >>> ds = DeepSearch(obj, item, verbose_level=2)
        >>> pprint(ds, indent=2)
        { 'matched_paths': {"root[1]['somewhere']": 'around'},
          'matched_values': { 'root[0]': 'something somewhere',
                              "root[1]['long']": 'somewhere'}}

    """
    warning_num: int = 0

    def __init__(self, obj: Any, item: Any, exclude_paths: Union[SetOrdered, Set[str], List[str]]=SetOrdered(), exclude_regex_paths: Union[SetOrdered, Set[Union[str, Pattern[str]]], List[Union[str, Pattern[str]]]]=SetOrdered(), exclude_types: Union[SetOrdered, Set[type], List[type]]=SetOrdered(), verbose_level: int=1, case_sensitive: bool=False, match_string: bool=False, use_regexp: bool=False, strict_checking: bool=True, **kwargs: Any) -> None:
        if kwargs:
            raise ValueError('The following parameter(s) are not valid: %s\nThe valid parameters are obj, item, exclude_paths, exclude_types,\ncase_sensitive, match_string and verbose_level.' % ', '.join(kwargs.keys()))
        self.obj: Any = obj
        self.case_sensitive: bool = case_sensitive if isinstance(item, strings) else True
        item = item if self.case_sensitive else item.lower() if isinstance(item, str) else item
        self.exclude_paths: SetOrdered = SetOrdered(exclude_paths)
        self.exclude_regex_paths: List[Pattern[str]] = [re.compile(exclude_regex_path) for exclude_regex_path in exclude_regex_paths]
        self.exclude_types: SetOrdered = SetOrdered(exclude_types)
        self.exclude_types_tuple: tuple[type, ...] = tuple(exclude_types)
        self.verbose_level: int = verbose_level
        self.update(matched_paths=self.__set_or_dict(), matched_values=self.__set_or_dict(), unprocessed=[])
        self.matched_paths: Union[Dict[str, Any], SetOrdered]
        self.matched_values: Union[Dict[str, Any], SetOrdered]
        self.unprocessed: List[str]
        self.use_regexp: bool = use_regexp
        if not strict_checking and (isinstance(item, numbers) or isinstance(item, ipranges)):
            item = str(item)
        if self.use_regexp:
            try:
                item = re.compile(item)
            except TypeError as e:
                raise TypeError(f'The passed item of {item} is not usable for regex: {e}') from None
        self.strict_checking: bool = strict_checking
        self.match_string: bool = match_string
        self.__search(obj, item, parents_ids=frozenset({id(obj)}))
        empty_keys = [k for k, v in self.items() if not v]
        for k in empty_keys:
            del self[k]

    def __set_or_dict(self) -> Union[Dict[str, Any], SetOrdered]:
        pass

    def __report(self, report_key: str, key: str, value: Any) -> None:
        pass

    def __search_obj(self, obj: Any, item: Any, parent: str, parents_ids: FrozenSet[int]=frozenset(), is_namedtuple: bool=False) -> None:
        """Search objects"""
        pass

    def __skip_this(self, item: Any, parent: str) -> bool:
        pass

    def __search_dict(self, obj: Union[Dict[Any, Any], MutableMapping[Any, Any]], item: Any, parent: str, parents_ids: FrozenSet[int]=frozenset(), print_as_attribute: bool=False) -> None:
        """Search dictionaries"""
        pass

    def __search_iterable(self, obj: Iterable[Any], item: Any, parent: str='root', parents_ids: FrozenSet[int]=frozenset()) -> None:
        """Search iterables except dictionaries, sets and strings."""
        pass

    def __search_str(self, obj: Union[str, bytes, memoryview], item: Union[str, bytes, memoryview, Pattern[str]], parent: str) -> None:
        """Compare strings"""
        pass

    def __search_numbers(self, obj: Any, item: Any, parent: str) -> None:
        pass

    def __search_tuple(self, obj: Tuple[Any, ...], item: Any, parent: str, parents_ids: FrozenSet[int]) -> None:
        pass

    def __search(self, obj: Any, item: Any, parent: str='root', parents_ids: FrozenSet[int]=frozenset()) -> None:
        """The main search method"""
        pass

class grep:
    __doc__ = doc

    def __init__(self, item: Any, **kwargs: Any) -> None:
        self.item: Any = item
        self.kwargs: Dict[str, Any] = kwargs

    def __ror__(self, other: Any) -> 'DeepSearch':
        return DeepSearch(obj=other, item=self.item, **self.kwargs)
if __name__ == '__main__':
    import doctest
    doctest.testmod()