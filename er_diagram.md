# Entity-Relationship Diagram

```mermaid
erDiagram
    LAKE ||--o{ WATER_EXTENT : has
    LAKE ||--o{ WELL : "is surrounded by"
    LAKE ||--o{ PARCEL : "is surrounded by"
    LAKE ||--o{ FIELD_OBSERVATION : receives
    APP_USER ||--o{ FIELD_OBSERVATION : submits
    APP_USER ||--o{ PARCEL : declares
    WATER_EXTENT ||--o| ALERT : triggers
    APP_USER |o--o{ ALERT : reviews

    LAKE {
        int lake_id PK
        string name
        float reference_area_km2
        geometry boundary "MultiPolygon"
    }
    WATER_EXTENT {
        int extent_id PK
        int lake_id FK
        int year
        float area_km2
        string source
    }
    WELL {
        int well_id PK
        int lake_id FK
        float depth_m
        boolean licensed
        geometry location "Point"
    }
    PARCEL {
        int parcel_id PK
        int lake_id FK
        int owner_id FK
        string crop_type
        string irrigation_method
        geometry boundary "Polygon"
    }
    APP_USER {
        int user_id PK
        string full_name
        string role
    }
    FIELD_OBSERVATION {
        int observation_id PK
        int lake_id FK
        int user_id FK
        date observed_on
        string description
        string status
        geometry location "Point"
    }
    ALERT {
        int alert_id PK
        int extent_id FK
        int reviewer_id FK
        float loss_percent
        string severity
        string status
    }
```
