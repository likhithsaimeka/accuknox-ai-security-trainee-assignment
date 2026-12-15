# Q3. Vector databases

## What problem they solve

A normal database is good at exact matches, like `WHERE email = 'x'`. But suppose a user searches "I can't sign in", and the correct help article is called "How to reset your password". None of the important words match, so a normal search misses it. A vector database searches by meaning instead of by words.

## How it works

1. An **embedding model** turns a piece of text into a **vector**. A vector is a long list of numbers, like `[0.12, -0.80, 0.33, ...]`. For example, the MiniLM model that we run inside our Go agent at Cycops gives 384 numbers for each piece of text.
2. The model is trained so that texts with a similar meaning get similar numbers. So "I can't sign in" and "reset my login" end up close together, and "track my food order" ends up far away, even though it has the same word "my".
3. To search, we turn the question into a vector and find the stored vectors that are closest to it. "Close" is usually measured with **cosine similarity**. A value of 1 means the vectors point in the same direction (same meaning), and 0 means they are not related.

![Texts with similar meaning end up close together](images/embedding_space.png)

(This is a 2D sketch to show the idea. Real vectors have hundreds of numbers.)

## Why do we need a special database?

We could compare the question with every stored vector one by one. That works for a few thousand vectors, but with millions of vectors it is too slow. Vector databases use special indexes (the most common one is called **HNSW**) that find the closest vectors without checking all of them. The result is approximate, so sometimes it can miss one of the true top 10, but it is much faster.

They also let us **filter** the results, for example "closest matches, but only from client X's files". For security, this part is very important.

## The main options

| Option | What it is | Good for | Downside |
|---|---|---|---|
| FAISS | A library from Meta, not a full database | Experiments, fast search inside our own code | No storage, filters, or access control. We have to build those ourselves |
| Chroma | Small, easy to use, Python-first | Prototypes | Not made for very large scale |
| pgvector | Adds vector search to PostgreSQL | Teams that already use Postgres | Slower than the dedicated databases at very large scale |
| Qdrant | Open-source vector database | Self-hosted production, good filtering | One more server to run and secure |
| Pinecone | Cloud service | No servers to manage | Paid, and the data goes to their cloud |

## My problem and my choice

**The problem** (made up, but based on my work): At Cycops, I built a scanner that finds things like Aadhaar numbers, PAN numbers, and card numbers in files. This works because these numbers have a fixed pattern. But some sensitive files have no pattern at all, like a salary sheet or a confidential contract. A pattern search cannot catch them.

**The idea:** A client marks a few files as "confidential examples". We split every scanned file into chunks, turn the chunks into vectors, and look for chunks that are very close to the confidential examples. If a file on a sales laptop looks almost the same as the board meeting notes, we raise an alert.

**What I need:**

- The data has to stay on our own servers. These vectors come from the client's most sensitive files, and research has shown that text can be partly rebuilt from its vector. So I would not send them to a cloud service.
- Each client must only see their own matches.
- Filtering by client, device, and date.
- Around 10 million vectors (assuming about 50 clients).
- A small team, and our product already uses PostgreSQL.

**My choice: pgvector.**

- It runs inside the PostgreSQL that we already have, on our own servers. There is nothing new to set up or secure.
- Every row has a `client_id`, so every search filters by client. I can also join the matches with our devices and files tables using normal SQL. I have kept client data separate in Postgres before, on a multi-tenant platform at Cycops (60 tables). There we used row-level security, and I would turn it on here too. Then, even if a query forgets the `client_id` filter, the database itself only returns that client's rows.
- 10 million vectors is fine for pgvector with an HNSW index.

A search would look like this (`<=>` is the cosine distance operator in pgvector):

```sql
SELECT file_id
FROM file_chunks
WHERE client_id = 42
ORDER BY embedding <=> '[0.12, -0.80, 0.33, ...]'
LIMIT 10;
```

**Why not the others:** Pinecone is not an option because the data would leave our servers. With FAISS, I would have to build storage, filtering, and deletes myself. Qdrant would also work well, but it is one more system to run and secure.

**What I give up:** If this grows to hundreds of millions of vectors, a dedicated database like Qdrant would be faster. At that point, I would move the vectors to a self-hosted Qdrant and keep everything else in Postgres.
