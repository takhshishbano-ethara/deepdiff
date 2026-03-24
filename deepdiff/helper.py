import sys
import re
import os
import datetime
import uuid
import logging
import warnings
import string
import time
import enum
import ipaddress
from typing import NamedTuple, Any, List, Optional, Dict, Union, TYPE_CHECKING, Tuple, Iterable, Iterator, Set, FrozenSet, Callable, Pattern, Type, TypeVar, Generic, Literal, overload
from collections.abc import Mapping, Sequence, Generator
from ast import literal_eval
from decimal import Decimal, localcontext, InvalidOperation as InvalidDecimalOperation
from itertools import repeat
from orderly_set import StableSetEq as SetOrderedBase
from threading import Timer
if TYPE_CHECKING:
    from pytz.tzinfo import BaseTzInfo

class np_type:
    pass

class pydantic_base_model_type:
    pass

class SetOrdered(SetOrderedBase):

    def __repr__(self) -> str:
        return str(list(self))
try:
    import numpy as np
except ImportError:
    np = None
    np_array_factory = 'numpy not available'
    np_ndarray = np_type
    np_bool_ = np_type
    np_int8 = np_type
    np_int16 = np_type
    np_int32 = np_type
    np_int64 = np_type
    np_uint8 = np_type
    np_uint16 = np_type
    np_uint32 = np_type
    np_uint64 = np_type
    np_intp = np_type
    np_uintp = np_type
    np_float32 = np_type
    np_float64 = np_type
    np_double = np_type
    np_floating = np_type
    np_complex64 = np_type
    np_complex128 = np_type
    np_cdouble = np_type
    np_complexfloating = np_type
    np_datetime64 = np_type
else:
    np_array_factory = np.array
    np_ndarray = np.ndarray
    np_bool_ = np.bool_
    np_int8 = np.int8
    np_int16 = np.int16
    np_int32 = np.int32
    np_int64 = np.int64
    np_uint8 = np.uint8
    np_uint16 = np.uint16
    np_uint32 = np.uint32
    np_uint64 = np.uint64
    np_intp = np.intp
    np_uintp = np.uintp
    np_float32 = np.float32
    np_float64 = np.float64
    np_double = np.double
    np_floating = np.floating
    np_complex64 = np.complex64
    np_complex128 = np.complex128
    np_cdouble = np.cdouble
    np_complexfloating = np.complexfloating
    np_datetime64 = np.datetime64
numpy_numbers: Tuple[Type[Any], ...] = (np_int8, np_int16, np_int32, np_int64, np_uint8, np_uint16, np_uint32, np_uint64, np_intp, np_uintp, np_float32, np_float64, np_double, np_floating, np_complex64, np_complex128, np_cdouble)
numpy_complex_numbers: Tuple[Type[Any], ...] = (np_complexfloating, np_complex64, np_complex128, np_cdouble)
numpy_dtypes: Set[Type[Any]] = set(numpy_numbers)
numpy_dtypes.add(np_bool_)
numpy_dtypes.add(np_datetime64)
numpy_dtype_str_to_type: Dict[str, Type[Any]] = {item.__name__: item for item in numpy_dtypes}
try:
    from pydantic.main import BaseModel as PydanticBaseModel
except ImportError:
    PydanticBaseModel = pydantic_base_model_type
logger = logging.getLogger(__name__)
py_major_version = sys.version_info.major
py_minor_version = sys.version_info.minor
py_current_version: Decimal = Decimal('{}.{}'.format(py_major_version, py_minor_version))
py2 = py_major_version == 2
py3 = py_major_version == 3
py4 = py_major_version == 4
NUMERICS: FrozenSet[str] = frozenset(string.digits)

class EnumBase(str, enum.Enum):

    def __repr__(self) -> str:
        """
        We need to add a single quotes so we can easily copy the value when we do ipdb.
        """
        return f"'{self.name}'"

    def __str__(self) -> str:
        return self.name

def _int_or_zero(value: str) -> int:
    """
    Tries to extract some number from a string.

    12c becomes 12
    """
    pass

def get_semvar_as_integer(version: str) -> int:
    """
    Converts:

    '1.23.5' to 1023005
    """
    pass
dict_ = dict
if py4:
    logger.warning('Python 4 is not supported yet. Switching logic to Python 3.')
    py3 = True
if py2:
    sys.exit('Python 2 is not supported anymore. The last version of DeepDiff that supported Py2 was 3.3.0')
pypy3 = py3 and hasattr(sys, 'pypy_translation_info')
if np and get_semvar_as_integer(np.__version__) < 1019000:
    sys.exit('The minimum required Numpy version is 1.19.0. Please upgrade your Numpy package.')
strings: Tuple[Type[str], Type[bytes], Type[memoryview]] = (str, bytes, memoryview)
unicode_type = str
bytes_type = bytes
only_complex_number: Tuple[Type[Any], ...] = (complex,) + numpy_complex_numbers
only_numbers: Tuple[Type[Any], ...] = (int, float, complex, Decimal) + numpy_numbers
datetimes: Tuple[Type[Any], ...] = (datetime.datetime, datetime.date, datetime.timedelta, datetime.time, np_datetime64)
ipranges: Tuple[Type[Any], ...] = (ipaddress.IPv4Interface, ipaddress.IPv6Interface, ipaddress.IPv4Network, ipaddress.IPv6Network, ipaddress.IPv4Address, ipaddress.IPv6Address)
uuids: Tuple[Type[uuid.UUID]] = (uuid.UUID,)
times: Tuple[Type[Any], ...] = (datetime.datetime, datetime.time, np_datetime64)
numbers: Tuple[Type[Any], ...] = only_numbers + datetimes
NumberType = Union[int, float, complex, Decimal, datetime.datetime, datetime.date, datetime.timedelta, datetime.time, Any]
booleans: Tuple[Type[bool], Type[Any]] = (bool, np_bool_)
basic_types: Tuple[Type[Any], ...] = strings + numbers + uuids + booleans + (type(None),)

class IndexedHash(NamedTuple):
    indexes: List[Any]
    item: Any
current_dir = os.path.dirname(os.path.abspath(__file__))
ID_PREFIX = '!>*id'
KEY_TO_VAL_STR = '{}:{}'
TREE_VIEW = 'tree'
TEXT_VIEW = 'text'
DELTA_VIEW = '_delta'
COLORED_VIEW = 'colored'
COLORED_COMPACT_VIEW = 'colored_compact'
ENUM_INCLUDE_KEYS: List[str] = ['__objclass__', 'name', 'value']

def short_repr(item: Any, max_length: int=15) -> str:
    """Short representation of item if it is too long"""
    pass

class ListItemRemovedOrAdded:
    """Class of conditions to be checked"""
    pass

class OtherTypes:

    def __repr__(self) -> str:
        return 'Error: {}'.format(self.__class__.__name__)
    __str__ = __repr__

class Skipped(OtherTypes):
    pass

class Unprocessed(OtherTypes):
    pass

class NotHashed(OtherTypes):
    pass

class NotPresent:
    """
    In a change tree, this indicated that a previously existing object has been removed -- or will only be added
    in the future.
    We previously used None for this but this caused problem when users actually added and removed None. Srsly guys? :D
    """

    def __repr__(self) -> str:
        return 'not present'
    __str__ = __repr__

class CannotCompare(Exception):
    """
    Exception when two items cannot be compared in the compare function.
    """
    pass
unprocessed = Unprocessed()
skipped = Skipped()
not_hashed = NotHashed()
notpresent = NotPresent()
RemapDict = dict_

class indexed_set(set):
    """
    A set class that lets you get an item by index

    >>> a = indexed_set()
    >>> a.add(10)
    >>> a.add(20)
    >>> a[0]
    10
    """

def add_to_frozen_set(parents_ids: FrozenSet[int], item_id: int) -> FrozenSet[int]:
    pass

def convert_item_or_items_into_set_else_none(items: Union[str, Iterable[str], None]) -> Optional[Set[str]]:
    pass

def add_root_to_paths(paths: Optional[Iterable[str]]) -> Optional[SetOrdered]:
    """
    Sometimes the users want to just pass
    [key] instead of root[key] for example.
    Here we automatically add all sorts of variations that might match
    the path they were supposed to pass. 
    """
    pass
RE_COMPILED_TYPE = type(re.compile(''))

def convert_item_or_items_into_compiled_regexes_else_none(items: Union[str, Pattern[str], Iterable[Union[str, Pattern[str]]], None]) -> Optional[List[Pattern[str]]]:
    pass

def get_id(obj: Any) -> str:
    """
    Adding some characters to id so they are not just integers to reduce the risk of collision.
    """
    pass

def get_type(obj: Any) -> Type[Any]:
    """
    Get the type of object or if it is a class, return the class itself.
    """
    pass

def numpy_dtype_string_to_type(dtype_str: str) -> Type[Any]:
    pass

def type_in_type_group(item: Any, type_group: Tuple[Type[Any], ...]) -> bool:
    pass

def type_is_subclass_of_type_group(item: Any, type_group: Tuple[Type[Any], ...]) -> bool:
    pass

def get_doc(doc_filename: str) -> str:
    pass
number_formatting: Dict[str, str] = {'f': '{:.%sf}', 'e': '{:.%se}'}

def number_to_string(number: Any, significant_digits: int, number_format_notation: Literal['f', 'e']='f') -> Any:
    """
    Convert numbers to string considering significant digits.
    """
    pass

class DeepDiffDeprecationWarning(DeprecationWarning):
    """
    Use this warning instead of DeprecationWarning
    """
    pass

def cartesian_product(a: Iterable[Tuple[Any, ...]], b: Iterable[Any]) -> Iterator[Tuple[Any, ...]]:
    """
    Get the Cartesian product of two iterables

    **parameters**

    a: list of lists
    b: iterable to do the Cartesian product
    """
    pass

def cartesian_product_of_shape(dimentions: Iterable[int], result: Optional[Tuple[Tuple[Any, ...], ...]]=None) -> Iterator[Tuple[Any, ...]]:
    """
    Cartesian product of a dimentions iterable.
    This is mainly used to traverse Numpy ndarrays.

    Each array has dimentions that are defines in ndarray.shape
    """
    pass

def get_numpy_ndarray_rows(obj: Any, shape: Optional[Tuple[int, ...]]=None) -> Generator[Tuple[Tuple[int, ...], Any], None, None]:
    """
    Convert a multi dimensional numpy array to list of rows
    """
    pass

class _NotFound:

    def __eq__(self, other: Any) -> bool:
        return False
    __req__ = __eq__

    def __repr__(self) -> str:
        return 'not found'
    __str__ = __repr__
not_found = _NotFound()
warnings.simplefilter('once', DeepDiffDeprecationWarning)

class RepeatedTimer:
    """
    Threaded Repeated Timer by MestreLion
    https://stackoverflow.com/a/38317060/1497443
    """

    def __init__(self, interval: float, function: Callable[..., Any], *args: Any, **kwargs: Any) -> None:
        self._timer = None
        self.interval = interval
        self.function = function
        self.args = args
        self.start_time = time.time()
        self.kwargs = kwargs
        self.is_running = False
        self.start()

    def _get_duration_sec(self) -> int:
        pass

    def _run(self) -> None:
        pass

    def start(self) -> None:
        pass

    def stop(self) -> int:
        pass

def _eval_decimal(params: str) -> Decimal:
    pass

def _eval_datetime(params: str) -> datetime.datetime:
    pass

def _eval_date(params: str) -> datetime.date:
    pass
LITERAL_EVAL_PRE_PROCESS: List[Tuple[str, str, Callable[[str], Any]]] = [('Decimal(', ')', _eval_decimal), ('datetime.datetime(', ')', _eval_datetime), ('datetime.date(', ')', _eval_date)]

def literal_eval_extended(item: str) -> Any:
    """
    An extended version of literal_eval
    """
    pass

def time_to_seconds(t: datetime.time) -> int:
    pass

def datetime_normalize(truncate_datetime: Union[str, None], obj: Union[datetime.datetime, datetime.time], default_timezone: Union[datetime.timezone, 'BaseTzInfo']=datetime.timezone.utc) -> Any:
    pass

def has_timezone(dt: datetime.datetime) -> bool:
    """
    Function to check if a datetime object has a timezone

    Checking dt.tzinfo.utcoffset(dt) ensures that the datetime object is truly timezone-aware
    because some datetime objects may have a tzinfo attribute that is not None but still
    doesn't provide a valid offset.

    Certain tzinfo objects, such as pytz.timezone(None), can exist but do not provide meaningful UTC offset information.
    If tzinfo is present but calling .utcoffset(dt) returns None, the datetime is not truly timezone-aware.
    """
    pass

def get_truncate_datetime(truncate_datetime: Union[str, None]) -> Union[str, None]:
    """
    Validates truncate_datetime value
    """
    pass

def cartesian_product_numpy(*arrays: Any) -> Any:
    """
    Cartesian product of Numpy arrays by Paul Panzer
    https://stackoverflow.com/a/49445693/1497443
    """
    pass

def diff_numpy_array(A: Any, B: Any) -> Any:
    """
    Numpy Array A - B
    return items in A that are not in B
    By Divakar
    https://stackoverflow.com/a/52417967/1497443
    """
    pass
PYTHON_TYPE_TO_NUMPY_TYPE: Dict[Type[Any], Type[Any]] = {int: np_int64, float: np_float64, Decimal: np_float64}

def get_homogeneous_numpy_compatible_type_of_seq(seq: Sequence[Any]) -> Union[Type[Any], Literal[False]]:
    """
    Return with the numpy dtype if the array can be converted to a non-object numpy array.
    Originally written by mgilson https://stackoverflow.com/a/13252348/1497443
    This is the modified version.
    """
    pass

def detailed__dict__(obj: Any, ignore_private_variables: bool=True, ignore_keys: FrozenSet[str]=frozenset(), include_keys: Optional[List[str]]=None) -> Dict[str, Any]:
    """
    Get the detailed dictionary of an object.

    This is used so we retrieve object properties too.
    """
    pass

def named_tuple_repr(self: NamedTuple) -> str:
    pass

class OpcodeTag(EnumBase):
    insert = 'insert'
    delete = 'delete'
    equal = 'equal'
    replace = 'replace'

class Opcode(NamedTuple):
    tag: str
    t1_from_index: int
    t1_to_index: int
    t2_from_index: int
    t2_to_index: int
    old_values: Optional[List[Any]] = None
    new_values: Optional[List[Any]] = None
    __repr__ = __str__ = named_tuple_repr

class FlatDataAction(EnumBase):
    values_changed = 'values_changed'
    type_changes = 'type_changes'
    set_item_added = 'set_item_added'
    set_item_removed = 'set_item_removed'
    dictionary_item_added = 'dictionary_item_added'
    dictionary_item_removed = 'dictionary_item_removed'
    iterable_item_added = 'iterable_item_added'
    iterable_item_removed = 'iterable_item_removed'
    iterable_item_moved = 'iterable_item_moved'
    iterable_items_inserted = 'iterable_items_inserted'
    iterable_items_deleted = 'iterable_items_deleted'
    iterable_items_replaced = 'iterable_items_replaced'
    iterable_items_equal = 'iterable_items_equal'
    attribute_removed = 'attribute_removed'
    attribute_added = 'attribute_added'
    unordered_iterable_item_added = 'unordered_iterable_item_added'
    unordered_iterable_item_removed = 'unordered_iterable_item_removed'
    initiated = 'initiated'
OPCODE_TAG_TO_FLAT_DATA_ACTION = {OpcodeTag.insert: FlatDataAction.iterable_items_inserted, OpcodeTag.delete: FlatDataAction.iterable_items_deleted, OpcodeTag.replace: FlatDataAction.iterable_items_replaced, OpcodeTag.equal: FlatDataAction.iterable_items_equal}
FLAT_DATA_ACTION_TO_OPCODE_TAG = {v: i for i, v in OPCODE_TAG_TO_FLAT_DATA_ACTION.items()}
UnkownValueCode: str = 'unknown___'

class FlatDeltaRow(NamedTuple):
    path: List
    action: FlatDataAction
    value: Optional[Any] = UnkownValueCode
    old_value: Optional[Any] = UnkownValueCode
    type: Optional[Any] = UnkownValueCode
    old_type: Optional[Any] = UnkownValueCode
    new_path: Optional[List] = None
    t1_from_index: Optional[int] = None
    t1_to_index: Optional[int] = None
    t2_from_index: Optional[int] = None
    t2_to_index: Optional[int] = None
    __repr__ = __str__ = named_tuple_repr
JSON = Union[Dict[str, str], List[str], List[int], Dict[str, 'JSON'], List['JSON'], str, int, float, bool, None]

class SummaryNodeType(EnumBase):
    dict = 'dict'
    list = 'list'
    leaf = 'leaf'