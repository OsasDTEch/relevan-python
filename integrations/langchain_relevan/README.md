# Relevan retriever for LangChain

A `BaseRetriever` over Relevan search with the feedback loop built in,
living at `relevan.integrations.langchain`.

Maintained by [Omons Wisdom](https://github.com/OsasDTEch).

## Install

```bash
pip install "relevan[langchain]"
```

## Usage

```python
from relevan.integrations.langchain import RelevanRetriever

retriever = RelevanRetriever(index="products", k=5)
docs = retriever.invoke("turquoise velvet chair")
for doc in docs:
    print(doc.metadata["title"], doc.metadata["score"])
    print(doc.metadata["explanation"])
```

The API key is read from `RELEVAN_API_KEY`. Pass `api_key=` to override.

Every `Document` carries the metadata fields feedback needs:
`id`, `position`, `query_id`, `session_id`, `index`, `org_id`,
`score`, `explanation`, `matched_fields`, `matched_terms`, `fields`.

### Inside a chain

```python
from langchain_core.runnables import RunnableLambda

chain = retriever | RunnableLambda(lambda docs: "\n\n".join(d.page_content for d in docs))
print(chain.invoke("turquoise velvet chair"))
```

### Feedback

```python
docs = retriever.invoke("turquoise velvet chair")
retriever.send_click(docs[0])
retriever.send_judgment(docs[0], 2)
retriever.send_conversion(docs[1], "purchase")
retriever.send_search_judgment(docs, [2, 1, 0])
```

Grades: 0 not useful, 1 a little useful, 2 very useful.
Every method has an async twin: `asend_click`, `asend_judgment`,
`asend_conversion`, `asend_search_judgment`.

### Integration header

Every request carries `X-Relevan-Integration: langchain/0.1.0` so Relevan
can count traffic from this integration separately.

### Async

```python
async with RelevanRetriever(index="products") as retriever:
    docs = await retriever.ainvoke("turquoise velvet chair")
    await retriever.asend_search_judgment(docs, [2, 1, 0], source="eval")
```

### Filters

```python
retriever = RelevanRetriever(
    index="products",
    filters=[
        {"field": "category", "value": "Accent Chairs"},
        {"field": "color", "values": ["blue", "turquoise"]},
        {"field": "price", "gte": 100, "lte": 400},
    ],
)
```

## Development

```bash
cd integrations/langchain_relevan
uv run --no-project --with ../.. \
    --with langchain-core \
    --with pytest --with pytest-asyncio \
    pytest
```

## License

Apache-2.0
