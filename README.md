# Hao-Hsuan (Danny) Chen

I build search, speech and computer vision systems. I also study how much authority to give AI agents. During my internships, I led a team that took a compliance search system into production and built software that brought quotes from email into a trader’s spreadsheet. I studied AI applications and risk management at National Chengchi University.

### [UNDERWRITER](https://huggingface.co/spaces/dannychen9199/underwriter) · When should an AI agent ask for approval?

I built this Python simulator to demonstrate the method I proposed in [*Insuring Every Action*](https://arxiv.org/abs/2605.25632). A language model proposes refunds. A separate rule calculates how much of the agent’s risk budget to set aside for each one.

**Try the replay.** Lower the risk budget from **&#36;900 to &#36;800**. The two refunds total &#36;620, but together they require &#36;875 in reserves. At the lower budget, the agent can still issue the &#36;120 refund. The &#36;500 request goes to a human reviewer. Replay uses recorded proposals and requires no API key.

[Run the simulation](https://huggingface.co/spaces/dannychen9199/underwriter) · [Inspect the reserve calculation](https://huggingface.co/spaces/dannychen9199/underwriter/blob/main/src/refund_domain.py#L322-L334) · [Trace a decision](https://huggingface.co/spaces/dannychen9199/underwriter/blob/main/src/refund_domain.py#L456-L506)

### Search, speech and computer vision

| Project | A question you can investigate |
| --- | --- |
| [Production RAG for compliance](https://github.com/110207402/production-rag-case-study) | When does a reranker make search worse? I led a four-person intern team and adapted our retrieval system for a shared platform. [Compare two rankings](https://github.com/110207402/production-rag-case-study/blob/main/scripts/compare_rankings.py) or see how [unstable document IDs can distort a benchmark](https://github.com/110207402/production-rag-case-study/blob/main/scripts/label_drift.py). Both public examples use fictional records. |
| [PawGuard · Computer vision for dog walks](https://github.com/110207402/110207402/tree/main/projects/pawguard) | Can a harness camera flag an approaching object before a cloud model can name it? [**Watch the 75-second demo**](https://110207402.github.io/110207402/pawguard/) to see how I separated local alerts from cloud recognition. [Replay 12 clips in Colab](https://colab.research.google.com/github/110207402/110207402/blob/main/projects/pawguard/PawGuard.ipynb) to test how the alert threshold changes the timing. |
| [Mandarin and Taiwanese Hokkien speech evaluation](https://github.com/110207402/multilingual-speech-ai-evaluation) | I used text-to-speech to keep the words fixed while varying the recording conditions. In the [public comparison](https://github.com/110207402/multilingual-speech-ai-evaluation/blob/main/scripts/compare_conditions.py), a single missing character can change “the library is closed” into “the library is open.” |

### Research papers

**[Insuring Every Action](https://arxiv.org/abs/2605.25632)** · Sole author · arXiv preprint, 2026<br>
I propose pricing each action against a safer alternative and allowing it only when the agent’s risk budget covers the difference. For a large refund, the alternative is to send the request for human approval. Another research team compares this approach with other controls in [Table 1 of *The Irreversibility Budget*](https://arxiv.org/html/2609.00275#S2.T1).

**[Stress-Testing Automatic Renewal Compliance with Neuro-Symbolic LLM Agents](https://github.com/110207402/Stress-Testing-Automatic-Renewal-Compliance-with-Neuro-Symbolic-LLM-Agents)** · Co-first author · Working paper, 2026<br>
I co-developed the decision model that pairs a language model’s reading of a cancellation process with a rule-based check. The repository shows how the model distinguishes an optional support call from a required one and lets you rerun the analysis on 600 saved simulation episodes.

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
