import logging
from collections.abc import Mapping
from copy import copy
from typing import Any, Dict, List, Optional, Set, Union, Literal, Type, TYPE_CHECKING
from deepdiff.helper import RemapDict, strings, notpresent, get_type, numpy_numbers, np, literal_eval_extended, dict_, SetOrdered
from deepdiff.path import stringify_element
if TYPE_CHECKING:
    from deepdiff.diff import DeepDiff
logger = logging.getLogger(__name__)
FORCE_DEFAULT: Literal['fake'] = 'fake'
UP_DOWN: Dict[str, str] = {'up': 'down', 'down': 'up'}
REPORT_KEYS: Set[str] = {'type_changes', 'dictionary_item_added', 'dictionary_item_removed', 'values_changed', 'unprocessed', 'iterable_item_added', 'iterable_item_removed', 'iterable_item_moved', 'attribute_added', 'attribute_removed', 'set_item_removed', 'set_item_added', 'repetition_change'}
CUSTOM_FIELD: str = '__internal:custom:extra_info'

class DoesNotExist(Exception):
    pass

class ResultDict(RemapDict):

    def remove_empty_keys(self) -> None:
        """
        Remove empty keys from this object. Should always be called after the result is final.
        :return:
        """
        pass

class TreeResult(ResultDict):

    def __init__(self) -> None:
        for key in REPORT_KEYS:
            self[key] = SetOrdered()

    def mutual_add_removes_to_become_value_changes(self) -> None:
        """
        There might be the same paths reported in the results as removed and added.
        In such cases they should be reported as value_changes.

        Note that this function mutates the tree in ways that causes issues when report_repetition=True
        and should be avoided in that case.

        This function should only be run on the Tree Result.
        """
        pass

    def __getitem__(self, item: str) -> SetOrdered:
        if item not in self:
            self[item] = SetOrdered()
        result = self.get(item)
        if result is None:
            result = SetOrdered()
            self[item] = result
        return result

    def __len__(self) -> int:
        length = 0
        for value in self.values():
            if isinstance(value, SetOrdered):
                length += len(value)
            elif isinstance(value, int):
                length += 1
        return length

class TextResult(ResultDict):
    ADD_QUOTES_TO_STRINGS: bool = True

    def __init__(self, tree_results: Optional['TreeResult']=None, verbose_level: int=1) -> None:
        self.verbose_level = verbose_level
        self.update({'type_changes': dict_(), 'dictionary_item_added': self.__set_or_dict(), 'dictionary_item_removed': self.__set_or_dict(), 'values_changed': dict_(), 'unprocessed': [], 'iterable_item_added': dict_(), 'iterable_item_removed': dict_(), 'iterable_item_moved': dict_(), 'attribute_added': self.__set_or_dict(), 'attribute_removed': self.__set_or_dict(), 'set_item_removed': SetOrdered(), 'set_item_added': SetOrdered(), 'repetition_change': dict_()})
        if tree_results:
            self._from_tree_results(tree_results)

    def __set_or_dict(self) -> Union[Dict[str, Any], SetOrdered]:
        pass

    def _from_tree_results(self, tree: 'TreeResult') -> None:
        """
        Populate this object by parsing an existing reference-style result dictionary.
        :param tree: A TreeResult
        :return:
        """
        pass

    def _from_tree_default(self, tree: 'TreeResult', report_type: str, ignore_if_in_iterable_opcodes: bool=False) -> None:
        pass

    def _from_tree_type_changes(self, tree):
        pass

    def _from_tree_value_changed(self, tree):
        pass

    def _from_tree_iterable_item_moved(self, tree):
        pass

    def _from_tree_unprocessed(self, tree):
        pass

    def _from_tree_set_item_added_or_removed(self, tree, key):
        pass

    def _from_tree_set_item_added(self, tree):
        pass

    def _from_tree_set_item_removed(self, tree):
        pass

    def _from_tree_repetition_change(self, tree):
        pass

    def _from_tree_deep_distance(self, tree):
        pass

    def _from_tree_custom_results(self, tree):
        pass

class DeltaResult(TextResult):
    ADD_QUOTES_TO_STRINGS: bool = False

    def __init__(self, tree_results: Optional['TreeResult']=None, ignore_order: Optional[bool]=None, always_include_values: bool=False, _iterable_opcodes: Optional[Dict[str, Any]]=None) -> None:
        self.ignore_order = ignore_order
        self.always_include_values = always_include_values
        self.update({'type_changes': dict_(), 'dictionary_item_added': dict_(), 'dictionary_item_removed': dict_(), 'values_changed': dict_(), 'iterable_item_added': dict_(), 'iterable_item_removed': dict_(), 'iterable_item_moved': dict_(), 'attribute_added': dict_(), 'attribute_removed': dict_(), 'set_item_removed': dict_(), 'set_item_added': dict_(), 'iterable_items_added_at_indexes': dict_(), 'iterable_items_removed_at_indexes': dict_(), '_iterable_opcodes': _iterable_opcodes or {}})
        if tree_results:
            self._from_tree_results(tree_results)

    def _from_tree_results(self, tree):
        """
        Populate this object by parsing an existing reference-style result dictionary.
        :param tree: A TreeResult
        :return:
        """
        pass

    def _from_tree_iterable_item_added_or_removed(self, tree, report_type, delta_report_key):
        pass

    def _from_tree_type_changes(self, tree):
        pass

    def _from_tree_value_changed(self, tree):
        pass

    def _from_tree_repetition_change(self, tree):
        pass

    def _from_tree_iterable_item_moved(self, tree):
        pass

class DiffLevel:
    """
    An object of this class represents a single object-tree-level in a reported change.
    A double-linked list of these object describes a single change on all of its levels.
    Looking at the tree of all changes, a list of those objects represents a single path through the tree
    (which is just fancy for "a change").
    This is the result object class for object reference style reports.

    Example:

    >>> t1 = {2: 2, 4: 44}
    >>> t2 = {2: "b", 5: 55}
    >>> ddiff = DeepDiff(t1, t2, view='tree')
    >>> ddiff
    {'dictionary_item_added': {<DiffLevel id:4560126096, t1:None, t2:55>},
     'dictionary_item_removed': {<DiffLevel id:4560126416, t1:44, t2:None>},
     'type_changes': {<DiffLevel id:4560126608, t1:2, t2:b>}}

    Graph:

    <DiffLevel id:123, original t1,t2>          <DiffLevel id:200, original t1,t2>
                    ↑up                                         ↑up
                    |                                           |
                    | ChildRelationship                         | ChildRelationship
                    |                                           |
                    ↓down                                       ↓down
    <DiffLevel id:13, t1:None, t2:55>            <DiffLevel id:421, t1:44, t2:None>
    .path() = 'root[5]'                         .path() = 'root[4]'

    Note that the 2 top level DiffLevel objects are 2 different objects even though
    they are essentially talking about the same diff operation.


    A ChildRelationship object describing the relationship between t1 and it's child object,
    where t1's child object equals down.t1.

    Think about it like a graph:

    +---------------------------------------------------------------+
    |                                                               |
    |    parent                 difflevel                 parent    |
    |      +                          ^                     +       |
    +------|--------------------------|---------------------|-------+
           |                      |   | up                  |
           | Child                |   |                     | ChildRelationship
           | Relationship         |   |                     |
           |                 down |   |                     |
    +------|----------------------|-------------------------|-------+
    |      v                      v                         v       |
    |    child                  difflevel                 child     |
    |                                                               |
    +---------------------------------------------------------------+


    The child_rel example:

    # dictionary_item_removed is a set so in order to get an item from it:
    >>> (difflevel,) = ddiff['dictionary_item_removed'])
    >>> difflevel.up.t1_child_rel
    <DictRelationship id:456, parent:{2: 2, 4: 44}, child:44, param:4>

    >>> (difflevel,) = ddiff['dictionary_item_added'])
    >>> difflevel
    <DiffLevel id:4560126096, t1:None, t2:55>

    >>> difflevel.up
    >>> <DiffLevel id:4560154512, t1:{2: 2, 4: 44}, t2:{2: 'b', 5: 55}>

    >>> difflevel.up
    <DiffLevel id:4560154512, t1:{2: 2, 4: 44}, t2:{2: 'b', 5: 55}>

    # t1 didn't exist
    >>> difflevel.up.t1_child_rel

    # t2 is added
    >>> difflevel.up.t2_child_rel
    <DictRelationship id:4560154384, parent:{2: 'b', 5: 55}, child:55, param:5>

    """

    def __init__(self, t1: Any, t2: Any, down: Optional['DiffLevel']=None, up: Optional['DiffLevel']=None, report_type: Optional[str]=None, child_rel1: Optional['ChildRelationship']=None, child_rel2: Optional['ChildRelationship']=None, additional: Optional[Dict[str, Any]]=None, verbose_level: int=1) -> None:
        """
        :param child_rel1: Either:
                            - An existing ChildRelationship object describing the "down" relationship for t1; or
                            - A ChildRelationship subclass. In this case, we will create the ChildRelationship objects
                              for both t1 and t2.
                            Alternatives for child_rel1 and child_rel2 must be used consistently.
        :param child_rel2: Either:
                            - An existing ChildRelationship object describing the "down" relationship for t2; or
                            - The param argument for a ChildRelationship class we shall create.
                           Alternatives for child_rel1 and child_rel2 must be used consistently.
        """
        self.t1 = t1
        self.t2 = t2
        self.down = down
        self.up = up
        self.report_type = report_type
        self.additional = dict_() if additional is None else additional
        self.t1_child_rel = child_rel1
        self.t2_child_rel = child_rel2
        self._path = dict_()
        self.verbose_level = verbose_level

    def __repr__(self) -> str:
        if self.verbose_level:
            from deepdiff.summarize import summarize
            if self.additional:
                additional_repr = summarize(self.additional, max_length=35)
                result = '<{} {}>'.format(self.path(), additional_repr)
            else:
                t1_repr = summarize(self.t1, max_length=35)
                t2_repr = summarize(self.t2, max_length=35)
                result = '<{} t1:{}, t2:{}>'.format(self.path(), t1_repr, t2_repr)
        else:
            result = '<{}>'.format(self.path())
        return result

    def __setattr__(self, key: str, value: Any) -> None:
        if key in UP_DOWN and value is not None:
            self.__dict__[key] = value
            opposite_key = UP_DOWN[key]
            value.__dict__[opposite_key] = self
        else:
            self.__dict__[key] = value

    def __iter__(self) -> Any:
        yield self.t1
        yield self.t2

    @property
    def repetition(self) -> Dict[str, Any]:
        pass

    def auto_generate_child_rel(self, klass: Type['ChildRelationship'], param: Any, param2: Optional[Any]=None) -> None:
        """
        Auto-populate self.child_rel1 and self.child_rel2.
        This requires self.down to be another valid DiffLevel object.
        :param klass: A ChildRelationship subclass describing the kind of parent-child relationship,
                      e.g. DictRelationship.
        :param param: A ChildRelationship subclass-dependent parameter describing how to get from parent to child,
                      e.g. the key in a dict
        """
        pass

    @property
    def all_up(self) -> 'DiffLevel':
        """
        Get the root object of this comparison.
        (This is a convenient wrapper for following the up attribute as often as you can.)
        :rtype: DiffLevel
        """
        pass

    @property
    def all_down(self) -> 'DiffLevel':
        """
        Get the leaf object of this comparison.
        (This is a convenient wrapper for following the down attribute as often as you can.)
        :rtype: DiffLevel
        """
        pass

    @staticmethod
    def _format_result(root: str, result: Optional[str]) -> Optional[str]:
        pass

    def get_root_key(self, use_t2: bool=False) -> Any:
        """
        Get the path's root key value for this change

        For example if the path to the element that is reported to have a change in value is root['X'][0]
        then get_root_key should return 'X'
        """
        pass

    def path(self, root: str='root', force: Optional[str]=None, get_parent_too: bool=False, use_t2: bool=False, output_format: Literal['str', 'list']='str', reporting_move: bool=False) -> Any:
        """
        A python syntax string describing how to descend to this level, assuming the top level object is called root.
        Returns None if the path is not representable as a string.
        This might be the case for example if there are sets involved (because then there's not path at all) or because
        custom objects used as dictionary keys (then there is a path but it's not representable).
        Example: root['ingredients'][0]
        Note: We will follow the left side of the comparison branch, i.e. using the t1's to build the path.
        Using t1 or t2 should make no difference at all, except for the last step of a child-added/removed relationship.
        If it does in any other case, your comparison path is corrupt.

        **Parameters**

        :param root: The result string shall start with this var name
        :param force: Bends the meaning of "no string representation".
                      If None:
                        Will strictly return Python-parsable expressions. The result those yield will compare
                        equal to the objects in question.
                      If 'yes':
                        Will return a path including '(unrepresentable)' in place of non string-representable parts.
                      If 'fake':
                        Will try to produce an output optimized for readability.
                        This will pretend all iterables are subscriptable, for example.
        :param output_format: The format of the output. The options are 'str' which is the default and produces a
                              string representation of the path or 'list' to produce a list of keys and attributes
                              that produce the path.

        :param reporting_move: This should be set to true if and only if we are reporting on iterable_item_moved.
                               All other cases should leave this set to False.
        """
        pass

    def create_deeper(self, new_t1: Any, new_t2: Any, child_relationship_class: Type['ChildRelationship'], child_relationship_param: Optional[Any]=None, child_relationship_param2: Optional[Any]=None, report_type: Optional[str]=None) -> 'DiffLevel':
        """
        Start a new comparison level and correctly link it to this one.
        :rtype: DiffLevel
        :return: New level
        """
        pass

    def branch_deeper(self, new_t1: Any, new_t2: Any, child_relationship_class: Type['ChildRelationship'], child_relationship_param: Optional[Any]=None, child_relationship_param2: Optional[Any]=None, report_type: Optional[str]=None) -> 'DiffLevel':
        """
        Branch this comparison: Do not touch this comparison line, but create a new one with exactly the same content,
        just one level deeper.
        :rtype: DiffLevel
        :return: New level in new comparison line
        """
        pass

    def copy(self) -> 'DiffLevel':
        """
        Get a deep copy of this comparision line.
        :return: The leaf ("downmost") object of the copy.
        """
        pass

class ChildRelationship:
    """
    Describes the relationship between a container object (the "parent") and the contained
    "child" object.
    """
    param_repr_format: Optional[str] = None
    quote_str: Optional[str] = None

    @staticmethod
    def create(klass: Type['ChildRelationship'], parent: Any, child: Any, param: Optional[Any]=None) -> 'ChildRelationship':
        pass

    def __init__(self, parent: Any, child: Any, param: Optional[Any]=None) -> None:
        self.parent = parent
        self.child = child
        self.param = param

    def __repr__(self) -> str:
        from deepdiff.summarize import summarize
        name = '<{} parent:{}, child:{}, param:{}>'
        parent = summarize(self.parent, max_length=35)
        child = summarize(self.child, max_length=35)
        param = summarize(self.param, max_length=15)
        return name.format(self.__class__.__name__, parent, child, param)

    def get_param_repr(self, force: Optional[str]=None) -> Optional[str]:
        """
        Returns a formatted param python parsable string describing this relationship,
        or None if the relationship is not representable as a string.
        This string can be appended to the parent Name.
        Subclasses representing a relationship that cannot be expressed as a string override this method to return None.
        Examples: "[2]", ".attribute", "['mykey']"
        :param force: Bends the meaning of "no string representation".
              If None:
                Will strictly return partials of Python-parsable expressions. The result those yield will compare
                equal to the objects in question.
              If 'yes':
                Will return a formatted param including '(unrepresentable)' instead of the non string-representable part.

        """
        pass

    def stringify_param(self, force: Optional[str]=None) -> Optional[str]:
        """
        Convert param to a string. Return None if there is no string representation.
        This is called by get_param_repr()
        :param force: Bends the meaning of "no string representation".
                      If None:
                        Will strictly return Python-parsable expressions. The result those yield will compare
                        equal to the objects in question.
                      If 'yes':
                        Will return '(unrepresentable)' instead of None if there is no string representation

        TODO: stringify_param has issues with params that when converted to string via repr,
        it is not straight forward to turn them back into the original object.
        Although repr is meant to be able to reconstruct the original object but for complex objects, repr
        often does not recreate the original object.
        Perhaps we should log that the repr reconstruction failed so the user is aware.
        """
        pass

class DictRelationship(ChildRelationship):
    param_repr_format: Optional[str] = '[{}]'
    quote_str: Optional[str] = "'{}'"

class NumpyArrayRelationship(ChildRelationship):
    param_repr_format: Optional[str] = '[{}]'
    quote_str: Optional[str] = None

class SubscriptableIterableRelationship(DictRelationship):
    pass

class InaccessibleRelationship(ChildRelationship):
    pass

class SetRelationship(InaccessibleRelationship):
    pass

class NonSubscriptableIterableRelationship(InaccessibleRelationship):
    param_repr_format: Optional[str] = '[{}]'

    def get_param_repr(self, force: Optional[str]=None) -> Optional[str]:
        pass

class AttributeRelationship(ChildRelationship):
    param_repr_format: Optional[str] = '.{}'