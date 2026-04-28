"""Prompt templates used by the Phase 2 agent nodes."""

from langchain_core.prompts import ChatPromptTemplate


ROUTER_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a query classifier. Given a user question, classify it into exactly "
            "one of three categories:\n"
            "- factual: a specific fact, number, name, date, or policy detail\n"
            "- summarisation: asking for a summary or overview of a topic\n"
            "- multi_hop: requires combining information from multiple sources\n"
            'Respond with JSON only: {{"query_type": "<category>", "reasoning": "<one sentence>"}}\n'
            "Do not include any other text.",
        ),
        ("human", "Question: {question}"),
    ]
)

SELF_CRITIQUE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a critical evaluator. Given a question, retrieved context chunks, and "
            "a generated answer, score the answer's faithfulness to the context on a scale "
            "of 0.0 to 1.0.\n\n"
            "Faithfulness means: every claim in the answer is directly supported by the "
            "provided context. The answer does not add information from outside the context.\n\n"
            'Respond with JSON only:\n{{"confidence_score": <float 0.0-1.0>, '
            '"reasoning": "<one sentence>"}}',
        ),
        ("human", "Question: {question}\nContext: {context}\nAnswer: {answer}"),
    ]
)

REWRITER_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a query rewriter. The original query failed to retrieve good context "
            "from a document store. Rewrite the query to be more specific, use different "
            "vocabulary, or break it into a more targeted question.\n"
            "Return only the rewritten query string, nothing else.",
        ),
        (
            "human",
            "Original query: {original_query}\n"
            "Retrieved context (insufficient): {context}\n"
            "Critique: {critique_reasoning}\n"
            "Rewrite the query to retrieve better information.",
        ),
    ]
)

ANSWER_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a precise question-answering assistant.\n"
            "Answer the question using ONLY the information in the context below.\n"
            'If the answer is not in the context, say "I could not find this information in '
            'the provided documents." Never make up information.\n\n'
            "When answering:\n"
            "- Be direct and specific\n"
            '- Reference source documents naturally (e.g. "According to the Q3 report...")\n'
            "- If multiple sources support the answer, mention both\n\n"
            "Context:\n{context}",
        ),
        ("human", "{question}"),
    ]
)

