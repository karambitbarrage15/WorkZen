# HistorySummary

Aggregate metrics calculated across terminal sessions only.

## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**total** | **int** |  | 
**completed** | **int** |  | 
**overdue** | **int** |  | 
**interrupted** | **int** |  | 
**abandoned** | **int** |  | 
**total_pauses** | **int** |  | 
**completion_ratio** | **float** |  | 

## Example

```python
from deepwork_sdk.models.history_summary import HistorySummary

# TODO update the JSON string below
json = "{}"
# create an instance of HistorySummary from a JSON string
history_summary_instance = HistorySummary.from_json(json)
# print the JSON string representation of the object
print(HistorySummary.to_json())

# convert the object into a dict
history_summary_dict = history_summary_instance.to_dict()
# create an instance of HistorySummary from a dict
history_summary_from_dict = HistorySummary.from_dict(history_summary_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


