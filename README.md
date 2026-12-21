# Conversation Memory Benchmark

**Can an AI tell a correction from a disagreement?**

Ilia says a chime was made of **bronze**. Two days later, a new message says **copper**.

*What did Ilia last say the chime was made of?*

| Who sent the second message? | Correct answer | Why? |
|---|---|---|
| Ilia | **Copper** | Ilia corrected the earlier report. |
| Ravi | **Bronze** | Ravi disagreed. Ilia’s account hasn’t changed. |

Download [the chime demo](reports/chime.html) and open it in a browser. Switch the sender to replay the answers from two AI models, Qwen and Ministral. It works offline.

## What we found

Graphiti, the memory system we tested, marked the bronze note as out of date in both versions. When we hid that note, the AI saw only “copper,” even when Ravi said it.

We tested both versions of 48 stories. The filter hid the last note linking the answer to its source in **24 of 48 disagreements** and **1 of 48 corrections**. [Inspect the results](reports/matched.md#primary-evidence-and-controls).

We also test what people had reported by a given date and who can still see it after permissions change. [All conversations are synthetic](docs/data.md).

[One-page summary](paper/explained.pdf) · [Research paper (PDF)](paper/iclr-draft.pdf) · [Illustrated paper and sources](paper/README.md) <!-- full checkout only -->

## Check the results offline

Run this from the project folder with Python 3.11 or newer. It checks the recorded results without running any AI models.

```sh
python3.11 -ISB integrations/reproduce.py
```

[Run individual tests](docs/running.md) · [Test your own system](docs/paired-adapter.md) · [Explore the experiments](docs/experiments.md)

[Contribute](CONTRIBUTING.md) · [Cite](CITATION.cff) · [Code (Apache 2.0)](LICENSE) · [Data and documentation (CC BY 4.0)](DATA-LICENSE.md) <!-- full checkout only -->
