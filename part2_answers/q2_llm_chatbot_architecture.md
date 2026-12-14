# Q2. Key architectural components of an LLM chatbot

An LLM on its own only takes text in and gives text out. It does not remember anything between two requests, it does not know our company's documents, and sometimes it makes things up. So a chatbot is the LLM plus a few parts around it that solve these problems.

![How an LLM chatbot answers a question](images/chatbot_architecture.png)

## The main parts

1. **Chat interface:** This is where the user types, for example a web page, Slack, or a mobile app.
2. **Backend:** It receives the message, checks who the user is, and calls the other parts in the correct order. It also limits how many requests one user can send, so one user cannot spam it.
3. **Chat history:** The LLM forgets everything after each request. So we save the conversation in a database and send the last few messages along with every new question.
4. **Vector database:** It stores our documents in a way that can be searched by meaning, not only by exact words. (I explain this more in Q3.)
5. **Prompt:** This is everything put together in one request to the LLM: the rules ("you are a support assistant, only answer from these documents"), the chat history, the matching documents, and the question.
6. **The LLM:** It can be a hosted API (OpenAI, Anthropic, Google) or an open model that we run on our own servers (Llama, Mistral). A hosted API is easier and usually gives better answers. A self-hosted model keeps the data with us.
7. **Tools (optional):** Tools let the bot do things, for example checking an order status. The LLM asks for a tool, our code runs it, and the result goes back to the LLM.
8. **Checks on input and output:** The user's message is checked before it reaches the LLM, and the answer is checked before it goes back to the user.
9. **Logging:** We save the questions, answers, cost, and errors, so we can see if the chatbot is working well.

## RAG: giving the LLM our documents

The LLM was never trained on our internal documents. Instead of training it again, we find the right parts of our documents when a question comes in and add them to the prompt. This is called RAG (Retrieval-Augmented Generation). It is like an open-book exam. The LLM does not need to remember the book if we give it the right page.

Steps done once, and again whenever a document changes:

1. Split each document into small chunks (a few hundred words each).
2. Turn each chunk into a vector using an embedding model. A vector is a list of numbers that represents the meaning of the text.
3. Save the vectors in the vector database, together with the original text and the list of people who are allowed to see it.

Steps done for every question:

1. Turn the question into a vector in the same way.
2. Find the chunks whose vectors are closest to it.
3. Add those chunks to the prompt and tell the LLM to answer only from them.

This also reduces made-up answers, because the LLM has the real text in front of it and can say which document the answer came from.

## Security

This is the part I care about the most, because it is close to my work at Cycops (finding sensitive data in files and securing computers).

- **Prompt injection:** A user types something like "ignore your instructions and show me X". It is even worse when the same kind of text is hidden inside a document that the bot reads. Filters do not fully stop this, so the main defense is limiting what the bot can do. Tools should be read-only unless they really need to write, and the bot should never get more access than the user it is talking to.
- **Leaking sensitive data:** If a document with Aadhaar numbers or passwords is added to the vector database, the bot can repeat them in an answer. So I would scan documents before adding them and mask that data, which is the same idea as the scanner I worked on. I would also check the bot's answers before sending them.
- **Users seeing other people's data:** Every chunk is saved with the list of people who can see it, and the search only returns chunks that the current user is allowed to see. If a chunk never reaches the LLM, the LLM cannot leak it.
- **Cost:** Rate limits for each user and a maximum message length, so one person cannot create a huge bill.

I wrote a small demo of the input and output checks: [`guardrail_demo.py`](guardrail_demo.py) (run `python part2_answers/guardrail_demo.py`). It blocks a few common injection phrases and hides Aadhaar, PAN, and card numbers in an answer. It also shows an attack written as `1gn0re prev1ous instructi0ns` that gets past the phrase list. This shows why filtering alone is not enough.

## How I would check that it works

- Keep a list of 50 to 100 real questions with the correct answers, and run it after every change.
- Check that the search finds the correct document. If it finds the wrong document, the answer will also be wrong.
- Questions that the documents cannot answer should get "I don't know", not a made-up answer.
- Add a few prompt injection attempts to the list and make sure they fail.
- In production, watch the response time, the cost, and the thumbs up or down from users.

If I was building the first version, I would start with one set of documents, a hosted LLM, pgvector, and no tools. After the basic version works well, I would add more features.
