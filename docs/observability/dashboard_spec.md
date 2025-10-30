# Observability Dashboard Specification

## Overview
This document specifies the metrics, logs, and alerts for the Customer Support Chatbot MVP observability stack.

## Architecture Components

- **Log Analytics Workspace**: Central repository for logs and metrics
- **Application Insights**: Application performance monitoring and distributed tracing
- **Azure Monitor**: Alerting and dashboard orchestration
- **Container Apps**: Native metrics and diagnostics

## Dashboard: Chatbot Operations

### Tab 1: Service Health

**Purpose**: Monitor overall application health and performance

#### Metrics

| Metric | Query | Visualization | Threshold |
|--------|-------|---------------|-----------|
| Request Throughput | `requests/count` | Line chart | N/A |
| Success Rate | `requests \| summarize success_rate = 100.0 * countif(success == true) / count()` | KPI | >95% |
| Error Rate | `requests \| summarize error_rate = 100.0 * countif(success == false) / count()` | KPI | <5% |
| P50 Latency | `requests \| summarize percentile(duration, 50)` | Line chart | <1s |
| P95 Latency | `requests \| summarize percentile(duration, 95)` | Line chart | <3s |
| P99 Latency | `requests \| summarize percentile(duration, 99)` | Line chart | <5s |
| Container CPU Usage | `perf \| where ObjectName == "K8SContainer" \| summarize avg(CounterValue)` | Area chart | <80% |
| Container Memory Usage | `perf \| where ObjectName == "K8SContainer" \| summarize avg(CounterValue)` | Area chart | <75% |
| Active Replicas | Container Apps metrics | Gauge | 1-4 |

#### Log Queries

**Recent Errors (Last Hour)**
```kusto
ContainerAppConsoleLogs_CL
| where TimeGenerated > ago(1h)
| where Log_s contains "error" or Log_s contains "ERROR"
| project TimeGenerated, Log_s
| order by TimeGenerated desc
| take 50
```

**HTTP Request Summary**
```kusto
AppRequests
| where TimeGenerated > ago(15m)
| summarize 
    RequestCount = count(),
    AvgDuration = avg(DurationMs),
    P95Duration = percentile(DurationMs, 95),
    SuccessCount = countif(Success == true),
    FailureCount = countif(Success == false)
    by bin(TimeGenerated, 1m)
| order by TimeGenerated desc
```

### Tab 2: LangGraph Metrics

**Purpose**: Monitor LangGraph-specific performance and behavior

#### Metrics

| Metric | Source | Visualization | Notes |
|--------|--------|---------------|-------|
| Node Execution Time | Custom logs (structured) | Heatmap by node | Track per-node latency |
| Fallback Trigger Count | Custom logs | Counter | Monitor when fallbacks occur |
| Unsupported Intent Count | Custom logs | Counter | Track unhandled user requests |
| Escalation Rate | Custom logs | Percentage | Requests escalated to human |
| Graph Execution Success | Custom logs | Percentage | End-to-end graph completion |

#### Log Queries

**Node Performance Analysis**
```kusto
ContainerAppConsoleLogs_CL
| where Log_s contains "graph_node"
| extend NodeData = parse_json(Log_s)
| extend NodeName = tostring(NodeData.graph_node)
| extend LatencyMs = toint(NodeData.latency_ms)
| summarize 
    AvgLatency = avg(LatencyMs),
    P95Latency = percentile(LatencyMs, 95),
    ExecutionCount = count()
    by NodeName
| order by AvgLatency desc
```

**Fallback Events**
```kusto
ContainerAppConsoleLogs_CL
| where Log_s contains "fallback"
| extend LogData = parse_json(Log_s)
| project TimeGenerated, 
    SessionId = tostring(LogData.session_id),
    Reason = tostring(LogData.fallback_reason)
| order by TimeGenerated desc
```

### Tab 3: OpenAI Usage & Costs

**Purpose**: Track token consumption and estimated costs

#### Metrics

| Metric | Source | Visualization | Alert Threshold |
|--------|--------|---------------|-----------------|
| Tokens In (Total) | Custom logs | Counter | N/A |
| Tokens Out (Total) | Custom logs | Counter | N/A |
| Tokens per Request | Custom logs | Histogram | N/A |
| Estimated Daily Cost | Calculated | KPI | >$5/day |
| Cost per Session | Calculated | Average | >$0.10 |

#### Cost Calculation

**Assumptions:**
- GPT-4 input: $0.03 per 1K tokens
- GPT-4 output: $0.06 per 1K tokens

**Query: Daily Cost Estimate**
```kusto
ContainerAppConsoleLogs_CL
| where TimeGenerated > ago(1d)
| extend LogData = parse_json(Log_s)
| extend TokensIn = toint(LogData.tokens_in)
| extend TokensOut = toint(LogData.tokens_out)
| summarize 
    TotalTokensIn = sum(TokensIn),
    TotalTokensOut = sum(TokensOut)
| extend EstimatedCost = (TotalTokensIn / 1000.0 * 0.03) + (TotalTokensOut / 1000.0 * 0.06)
| project EstimatedCost
```

**Query: Cost by Region**
```kusto
ContainerAppConsoleLogs_CL
| where TimeGenerated > ago(7d)
| extend LogData = parse_json(Log_s)
| extend TokensIn = toint(LogData.tokens_in)
| extend TokensOut = toint(LogData.tokens_out)
| extend Region = tostring(LogData.user_region)
| summarize 
    TotalTokensIn = sum(TokensIn),
    TotalTokensOut = sum(TokensOut),
    RequestCount = count()
    by Region
| extend EstimatedCost = (TotalTokensIn / 1000.0 * 0.03) + (TotalTokensOut / 1000.0 * 0.06)
| project Region, RequestCount, EstimatedCost
| order by EstimatedCost desc
```

### Tab 4: Traffic Mix & Regional Analysis

**Purpose**: Understand traffic patterns by region

#### Metrics

| Metric | Source | Visualization | Notes |
|--------|--------|---------------|-------|
| Sessions by Region | Custom logs | Pie chart | Singapore vs Dubai split |
| Concurrent Users | Custom logs | Line chart | Peak concurrency tracking |
| Average Session Duration | Custom logs | Bar chart by region | Time in conversation |
| Messages per Session | Custom logs | Histogram | User engagement level |

#### Log Queries

**Regional Traffic Distribution**
```kusto
ContainerAppConsoleLogs_CL
| where TimeGenerated > ago(24h)
| where Log_s contains "user_region"
| extend LogData = parse_json(Log_s)
| extend Region = tostring(LogData.user_region)
| summarize SessionCount = dcount(tostring(LogData.session_id)) by Region
```

**Peak Concurrency by Hour**
```kusto
ContainerAppConsoleLogs_CL
| where TimeGenerated > ago(7d)
| extend LogData = parse_json(Log_s)
| extend SessionId = tostring(LogData.session_id)
| summarize ActiveSessions = dcount(SessionId) by bin(TimeGenerated, 1h)
| order by TimeGenerated asc
```

## Alerts Configuration

### Critical Alerts (Immediate Action)

| Alert Name | Condition | Severity | Action |
|------------|-----------|----------|--------|
| High Error Rate | Error rate > 5% for 5 minutes | Critical | Email + Teams/Slack |
| Service Down | No successful requests for 5 minutes | Critical | Email + Teams/Slack + SMS |
| High P95 Latency | P95 > 3s for 10 minutes | High | Email + Teams/Slack |
| Container CPU Critical | CPU > 90% for 5 minutes | High | Email + Teams/Slack |
| Container Memory Critical | Memory > 85% for 5 minutes | High | Email + Teams/Slack |

### Warning Alerts (Monitoring Required)

| Alert Name | Condition | Severity | Action |
|------------|-----------|----------|--------|
| Elevated Error Rate | Error rate > 3% for 10 minutes | Medium | Email |
| Moderate Latency | P95 > 2s for 15 minutes | Medium | Email |
| Container CPU Warning | CPU > 80% for 15 minutes | Medium | Email |
| Container Memory Warning | Memory > 75% for 10 minutes | Medium | Email |
| Database Connections High | > 70% of max connections | Medium | Email |
| Storage Near Capacity | > 75% storage used | Medium | Email |

### Cost Alerts

| Alert Name | Condition | Severity | Action |
|------------|-----------|----------|--------|
| Daily Cost Threshold | Estimated daily cost > $5 | Medium | Email |
| Monthly Budget Warning | 80% of $150 budget consumed | Medium | Email + Weekly digest |
| Monthly Budget Critical | 95% of $150 budget consumed | High | Email + Immediate review |

## Alert Action Groups

### DevOps Team
- Email: devops@example.com
- Teams Channel: #chatbot-alerts
- On-call rotation: PagerDuty integration

### Management Team
- Email: management@example.com
- Frequency: Daily digest for non-critical
- Immediate: Critical alerts only

## Log Retention Policy

| Log Type | Retention Period | Archive After | Reason |
|----------|------------------|---------------|--------|
| Application Logs | 30 days | 90 days | Debugging and analysis |
| Metrics | 90 days | 365 days | Performance trends |
| Audit Logs | 90 days | 2 years | Compliance |
| Diagnostic Logs | 30 days | 90 days | Troubleshooting |

## Dashboard Access

### Azure Portal
1. Navigate to Azure Monitor
2. Select "Workbooks"
3. Open "Chatbot Operations" workbook

### API Access
- Log Analytics API: For programmatic queries
- Application Insights API: For telemetry export
- Prometheus endpoint: For external monitoring tools (future)

## Ownership & Responsibilities

| Component | Owner | Backup |
|-----------|-------|--------|
| Dashboard Maintenance | Engineer A | Engineer B |
| Alert Configuration | Engineer B | Engineer A |
| Cost Monitoring | Both | Management |
| Log Analysis (Incidents) | On-call rotation | Team lead |

## Future Enhancements

- [ ] Add Redis cache metrics (when implemented)
- [ ] Integrate custom Prometheus metrics
- [ ] Create user-facing status page
- [ ] Add anomaly detection with ML
- [ ] Implement distributed tracing visualization
- [ ] Add business metrics (CSAT, resolution rate)

## References

- [Azure Monitor Documentation](https://docs.microsoft.com/en-us/azure/azure-monitor/)
- [Application Insights Query Language](https://docs.microsoft.com/en-us/azure/data-explorer/kusto/query/)
- [Container Apps Observability](https://docs.microsoft.com/en-us/azure/container-apps/observability)
