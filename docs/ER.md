# ER-диаграмма

```mermaid
erDiagram
    USER ||--o{ TICKET : author
    USER ||--o{ TICKET : assignee
    TICKET ||--o{ COMMENT : has
    USER ||--o{ COMMENT : writes
    USER ||--o{ ACTION_LOG : performs
    USER ||--o{ NOTIFICATION : receives

    USER {
        int id PK
        string name
        string email
        string role
        string username
        string password_hash
        bool is_blocked
    }
    TICKET {
        int id PK
        string title
        string description
        int author_id FK
        int assignee_id FK
        string category
        string priority
        string status
        string created_at
        string resolved_at
        string archived_at
    }
    COMMENT {
        int id PK
        int ticket_id FK
        int author_id FK
        string text
        string created_at
    }
    ACTION_LOG {
        int id PK
        string timestamp
        string action_type
        string entity_type
        int entity_id
        string result
        int user_id FK
        json before
        json after
    }
    NOTIFICATION {
        int id PK
        int user_id FK
        string event_type
        string message
        string created_at
        bool is_read
    }
```

## Примечания

- Хранилище — JSON (`storage/data.json`), реляционная СУБД не используется.
- Схема отражает логические связи между сущностями.