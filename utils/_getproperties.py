"""Read SAP GUI object properties and component trees."""

from __future__ import annotations

from typing import Any


PROPERTY_NAMES = (
	"Id",
	"Type",
	"TypeAsNumber",
	"Name",
	"Text",
	"Tooltip",
	"Visible",
	"Changeable",
	"Enabled",
	"Required",
	"ReadOnly",
	"Focused",
	"Selected",
	"Value",
	"Key",
	"MessageType",
	"ScreenNumber",
	"Program",
	"Transaction",
	"Title",
	"Left",
	"Top",
	"Width",
	"Height",
)


def serializable_value(value: Any) -> str | int | float | bool | None:
	"""Convert a SAP COM property value into a JSON-compatible scalar."""
	if value is None or isinstance(value, (str, int, float, bool)):
		return value
	return str(value)


def read_properties(component: Any) -> dict[str, Any]:
	"""Read supported SAP GUI properties from one component."""
	properties: dict[str, Any] = {}
	for property_name in PROPERTY_NAMES:
		try:
			properties[property_name] = serializable_value(getattr(component, property_name))
		except Exception:
			pass
	return properties


def read_property_errors(component: Any) -> dict[str, str]:
	"""Return errors for unsupported or unreadable SAP GUI properties."""
	property_errors: dict[str, str] = {}
	for property_name in PROPERTY_NAMES:
		try:
			getattr(component, property_name)
		except Exception as error:
			property_errors[property_name] = str(error)
	return property_errors


def read_object_tree(component: Any) -> dict[str, Any]:
	"""Read a SAP GUI component and all currently available descendants."""
	children: list[dict[str, Any]] = []
	try:
		for index in range(component.Children.Count):
			children.append(read_object_tree(component.Children(index)))
	except Exception:
		pass
	return {"properties": read_properties(component), "children": children}
