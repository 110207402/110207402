# Hao-Hsuan (Danny) Chen

I build search and speech tools. I’m especially interested in what happens between a promising model result and a system someone can use. The projects below include the evaluation code as well as the engineering decisions.

## Selected projects

| Project | What to look at |
| --- | --- |
| [Production RAG for compliance](https://github.com/110207402/production-rag-case-study) | I led a four-person team that built a compliance search system, then adapted its core for a shared retrieval pipeline. Read why we dropped a paid reranker, or [run the paired ranking example](https://github.com/110207402/production-rag-case-study/blob/main/scripts/compare_rankings.py). |
| [Mandarin and Taiwanese Hokkien speech evaluation](https://github.com/110207402/multilingual-speech-ai-evaluation) | I used text-to-speech to hold the words constant while changing the recording conditions. The public repository includes [scoring code and synthetic predictions](https://github.com/110207402/multilingual-speech-ai-evaluation/blob/main/examples/synthetic_predictions.jsonl). |
| [DanceLight catalog search](https://github.com/110207402/DanceLight--LED-AI-Chatbot-and-attribute-searching) | An industry capstone on searching lighting catalogs. The application supports both product questions and searches by specification. |
| [Taiwan Food CNN](https://github.com/110207402/taiwan-food-cnn) | A comparison of image classifiers on 34 Taiwanese food categories. |

## A small experiment to try

[Reorder a library catalog and watch the score change.](https://github.com/110207402/production-rag-case-study/blob/main/scripts/label_drift.py) The fictional search engine returns exactly the same results each time. What changes is how the evaluator identifies the correct source. It’s a short example of a question I ask whenever a score jumps: did the system improve, or did the measurement change?

I’ve also built trading-room software that extracts quotes from email, puts them into a trader’s spreadsheet and flags uncertain fields for review. I work primarily with Python, SQL and PyTorch.
