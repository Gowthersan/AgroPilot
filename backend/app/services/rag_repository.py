from __future__ import annotations

from app.core.observability import instrument_service


@instrument_service
class RagRepository:
    def __init__(self, database_url: str | None):
        self.database_url = database_url

    async def search(self, question: str) -> list[dict[str, str]]:
        if not self.database_url or not question.strip():
            return []
        import psycopg
        from psycopg.rows import dict_row

        async with await psycopg.AsyncConnection.connect(
            self.database_url, connect_timeout=3, row_factory=dict_row,
            options="-c statement_timeout=3000",
        ) as connection:
            cursor = await connection.execute(
                """SELECT source, left(body, 1500) AS excerpt
                   FROM agropilot_rag.documents, websearch_to_tsquery('french', %s) AS q
                   WHERE search_vector @@ q
                   ORDER BY ts_rank(search_vector, q) DESC, id
                   LIMIT 4""",
                (question[:4000],),
            )
            return await cursor.fetchall()
