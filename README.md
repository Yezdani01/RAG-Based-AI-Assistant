# EduRag

### An AI teaching assistant for learning from course materials

EduRag helps students understand Machine Learning and Transformers through conversational answers grounded in lecture transcripts and study notes. It combines retrieval-augmented generation (RAG) with source references, so students can explore an explanation and check the material behind it.

**[Try the live demo](https://edurag-learning.streamlit.app/)**

No installation is needed. Open the demo, choose a suggested question, or ask about a topic from the course.

## What you can do

- **Ask course questions** and receive concise, streamed answers with citations.
- **Explore supporting sources** through expandable passages and available timestamped lecture links.
- **Find a starting point** with four randomly selected questions from a pool of 100 course prompts.
- **Study in different ways** with explanations, comparisons, worked examples, and one-question-at-a-time quizzes.
- **Search the materials directly** to find relevant passages.
- **Organize conversations** with new chats, rename controls, and deletion.
- **Choose light or dark mode** in a responsive interface with a thinking animation while answers load.

## Course collection

The indexed collection contains **2,626 passages** from eight Stanford CME295 lectures on Transformers and Large Language Models and five units of Machine Learning notes.

Topics include attention, tokenization, embeddings, model training, reasoning, RAG, tool use, evaluation, classification, decision trees, SVMs, clustering, neural networks, CNNs, and reinforcement learning.

Try asking

> How do precision and recall differ?
>
> Explain self-attention in simple terms.
>
> Quiz me on the confusion matrix, one question at a time.

## How it works

1. **Retrieve** — The question is matched against the course collection using semantic embeddings and TF-IDF search.
2. **Ground** — Relevant passages and a short conversation history provide context for the answer.
3. **Generate** — A Groq-hosted language model streams a concise response.
4. **Reference** — Supporting source passages and available lecture timestamps let students investigate further.

Retrieval runs locally on the application server. Short context windows and a completion limit help control token usage.

## Technology

| Component | Technology |
| --- | --- |
| Interface | Python, Streamlit, custom CSS |
| Semantic retrieval | FastEmbed, BAAI/bge-small-en-v1.5 |
| Keyword retrieval | scikit-learn TF-IDF |
| Answer generation | Groq API with openai/gpt-oss-20b |
| Course index | JSON, NumPy |
| Validation | pytest, Streamlit AppTest |

## About the demo

Conversations stay in the current browser session and can clear when it ends. When visitor tracking is enabled, a name or nickname is required. The project owner stores the name, a browser identifier, visit times, and API usage statistics. Other visitors cannot access these records. Names are sent to Groq for personalized replies. Chat text is not stored in the usage database. Browser counts are estimates and can change when storage is cleared or devices change. Relevant course passages and recent messages are sent to Groq to generate answers. AI answers can contain mistakes, so the supporting sources remain part of the learning experience.

The demo focuses on the indexed course collection. Availability depends on hosting and the shared AI quota.

---

Built by **[Hamza](https://github.com/Yezdani01)**.

**[Open EduRag](https://edurag-learning.streamlit.app/)**
