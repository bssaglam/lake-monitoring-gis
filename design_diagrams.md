# Design Diagrams

## 1. Use-Case Diagram

```mermaid
flowchart LR
    E["Actor: DSI Expert"]
    F["Actor: Field Officer"]
    M["Actor: Farmer"]
    R["Actor: Researcher"]
    G["Actor: Local Authority"]
    subgraph System["Lake Monitoring and Early Warning System"]
        U1([Monitor lake area change])
        U2([Review alert])
        U3([Submit field observation])
        U4([Register well])
        U5([Declare parcel and irrigation])
        U6([Query data])
        U7([View anonymised report])
        U8([Verify observation])
    end
    E --- U1
    E --- U2
    E --- U8
    F --- U3
    F --- U4
    M --- U5
    R --- U6
    G --- U7
    U2 -. "«include»" .-> U1
```

## 2. Sequence Diagram: Generating and Reviewing an Alert

```mermaid
sequenceDiagram
    actor Expert as DSI Expert
    participant App as Application
    participant DB as PostGIS Database
    actor Gov as Local Authority

    Expert->>App: Add yearly water area
    App->>DB: INSERT water_extent
    App->>DB: Get reference area of the lake
    DB-->>App: reference_area_km2
    App->>App: Calculate loss percentage
    alt loss is above threshold
        App->>DB: INSERT alert (status = Created)
        App-->>Expert: Show new alert
        Expert->>App: Review and confirm
        App->>DB: UPDATE alert (status = Confirmed)
        App-->>Gov: Send anonymised report
    else loss is within limits
        App-->>Expert: No alert
    end
```

## 3. State-Machine Diagram: Life Cycle of an Alert

```mermaid
stateDiagram-v2
    [*] --> Created : loss above threshold
    Created --> UnderReview : expert opens alert
    UnderReview --> Confirmed : data verified
    UnderReview --> Rejected : measurement error
    Confirmed --> ActionTaken : authority applies measure
    ActionTaken --> Closed : follow-up completed
    Rejected --> Closed
    Closed --> [*]
```
