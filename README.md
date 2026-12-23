# Sentence checker

Run with Python 3 and UTF-8 text files. Only the standard library is used.

```sh
python check.py examples/reference_policy_rules.txt examples/supported_answer_example.txt
python check.py examples/reference_policy_rules.txt examples/unsupported_answer_example.txt
python check.py examples/reference_policy_rules.txt examples/partial_answer_example.txt
python -m unittest -v
```

Each answer sentence is printed with its label and closest reference sentence.
Numbered list markers at the start of lines are removed before sentence splitting.
The checker ranks references by Jaccard overlap of lowercase content words.
It normalizes `you` to `customers` and `can` to `may` for these policy examples.
Conflicting numbers or a difference in negation produce an unsupported verdict.
Otherwise overlap of at least 0.8 is supported, at least 0.4 is partial, and
lower scores are unsupported. Empty references yield unsupported claims.

## Known limitation

The paraphrase “You have a month to send back clothes you haven't worn.”
may be labeled unsupported even when it refers to the 30-day return policy.
The checker relies on word overlap. With more time, I'd try an entailment model
to evaluate the meaning of the sentences.

The tests read the four example files and check the expected labels.
This lexical heuristic can misclassify paraphrases, complex negation and context.
