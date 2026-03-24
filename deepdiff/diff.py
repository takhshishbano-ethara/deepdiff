import difflib
import logging
import types
import datetime
import uuid
from enum import Enum
from copy import deepcopy
from math import isclose as is_close
from typing import List, Dict, Callable, Union, Any, Pattern, Tuple, Optional, Set, FrozenSet, TYPE_CHECKING, Protocol, Literal
from collections.abc import Mapping, Iterable, Sequence
from collections import defaultdict
from inspect import getmembers
from itertools import zip_longest
from functools import lru_cache
from deepdiff.helper import strings, bytes_type, numbers, uuids, ListItemRemovedOrAdded, notpresent, IndexedHash, unprocessed, add_to_frozen_set, basic_types, convert_item_or_items_into_set_else_none, get_type, convert_item_or_items_into_compiled_regexes_else_none, type_is_subclass_of_type_group, type_in_type_group, get_doc, number_to_string, datetime_normalize, KEY_TO_VAL_STR, booleans, np_ndarray, np_floating, get_numpy_ndarray_rows, RepeatedTimer, TEXT_VIEW, TREE_VIEW, DELTA_VIEW, COLORED_VIEW, COLORED_COMPACT_VIEW, detailed__dict__, add_root_to_paths, np, get_truncate_datetime, dict_, CannotCompare, ENUM_INCLUDE_KEYS, PydanticBaseModel, Opcode, SetOrdered, ipranges
from deepdiff.serialization import SerializationMixin
from deepdiff.distance import DistanceMixin, logarithmic_similarity
from deepdiff.model import RemapDict, ResultDict, TextResult, TreeResult, DiffLevel, DictRelationship, AttributeRelationship, REPORT_KEYS, SubscriptableIterableRelationship, NonSubscriptableIterableRelationship, SetRelationship, NumpyArrayRelationship, CUSTOM_FIELD, FORCE_DEFAULT
from deepdiff.deephash import DeepHash, combine_hashes_lists
from deepdiff.base import Base
from deepdiff.lfucache import LFUCache, DummyLFU
from deepdiff.colored_view import ColoredView
if TYPE_CHECKING:
    from pytz.tzinfo import BaseTzInfo
logger = logging.getLogger(__name__)
MAX_PASSES_REACHED_MSG = 'DeepDiff has reached the max number of passes of {}. You can possibly get more accurate results by increasing the max_passes parameter.'
MAX_DIFFS_REACHED_MSG = 'DeepDiff has reached the max number of diffs of {}. You can possibly get more accurate results by increasing the max_diffs parameter.'
notpresent_indexed = IndexedHash(indexes=[0], item=notpresent)
doc = get_doc('diff_doc.rst')
PROGRESS_MSG = 'DeepDiff {} seconds in progress. Pass #{}, Diff #{}'

def _report_progress(_stats: Dict[str, Any], progress_logger: Callable[[str], None], duration: float) -> None:
    """
    Report the progress every few seconds.
    """
    pass
DISTANCE_CACHE_HIT_COUNT = 'DISTANCE CACHE HIT COUNT'
DIFF_COUNT = 'DIFF COUNT'
PASSES_COUNT = 'PASSES COUNT'
MAX_PASS_LIMIT_REACHED = 'MAX PASS LIMIT REACHED'
MAX_DIFF_LIMIT_REACHED = 'MAX DIFF LIMIT REACHED'
DISTANCE_CACHE_ENABLED = 'DISTANCE CACHE ENABLED'
PREVIOUS_DIFF_COUNT = 'PREVIOUS DIFF COUNT'
PREVIOUS_DISTANCE_CACHE_HIT_COUNT = 'PREVIOUS DISTANCE CACHE HIT COUNT'
CANT_FIND_NUMPY_MSG = 'Unable to import numpy. This must be a bug in DeepDiff since a numpy array is detected.'
INVALID_VIEW_MSG = "view parameter must be one of 'text', 'tree', 'delta', 'colored' or 'colored_compact'. But {} was passed."
CUTOFF_RANGE_ERROR_MSG = 'cutoff_distance_for_pairs needs to be a positive float max 1.'
VERBOSE_LEVEL_RANGE_MSG = 'verbose_level should be 0, 1, or 2.'
PURGE_LEVEL_RANGE_MSG = 'cache_purge_level should be 0, 1, or 2.'
_ENABLE_CACHE_EVERY_X_DIFF = '_ENABLE_CACHE_EVERY_X_DIFF'
model_fields_set = frozenset(['model_fields_set'])
CUTOFF_DISTANCE_FOR_PAIRS_DEFAULT = 0.3
CUTOFF_INTERSECTION_FOR_PAIRS_DEFAULT = 0.7
DEEPHASH_PARAM_KEYS = ('exclude_types', 'exclude_paths', 'include_paths', 'exclude_regex_paths', 'hasher', 'significant_digits', 'number_format_notation', 'ignore_string_type_changes', 'ignore_numeric_type_changes', 'ignore_uuid_types', 'use_enum_value', 'ignore_type_in_groups', 'ignore_type_subclasses', 'ignore_string_case', 'exclude_obj_callback', 'ignore_private_variables', 'encodings', 'ignore_encoding_errors', 'default_timezone', 'custom_operators')

class DeepDiffProtocol(Protocol):
    t1: Any
    t2: Any
    cutoff_distance_for_pairs: float
    use_log_scale: bool
    log_scale_similarity_threshold: float
    view: str
    math_epsilon: Optional[float]

class DeepDiff(ResultDict, SerializationMixin, DistanceMixin, DeepDiffProtocol, Base):
    __doc__ = doc
    CACHE_AUTO_ADJUST_THRESHOLD = 0.25

    def __init__(self, t1: Any, t2: Any, _original_type: Optional[Any]=None, cache_purge_level: int=1, cache_size: int=0, cache_tuning_sample_size: int=0, custom_operators: Optional[List[Any]]=None, cutoff_distance_for_pairs: float=CUTOFF_DISTANCE_FOR_PAIRS_DEFAULT, cutoff_intersection_for_pairs: float=CUTOFF_INTERSECTION_FOR_PAIRS_DEFAULT, default_timezone: Union[datetime.timezone, 'BaseTzInfo']=datetime.timezone.utc, encodings: Optional[List[str]]=None, exclude_obj_callback: Optional[Callable]=None, exclude_obj_callback_strict: Optional[Callable]=None, exclude_paths: Union[str, List[str], Set[str], FrozenSet[str], None]=None, exclude_regex_paths: Union[str, List[str], Pattern[str], List[Pattern[str]], None]=None, exclude_types: Optional[List[type]]=None, get_deep_distance: bool=False, group_by: Union[str, Tuple[str, str], None]=None, group_by_sort_key: Union[str, Callable, None]=None, hasher: Optional[Callable]=None, hashes: Optional[Dict[Any, Any]]=None, ignore_encoding_errors: bool=False, ignore_nan_inequality: bool=False, ignore_numeric_type_changes: bool=False, ignore_order: bool=False, ignore_order_func: Optional[Callable]=None, ignore_private_variables: bool=True, ignore_string_case: bool=False, ignore_string_type_changes: bool=False, ignore_type_in_groups: Optional[List[Tuple[Any, ...]]]=None, ignore_type_subclasses: bool=False, ignore_uuid_types: bool=False, include_obj_callback: Optional[Callable]=None, include_obj_callback_strict: Optional[Callable]=None, include_paths: Union[str, List[str], None]=None, iterable_compare_func: Optional[Callable]=None, log_frequency_in_sec: int=0, log_scale_similarity_threshold: float=0.1, log_stacktrace: bool=False, math_epsilon: Optional[float]=None, max_diffs: Optional[int]=None, max_passes: int=10000000, number_format_notation: Literal['f', 'e']='f', number_to_string_func: Optional[Callable]=None, progress_logger: Callable[[str], None]=logger.info, report_repetition: bool=False, significant_digits: Optional[int]=None, threshold_to_diff_deeper: float=0.33, truncate_datetime: Optional[str]=None, use_enum_value: bool=False, use_log_scale: bool=False, verbose_level: int=1, view: str=TEXT_VIEW, zip_ordered_iterables: bool=False, _parameters: Optional[Dict[str, Any]]=None, _shared_parameters: Optional[Dict[str, Any]]=None, **kwargs):
        super().__init__()
        if kwargs:
            raise ValueError('The following parameter(s) are not valid: %s\nThe valid parameters are ignore_order, report_repetition, significant_digits, number_format_notation, exclude_paths, include_paths, exclude_types, exclude_regex_paths, ignore_type_in_groups, ignore_string_type_changes, ignore_numeric_type_changes, ignore_type_subclasses, ignore_uuid_types, truncate_datetime, ignore_private_variables, ignore_nan_inequality, number_to_string_func, verbose_level, view, hasher, hashes, max_passes, max_diffs, zip_ordered_iterables, cutoff_distance_for_pairs, cutoff_intersection_for_pairs, log_frequency_in_sec, cache_size, cache_tuning_sample_size, get_deep_distance, group_by, group_by_sort_key, cache_purge_level, log_stacktrace,math_epsilon, iterable_compare_func, use_enum_value, _original_type, threshold_to_diff_deeper, default_timezone ignore_order_func, custom_operators, encodings, ignore_encoding_errors, use_log_scale, log_scale_similarity_threshold _parameters and _shared_parameters.' % ', '.join(kwargs.keys()))
        if _parameters:
            self.__dict__.update(_parameters)
        else:
            self.custom_operators = custom_operators or []
            self.ignore_order = ignore_order
            self.ignore_order_func = ignore_order_func
            ignore_type_in_groups = ignore_type_in_groups or []
            if numbers == ignore_type_in_groups or numbers in ignore_type_in_groups:
                ignore_numeric_type_changes = True
            self.ignore_numeric_type_changes = ignore_numeric_type_changes
            if strings == ignore_type_in_groups or strings in ignore_type_in_groups:
                ignore_string_type_changes = True
            uuid_str_group = (uuids[0], str)
            if uuid_str_group == ignore_type_in_groups or uuid_str_group in ignore_type_in_groups:
                ignore_uuid_types = True
            self.ignore_uuid_types = ignore_uuid_types
            self.use_enum_value = use_enum_value
            self.log_scale_similarity_threshold = log_scale_similarity_threshold
            self.use_log_scale = use_log_scale
            self.default_timezone = default_timezone
            self.log_stacktrace = log_stacktrace
            self.threshold_to_diff_deeper = threshold_to_diff_deeper
            self.ignore_string_type_changes = ignore_string_type_changes
            self.ignore_type_in_groups = self.get_ignore_types_in_groups(ignore_type_in_groups=ignore_type_in_groups, ignore_string_type_changes=ignore_string_type_changes, ignore_numeric_type_changes=ignore_numeric_type_changes, ignore_type_subclasses=ignore_type_subclasses, ignore_uuid_types=ignore_uuid_types)
            self.report_repetition = report_repetition
            self.exclude_paths = add_root_to_paths(convert_item_or_items_into_set_else_none(exclude_paths))
            self.include_paths = add_root_to_paths(convert_item_or_items_into_set_else_none(include_paths))
            self.exclude_regex_paths = convert_item_or_items_into_compiled_regexes_else_none(exclude_regex_paths)
            self.exclude_types = set(exclude_types) if exclude_types else None
            self.exclude_types_tuple = tuple(exclude_types) if exclude_types else None
            self.ignore_type_subclasses = ignore_type_subclasses
            self.type_check_func = type_in_type_group if ignore_type_subclasses else type_is_subclass_of_type_group
            self.ignore_string_case = ignore_string_case
            self.exclude_obj_callback = exclude_obj_callback
            self.exclude_obj_callback_strict = exclude_obj_callback_strict
            self.include_obj_callback = include_obj_callback
            self.include_obj_callback_strict = include_obj_callback_strict
            self.number_to_string = number_to_string_func or number_to_string
            self.iterable_compare_func = iterable_compare_func
            self.zip_ordered_iterables = zip_ordered_iterables
            self.ignore_private_variables = ignore_private_variables
            self.ignore_nan_inequality = ignore_nan_inequality
            self.hasher = hasher
            self.cache_tuning_sample_size = cache_tuning_sample_size
            self.group_by = group_by
            if callable(group_by_sort_key):
                self.group_by_sort_key = group_by_sort_key
            elif group_by_sort_key:

                def _group_by_sort_key(x):
                    return x[group_by_sort_key]
                self.group_by_sort_key = _group_by_sort_key
            else:
                self.group_by_sort_key = None
            self.encodings = encodings
            self.ignore_encoding_errors = ignore_encoding_errors
            self.significant_digits = self.get_significant_digits(significant_digits, ignore_numeric_type_changes)
            self.math_epsilon = math_epsilon
            if self.math_epsilon is not None and self.ignore_order:
                logger.warning('math_epsilon in conjunction with ignore_order=True is only used for flat object comparisons. Custom math_epsilon will not have an effect when comparing nested objects.')
            self.truncate_datetime = get_truncate_datetime(truncate_datetime)
            self.number_format_notation = number_format_notation
            if verbose_level in {0, 1, 2}:
                self.verbose_level = verbose_level
            else:
                raise ValueError(VERBOSE_LEVEL_RANGE_MSG)
            if cache_purge_level not in {0, 1, 2}:
                raise ValueError(PURGE_LEVEL_RANGE_MSG)
            self.view = view
            self.max_passes = max_passes
            self.max_diffs = max_diffs
            self.cutoff_distance_for_pairs = float(cutoff_distance_for_pairs)
            self.cutoff_intersection_for_pairs = float(cutoff_intersection_for_pairs)
            if self.cutoff_distance_for_pairs < 0 or self.cutoff_distance_for_pairs > 1:
                raise ValueError(CUTOFF_RANGE_ERROR_MSG)
            self.progress_logger = progress_logger
            self.cache_size = cache_size
            _parameters = self.__dict__.copy()
            _parameters['group_by'] = None
            if log_stacktrace:
                self.log_err = logger.exception
            else:
                self.log_err = logger.error
        if _shared_parameters:
            self.is_root = False
            self._shared_parameters = _shared_parameters
            self.__dict__.update(_shared_parameters)
            progress_timer = None
        else:
            self.is_root = True
            self._distance_cache = LFUCache(cache_size) if cache_size else DummyLFU()
            self._stats = {PASSES_COUNT: 0, DIFF_COUNT: 0, DISTANCE_CACHE_HIT_COUNT: 0, PREVIOUS_DIFF_COUNT: 0, PREVIOUS_DISTANCE_CACHE_HIT_COUNT: 0, MAX_PASS_LIMIT_REACHED: False, MAX_DIFF_LIMIT_REACHED: False, DISTANCE_CACHE_ENABLED: bool(cache_size)}
            self.hashes = dict_() if hashes is None else hashes
            self._numpy_paths = dict_()
            self.group_by_keys = set()
            self._shared_parameters = {'hashes': self.hashes, '_stats': self._stats, '_distance_cache': self._distance_cache, 'group_by_keys': self.group_by_keys, '_numpy_paths': self._numpy_paths, _ENABLE_CACHE_EVERY_X_DIFF: self.cache_tuning_sample_size * 10}
            if log_frequency_in_sec:
                progress_timer = RepeatedTimer(log_frequency_in_sec, _report_progress, self._stats, progress_logger)
            else:
                progress_timer = None
        self._parameters = _parameters
        self.deephash_parameters = self._get_deephash_params()
        self.tree = TreeResult()
        self._iterable_opcodes = {}
        if group_by and self.is_root:
            try:
                original_t1 = t1
                t1 = self._group_iterable_to_dict(t1, group_by, item_name='t1')
            except (KeyError, ValueError):
                pass
            else:
                try:
                    t2 = self._group_iterable_to_dict(t2, group_by, item_name='t2')
                except (KeyError, ValueError):
                    t1 = original_t1
        self.t1 = t1
        self.t2 = t2
        try:
            root = DiffLevel(t1, t2, verbose_level=self.verbose_level)
            self._diff(root, parents_ids=frozenset({id(t1)}), _original_type=_original_type)
            if get_deep_distance and view in {TEXT_VIEW, TREE_VIEW}:
                self.tree['deep_distance'] = self._get_rough_distance()
            self.tree.remove_empty_keys()
            view_results = self._get_view_results(self.view)
            if isinstance(view_results, ColoredView):
                self.update(view_results.tree)
                self._colored_view = view_results
            else:
                self.update(view_results)
        finally:
            if self.is_root:
                if cache_purge_level:
                    del self._distance_cache
                    del self.hashes
                del self._shared_parameters
                del self._parameters
                for key in (PREVIOUS_DIFF_COUNT, PREVIOUS_DISTANCE_CACHE_HIT_COUNT, DISTANCE_CACHE_ENABLED):
                    del self._stats[key]
                if progress_timer:
                    duration = progress_timer.stop()
                    self._stats['DURATION SEC'] = duration
                    logger.info('stats {}'.format(self.get_stats()))
                if cache_purge_level == 2:
                    self.__dict__.clear()

    def _get_deephash_params(self):
        pass

    def _report_result(self, report_type, change_level, local_tree=None):
        """
        Add a detected change to the reference-style result dictionary.
        report_type will be added to level.
        (We'll create the text-style report from there later.)
        :param report_type: A well defined string key describing the type of change.
                            Examples: "set_item_added", "values_changed"
        :param change_level: A DiffLevel object describing the objects in question in their
                       before-change and after-change object structure.

        :local_tree: None
        """
        pass

    def custom_report_result(self, report_type, level, extra_info=None):
        """
        Add a detected change to the reference-style result dictionary.
        report_type will be added to level.
        (We'll create the text-style report from there later.)
        :param report_type: A well defined string key describing the type of change.
                            Examples: "set_item_added", "values_changed"
        :param parent: A DiffLevel object describing the objects in question in their
                       before-change and after-change object structure.
        :param extra_info: A dict that describe this result
        :rtype: None
        """
        pass

    @staticmethod
    def _dict_from_slots(object: Any) -> Dict[str, Any]:
        pass

    def _diff_enum(self, level: Any, parents_ids: FrozenSet[int]=frozenset(), local_tree: Optional[Any]=None) -> None:
        pass

    def _diff_obj(self, level: Any, parents_ids: FrozenSet[int]=frozenset(), is_namedtuple: bool=False, local_tree: Optional[Any]=None, is_pydantic_object: bool=False) -> None:
        """Difference of 2 objects"""
        pass

    def _skip_this(self, level: Any) -> bool:
        """
        Check whether this comparison should be skipped because one of the objects to compare meets exclusion criteria.
        :rtype: bool
        """
        pass

    def _skip_this_key(self, level: Any, key: Any) -> bool:
        pass

    def _get_clean_to_keys_mapping(self, keys: Any, level: Any) -> Dict[Any, Any]:
        """
        Get a dictionary of cleaned value of keys to the keys themselves.
        This is mainly used to transform the keys when the type changes of keys should be ignored.

        TODO: needs also some key conversion for groups of types other than the built-in strings and numbers.
        """
        pass

    def _diff_dict(self, level: Any, parents_ids: FrozenSet[int]=frozenset([]), print_as_attribute: bool=False, override: bool=False, override_t1: Optional[Any]=None, override_t2: Optional[Any]=None, local_tree: Optional[Any]=None) -> None:
        """Difference of 2 dictionaries"""
        pass

    def _diff_set(self, level: Any, local_tree: Optional[Any]=None) -> None:
        """Difference of sets"""
        pass

    @staticmethod
    def _iterables_subscriptable(t1: Any, t2: Any) -> bool:
        pass

    def _diff_iterable(self, level: Any, parents_ids: FrozenSet[int]=frozenset(), _original_type: Optional[type]=None, local_tree: Optional[Any]=None) -> None:
        """Difference of iterables"""
        pass

    def _compare_in_order(self, level, t1_from_index=None, t1_to_index=None, t2_from_index=None, t2_to_index=None) -> List[Tuple[Tuple[int, int], Tuple[Any, Any]]]:
        """
        Default compare if `iterable_compare_func` is not provided.
        This will compare in sequence order.
        """
        pass

    def _get_matching_pairs(self, level, t1_from_index=None, t1_to_index=None, t2_from_index=None, t2_to_index=None) -> List[Tuple[Tuple[int, int], Tuple[Any, Any]]]:
        """
        Given a level get matching pairs. This returns list of two tuples in the form:
        [
          (t1 index, t2 index), (t1 item, t2 item)
        ]

        This will compare using the passed in `iterable_compare_func` if available.
        Default it to compare in order
        """
        pass

    def _diff_iterable_in_order(self, level, parents_ids=frozenset(), _original_type=None, local_tree=None):
        pass

    def _all_values_basic_hashable(self, iterable: Iterable[Any]) -> bool:
        """
        Are all items basic hashable types?
        Or there are custom types too?
        """
        pass

    def _diff_by_forming_pairs_and_comparing_one_by_one(self, level, local_tree, parents_ids=frozenset(), _original_type=None, child_relationship_class=None, t1_from_index=None, t1_to_index=None, t2_from_index=None, t2_to_index=None):
        pass

    def _diff_ordered_iterable_by_difflib(self, level, local_tree, parents_ids=frozenset(), _original_type=None, child_relationship_class=None):
        pass

    def _diff_str(self, level, local_tree=None):
        """Compare strings"""
        pass

    def _diff_tuple(self, level, parents_ids, local_tree=None):
        pass

    def _add_hash(self, hashes, item_hash, item, i):
        pass

    def _create_hashtable(self, level, t):
        """Create hashtable of {item_hash: (indexes, item)}"""
        pass

    @staticmethod
    @lru_cache(maxsize=2028)
    def _get_distance_cache_key(added_hash, removed_hash):
        pass

    def _get_rough_distance_of_hashed_objs(self, added_hash, removed_hash, added_hash_obj, removed_hash_obj, _original_type=None):
        pass

    def _get_most_in_common_pairs_in_iterables(self, hashes_added, hashes_removed, t1_hashtable, t2_hashtable, parents_ids, _original_type):
        """
        Get the closest pairs between items that are removed and items that are added.

        returns a dictionary of hashes that are closest to each other.
        The dictionary is going to be symmetrical so any key will be a value too and otherwise.

        Note that due to the current reporting structure in DeepDiff, we don't compare an item that
        was added to an item that is in both t1 and t2.

        For example

        [{1, 2}, {4, 5, 6}]
        [{1, 2}, {1, 2, 3}]

        is only compared between {4, 5, 6} and {1, 2, 3} even though technically {1, 2, 3} is
        just one item different than {1, 2}

        Perhaps in future we can have a report key that is item duplicated and modified instead of just added.
        """
        pass

    def _diff_iterable_with_deephash(self, level, parents_ids, _original_type=None, local_tree=None):
        """Diff of hashable or unhashable iterables. Only used when ignoring the order."""
        pass

    def _diff_booleans(self, level, local_tree=None):
        pass

    def _diff_numbers(self, level, local_tree=None, report_type_change=True):
        """Diff Numbers"""
        pass

    def _diff_ipranges(self, level, local_tree=None):
        """Diff IP ranges"""
        pass

    def _diff_datetime(self, level, local_tree=None):
        """Diff DateTimes"""
        pass

    def _diff_time(self, level, local_tree=None):
        """Diff DateTimes"""
        pass

    def _diff_uuids(self, level, local_tree=None):
        """Diff UUIDs"""
        pass

    def _diff_numpy_array(self, level, parents_ids=frozenset(), local_tree=None):
        """Diff numpy arrays"""
        pass

    def _diff_types(self, level, local_tree=None):
        """Diff types"""
        pass

    def _count_diff(self):
        pass

    def _auto_tune_cache(self):
        pass

    def _auto_off_cache(self):
        """
        Auto adjust the cache based on the usage
        """
        pass

    def _use_custom_operator(self, level):
        """
        For each level we check all custom operators.
        If any one of them was a match for the level, we run the diff of the operator.
        If the operator returned True, the operator must have decided these objects should not
        be compared anymore. It might have already reported their results.
        In that case the report will appear in the final results of this diff.
        Otherwise basically the 2 objects in the level are being omitted from the results.
        """
        pass

    def _diff(self, level, parents_ids=frozenset(), _original_type=None, local_tree=None):
        """
        The main diff method

        **parameters**

        level: the tree level or tree node
        parents_ids: the ids of all the parent objects in the tree from the current node.
        _original_type: If the objects had an original type that was different than what currently exists in the level.t1 and t2
        """
        pass

    def _get_view_results(self, view):
        """
        Get the results based on the view
        """
        pass

    @staticmethod
    def _get_key_for_group_by(row, group_by, item_name):
        pass

    def _group_iterable_to_dict(self, item, group_by, item_name):
        """
        Convert a list of dictionaries into a dictionary of dictionaries
        where the key is the value of the group_by key in each dictionary.
        """
        pass

    def get_stats(self):
        """
        Get some stats on internals of the DeepDiff run.
        """
        pass

    @property
    def affected_paths(self):
        """
        Get the list of paths that were affected.
        Whether a value was changed or they were added or removed.

        Example
            >>> t1 = {1: 1, 2: 2, 3: [3], 4: 4}
            >>> t2 = {1: 1, 2: 4, 3: [3, 4], 5: 5, 6: 6}
            >>> ddiff = DeepDiff(t1, t2)
            >>> ddiff
            >>> pprint(ddiff, indent=4)
            {   'dictionary_item_added': [root[5], root[6]],
                'dictionary_item_removed': [root[4]],
                'iterable_item_added': {'root[3][1]': 4},
                'values_changed': {'root[2]': {'new_value': 4, 'old_value': 2}}}
            >>> ddiff.affected_paths
            SetOrdered(['root[3][1]', 'root[4]', 'root[5]', 'root[6]', 'root[2]'])
            >>> ddiff.affected_root_keys
            SetOrdered([3, 4, 5, 6, 2])

        """
        pass

    @property
    def affected_root_keys(self):
        """
        Get the list of root keys that were affected.
        Whether a value was changed or they were added or removed.

        Example
            >>> t1 = {1: 1, 2: 2, 3: [3], 4: 4}
            >>> t2 = {1: 1, 2: 4, 3: [3, 4], 5: 5, 6: 6}
            >>> ddiff = DeepDiff(t1, t2)
            >>> ddiff
            >>> pprint(ddiff, indent=4)
            {   'dictionary_item_added': [root[5], root[6]],
                'dictionary_item_removed': [root[4]],
                'iterable_item_added': {'root[3][1]': 4},
                'values_changed': {'root[2]': {'new_value': 4, 'old_value': 2}}}
            >>> ddiff.affected_paths
            SetOrdered(['root[3][1]', 'root[4]', 'root[5]', 'root[6]', 'root[2]'])
            >>> ddiff.affected_root_keys
            SetOrdered([3, 4, 5, 6, 2])
        """
        pass

    def __str__(self):
        if hasattr(self, '_colored_view') and self.view in {COLORED_VIEW, COLORED_COMPACT_VIEW}:
            return str(self._colored_view)
        return super().__str__()
if __name__ == '__main__':
    import doctest
    doctest.testmod()