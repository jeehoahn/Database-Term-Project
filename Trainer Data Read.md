```mermaid
sequenceDiagram
    User->>FletUI: 트레이너 목록 요청
    FletUI->>DuckDB(pokemon.db): SELECT * FROM Trainer
    DuckDB(pokemon.db)-->>FletUI: 결과 반환
    FletUI-->>User: 화면 표시
```