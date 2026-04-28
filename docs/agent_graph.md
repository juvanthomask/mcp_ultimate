# KnowledgeFlow Agent Graph

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	query_router(query_router)
	retriever(retriever)
	self_critique(self_critique)
	query_rewriter(query_rewriter)
	answer_generator(answer_generator)
	__end__([<p>__end__</p>]):::last
	__start__ --> query_router;
	answer_generator --> self_critique;
	query_rewriter --> retriever;
	query_router --> retriever;
	retriever --> answer_generator;
	self_critique -. &nbsp;rewrite&nbsp; .-> query_rewriter;
	self_critique -. &nbsp;done&nbsp; .-> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc

```
