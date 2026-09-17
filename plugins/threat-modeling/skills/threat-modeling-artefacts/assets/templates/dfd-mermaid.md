<!-- INSTRUCTION: Mermaid DFD scaffold. Copy into the TM document or any artefact that needs a DFD. See references/dfd-with-mermaid.md for conventions. -->

```mermaid
flowchart TB
  %% External entities — rectangles
  subgraph public ["Public internet"]
    ext_user[End user]
    ext_thirdparty[Third party]
  end

  %% Your trust zone — public-subnet processes
  subgraph public_subnet ["Your VPC — public subnets"]
    proc_ingress([Ingress / edge service])
  end

  %% Your trust zone — private-subnet processes
  subgraph private_subnet ["Your VPC — private subnets"]
    proc_app([Application service])
    proc_worker([Worker / background job])
    store_db[(Primary data store)]
    store_audit[(Audit log)]
  end

  %% Data flows — every flow crossing a trust boundary is labelled with auth + data
  ext_user -- "OAuth 2.0 + request body" --> proc_ingress
  ext_thirdparty -- "signed webhook + payload" --> proc_ingress
  proc_ingress -- "internal mTLS + validated request" --> proc_app
  proc_app -- "JDBC + query" --> store_db
  proc_app -- "internal mTLS + event" --> proc_worker
  proc_worker -- "internal mTLS + outbound call" --> ext_thirdparty
  proc_app -- "structured log" --> store_audit

  %% Trust-boundary styling
  style public stroke-dasharray: 5 5,stroke:#888
  style public_subnet stroke-dasharray: 5 5,stroke:#f4a261
  style private_subnet stroke-dasharray: 5 5,stroke:#2a9d8f
```

<!-- INSTRUCTION: Replace placeholders. Add `?` to any unknown element or auth model — see references/dfd-with-mermaid.md for the first-cut DFD pattern used at kickoff. -->

<!-- HOUSE STYLE: Default element prefixes are ext_*, proc_*, store_*. Default trust-boundary styling uses dashed strokes with three colours (public, public subnet, private subnet). Customise if your org has a different visual convention. -->
