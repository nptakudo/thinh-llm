# Architecture Overview

This document provides a comprehensive overview of the Customer Support Chatbot MVP architecture.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Clients                             │
│                  (Singapore / Dubai Regions)                     │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        │ HTTPS
                        ▼
┌─────────────────────────────────────────────────────────────────┐
│              Azure Container Apps (ACA)                          │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              FastAPI Application                          │  │
│  │  ┌────────────────┐  ┌────────────────┐                 │  │
│  │  │  Chat Router   │  │ Health Router  │                 │  │
│  │  └───────┬────────┘  └────────────────┘                 │  │
│  │          │                                                │  │
│  │          ▼                                                │  │
│  │  ┌─────────────────────────────────────┐                │  │
│  │  │     LangGraph Chatbot Engine        │                │  │
│  │  │  ┌──────────┐  ┌──────────────┐    │                │  │
│  │  │  │  Intent  │  │   Support    │    │                │  │
│  │  │  │  Router  │→ │   Nodes      │    │                │  │
│  │  │  └──────────┘  └──────────────┘    │                │  │
│  │  └─────────────────────────────────────┘                │  │
│  │          │          │          │                         │  │
│  └──────────┼──────────┼──────────┼─────────────────────────┘  │
│             │          │          │                             │
└─────────────┼──────────┼──────────┼─────────────────────────────┘
              │          │          │
    ┌─────────┘          │          └──────────┐
    │                    │                     │
    ▼                    ▼                     ▼
┌─────────┐    ┌──────────────────┐    ┌──────────────┐
│ OpenAI  │    │   PostgreSQL     │    │Azure Storage │
│   API   │    │ Flexible Server  │    │   (Blobs)    │
└─────────┘    └──────────────────┘    └──────────────┘
                                              │
                                    ┌─────────┴──────────┐
                                    │                    │
                            ┌───────▼──────┐   ┌────────▼────────┐
                            │ Knowledge    │   │  Ingestion      │
                            │ Documents    │   │  Manifests      │
                            └──────────────┘   └─────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    Observability Layer                           │
│  ┌──────────────────┐  ┌──────────────────┐ ┌────────────────┐│
│  │  Application     │  │  Log Analytics   │ │  Azure Monitor ││
│  │  Insights        │  │  Workspace       │ │    Alerts      ││
│  └──────────────────┘  └──────────────────┘ └────────────────┘│
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      Security Layer                              │
│  ┌──────────────────┐  ┌──────────────────┐                    │
│  │   Azure Key      │  │   Managed        │                    │
│  │   Vault          │  │   Identity       │                    │
│  └──────────────────┘  └──────────────────┘                    │
└─────────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. API Layer (FastAPI)

**Responsibilities:**
- HTTP request handling and routing
- Request validation using Pydantic models
- Response serialization
- Error handling and logging
- OpenTelemetry instrumentation

**Key Features:**
- Async/await for high concurrency
- Structured JSON logging with context
- Request ID tracking for distributed tracing
- Health check endpoints for Container Apps
- CORS configuration for web clients

**Endpoints:**
- `GET /` - Root endpoint with service info
- `GET /api/v1/health` - Comprehensive health check
- `GET /api/v1/health/liveness` - Kubernetes liveness probe
- `GET /api/v1/health/readiness` - Kubernetes readiness probe
- `POST /api/v1/chat` - Main chat interface
- `GET /api/v1/chat/history/{session_id}` - Retrieve chat history

### 2. LangGraph Chatbot Engine

**Architecture:**
```
┌────────────────────────────────────────────────────────┐
│                  LangGraph Workflow                     │
│                                                         │
│   ┌───────────┐                                        │
│   │   START   │                                        │
│   └─────┬─────┘                                        │
│         │                                               │
│         ▼                                               │
│   ┌──────────────┐                                     │
│   │ Intent Router│─────┐                              │
│   └──────┬───────┘     │                              │
│          │             │                               │
│   ┌──────┴─────┐  ┌────▼────────┐  ┌──────────────┐  │
│   │  General   │  │   Order     │  │  Escalation  │  │
│   │  Support   │  │   Status    │  │    Node      │  │
│   └──────┬─────┘  └────┬────────┘  └──────┬───────┘  │
│          │             │                   │           │
│          └─────────────┴───────────────────┘           │
│                        │                               │
│                        ▼                               │
│                  ┌──────────┐                         │
│                  │   END    │                         │
│                  └──────────┘                         │
└────────────────────────────────────────────────────────┘
```

**Nodes:**
- **Intent Router**: Classifies user intent using LLM
- **General Support**: Handles general inquiries
- **Order Status**: Lookup and report order information
- **Escalation**: Transfer to human agent

**State Management:**
- Persistent session state in PostgreSQL
- Message history tracking
- Intent classification results
- Escalation flags

### 3. Data Layer

#### PostgreSQL Flexible Server

**Purpose:**
- Session state persistence
- Conversation history
- User metadata
- Admin configurations
- Analytics data

**Configuration:**
- SKU: B2s (Burstable)
- Storage: 32 GB with auto-grow
- Backup: 7-day retention
- High Availability: Disabled (enable for prod)

#### Azure Blob Storage

**Containers:**
- `knowledge-docs`: Customer support knowledge base documents
- `ingestion-manifests`: Metadata for document ingestion
- `evaluation-logs`: Model evaluation results

**Lifecycle Policies:**
- Move to Cool tier after 45 days of no access
- Delete ingestion scratch files after 7 days

### 4. Observability

#### Application Insights

**Collected Metrics:**
- Request throughput (requests/minute)
- Response latency (p50, p95, p99)
- Error rate and types
- Dependency call durations (OpenAI, Database, Storage)
- Custom events (intent classification, escalations)

**Distributed Tracing:**
- Full request traces with OpenTelemetry
- Correlation across microservices
- Database query performance
- External API call tracking

#### Structured Logging

**Log Format (JSON):**
```json
{
  "timestamp": "2025-10-30T10:00:00Z",
  "level": "INFO",
  "logger": "app.routers.chat",
  "request_id": "uuid-here",
  "session_id": "session-uuid",
  "user_region": "singapore",
  "graph_node": "general_support",
  "latency_ms": 245.67,
  "tokens_in": 45,
  "tokens_out": 78,
  "message": "chat_response_generated"
}
```

**Key Fields:**
- `request_id`: Unique identifier for each request
- `session_id`: User session identifier
- `user_region`: Geographic region (singapore/dubai)
- `graph_node`: Current LangGraph node
- `latency_ms`: Processing time
- `tokens_in/out`: OpenAI token usage

#### Dashboards

**Chatbot Ops Workbook:**

1. **Service Health Tab**
   - Request throughput over time
   - Success vs. error rate
   - Latency percentiles (p50, p95, p99)
   - Container CPU and memory usage

2. **LangGraph Metrics Tab**
   - Node-level latency breakdown
   - Intent classification accuracy
   - Fallback/unsupported intent counts
   - Escalation triggers

3. **OpenAI Usage Tab**
   - Tokens per request (input/output)
   - Cost per model (GPT-4, GPT-3.5)
   - Daily spending trends
   - Rate limit approaches

4. **Traffic Mix Tab**
   - Singapore vs Dubai session distribution
   - Concurrency peaks vs capacity
   - Regional response times

#### Alerts

**Critical Alerts:**
- Error rate > 5% for 5 minutes → Email + Teams
- p95 latency > 3s for 10 minutes → Email
- Container CPU > 80% for 15 minutes → Email + Teams

**Warning Alerts:**
- Memory usage > 75% for 10 minutes
- Database connections > 70% of max
- Storage usage > 75%
- Monthly cost > 80% of budget

## Security Architecture

### Authentication & Authorization

- **API Authentication**: Bearer token (to be implemented)
- **Azure Services**: Managed Identity
- **Key Vault Access**: RBAC-based permissions

### Network Security

- **Virtual Network**: Private connectivity between resources
- **Subnets**:
  - `aca-subnet` (10.10.1.0/24): Container Apps
  - `data-subnet` (10.10.2.0/24): Database, Storage
- **NSG Rules**: Restrict traffic to necessary ports only

### Secrets Management

- **Azure Key Vault**: Centralized secret storage
- **Managed Identities**: No credentials in code
- **Secret Rotation**: Quarterly rotation policy
- **Audit Logging**: All secret access logged

### Data Protection

- **Encryption in Transit**: TLS 1.2+ for all connections
- **Encryption at Rest**: Azure Storage encryption, PostgreSQL encryption
- **PII Handling**: Minimal collection, logged access

## Deployment Architecture

### Environments

| Environment | Purpose | Scaling | Availability |
|------------|---------|---------|--------------|
| **dev** | Development & testing | Min: 0, Max: 2 | Single region |
| **prod** | Production traffic | Min: 1, Max: 4 | Single region (HA optional) |

### CI/CD Pipeline

```
┌──────────────┐
│  Developer   │
│  Push Code   │
└──────┬───────┘
       │
       ▼
┌──────────────────────────────────────┐
│       GitHub Pull Request             │
│  - Trigger CI Workflow                │
│  - Run linting (ruff, mypy)          │
│  - Run unit tests                     │
│  - Build Docker image                 │
│  - Run smoke tests                    │
└──────┬───────────────────────────────┘
       │
       │ (on merge to main)
       ▼
┌──────────────────────────────────────┐
│     Deploy to Dev Workflow            │
│  - Build & push to ACR                │
│  - Update Container App               │
│  - Run post-deploy smoke tests        │
└──────┬───────────────────────────────┘
       │
       │ (manual promotion)
       ▼
┌──────────────────────────────────────┐
│    Deploy to Prod Workflow            │
│  - Require approval                   │
│  - Build & push to ACR                │
│  - Blue/green deployment              │
│  - Run production smoke tests         │
│  - Monitor for 15 minutes             │
└──────────────────────────────────────┘
```

### Auto-Scaling

**Container Apps Scaling Rules:**
1. **HTTP Concurrency**: Scale out at 50 concurrent requests
2. **CPU-based**: Scale out at 70% CPU usage
3. **Schedule-based**: Pre-scale during peak hours (to be implemented)

**Scaling Behavior:**
- Dev: 0-2 replicas (scale to zero when idle)
- Prod: 1-4 replicas (always available)

## Cost Optimization

### Resource Sizing

| Resource | Dev SKU | Prod SKU | Monthly Cost (Est.) |
|----------|---------|----------|---------------------|
| Container Apps | 0.5 vCPU, 1 GB | 1 vCPU, 2 GB | $20-40 |
| PostgreSQL | B2s | B2s | $30 |
| Storage | Hot tier | Hot tier | $10 |
| ACR | Basic | Basic | $5 |
| Log Analytics | Pay-as-you-go | Pay-as-you-go | $10-20 |
| **Total** | | | **$75-105** |

*Note: OpenAI API costs are separate and variable based on usage*

### Cost Controls

1. **Container Apps**: Scale to zero in dev, right-size prod
2. **Storage**: Lifecycle policies to move to Cool tier
3. **Database**: Right-sized B2s, scale up if needed
4. **Logs**: 30-day retention, export to cheap storage
5. **Monitoring**: Budget alerts at 80% threshold

## Performance Targets

| Metric | Target | Measurement |
|--------|--------|-------------|
| **Response Time** | p95 < 2s | Application Insights |
| **Error Rate** | < 1% | Application Insights |
| **Availability** | > 99.5% | Azure Monitor |
| **Concurrent Users** | 100+ | Load testing |
| **Throughput** | 1000 req/min | Application Insights |

## Future Enhancements

1. **Multi-region deployment** for MEA expansion
2. **Private Endpoints** for all Azure services
3. **Azure Front Door** for global load balancing
4. **Redis Cache** for session state
5. **Vector Database** for knowledge base (Azure Cognitive Search)
6. **Advanced analytics** with Synapse Analytics
7. **A/B testing** framework for model evaluation
8. **WebSocket support** for real-time chat
