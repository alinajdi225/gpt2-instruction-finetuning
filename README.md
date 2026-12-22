# Instruction finetuning of GPT-2

This repository finetunes GPT-2 to follow instructions on a 664-example dataset curated with an LLM, then evaluates and discusses the results.

**Start here: [GPT2_Instruction_Finetuning.ipynb](GPT2_Instruction_Finetuning.ipynb).** It is already executed, so all outputs, charts and the discussion can be read on GitHub without running anything.

## What is inside

| File | Contents |
|---|---|
| `GPT2_Instruction_Finetuning.ipynb` | The full experiment: data, GPT-2 model code, training, evaluation, discussion |
| `build_dataset.py` | Builds the instruction dataset, and includes the curation prompt that was given to the LLM |
| `data/instruction_data.json` | The dataset: 664 examples in Alpaca format, covering 20 task types |
| `data/test_responses.json` | Every model's answers on the test set, with the automatic scores |
| `data/manual_labels.json` | Hand-written correct/incorrect labels for all 198 test answers |

## Experiments

* **Baseline:** pretrained GPT-2 medium (355M) with no finetuning.
* **Run A:** full finetuning of GPT-2 small (124M).
* **Run B:** LoRA finetuning (r = 16) of GPT-2 medium (355M), training 1.9% of the parameters.

| | Base | A: small, full FT | B: medium, LoRA |
|---|---|---|---|
| Accuracy (manual labels) | 0.0% | 25.8% | 27.3% |
| Exact match | 0.0% | 18.2% | 13.6% |

Each finetuned model is clearly better than the base model, but the two are statistically indistinguishable from each other on 66 test examples. The notebook's discussion also shows that the Llama 3.1 8B judge used for automatic scoring was unreliable.

## Running it

1. Install Python 3.12, then run `pip install -r requirements.txt`.
2. Install [Ollama](https://ollama.com) and run `ollama pull llama3.1:8b` (the judge model).
3. Run the notebook. The GPT-2 weights download from the Hugging Face Hub automatically.

A full run takes about 35–40 minutes on an RTX 3060 (6 GB). That is roughly 10 minutes for the base-model answers, 8 minutes for training and generating the finetuned answers, and 16 minutes for LLM judging.
