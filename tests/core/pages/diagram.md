# Refund Requests

A shop manager approves each refund under £500.

```mermaid
sequenceDiagram
    autonumber
    participant C as Customer
    participant S as Shop manager
    actor F
    C->>S: refund request with the order number
    activate S
    Note over S: check the order against the till log
    alt refund under £500
        S-->>C: refund to the card
    else refund over £500
        S->>F: request for approval
    end
    loop each open request
        S-)F: weekly list
    end
```

```mermaid
flowchart TB
    subgraph before["Before the move"]
        direction TB
        R1["Refund request<br/>with the order number"] --> D{"over £500?"}
        D -->|yes| A1(Finance director)
        D -- no --> A2[/Shop manager/]
    end
    subgraph after
        R2[Refund request] -. weekly .-> A3([Shop manager])
    end
    before ~~~ after
    classDef late fill:#a22
```

```mermaid
stateDiagram-v2
    state "Waiting for approval" as waiting
    waiting --> paid: approval
```

```python
REFUND_LIMIT_PENCE = 50_000
```

```text
sequenceDiagram
    C->>S: refund request
```

```
%% the refund flow
flowchart LR
    R[Refund request] --> F[Finance director]
```

```text
graph of the refunds by month
```
