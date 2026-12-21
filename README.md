# Conversation Memory Benchmark

**Can an AI still cite what someone said after a newer message arrives?**

Ilia says a chime was made of **bronze**. Two days later, a new message says **copper**.

*What did Ilia last say the chime was made of?*

| Who sent the second message? | Correct answer | Why? |
|---|---|---|
| Ilia | **Copper** | Ilia revised the earlier report. |
| Ravi | **Bronze** | Ravi disagreed. Ilia’s account hasn’t changed. |

Download [the chime demo](reports/chime.html) and open it in a browser. Switch the sender to replay the answers from two AI models, Qwen and Ministral. It works offline.

## What we found

With Qwen extracting facts, Graphiti marked the bronze note as out of date in both versions. When our application hid that note, the AI could cite only the copper report.

In **20 of 48 fictional disagreements**, filtering left no way to cite the first speaker. Qwen had already answered and cited **17 of those 20** correctly before filtering. With Ministral extracting facts, the same filter removed every link to the first speaker’s report in **3 of 48** disagreements. [Inspect the results](reports/matched.md#primary-evidence-and-controls) or [compare extractors](docs/sensitivity.md#alternative-writer-results).

We also test what people had reported by a given date and who can still see it after permissions change. [All conversations are synthetic](docs/data.md).

[One-page summary](paper/explained.pdf) · [Research paper (PDF)](paper/iclr-draft.pdf) · [Illustrated paper and sources](paper/README.md) <!-- full checkout only -->

## Check the results offline

Run this from the project folder with Python 3.11 or newer. It checks the recorded results without running any AI models.

```sh
python3.11 -ISB integrations/reproduce.py
```

[Run individual tests](docs/running.md) · [Test your own system](docs/paired-adapter.md) · [Explore the experiments](docs/experiments.md)

[Contribute](CONTRIBUTING.md) · [Cite](CITATION.cff) · [Code (Apache 2.0)](LICENSE) · [Data and documentation (CC BY 4.0)](DATA-LICENSE.md) <!-- full checkout only -->
