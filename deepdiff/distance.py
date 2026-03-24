import math
import datetime
from typing import TYPE_CHECKING, Callable, Protocol, Any, Union, Optional
from deepdiff.deephash import DeepHash
from deepdiff.helper import DELTA_VIEW, numbers, strings, add_to_frozen_set, not_found, only_numbers, np, np_float64, time_to_seconds, cartesian_product_numpy, np_ndarray, np_array_factory, get_homogeneous_numpy_compatible_type_of_seq, dict_, CannotCompare, NumberType
from collections.abc import Mapping, Iterable
if TYPE_CHECKING:
    from deepdiff.diff import DeepDiffProtocol

    class DistanceProtocol(DeepDiffProtocol, Protocol):
        hashes: dict
        deephash_parameters: dict
        iterable_compare_func: Optional[Callable]
        math_epsilon: Optional[float]
        cutoff_distance_for_pairs: float

        def __get_item_rough_length(self, item, parent: str='root') -> float:
            pass

        def _to_delta_dict(self, directed: bool=True, report_repetition_required: bool=True, always_include_values: bool=False) -> dict:
            pass

        def __calculate_item_deephash(self, item: Any) -> None:
            pass
DISTANCE_CALCS_NEEDS_CACHE = "Distance calculation can not happen once the cache is purged. Try with _cache='keep'"

class DistanceMixin:

    def _get_rough_distance(self: 'DistanceProtocol'):
        """
        Gives a numeric value for the distance of t1 and t2 based on how many operations are needed to convert
        one to the other.

        This is a similar concept to the Levenshtein Edit Distance but for the structured data and is it is designed
        to be between 0 and 1.

        A distance of zero means the objects are equal and a distance of 1 is very far.

        Note: The distance calculation formula is subject to change in future. Use the distance results only as a
        way of comparing the distances of pairs of items with other pairs rather than an absolute distance
        such as the one provided by Levenshtein edit distance.

        Info: The current algorithm is based on the number of operations that are needed to convert t1 to t2 divided
        by the number of items that make up t1 and t2.
        """
        pass

    def __get_item_rough_length(self: 'DistanceProtocol', item, parent='root'):
        """
        Get the rough length of an item.
        It is used as a part of calculating the rough distance between objects.

        **parameters**

        item: The item to calculate the rough length for
        parent: It is only used for DeepHash reporting purposes. Not really useful here.
        """
        pass

    def __calculate_item_deephash(self: 'DistanceProtocol', item: Any) -> None:
        pass

    def _precalculate_distance_by_custom_compare_func(self: 'DistanceProtocol', hashes_added, hashes_removed, t1_hashtable, t2_hashtable, _original_type):
        pass

    def _precalculate_numpy_arrays_distance(self: 'DistanceProtocol', hashes_added, hashes_removed, t1_hashtable, t2_hashtable, _original_type):
        pass

def _get_item_length(item, parents_ids=frozenset([])):
    """
    Get the number of operations in a diff object.
    It is designed mainly for the delta view output
    but can be used with other dictionary types of view outputs too.
    """
    pass

def _get_numbers_distance(num1, num2, max_=1, use_log_scale=False, log_scale_similarity_threshold=0.1):
    """
    Get the distance of 2 numbers. The output is a number between 0 to the max.
    The reason is the
    When max is returned means the 2 numbers are really far, and 0 means they are equal.
    """
    pass

def _numpy_div(a, b, replace_inf_with=1):
    pass
MATH_LOG_OFFSET = 1e-10

def numpy_apply_log_keep_sign(array, offset=MATH_LOG_OFFSET):
    pass

def logarithmic_similarity(a: NumberType, b: NumberType, threshold: float=0.1) -> float:
    """
    A threshold of 0.1 translates to about 10.5% difference.
    A threshold of 0.5 translates to about 65% difference.
    A threshold of 0.05 translates to about 5.1% difference.
    """
    pass

def logarithmic_distance(a: NumberType, b: NumberType) -> float:
    pass

def _get_numpy_array_distance(num1, num2, max_=1, use_log_scale=False, log_scale_similarity_threshold=0.1):
    """
    Get the distance of 2 numbers. The output is a number between 0 to the max.
    The reason is the
    When max is returned means the 2 numbers are really far, and 0 means they are equal.
    """
    pass

def _get_datetime_distance(date1, date2, max_, use_log_scale, log_scale_similarity_threshold):
    pass

def _get_date_distance(date1, date2, max_, use_log_scale, log_scale_similarity_threshold):
    pass

def _get_timedelta_distance(timedelta1, timedelta2, max_, use_log_scale, log_scale_similarity_threshold):
    pass

def _get_time_distance(time1, time2, max_, use_log_scale, log_scale_similarity_threshold):
    pass
TYPES_TO_DIST_FUNC = [(only_numbers, _get_numbers_distance), (datetime.datetime, _get_datetime_distance), (datetime.date, _get_date_distance), (datetime.timedelta, _get_timedelta_distance), (datetime.time, _get_time_distance)]

def get_numeric_types_distance(num1, num2, max_, use_log_scale=False, log_scale_similarity_threshold=0.1):
    pass