# deepwork_sdk.SessionsApi

All URIs are relative to *http://localhost:8000*

Method | HTTP request | Description
------------- | ------------- | -------------
[**complete_session**](SessionsApi.md#complete_session) | **PATCH** /sessions/{session_id}/complete | Complete an active session
[**create_session**](SessionsApi.md#create_session) | **POST** /sessions/ | Schedule a new work session
[**get_session_history**](SessionsApi.md#get_session_history) | **GET** /sessions/history | Get session history and summary stats
[**pause_session**](SessionsApi.md#pause_session) | **PATCH** /sessions/{session_id}/pause | Pause an active session
[**resume_session**](SessionsApi.md#resume_session) | **PATCH** /sessions/{session_id}/resume | Resume a paused session
[**start_session**](SessionsApi.md#start_session) | **PATCH** /sessions/{session_id}/start | Start a scheduled session


# **complete_session**
> Session complete_session(session_id)

Complete an active session

Mark an active session completed or overdue relative to the 10% grace deadline.

### Example


```python
import deepwork_sdk
from deepwork_sdk.models.session import Session
from deepwork_sdk.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to http://localhost:8000
# See configuration.py for a list of all supported configuration parameters.
configuration = deepwork_sdk.Configuration(
    host = "http://localhost:8000"
)


# Enter a context with an instance of the API client
with deepwork_sdk.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = deepwork_sdk.SessionsApi(api_client)
    session_id = 56 # int | Positive integer identifier of the work session.

    try:
        # Complete an active session
        api_response = api_instance.complete_session(session_id)
        print("The response of SessionsApi->complete_session:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling SessionsApi->complete_session: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **session_id** | **int**| Positive integer identifier of the work session. | 

### Return type

[**Session**](Session.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful Response |  -  |
**404** | Session not found |  -  |
**409** | Invalid lifecycle transition or expired pause |  -  |
**500** | Unexpected server error |  -  |
**503** | SQLite database busy |  -  |
**422** | Validation Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **create_session**
> Session create_session(session_create)

Schedule a new work session

Create a scheduled work session ready to be started manually.

### Example


```python
import deepwork_sdk
from deepwork_sdk.models.session import Session
from deepwork_sdk.models.session_create import SessionCreate
from deepwork_sdk.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to http://localhost:8000
# See configuration.py for a list of all supported configuration parameters.
configuration = deepwork_sdk.Configuration(
    host = "http://localhost:8000"
)


# Enter a context with an instance of the API client
with deepwork_sdk.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = deepwork_sdk.SessionsApi(api_client)
    session_create = deepwork_sdk.SessionCreate() # SessionCreate | 

    try:
        # Schedule a new work session
        api_response = api_instance.create_session(session_create)
        print("The response of SessionsApi->create_session:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling SessionsApi->create_session: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **session_create** | [**SessionCreate**](SessionCreate.md)|  | 

### Return type

[**Session**](Session.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**201** | Successful Response |  -  |
**500** | Unexpected server error |  -  |
**503** | SQLite database busy |  -  |
**422** | Validation Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **get_session_history**
> History get_session_history(include_open=include_open)

Get session history and summary stats

Return past sessions (and optionally open sessions) plus terminal-only summary metrics.

### Example


```python
import deepwork_sdk
from deepwork_sdk.models.history import History
from deepwork_sdk.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to http://localhost:8000
# See configuration.py for a list of all supported configuration parameters.
configuration = deepwork_sdk.Configuration(
    host = "http://localhost:8000"
)


# Enter a context with an instance of the API client
with deepwork_sdk.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = deepwork_sdk.SessionsApi(api_client)
    include_open = False # bool | Include scheduled, active, and paused sessions in items. (optional) (default to False)

    try:
        # Get session history and summary stats
        api_response = api_instance.get_session_history(include_open=include_open)
        print("The response of SessionsApi->get_session_history:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling SessionsApi->get_session_history: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **include_open** | **bool**| Include scheduled, active, and paused sessions in items. | [optional] [default to False]

### Return type

[**History**](History.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful Response |  -  |
**500** | Unexpected server error |  -  |
**503** | SQLite database busy |  -  |
**422** | Validation Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **pause_session**
> Session pause_session(session_id, pause_request)

Pause an active session

Record an interruption reason and pause, or mark interrupted on the 4th pause.

### Example


```python
import deepwork_sdk
from deepwork_sdk.models.pause_request import PauseRequest
from deepwork_sdk.models.session import Session
from deepwork_sdk.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to http://localhost:8000
# See configuration.py for a list of all supported configuration parameters.
configuration = deepwork_sdk.Configuration(
    host = "http://localhost:8000"
)


# Enter a context with an instance of the API client
with deepwork_sdk.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = deepwork_sdk.SessionsApi(api_client)
    session_id = 56 # int | Positive integer identifier of the work session.
    pause_request = deepwork_sdk.PauseRequest() # PauseRequest | 

    try:
        # Pause an active session
        api_response = api_instance.pause_session(session_id, pause_request)
        print("The response of SessionsApi->pause_session:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling SessionsApi->pause_session: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **session_id** | **int**| Positive integer identifier of the work session. | 
 **pause_request** | [**PauseRequest**](PauseRequest.md)|  | 

### Return type

[**Session**](Session.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful Response |  -  |
**404** | Session not found |  -  |
**409** | Invalid lifecycle transition or expired pause |  -  |
**500** | Unexpected server error |  -  |
**503** | SQLite database busy |  -  |
**422** | Validation Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **resume_session**
> Session resume_session(session_id)

Resume a paused session

Resume a paused session unless its abandonment timeout has elapsed.

### Example


```python
import deepwork_sdk
from deepwork_sdk.models.session import Session
from deepwork_sdk.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to http://localhost:8000
# See configuration.py for a list of all supported configuration parameters.
configuration = deepwork_sdk.Configuration(
    host = "http://localhost:8000"
)


# Enter a context with an instance of the API client
with deepwork_sdk.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = deepwork_sdk.SessionsApi(api_client)
    session_id = 56 # int | Positive integer identifier of the work session.

    try:
        # Resume a paused session
        api_response = api_instance.resume_session(session_id)
        print("The response of SessionsApi->resume_session:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling SessionsApi->resume_session: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **session_id** | **int**| Positive integer identifier of the work session. | 

### Return type

[**Session**](Session.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful Response |  -  |
**404** | Session not found |  -  |
**409** | Invalid lifecycle transition or expired pause |  -  |
**500** | Unexpected server error |  -  |
**503** | SQLite database busy |  -  |
**422** | Validation Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **start_session**
> Session start_session(session_id)

Start a scheduled session

Transition a scheduled session to active and record its start time.

### Example


```python
import deepwork_sdk
from deepwork_sdk.models.session import Session
from deepwork_sdk.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to http://localhost:8000
# See configuration.py for a list of all supported configuration parameters.
configuration = deepwork_sdk.Configuration(
    host = "http://localhost:8000"
)


# Enter a context with an instance of the API client
with deepwork_sdk.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = deepwork_sdk.SessionsApi(api_client)
    session_id = 56 # int | Positive integer identifier of the work session.

    try:
        # Start a scheduled session
        api_response = api_instance.start_session(session_id)
        print("The response of SessionsApi->start_session:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling SessionsApi->start_session: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **session_id** | **int**| Positive integer identifier of the work session. | 

### Return type

[**Session**](Session.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful Response |  -  |
**404** | Session not found |  -  |
**409** | Invalid lifecycle transition or expired pause |  -  |
**500** | Unexpected server error |  -  |
**503** | SQLite database busy |  -  |
**422** | Validation Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

