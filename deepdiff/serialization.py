import pickle
import sys
import io
import os
import json
import uuid
import logging
import re
import builtins
import datetime
import decimal
import orderly_set
import collections
import ipaddress
import base64
from copy import deepcopy, copy
from functools import partial
from collections.abc import Mapping, KeysView
from typing import Callable, Optional, Union, overload, Literal, Any
from deepdiff.helper import strings, get_type, TEXT_VIEW, np_float32, np_float64, np_int32, np_int64, np_ndarray, Opcode, SetOrdered, pydantic_base_model_type, PydanticBaseModel, NotPresent, ipranges
from deepdiff.model import DeltaResult
try:
    import orjson
except ImportError:
    orjson = None
logger = logging.getLogger(__name__)

class UnsupportedFormatErr(TypeError):
    pass
NONE_TYPE = type(None)
CSV_HEADER_MAX_CHUNK_SIZE = 2048
MODULE_NOT_FOUND_MSG = 'DeepDiff Delta did not find {} in your modules. Please make sure it is already imported.'
FORBIDDEN_MODULE_MSG = "Module '{}' is forbidden. You need to explicitly pass it by passing a safe_to_import parameter"
DELTA_IGNORE_ORDER_NEEDS_REPETITION_REPORT = 'report_repetition must be set to True when ignore_order is True to create the delta object.'
DELTA_ERROR_WHEN_GROUP_BY = 'Delta can not be made when group_by is used since the structure of data is modified from the original form.'
SAFE_TO_IMPORT = frozenset({'builtins.range', 'builtins.complex', 'builtins.set', 'builtins.frozenset', 'builtins.slice', 'builtins.str', 'builtins.bytes', 'builtins.list', 'builtins.tuple', 'builtins.int', 'builtins.float', 'builtins.dict', 'builtins.bool', 'builtins.bin', 'builtins.None', 'datetime.datetime', 'datetime.time', 'datetime.timedelta', 'decimal.Decimal', 'uuid.UUID', 'orderly_set.sets.OrderedSet', 'orderly_set.sets.OrderlySet', 'orderly_set.sets.StableSetEq', 'deepdiff.helper.SetOrdered', 'collections.namedtuple', 'collections.OrderedDict', 're.Pattern', 'deepdiff.helper.Opcode', 'ipaddress.IPv4Interface', 'ipaddress.IPv6Interface', 'ipaddress.IPv4Network', 'ipaddress.IPv6Network', 'ipaddress.IPv4Address', 'ipaddress.IPv6Address', 'collections.abc.KeysView'})
TYPE_STR_TO_TYPE = {'range': range, 'complex': complex, 'set': set, 'frozenset': frozenset, 'slice': slice, 'str': str, 'bytes': bytes, 'list': list, 'tuple': tuple, 'int': int, 'float': float, 'dict': dict, 'bool': bool, 'bin': bin, 'None': None, 'NoneType': None, 'datetime': datetime.datetime, 'time': datetime.time, 'timedelta': datetime.timedelta, 'Decimal': decimal.Decimal, 'SetOrdered': SetOrdered, 'namedtuple': collections.namedtuple, 'OrderedDict': collections.OrderedDict, 'Pattern': re.Pattern, 'iprange': str, 'IPv4Address': ipaddress.IPv4Address, 'IPv6Address': ipaddress.IPv6Address, 'KeysView': list}

class ModuleNotFoundError(ImportError):
    """
    Raised when the module is not found in sys.modules
    """
    pass

class ForbiddenModule(ImportError):
    """
    Raised when a module is not explicitly allowed to be imported
    """
    pass

class SerializationMixin:

    def to_json_pickle(self):
        """
        :ref:`to_json_pickle_label`
        Get the json pickle of the diff object. Unless you need all the attributes and functionality of DeepDiff, running to_json() is the safer option that json pickle.
        """
        pass

    @classmethod
    def from_json_pickle(cls, value):
        """
        :ref:`from_json_pickle_label`
        Load DeepDiff object with all the bells and whistles from the json pickle dump.
        Note that json pickle dump comes from to_json_pickle
        """
        pass

    def to_json(self, default_mapping: Optional[dict]=None, force_use_builtin_json=False, **kwargs):
        """
        Dump json of the text view.
        **Parameters**

        default_mapping : dictionary(optional), a dictionary of mapping of different types to json types.

        by default DeepDiff converts certain data types. For example Decimals into floats so they can be exported into json.
        If you have a certain object type that the json serializer can not serialize it, please pass the appropriate type
        conversion through this dictionary.

        force_use_builtin_json: Boolean, default = False
            When True, we use Python's builtin Json library for serialization,
            even if Orjson is installed.


        kwargs: Any other kwargs you pass will be passed on to Python's json.dumps()

        **Example**

        Serialize custom objects
            >>> class A:
            ...     pass
            ...
            >>> class B:
            ...     pass
            ...
            >>> t1 = A()
            >>> t2 = B()
            >>> ddiff = DeepDiff(t1, t2)
            >>> ddiff.to_json()
            TypeError: We do not know how to convert <__main__.A object at 0x10648> of type <class '__main__.A'> for json serialization. Please pass the default_mapping parameter with proper mapping of the object to a basic python type.

            >>> default_mapping = {A: lambda x: 'obj A', B: lambda x: 'obj B'}
            >>> ddiff.to_json(default_mapping=default_mapping)
            '{"type_changes": {"root": {"old_type": "A", "new_type": "B", "old_value": "obj A", "new_value": "obj B"}}}'
        """
        pass

    def to_dict(self, view_override: Optional[str]=None) -> dict:
        """
        convert the result to a python dictionary. You can override the view type by passing view_override.

        **Parameters**

        view_override: view type, default=None,
            override the view that was used to generate the diff when converting to the dictionary.
            The options are the text or tree.
        """
        pass

    def _to_delta_dict(self, directed: bool=True, report_repetition_required: bool=True, always_include_values: bool=False) -> dict:
        """
        Dump to a dictionary suitable for delta usage.
        Unlike to_dict, this is not dependent on the original view that the user chose to create the diff.

        **Parameters**

        directed : Boolean, default=True, whether to create a directional delta dictionary or a symmetrical

        Note that in the current implementation the symmetrical delta (non-directional) is ONLY used for verifying that
        the delta is being applied to the exact same values as what was used to generate the delta and has
        no other usages.

        If this option is set as True, then the dictionary will not have the "old_value" in the output.
        Otherwise it will have the "old_value". "old_value" is the value of the item in t1.

        If delta = Delta(DeepDiff(t1, t2)) then
        t1 + delta == t2

        Note that it the items in t1 + delta might have slightly different order of items than t2 if ignore_order
        was set to be True in the diff object.

        """
        pass

    def pretty(self, prefix: Optional[Union[str, Callable]]=None):
        """
        The pretty human readable string output for the diff object
        regardless of what view was used to generate the diff.

        prefix can be a callable or a string or None.

        Example:
            >>> t1={1,2,4}
            >>> t2={2,3}
            >>> print(DeepDiff(t1, t2).pretty())
            Item root[3] added to set.
            Item root[4] removed from set.
            Item root[1] removed from set.
        """
        pass
_MAX_ALLOC_SIZE = 128 * 1024 * 1024
_SIZE_SENSITIVE_CALLABLES = frozenset({bytes, bytearray})

class _SafeConstructor:
    """Wraps a type constructor to prevent excessive memory allocation via the REDUCE opcode."""
    __slots__ = ('_wrapped',)

    def __init__(self, wrapped):
        self._wrapped = wrapped

    def __call__(self, *args, **kwargs):
        for arg in args:
            if isinstance(arg, int) and arg > _MAX_ALLOC_SIZE:
                raise pickle.UnpicklingError('Refusing to create {}() with size {}: exceeds the maximum allowed size of {} bytes. This could be a denial-of-service attack payload.'.format(self._wrapped.__name__, arg, _MAX_ALLOC_SIZE))
        return self._wrapped(*args, **kwargs)

class _RestrictedUnpickler(pickle.Unpickler):

    def __init__(self, *args, **kwargs):
        self.safe_to_import = kwargs.pop('safe_to_import', None)
        if self.safe_to_import:
            if isinstance(self.safe_to_import, strings):
                self.safe_to_import = set([self.safe_to_import])
            elif isinstance(self.safe_to_import, (set, frozenset)):
                pass
            else:
                self.safe_to_import = set(self.safe_to_import)
            self.safe_to_import = self.safe_to_import | SAFE_TO_IMPORT
        else:
            self.safe_to_import = SAFE_TO_IMPORT
        super().__init__(*args, **kwargs)

    def find_class(self, module, name):
        pass

    def persistent_load(self, pid):
        pass

class _RestrictedPickler(pickle.Pickler):

    def persistent_id(self, obj):
        pass

def pickle_dump(obj, file_obj=None, protocol=4):
    """
    **pickle_dump**
    Dumps the obj into pickled content.

    **Parameters**

    obj : Any python object

    file_obj : (Optional) A file object to dump the contents into

    **Returns**

    If file_obj is passed the return value will be None. It will write the object's pickle contents into the file.
    However if no file_obj is passed, then it will return the pickle serialization of the obj in the form of bytes.
    """
    pass

def pickle_load(content=None, file_obj=None, safe_to_import=None):
    """
    **pickle_load**
    Load the pickled content. content should be a bytes object.

    **Parameters**

    content : Bytes of pickled object. 

    file_obj : A file object to load the content from

    safe_to_import : A set of modules that needs to be explicitly allowed to be loaded.
        Example: {'mymodule.MyClass', 'decimal.Decimal'}
        Note that this set will be added to the basic set of modules that are already allowed.
        The set of what is already allowed can be found in deepdiff.serialization.SAFE_TO_IMPORT

    **Returns**

        A delta object that can be added to t1 to recreate t2.

    **Examples**

    Importing
        >>> from deepdiff import DeepDiff, Delta
        >>> from pprint import pprint


    """
    pass

def _get_pretty_form_text(verbose_level):
    pass

def pretty_print_diff(diff):
    pass

def load_path_content(path, file_type=None):
    """
    Loads and deserializes the content of the path.
    """
    pass

def save_content_to_path(content, path, file_type=None, keep_backup=True):
    """
    Saves and serializes the content of the path.
    """
    pass

def _save_content(content, path, file_type, keep_backup=True):
    pass

def _serialize_decimal(value):
    pass

def _serialize_tuple(value):
    pass

def _serialize_bytes(value):
    """
    Serialize bytes to JSON-compatible format.
    First tries UTF-8 decoding for backward compatibility.
    Falls back to base64 encoding for binary data.
    """
    pass
JSON_CONVERTOR = {decimal.Decimal: _serialize_decimal, SetOrdered: list, orderly_set.StableSetEq: list, set: list, type: lambda x: x.__name__, bytes: _serialize_bytes, datetime.datetime: lambda x: x.isoformat(), uuid.UUID: lambda x: str(x), np_float32: float, np_float64: float, np_int32: int, np_int64: int, np_ndarray: lambda x: x.tolist(), tuple: _serialize_tuple, Mapping: dict, NotPresent: str, ipranges: str, memoryview: lambda x: x.tobytes(), KeysView: list}
if PydanticBaseModel is not pydantic_base_model_type:
    JSON_CONVERTOR[PydanticBaseModel] = lambda x: x.model_dump()

def json_convertor_default(default_mapping=None):
    pass

class JSONDecoder(json.JSONDecoder):

    def __init__(self, *args, **kwargs):
        json.JSONDecoder.__init__(self, *args, object_hook=self.object_hook, **kwargs)

    def object_hook(self, obj):
        pass

@overload
def json_dumps(item: Any, **kwargs) -> str:
    pass

@overload
def json_dumps(item: Any, default_mapping: Optional[dict], force_use_builtin_json: bool, return_bytes: Literal[True], **kwargs) -> bytes:
    pass

@overload
def json_dumps(item: Any, default_mapping: Optional[dict], force_use_builtin_json: bool, return_bytes: Literal[False], **kwargs) -> str:
    pass

def json_dumps(item: Any, default_mapping: Optional[dict]=None, force_use_builtin_json: bool=False, return_bytes: bool=False, **kwargs) -> Union[str, bytes]:
    """
    Dump json with extra details that are not normally json serializable

    parameters
    ----------

    force_use_builtin_json: Boolean, default = False
        When True, we use Python's builtin Json library for serialization,
        even if Orjson is installed.
    """
    pass
json_loads = partial(json.loads, cls=JSONDecoder)