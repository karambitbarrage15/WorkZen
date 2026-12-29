# Session

Canonical representation of a deep work session returned by the API.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **int** |  | 
**title** | **str** |  | 
**goal** | **str** |  | 
**scheduled_duration** | **int** |  | 
**status** | [**SessionStatus**](SessionStatus.md) |  | 
**created_at** | **str** |  | 
**start_time** | **str** |  | 
**end_time** | **str** |  | 
**pause_count** | **int** |  | 
**elapsed_seconds** | **int** |  | 
**abandon_at** | **str** |  | 

## Example

```python
from deepwork_sdk.models.session import Session

# TODO update the JSON string below
json = "{}"
# create an instance of Session from a JSON string
session_instance = Session.from_json(json)
# print the JSON string representation of the object
print(Session.to_json())

# convert the object into a dict
session_dict = session_instance.to_dict()
# create an instance of Session from a dict
session_from_dict = Session.from_dict(session_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


