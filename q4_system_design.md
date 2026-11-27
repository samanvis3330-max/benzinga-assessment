# Question 4 — Multi-Agent RAG Platform for Logistics Support

I’d design the platform for 2,000 requests per second at peak, a p95
response time under 3 seconds, and a knowledge base of about 50 million
documents that change continuously.

## 1. Request flow and agent coordination

I’d use LangGraph to coordinate a router, a retrieval agent, an internal API
agent, and a synthesis agent. “Where is shipment 123?” only needs the tracking
API. “Can I get a refund for this delayed shipment?” needs both shipment
status and the refund policy, so I’d fetch those in parallel.

The workflow carries the authenticated tenant, user permissions, deadline,
and evidence between steps. The router skips irrelevant steps and can return
a structured API result directly for simple tracking requests. Each call has
a timeout. If the tracking API is unavailable, the system can explain the
policy and say that it couldn’t verify the shipment’s eligibility.

## 2. Search and tenant isolation

For an English-language corpus, I’d start with bge-small-en-v1.5 for embeddings
and OpenSearch for keyword and vector search. Keyword search handles exact
matches like policy IDs. Vector search helps match questions to passages
written in different words.

I’d use HNSW for vector search, route queries to the tenant’s shard group,
and give large tenants dedicated indexes. I’d combine the keyword and vector
rankings, rerank up to 50 passages, and pass only the strongest evidence to
synthesis. I’d size the shards using the number of document chunks because
one document can produce several vectors. Both search paths and every
internal API call enforce tenant and user permissions.

## 3. Updates and deletions

I’d send document changes through Kafka and embed only new or modified
chunks. Each update carries a document version so an older event can’t
overwrite a newer version.

When a document is deleted, I’d block it from retrieval immediately,
invalidate cached answers that cite it, and remove its chunks from the
index. For tenant removal, I’d revoke access first and then purge the
tenant’s index entries, cached data, and stored files according to the
retention policy.

## 4. Latency, reliability, and cost

I’d start with these latency budgets and validate them under peak load:

| Stage | Budget |
| --- | ---: |
| Authentication and routing | 150 ms |
| Parallel retrieval and API calls | 650 ms |
| Answer generation and validation | 1,700 ms |
| Headroom | 300 ms |
| Total | 2,800 ms |

I’d set per-tenant rate limits, cap tool calls and output tokens, and use
a tested fallback model when the primary provider degrades. I’d cache
stable policy answers only when the tenant, access permissions, and
document versions match. Live shipment status would come from the API.

The main costs are generation tokens, vector search infrastructure, and
embedding updates. Direct API routing for simple requests, smaller evidence
sets, and incremental embedding updates help control those costs.

## 5. Quality and rollout

I’d build a test set with real logistics questions, expected sources, and
cases where the system should say it lacks enough evidence. I’d measure
retrieval precision and recall, answer relevance, and whether citations
support the claims in the answer.

For the quality SLA, I’d agree on minimum correctness and citation support
using human-reviewed samples and track how often the system can answer.
In production, I’d monitor those metrics by tenant alongside latency,
tool failures, and changes in query patterns. I’d A/B test changes on a
small share of traffic and roll back to the previous model, prompt, or
index version if quality or latency gets worse.

## Two biggest risks

1. Cross-tenant data exposure. I’d test retrieval, APIs, and caches with
   users who have different permissions. Any unauthorized result blocks
   the release.
2. Slow or lower-quality answers at peak load. I’d replay representative
   traffic at 2,000 requests per second while updates are being indexed.
   I’d also simulate slow APIs and model failures, then check both p95
   latency and answer quality before increasing traffic.