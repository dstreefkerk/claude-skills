# Security acceptance criteria — Acme Lending partner platform

| Field | Value |
|---|---|
| Source threat model | `acme-lending-threat-model.md` v1.0 |
| Author | Priya Mehta |
| Date | 2026-03-20 |
| Format | Gherkin (primary) + user-story (where appropriate) |

> *These criteria drop into the engineering sprint planning for Q2 2026. Each scenario or story back-references a threat ID from the v1.0 threat model document.*

## Feature: Authenticated partner API access

```gherkin
Feature: Authenticated partner API access
  As Acme Lending
  We want only authorised brokers to access the partner API
  So that applicant data is protected from impersonation

  # Addresses threat TM-API-001 (Spoofing)
  Scenario: Reject unauthenticated API requests
    Given a partner API endpoint protected by OAuth 2.0 client credentials
    When a request arrives without a valid bearer token
    Then the response is 401 Unauthorised
    And the response body does not reveal whether the endpoint exists
    And the event is logged at severity=WARN with the source IP and request path

  # Addresses threat TM-API-001 (Spoofing) and TM-AUTH-003 (Spoofing, Elevation)
  Scenario: Reject tokens with the wrong audience
    Given a JWT issued for the audience "acme-staging"
    When the token is presented to a "acme-production" API endpoint
    Then the response is 401 Unauthorised
    And the event is logged at severity=ERROR with the token audience claim recorded

  # Addresses threat TM-API-001 (Spoofing)
  Scenario: Reject expired tokens
    Given a JWT whose `exp` claim is in the past
    When the token is presented to any partner API endpoint
    Then the response is 401 Unauthorised
    And the event is logged at severity=INFO with the token expiry time

  # Addresses threat TM-API-001 (Spoofing) — defence-in-depth
  Scenario: Every endpoint asserts auth at the service layer
    Given every endpoint in the partner API service
    When a request arrives at the service handler without an authenticated principal in the request context
    Then the handler returns 401 before reaching business logic
    # Implemented via a middleware test that asserts every registered route requires the principal
```

## Feature: Tenant-scoped authorisation

```gherkin
Feature: Tenant-scoped authorisation
  As Acme Lending
  We want every read and write to be scoped to the authenticated broker's tenant
  So that one broker cannot access another broker's applicants

  # Addresses threat TM-API-002 (Elevation of Privilege)
  Scenario: Reject cross-tenant application read
    Given broker firm A is authenticated
    And an application owned by broker firm B exists with ID "B-app-uuid"
    When broker A requests GET /v1/applications/B-app-uuid
    Then the response is 404 Not Found (not 403 — to avoid revealing existence)
    And the event is logged at severity=ERROR with both tenant IDs recorded

  # Addresses threat TM-API-002 (Elevation of Privilege)
  Scenario: CI BOLA test suite — every read endpoint
    Given a CI test that enumerates all read endpoints in the partner API OpenAPI schema
    When the test runs for each endpoint with a token from tenant A and an object owned by tenant B
    Then every endpoint returns 404 Not Found
    And the test fails the build if any endpoint returns 200 OK or 403 Forbidden

  # Addresses threat TM-BROKER-002 (Information disclosure)
  Scenario: Step-up authentication required for bulk export above threshold
    Given an authenticated broker requesting GET /v1/applications/export
    When the requested record count exceeds 500
    Then the response is 403 with a `WWW-Authenticate: stepup` challenge
    And the broker must complete an MFA challenge before retrying
    And the export event is logged at severity=INFO with the requested count and the MFA result
```

## Feature: GraphQL hardening

```gherkin
Feature: GraphQL hardening
  As Acme Lending
  We want GraphQL endpoints to be hardened against introspection and complexity attacks
  So that the API surface area and resource budget cannot be abused

  # Addresses threat TM-API-003 (Information disclosure)
  Scenario: Introspection disabled in production
    Given the production GraphQL endpoint
    When an introspection query is submitted (`{ __schema { types { name } } }`)
    Then the response is 400 Bad Request with the message "introspection disabled"
    And the event is logged at severity=INFO

  # Addresses threat TM-API-004 (Denial of Service)
  Scenario: Reject queries above depth limit
    Given the partner API GraphQL endpoint with max depth 8
    When a query of depth 9 or greater is submitted
    Then the response is 400 Bad Request with the message "query depth exceeds limit"
    And the event is logged at severity=WARN

  # Addresses threat TM-API-004 (Denial of Service)
  Scenario: Reject queries above complexity cost
    Given the partner API GraphQL endpoint with max cost 1000
    When a query with computed cost above 1000 is submitted
    Then the response is 400 Bad Request with the message "query cost exceeds limit"
    And the event is logged at severity=WARN with the computed cost
```

## Feature: Webhook signature verification

```gherkin
Feature: Bureau webhook signature verification
  As Acme Lending
  We want bureau webhook payloads to be cryptographically verified
  So that an attacker cannot inject false verification results

  # Addresses threat TM-WEBHOOK-001 (Tampering, Spoofing)
  Scenario: Reject webhooks with invalid signature
    Given a webhook arriving at /v1/webhooks/bureau/{bureau_id}
    When the HMAC-SHA256 signature in the X-Acme-Signature header does not match the payload signed with the bureau-specific key
    Then the response is 401 Unauthorised
    And the payload is discarded
    And the event is logged at severity=ERROR with the bureau_id and the source IP

  # Addresses threat TM-WEBHOOK-001 (Tampering, Spoofing)
  Scenario: Reject webhooks outside the replay window
    Given a webhook payload whose X-Acme-Timestamp is older than 5 minutes from the server clock
    When the webhook is received
    Then the response is 401 Unauthorised with the message "timestamp outside replay window"
    And the event is logged at severity=WARN

  # Addresses threat TM-WEBHOOK-002 (Information disclosure)
  Scenario: Reject webhooks whose payload does not match expected application
    Given a webhook payload with correlation_id matching an existing pending verification request
    When the bureau_id in the payload does not match the bureau the verification was sent to
    Then the response is 400 Bad Request with the message "bureau / correlation mismatch"
    And the event is logged at severity=ERROR
```

## Feature: Data protection at rest

```gherkin
Feature: Data protection at rest
  As Acme Lending
  We want all applicant data at rest to be encrypted with a managed key
  So that bucket or database compromise does not yield plaintext PII

  # Addresses threat TM-DATA-001 (Information disclosure)
  Scenario: All S3 buckets have default encryption set to KMS
    Given the Terraform module for S3 buckets
    When the module is applied
    Then every bucket has a default encryption configuration with KMSMasterKeyID set
    And the bucket has no allowance for unencrypted PUT objects
    # Enforced via OPA / Terraform policy check in CI

  # Addresses threat TM-DATA-002 (Information disclosure)
  Scenario: Driver licence images deleted 90 days after decision
    Given a driver licence image stored in the IDV bucket
    And the corresponding application has reached a final decision status
    When 90 days have elapsed since the decision_date metadata
    Then the object is deleted by the S3 lifecycle policy
    And the deletion event is logged in CloudTrail

  # Addresses threat TM-DATA-003 (Information disclosure)
  Scenario: Audit logs do not contain PII values
    Given application code that constructs an audit log entry
    When an applicant's DOB, driver licence, or full name would otherwise appear in a log field
    Then the value is redacted to a structured token (e.g. `<DOB:REDACTED>`)
    And the log entry includes the field name for searchability without the value
    # Enforced by the PII scrubber on the log shipper
```

## Story 1 — IMDSv2 enforcement on EKS nodes

**Title:** IMDSv2 enforced across all EKS node groups

**As a** security engineer
**I want** the EC2 instance metadata service to require IMDSv2 (session tokens) on every node in every EKS node group
**So that** an SSRF vulnerability in any in-cluster workload cannot retrieve IAM credentials via the metadata service

**Acceptance criteria:**

- Every node group in the EKS Terraform module sets `metadata_options.http_tokens = "required"`.
- Every node group sets `metadata_options.http_put_response_hop_limit = 1`.
- A Terraform plan that adds a node group without IMDSv2 enforcement fails the CI policy check.
- Existing nodes are rotated within 30 days of the policy taking effect.
- A test in CI invokes the IMDS from a pod and asserts the v1 endpoint returns 401.

**Addresses threat:** TM-INFRA-003 (Information disclosure, Elevation of Privilege)

---

## Story 2 — GitHub Actions pinned to commit SHA

**Title:** All third-party GitHub Actions pinned to commit SHA

**As a** security engineer
**I want** every third-party GitHub Action referenced in workflow files to be pinned to a commit SHA, not a tag
**So that** a compromised Action maintainer cannot inject malicious code into a CI run by re-pointing a tag

**Acceptance criteria:**

- Every `uses:` line in `.github/workflows/` referring to a non-Acme repository uses a full 40-character commit SHA.
- A pre-commit hook and a CI guard reject `uses:` lines pinned to tags (e.g. `@v4`) or branches (e.g. `@main`).
- A reviewed-actions list lives at `docs/security/reviewed-actions.md`, with an Action only allowed if it appears on the list.
- A quarterly review confirms each pinned SHA matches the current head of the upstream release.

**Addresses threat:** TM-CI-001 (Tampering)

---

## Story 3 — LLM input/output controls

**Title:** Application Assistant separates instructions from data and filters PII from outputs

**As a** broker staff user of the Application Assistant
**I want** uploaded documents to be treated as data and the Assistant's outputs to be free of cross-tenant PII
**So that** a malicious document cannot redirect the Assistant, and so that a context-retrieval bug cannot leak another tenant's data into my session

**Acceptance criteria:**

- Uploaded documents are wrapped in a `<document>` tag in the system prompt with explicit instructions to treat content inside as data.
- An input-sanitisation pass removes known prompt-injection markers (e.g. *"Ignore previous instructions"*) and logs the redaction at severity=INFO.
- Every LLM output passes a PII pattern filter (regex scan for DOBs, driver licence numbers, full names not matching the requesting broker's tenant); matches trigger a block and log at severity=ERROR.
- A test suite simulates context-retrieval bugs (returning another tenant's application) and asserts the output filter blocks the response.
- Every output is presented to broker staff with a "Review before sending" prompt; outputs cannot be sent without an explicit broker confirmation.
- The Assistant logs every input, every output, and every redaction with the broker user ID and the application ID.

**Addresses threats:** TM-LLM-001 (Tampering, Elevation), TM-LLM-002 (Information disclosure)

## Traceability

| Threat ID | Scenario(s) / Story title(s) |
|---|---|
| TM-API-001 | Reject unauthenticated API requests; Reject expired tokens; Every endpoint asserts auth at the service layer |
| TM-API-002 | Reject cross-tenant application read; CI BOLA test suite |
| TM-API-003 | Introspection disabled in production |
| TM-API-004 | Reject queries above depth limit; Reject queries above complexity cost |
| TM-AUTH-003 | Reject tokens with the wrong audience |
| TM-WEBHOOK-001 | Reject webhooks with invalid signature; Reject webhooks outside the replay window |
| TM-WEBHOOK-002 | Reject webhooks whose payload does not match expected application |
| TM-DATA-001 | All S3 buckets have default encryption set to KMS |
| TM-DATA-002 | Driver licence images deleted 90 days after decision |
| TM-DATA-003 | Audit logs do not contain PII values |
| TM-INFRA-003 | IMDSv2 enforced across all EKS node groups (Story 1) |
| TM-CI-001 | All third-party GitHub Actions pinned to commit SHA (Story 2) |
| TM-LLM-001 | Application Assistant separates instructions from data (Story 3) |
| TM-LLM-002 | Application Assistant filters PII from outputs (Story 3) |
| TM-BROKER-002 | Step-up authentication required for bulk export above threshold |

**Coverage check:** Threats TM-AUTH-001, TM-AUTH-002, TM-DATA-001 (legacy migration), TM-ML-001, TM-ML-002, TM-INFRA-001, TM-INFRA-002, TM-BROKER-001 do not appear above because their mitigations are operational (process, infrastructure, monitoring) rather than feature-level. They are tracked in the risk register and the broader compliance evidence package.
