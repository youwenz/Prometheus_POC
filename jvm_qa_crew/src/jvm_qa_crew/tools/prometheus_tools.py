# tools/prometheus_tools.py
import json
from datetime import datetime, timedelta
from crewai.tools import tool
from prometheus_api_client import PrometheusConnect

prom = PrometheusConnect(url="http://localhost:9090", disable_ssl=True)

@tool("search_metrics")
def search_metrics(keyword: str, limit: int = 10):
    """
    Search for metric names by keyword.
    Use this to discover metric names before querying.
    Returns top matches with their HELP text.
    """
    try:
        all_metrics = prom.all_metrics()
        matches = []
        keyword_lower = keyword.lower()

        for metric in all_metrics:
            if keyword_lower in metric.lower():
                # Get metadata for context
                try:
                    metadata = prom.get_metric_metadata(metric)
                    help_text = metadata.get('help', 'No description') if metadata else 'No description'
                    matches.append({
                        "name": metric,
                        "type": metadata.get('type', 'unknown') if metadata else 'unknown',
                        "help": help_text[:200] # Truncate help text to save tokens
                    })
                except:
                    matches.append({"name": metric, "type": "unknown", "help": "No description"})

            if len(matches) >= limit:
                break

        return json.dumps({
            "keyword": keyword,
            "found_count": len(matches),
            "metrics": matches
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool("query_prometheus")
def query_prometheus(promql: str, duration_minutes: int = 30):
    """
    Execute a raw PromQL query.
    Returns raw time-series data.
    YOU (the Agent) must analyze the values to determine anomalies.
    If the query is invalid, Prometheus error will be returned for you to fix.
    """
    try:
        end_time = datetime.now()
        start_time = end_time - timedelta(minutes=duration_minutes)

        # Execute range query
        data = prom.custom_query_range(
            query=promql,
            start_time=start_time,
            end_time=end_time,
            step="2m"
        )

        return json.dumps({
            "status": "success",
            "query": promql,
            "data": data
        })
    except Exception as e:
        # Return error so Agent can self-correct the PromQL
        return json.dumps({
            "status": "error",
            "query": promql,
            "error": str(e)
        })

@tool("get_metric_metadata")
def get_metric_metadata(metric_name: str):
    """
    Get detailed metadata (labels, type, help) for a specific metric.
    Use this to understand how to filter a metric (e.g., what labels are available).
    """
    try:
        metadata = prom.get_metric_metadata(metric_name)
        return json.dumps({
            "name": metric_name,
            "type": metadata.get('type'),
            "help": metadata.get('help'),
            "labels": list(metadata.get('labels', {}).keys()) if metadata else []
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool("get_time_context")
def get_time_context():
    """
    Returns current time and recent deployment events.
    Use this to construct 'offset' queries or correlate with deployments.
    """
    return json.dumps({
        "current_time": datetime.now().isoformat(),
        "recent_deployments": [
            {"time": "2024-02-27T08:30:00Z", "service": "checkout-service", "version": "v1.2.3"}
        ]
    })