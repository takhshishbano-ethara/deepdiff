import logging
import datetime
import uuid
from typing import Union, Optional, Any, List, TYPE_CHECKING, Dict, Tuple, Set, Callable, Iterator, Generator, TypeVar, Protocol
from collections.abc import Iterable, MutableMapping
from collections import defaultdict
from hashlib import sha1, sha256
from pathlib import Path
from enum import Enum
import re
from deepdiff.helper import strings, numbers, times, unprocessed, not_hashed, add_to_frozen_set, convert_item_or_items_into_set_else_none, get_doc, ipranges, convert_item_or_items_into_compiled_regexes_else_none, get_id, type_is_subclass_of_type_group, type_in_type_group, number_to_string, datetime_normalize, KEY_TO_VAL_STR, get_truncate_datetime, dict_, add_root_to_paths, PydanticBaseModel
from deepdiff.base import Base
if TYPE_CHECKING:
    from pytz.tzinfo import BaseTzInfo
    import pandas as pd
    import polars as pl
    import numpy as np
HashableType = Union[str, int, float, bytes, bool, tuple, frozenset, type(None)]
HashResult = Union[str, Any]
HashTuple = Tuple[HashResult, int]
HashesDict = Dict[Any, Union[HashTuple, List[Any]]]
PathType = Union[str, List[str], Set[str]]
RegexType = Union[str, re.Pattern[str], List[Union[str, re.Pattern[str]]]]
NumberToStringFunc = Callable[..., str]
try:
    import pandas
except ImportError:
    pandas = False
try:
    import polars
except ImportError:
    polars = False
try:
    import numpy as np
    booleanTypes: Tuple[type, ...] = (bool, np.bool_)
except ImportError:
    booleanTypes = (bool,)
logger: logging.Logger = logging.getLogger(__name__)
UNPROCESSED_KEY: object = object()
EMPTY_FROZENSET: frozenset = frozenset()
INDEX_VS_ATTRIBUTE: Tuple[str, str] = ('[%s]', '.%s')
HASH_LOOKUP_ERR_MSG: str = '{} is not one of the hashed items.'

def sha256hex(obj: Union[str, bytes]) -> str:
    """Use Sha256 as a cryptographic hash."""
    pass

def sha1hex(obj: Union[str, bytes]) -> str:
    """Use Sha1 as a cryptographic hash."""
    pass
default_hasher: Callable[[Union[str, bytes]], str] = sha256hex

def combine_hashes_lists(items: List[List[str]], prefix: Union[str, bytes]) -> str:
    """
    Combines lists of hashes into one hash
    This can be optimized in future.
    It needs to work with both murmur3 hashes (int) and sha256 (str)
    Although murmur3 is not used anymore.
    """
    pass

class BoolObj(Enum):
    TRUE = 1
    FALSE = 0

def prepare_string_for_hashing(obj: Union[str, bytes, memoryview], ignore_string_type_changes: bool=False, ignore_string_case: bool=False, encodings: Optional[List[str]]=None, ignore_encoding_errors: bool=False) -> str:
    """
    Clean type conversions
    """
    pass
doc = get_doc('deephash_doc.rst')

class DeepHash(Base):
    __doc__ = doc
    hashes: Dict[Any, Any]
    exclude_types_tuple: Tuple[type, ...]
    ignore_repetition: bool
    exclude_paths: Optional[Set[str]]
    include_paths: Optional[Set[str]]
    exclude_regex_paths: Optional[List[re.Pattern[str]]]
    hasher: Callable[[Union[str, bytes]], str]
    use_enum_value: bool
    default_timezone: Union[datetime.timezone, 'BaseTzInfo']
    significant_digits: Optional[int]
    truncate_datetime: Optional[str]
    number_format_notation: str
    ignore_type_in_groups: Any
    ignore_string_type_changes: bool
    ignore_numeric_type_changes: bool
    ignore_string_case: bool
    exclude_obj_callback: Optional[Callable[[Any, str], bool]]
    apply_hash: bool
    type_check_func: Callable[[type, Any], bool]
    number_to_string: Any
    ignore_private_variables: bool
    encodings: Optional[List[str]]
    ignore_encoding_errors: bool
    ignore_iterable_order: bool
    custom_operators: Optional[List[Any]]

    def __init__(self, obj: Any, *, apply_hash: bool=True, custom_operators: Optional[List[Any]]=None, default_timezone: Union[datetime.timezone, 'BaseTzInfo']=datetime.timezone.utc, encodings: Optional[List[str]]=None, exclude_obj_callback: Optional[Callable[[Any, str], bool]]=None, exclude_paths: Optional[PathType]=None, exclude_regex_paths: Optional[RegexType]=None, exclude_types: Optional[Union[List[type], Set[type], Tuple[type, ...]]]=None, hasher: Optional[Callable[[Union[str, bytes]], str]]=None, hashes: Optional[Union[Dict[Any, Any], 'DeepHash']]=None, ignore_encoding_errors: bool=False, ignore_iterable_order: bool=True, ignore_numeric_type_changes: bool=False, ignore_private_variables: bool=True, ignore_repetition: bool=True, ignore_string_case: bool=False, ignore_string_type_changes: bool=False, ignore_type_in_groups: Any=None, ignore_type_subclasses: bool=False, ignore_uuid_types: bool=False, include_paths: Optional[PathType]=None, number_format_notation: str='f', number_to_string_func: Optional[NumberToStringFunc]=None, parent: str='root', significant_digits: Optional[int]=None, truncate_datetime: Optional[str]=None, use_enum_value: bool=False, **kwargs) -> None:
        if kwargs:
            raise ValueError('The following parameter(s) are not valid: %s\nThe valid parameters are obj, hashes, exclude_types, significant_digits, truncate_datetime,exclude_paths, include_paths, exclude_regex_paths, hasher, ignore_repetition, number_format_notation, apply_hash, ignore_type_in_groups, ignore_string_type_changes, ignore_numeric_type_changes, ignore_type_subclasses, ignore_string_case, ignore_uuid_types, number_to_string_func, ignore_private_variables, parent, use_enum_value, default_timezone encodings, ignore_encoding_errors' % ', '.join(kwargs.keys()))
        if isinstance(hashes, MutableMapping):
            self.hashes = hashes
        elif isinstance(hashes, DeepHash):
            self.hashes = hashes.hashes
        else:
            self.hashes = dict_()
        exclude_types = set() if exclude_types is None else set(exclude_types)
        self.exclude_types_tuple = tuple(exclude_types)
        self.ignore_repetition = ignore_repetition
        self.exclude_paths = add_root_to_paths(convert_item_or_items_into_set_else_none(exclude_paths))
        self.include_paths = add_root_to_paths(convert_item_or_items_into_set_else_none(include_paths))
        self.exclude_regex_paths = convert_item_or_items_into_compiled_regexes_else_none(exclude_regex_paths)
        self.hasher = default_hasher if hasher is None else hasher
        self.hashes[UNPROCESSED_KEY] = []
        self.use_enum_value = use_enum_value
        self.default_timezone = default_timezone
        self.significant_digits = self.get_significant_digits(significant_digits, ignore_numeric_type_changes)
        self.truncate_datetime = get_truncate_datetime(truncate_datetime)
        self.number_format_notation = number_format_notation
        self.ignore_type_in_groups = self.get_ignore_types_in_groups(ignore_type_in_groups=ignore_type_in_groups, ignore_string_type_changes=ignore_string_type_changes, ignore_numeric_type_changes=ignore_numeric_type_changes, ignore_type_subclasses=ignore_type_subclasses, ignore_uuid_types=ignore_uuid_types)
        self.ignore_string_type_changes = ignore_string_type_changes
        self.ignore_numeric_type_changes = ignore_numeric_type_changes
        self.ignore_string_case = ignore_string_case
        self.exclude_obj_callback = exclude_obj_callback
        self.apply_hash = apply_hash
        self.type_check_func = type_in_type_group if ignore_type_subclasses else type_is_subclass_of_type_group
        self.number_to_string = number_to_string_func or number_to_string
        self.ignore_private_variables = ignore_private_variables
        self.encodings = encodings
        self.ignore_encoding_errors = ignore_encoding_errors
        self.ignore_iterable_order = ignore_iterable_order
        self.custom_operators = custom_operators
        self._hash(obj, parent=parent, parents_ids=frozenset({get_id(obj)}))
        if self.hashes[UNPROCESSED_KEY]:
            logger.warning('Can not hash the following items: {}.'.format(self.hashes[UNPROCESSED_KEY]))
        else:
            del self.hashes[UNPROCESSED_KEY]
    sha256hex: Callable[[Union[str, bytes]], str] = sha256hex
    sha1hex: Callable[[Union[str, bytes]], str] = sha1hex

    def __getitem__(self, obj: Any, extract_index: Optional[int]=0) -> Any:
        return self._getitem(self.hashes, obj, extract_index=extract_index, use_enum_value=self.use_enum_value)

    @staticmethod
    def _getitem(hashes: Dict[Any, Any], obj: Any, extract_index: Optional[int]=0, use_enum_value: bool=False) -> Any:
        """
        extract_index is zero for hash and 1 for count and None to get them both.
        To keep it backward compatible, we only get the hash by default so it is set to zero by default.
        """
        pass

    def __contains__(self, obj: Any) -> bool:
        result = False
        try:
            result = obj in self.hashes
        except (TypeError, KeyError):
            result = False
        if not result:
            result = get_id(obj) in self.hashes
        return result

    def get(self, key: Any, default: Any=None, extract_index: Optional[int]=0) -> Any:
        """
        Get method for the hashes dictionary.
        It can extract the hash for a given key that is already calculated when extract_index=0
        or the count of items that went to building the object whenextract_index=1.
        """
        pass

    @staticmethod
    def get_key(hashes: Dict[Any, Any], key: Any, default: Any=None, extract_index: Optional[int]=0, use_enum_value: bool=False) -> Any:
        """
        get_key method for the hashes dictionary.
        It can extract the hash for a given key that is already calculated when extract_index=0
        or the count of items that went to building the object whenextract_index=1.
        """
        pass

    def _get_objects_to_hashes_dict(self, extract_index: Optional[int]=0) -> Dict[Any, Any]:
        """
        A dictionary containing only the objects to hashes,
        or a dictionary of objects to the count of items that went to build them.
        extract_index=0 for hashes and extract_index=1 for counts.
        """
        pass

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, DeepHash):
            return self.hashes == other.hashes
        else:
            return self._get_objects_to_hashes_dict() == other
    __req__ = __eq__

    def __repr__(self) -> str:
        """
        Hide the counts since it will be confusing to see them when they are hidden everywhere else.
        """
        from deepdiff.summarize import summarize
        return summarize(self._get_objects_to_hashes_dict(extract_index=0), max_length=500)

    def __str__(self) -> str:
        return str(self._get_objects_to_hashes_dict(extract_index=0))

    def __bool__(self) -> bool:
        return bool(self.hashes)

    def keys(self) -> Any:
        pass

    def values(self) -> Generator[Any, None, None]:
        pass

    def items(self) -> Generator[Tuple[Any, Any], None, None]:
        pass

    def _prep_obj(self, obj: Any, parent: str, parents_ids: frozenset=EMPTY_FROZENSET, is_namedtuple: bool=False, is_pydantic_object: bool=False) -> HashTuple:
        """prepping objects"""
        pass

    def _skip_this(self, obj: Any, parent: str) -> bool:
        pass

    def _prep_dict(self, obj: Union[Dict[Any, Any], MutableMapping], parent: str, parents_ids: frozenset=EMPTY_FROZENSET, print_as_attribute: bool=False, original_type: Optional[type]=None) -> HashTuple:
        pass

    def _prep_iterable(self, obj: Iterable[Any], parent: str, parents_ids: frozenset=EMPTY_FROZENSET) -> HashTuple:
        pass

    def _prep_bool(self, obj: bool) -> BoolObj:
        pass

    def _prep_path(self, obj: Path) -> str:
        pass

    def _prep_number(self, obj: Union[int, float, complex]) -> str:
        pass

    def _prep_ipranges(self, obj) -> str:
        pass

    def _prep_datetime(self, obj: datetime.datetime) -> str:
        pass

    def _prep_date(self, obj: datetime.date) -> str:
        pass

    def _prep_tuple(self, obj: tuple, parent: str, parents_ids: frozenset) -> HashTuple:
        pass

    def _hash(self, obj: Any, parent: str, parents_ids: frozenset=EMPTY_FROZENSET) -> HashTuple:
        """The main hash method"""
        pass
if __name__ == '__main__':
    import doctest
    doctest.testmod()