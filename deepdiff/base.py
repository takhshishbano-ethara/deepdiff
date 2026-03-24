import uuid
from typing import List, Optional, Union, Tuple, Any, Type
from deepdiff.helper import strings, numbers, SetOrdered
DEFAULT_SIGNIFICANT_DIGITS_WHEN_IGNORE_NUMERIC_TYPES = 12
TYPE_STABILIZATION_MSG = 'Unable to stabilize the Numpy array {} due to {}. Please set ignore_order=False.'

class Base:
    numbers = numbers
    strings = strings

    def get_significant_digits(self, significant_digits: Optional[int], ignore_numeric_type_changes: bool) -> Optional[int]:
        pass

    def get_ignore_types_in_groups(self, ignore_type_in_groups: Optional[Union[List[Any], Tuple[Any, ...]]], ignore_string_type_changes: bool, ignore_numeric_type_changes: bool, ignore_type_subclasses: bool, ignore_uuid_types: bool=False) -> List[Union[SetOrdered, Tuple[Type[Any], ...]]]:
        pass