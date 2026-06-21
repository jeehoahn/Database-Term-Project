```mermaid
sequenceDiagram
    User->>FletUI: 웅이 선택
    FletUI->>DuckDB(pokemon.db): JOIN SQL 실행
    DuckDB(pokemon.db)-->>FletUI: JOIN 결과 전달
    FletUI-->>User: 웅이, 회색체육관, 꼬마돌 lv12, 롱스톤 lv14 시각화
```