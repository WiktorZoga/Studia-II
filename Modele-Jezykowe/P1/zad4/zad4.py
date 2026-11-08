import argparse
import random
import re
from collections import Counter
from pathlib import Path

import torch
from torch.nn import functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.utils import logging as transformers_logging

MODEL_NAME = "sdadas/polish-gpt2-large"
BASE_DIR = Path(__file__).parent

GROUPS = {
    "czy": ["czy"],
    "liczba": ["ile", "ilu", "z ilu", "na ilu"],
    "rok": ["w którym roku"],
    "wiek": ["w którym wieku"],
    "nazwa": ["jak nazywa się", "jak nazywał się", "jak nazywała się",
              "jak nazywają się", "jak nazywamy", "jak się nazywa"],
    "osoba": ["kto jest autorem", "kto był", "jak miał na imię"],
    "miejsce": ["w którym mieście", "w którym państwie"],
}
PREFIXES = [prefix for prefixes in GROUPS.values() for prefix in prefixes]
CENTURIES = [
    "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
    "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII",
    "XIX", "XX", "XXI",
]
FEW_SHOT_GROUPS = ["liczba", "nazwa", "osoba", "miejsce", "alternatywy", "inne"]


def load_data():
    questions = (BASE_DIR / "task4_questions.txt").read_text(encoding="utf-8").splitlines()
    answers = (BASE_DIR / "task4_answers.txt").read_text(encoding="utf-8").splitlines()
    answers = [line.split("\t") for line in answers]
    if len(questions) != len(answers):
        raise ValueError("Liczba pytań i odpowiedzi jest różna")
    return list(zip(questions, answers))


def words_of(text):
    return re.findall(r"\w+", text.lower())


def has_prefix(question, prefixes):
    words = words_of(question)
    return any(words[:len(prefix.split())] == prefix.split() for prefix in prefixes)


def get_group(question):
    if not has_prefix(question, GROUPS["nazwa"]):
        one_czy = len(re.findall(r"\bczy\b", question, re.I)) == 1
        if one_czy and re.search(r"[–—]\s*czy\b", question, re.I):
            return "czy", "czy"
        if re.search(r"\s+czy\s+", question, re.I):
            return "alternatywy", "czy"

    words = words_of(question)
    for prefix in sorted(PREFIXES, key=lambda text: len(text.split()), reverse=True):
        if words[:len(prefix.split())] == prefix.split():
            group = next(name for name, prefs in GROUPS.items() if prefix in prefs)
            return group, prefix
    return "inne", "brak"


def get_examples(data, wanted_group):
    pool = []
    for question, answers in data:
        if get_group(question)[0] != wanted_group:
            continue
        answer = answers[0]
        if len(answer.split()) > 3 or re.match(r"(?i)^ze?\s+", answer):
            continue
        if normalize(answer) in {"stopień", "niva", "lampasy", "alibi"}:
            continue
        pool.append((question, answer))
    return [pool[0], pool[len(pool) // 2], pool[-1]]


def load_model():
    transformers_logging.set_verbosity_error()
    transformers_logging.disable_progress_bar()
    if torch.backends.mps.is_available():
        device = "mps"
    elif torch.cuda.is_available():
        device = "cuda"
    else:
        device = "cpu"
    print("Ładowanie modelu...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, local_files_only=True).to(device)
    model.eval()
    print("Model gotowy")
    return tokenizer, model, device


def continuation_scores(tokenizer, model, device, context, endings):
    """Suma logarytmów tokenów dopisku. Większa suma = bardziej prawdopodobny napis."""
    context_ids = tokenizer.encode(context, add_special_tokens=False)
    encoded = [tokenizer.encode(ending, add_special_tokens=False) for ending in endings]
    sums = []
    for start in range(0, len(encoded), 16):
        chunk = encoded[start:start + 16]
        width = max(len(context_ids) + len(ids) for ids in chunk)
        input_ids = torch.full((len(chunk), width), tokenizer.eos_token_id, dtype=torch.long, device=device)
        attention = torch.zeros_like(input_ids)
        for row, ids in enumerate(chunk):
            joined = context_ids + ids
            input_ids[row, :len(joined)] = torch.tensor(joined, device=device)
            attention[row, :len(joined)] = 1
        with torch.no_grad():
            logits = model(input_ids=input_ids, attention_mask=attention).logits
        log_probs = F.log_softmax(logits[:, :-1], dim=-1)
        chosen = log_probs.gather(2, input_ids[:, 1:].unsqueeze(-1)).squeeze(-1)
        for row, ids in enumerate(chunk):
            begin = len(context_ids) - 1
            sums.append(chosen[row, begin:begin + len(ids)].sum().item())
    return sums


def best_ending(tokenizer, model, device, context, endings):
    scores = continuation_scores(tokenizer, model, device, context, endings)
    return endings[max(range(len(endings)), key=lambda index: scores[index])]


def generate(tokenizer, model, device, prompt, max_new):
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    with torch.no_grad():
        output = model.generate(
            **inputs, max_new_tokens=max_new, do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
        )
    return tokenizer.decode(output[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)


def generate_answer(tokenizer, model, device, question, examples):
    prompt = "".join(
        f"Pytanie: {example_question}\nOdpowiedź: {example_answer}\n"
        for example_question, example_answer in examples
    )
    prompt += f"Pytanie: {question}\nOdpowiedź:"
    text = generate(tokenizer, model, device, prompt, 8)
    text = text.split("\n", 1)[0]
    text = re.split(r"Pytanie:|Odpowiedź:|Odpowiedz:", text)[0]
    return text.strip(" .,:;-–")


def capital_prompt(question):
    text = question.strip().rstrip("?").strip()
    for pattern in (r"(?i)^które miasto jest stolicą (.+)", r"(?i)^jak nazywa się stolica (.+)"):
        match = re.match(pattern, text)
        if match:
            place = match.group(1)
            return f"Stolicą {place[0].lower() + place[1:]} jest"
    return None


def complete_sentence(tokenizer, model, device, prompt):
    text = generate(tokenizer, model, device, prompt, 6)
    return re.split(r"[\n?.,;]", text)[0].strip(" .,:;-–\"«»")


def variant_stem(question):
    text = re.sub(r"(?i)^czy\s+", "", question.strip().rstrip("?").strip())
    matches = list(re.finditer(r"\sczy\s+", text, re.I))
    if not matches:
        return None, []
    last = matches[-1]
    head, tail = text[:last.start()].strip(), text[last.end():].strip(" .")
    cut = max((item.end() for item in re.finditer(r"[:–—]| - ", head)), default=-1)
    if cut >= 0:
        stem = head[:cut].rstrip(" :–—-")
        parts = [part.strip(" .") for part in head[cut:].split(",") if part.strip()]
    else:
        cue = re.search(
            r"^(.*\b(?:to|jest|są|był|była|było|byli|były|ma|mają|walczyli|walczył|posiada|mierzy)\s+)(.+)$",
            head, re.I,
        )
        if cue and len(cue.group(2).split()) <= 5:
            stem, parts = cue.group(1).strip(), [cue.group(2).strip(" .")]
        else:
            head_words = head.split()
            stem, parts = " ".join(head_words[:-1]), head_words[-1:]
    options = []
    for raw in parts + [tail]:
        option = re.sub(r"^(?:też|także)\s+", "", raw.strip(" ."), flags=re.I)
        if option and option not in options and len(option.split()) <= 8:
            options.append(option)
    if not stem or len(options) < 2:
        return None, []
    return stem[0].upper() + stem[1:], options


def choose_yes_no(tokenizer, model, device, question):
    return best_ending(
        tokenizer, model, device, f"Pytanie: {question}\nOdpowiedź:", [" tak", " nie"]
    ).strip()


def choose_century(tokenizer, model, device, question):
    endings = [" w " + century for century in CENTURIES]
    return best_ending(tokenizer, model, device, f"{question} Było to", endings).strip()


def choose_year(tokenizer, model, device, question):
    endings = [f" {year}" for year in range(1000, 2027)]
    year = best_ending(
        tokenizer, model, device, f"{question} Wydarzyło się to w roku", endings
    )
    return "w " + year.strip()


def choose_variant(tokenizer, model, device, question):
    stem, options = variant_stem(question)
    if not stem:
        return None
    return best_ending(
        tokenizer, model, device, stem, [" " + option for option in options]
    ).strip()


def normalize(text):
    return " ".join(re.sub(r"[^\w]+", " ", text.lower()).split())


def is_correct(answer, correct_answers, question=""):
    # Przepisanie pytania nie jest odpowiedzią, nawet gdy zawiera rozwiązanie.
    if question and normalize(question) in normalize(answer):
        return False
    answer_words = normalize(answer).split()
    if len(correct_answers) == 1 and normalize(correct_answers[0]) in ("tak", "nie"):
        return bool(answer_words) and answer_words[0] == normalize(correct_answers[0])
    for correct in correct_answers:
        correct_words = normalize(correct).split()
        # Ta sama liczba lub wiek w innej erze nie jest poprawną odpowiedzią.
        if ("p n e" in " ".join(answer_words)) != ("p n e" in " ".join(correct_words)):
            continue
        for start in range(len(answer_words) - len(correct_words) + 1):
            if correct_words and answer_words[start:start + len(correct_words)] == correct_words:
                return True
    return False


def answer_one(tokenizer, model, device, question, examples):
    prompt = capital_prompt(question)
    if prompt:
        return complete_sentence(tokenizer, model, device, prompt), "dokończenie o stolicy"
    group, _prefix = get_group(question)
    if group == "czy":
        return choose_yes_no(tokenizer, model, device, question), "prawdopodobieństwo tak/nie"
    if group == "wiek":
        return choose_century(tokenizer, model, device, question), "prawdopodobieństwo wieku"
    if group == "rok":
        return choose_year(tokenizer, model, device, question), "prawdopodobieństwo roku"
    if group == "alternatywy":
        variant = choose_variant(tokenizer, model, device, question)
        if variant:
            return variant, "heurystyka wariantów"
    return generate_answer(tokenizer, model, device, question, examples[group]), "few-shot"


def main():
    parser = argparse.ArgumentParser(description="Ewaluacja odpowiedzi na pytania")
    parser.add_argument("--sample", type=int, help="Liczba losowych pytań do oceny")
    parser.add_argument("--seed", type=int, default=42, help="Ziarno losowania")
    args = parser.parse_args()
    data = load_data()
    examples = {group: get_examples(data, group) for group in FEW_SHOT_GROUPS}
    held_out = {question for pairs in examples.values() for question, _ in pairs}
    questions = [pair for pair in data if pair[0] not in held_out]
    if args.sample is not None:
        if not 1 <= args.sample <= len(questions):
            parser.error("--sample musi być dodatnie i nie większe od liczby pytań")
        questions = random.Random(args.seed).sample(questions, args.sample)

    print(f"Demonstracje: {len(held_out)}, oceniane pytania: {len(questions)}, seed: {args.seed}")
    tokenizer, model, device = load_model()
    correct_count = 0
    group_totals, group_correct = Counter(), Counter()
    for number, (question, correct_answers) in enumerate(questions, start=1):
        group, _prefix = get_group(question)
        answer, method = answer_one(tokenizer, model, device, question, examples)
        correct = is_correct(answer, correct_answers, question)
        correct_count += correct
        group_totals[group] += 1
        group_correct[group] += correct
        print(f"{number:4}/{len(questions)} {'OK' if correct else 'BŁĄD'} | {group} | {method}")
        print("    Pytanie:", question)
        print("    Odpowiedź:", answer)
        print("    Poprawne:", " / ".join(correct_answers))

    percent = 100 * correct_count / len(questions)
    print(f"\nWynik: {correct_count}/{len(questions)} ({percent:.1f}%)")
    print("Wyniki grup:")
    for group, total in sorted(group_totals.items()):
        print(f"  {group}: {group_correct[group]}/{total} ({100 * group_correct[group] / total:.1f}%)")


if __name__ == "__main__":
    main()
