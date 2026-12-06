from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, Union

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.search_context_fallback_kind import SearchContextFallbackKind
from ..types import UNSET, Unset

T = TypeVar("T", bound="SearchContextFallback")


@_attrs_define
class SearchContextFallback:
    """Present when the first query found no document and a less strict query found
    the results.

    Two shapes (``kind`` discriminates between them):

    ``relaxedMinimumShouldMatch``
        The fallback relaxed how many query terms a document must match.
        ``original_minimum_should_match`` and ``minimum_should_match`` are set.

    ``fuzzyShortQuery``
        The fallback allowed typos in a short query.
        ``fuzziness`` is set; ``original_minimum_should_match`` is absent.

    Attributes:
        kind (SearchContextFallbackKind):
        original_minimum_should_match (str | Unset): The share of query terms the
            first query required. Present for ``relaxedMinimumShouldMatch`` only.
            Example: 60%.
        minimum_should_match (str | Unset): The share of query terms the fallback
            query required. Present for ``relaxedMinimumShouldMatch`` only.
            Example: 1.
        fuzziness (str | int | Unset): Typo tolerance of the fallback query.
            Present for ``fuzzyShortQuery`` only. Example: AUTO:3,8.
    """

    kind: SearchContextFallbackKind
    original_minimum_should_match: Union[str, Unset] = UNSET
    minimum_should_match: Union[str, Unset] = UNSET
    fuzziness: Union[str, int, Unset] = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        kind = self.kind.value

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict["kind"] = kind
        if not isinstance(self.original_minimum_should_match, Unset):
            field_dict["originalMinimumShouldMatch"] = self.original_minimum_should_match
        if not isinstance(self.minimum_should_match, Unset):
            field_dict["minimumShouldMatch"] = self.minimum_should_match
        if not isinstance(self.fuzziness, Unset):
            field_dict["fuzziness"] = self.fuzziness

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        kind = SearchContextFallbackKind(d.pop("kind"))

        original_minimum_should_match = d.pop("originalMinimumShouldMatch", UNSET)
        minimum_should_match = d.pop("minimumShouldMatch", UNSET)
        fuzziness: Union[str, int, Unset] = d.pop("fuzziness", UNSET)

        search_context_fallback = cls(
            kind=kind,
            original_minimum_should_match=original_minimum_should_match,
            minimum_should_match=minimum_should_match,
            fuzziness=fuzziness,
        )

        search_context_fallback.additional_properties = d
        return search_context_fallback

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
