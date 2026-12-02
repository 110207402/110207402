# Hao-Hsuan (Danny) Chen

I build search and speech systems. During my internships, I led a team that took a compliance search system into production and built software that brought quotes from email into a trader’s spreadsheet. I studied AI applications and risk management at National Chengchi University. Here are some of the engineering and research decisions behind my work.

### Search, speech and language models

| Project | A question you can investigate |
| --- | --- |
| [Production RAG for compliance](https://github.com/110207402/production-rag-case-study) | When does a reranker make search worse? I led a four-person intern team and adapted our retrieval system for a shared platform. [Compare two rankings](https://github.com/110207402/production-rag-case-study/blob/main/scripts/compare_rankings.py) or see how [unstable document IDs can distort a benchmark](https://github.com/110207402/production-rag-case-study/blob/main/scripts/label_drift.py). Both public examples use fictional records. |
| [Mandarin and Taiwanese Hokkien speech evaluation](https://github.com/110207402/multilingual-speech-ai-evaluation) | I used text-to-speech to keep the words fixed while varying the recording conditions. In the [public comparison](https://github.com/110207402/multilingual-speech-ai-evaluation/blob/main/scripts/compare_conditions.py), a single missing character can change “the library is closed” into “the library is open.” |
| [Automatic-renewal compliance simulation](https://github.com/110207402/Stress-Testing-Automatic-Renewal-Compliance-with-Neuro-Symbolic-LLM-Agents) | In this joint research project, a language model reads a cancellation flow and a rule checks its judgment. Follow how the system distinguishes a support phone number from a *required* call, then rerun the analysis on 600 saved simulation episodes. |
| [Insuring Every Action](https://arxiv.org/abs/2605.25632) (arXiv preprint, 2026) | How much extra risk does an AI agent take by issuing a refund instead of sending it for human approval? The paper estimates that difference and checks whether the remaining risk budget covers it. [Table 1 of *The Irreversibility Budget*](https://arxiv.org/html/2609.00275) compares this approach with other controls on agent actions. |

### Applied data science

| Project | What you can check |
| --- | --- |
| [Taiwan equity portfolio backtest](https://github.com/110207402/110207402/tree/main/projects/taiwan-portfolio) | In my course team's backtest, the optimized allocation beat equal weighting on the held-out period. The public reproduction shows how much leverage it used and why a paired bootstrap leaves the apparent advantage uncertain. |
| [DanceLight catalog search](https://github.com/110207402/DanceLight--LED-AI-Chatbot-and-attribute-searching) | I managed this industry capstone and co-developed its retrieval system. Follow a buyer's order through the [catalog search](https://github.com/110207402/DanceLight--LED-AI-Chatbot-and-attribute-searching/blob/main/examples/order_shortlist.py) to see how a beam-angle requirement changes which fixtures qualify. |
| [Recognizing 34 Taiwanese dishes](https://github.com/110207402/taiwan-food-cnn) | Compare ConvNeXt-Tiny and ResNet-50 on the same test photographs, then inspect which dishes each model confuses. |

### Contributions to team repositories

- **[Forecasting rain in Taipei](https://github.com/112-2-dataScience/finalproject-group2).** Could yesterday's station readings help predict whether it would rain today? Our team compared three models using 1,869 daily observations. I wrote the [XGBoost model in R](https://github.com/112-2-dataScience/finalproject-group2/commit/455f82bbe629d1f531884572e05cf6fb9d9a4c16) and helped prepare the final report.
- **[AI CUP document retrieval](https://github.com/2024AICUP-ntuFintech/bm25_reranker).** I implemented a [two-reranker variant](https://github.com/2024AICUP-ntuFintech/bm25_reranker/commit/bfd8db7579d6b61ab34a81267da93c689ab2a7b3) that combined the models' scores to rank candidate documents.
- **[EchoLearn](https://github.com/Jason9339/EchoLearn).** I added the [speech metrics service](https://github.com/Jason9339/EchoLearn/commit/d81d64cd80207a5e405d67c3a26bc12bccdb1200) that compares a recording with a reference and measures errors in voicing and pitch. I also used FreeVC to convert 100 speech recordings to a single reference speaker’s voice.

I also built a [Traditional Chinese quiz for exploring finance thesis topics](https://110207402.github.io/finance-quiz/). It runs in the browser and suggests research questions, tools and datasets based on ten choices.
