from pathlib import Path

import torch
from torch.nn import functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_NAME = "sdadas/polish-gpt2-large"

device = "mps" if torch.backends.mps.is_available() else "cpu"
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME).to(device)
model.eval()
if tokenizer.pad_token_id is None:
    tokenizer.pad_token = tokenizer.eos_token


def continuation_scores(pairs):
    """Logarytm prawdopodobieństwa dopisku przy ustalonym początku.

    Zwraca sumę i średnią na token. Suma to prawdopodobieństwo całego
    dopisku. Średnia przydaje się, gdy model tnie porównywane słowa na
    różną liczbę kawałków i sama suma karze podział, a nie treść.
    Pary liczymy partiami; dla jednej opinii wynik jest ten sam.
    """
    encoded = []
    for context, continuation in pairs:
        encoded.append((
            tokenizer.encode(context, add_special_tokens=False),
            tokenizer.encode(continuation, add_special_tokens=False),
        ))

    sums = []
    means = []
    for start in range(0, len(encoded), 8):
        chunk = encoded[start : start + 8]
        width = max(len(context) + len(continuation) for context, continuation in chunk)
        input_ids = torch.full(
            (len(chunk), width), tokenizer.pad_token_id, dtype=torch.long, device=device
        )
        attention = torch.zeros_like(input_ids)
        for row, (context, continuation) in enumerate(chunk):
            ids = context + continuation
            input_ids[row, : len(ids)] = torch.tensor(ids, device=device)
            attention[row, : len(ids)] = 1

        with torch.no_grad():
            logits = model(input_ids=input_ids, attention_mask=attention).logits
        log_probs = F.log_softmax(logits[:, :-1, :], dim=-1)
        token_log_probs = log_probs.gather(
            2, input_ids[:, 1:].unsqueeze(-1)
        ).squeeze(-1)

        for row, (context, continuation) in enumerate(chunk):
            begin = len(context) - 1
            piece = token_log_probs[row, begin : begin + len(continuation)]
            total = piece.sum().item()
            sums.append(total)
            means.append(total / len(continuation))
    return sums, means


# Trzy konstrukcje tego samego pomysłu: dopisujemy ocenę i porównujemy,
# który dopisek jest prawdopodobniejszy. Bez few-shot.
# „sum” = prawdopodobieństwo całego dopisku.
# „mean” = średnia na token, gdy wielka litera tnie słowa na nierówne kawałki
# („Pole”+„cam” wobec „Od”+„ra”+„dzam”).
CONSTRUCTIONS = [
    (
        "W skrócie: polecam / nie polecam",
        lambda review: f"{review} W skrócie:",
        " polecam.",
        " nie polecam.",
        "sum",
    ),
    (
        "Polecam / Odradzam",
        lambda review: review,
        " Polecam.",
        " Odradzam.",
        "mean",
    ),
    (
        "To jest pozytywna / negatywna opinia",
        lambda review: f"{review} To jest",
        " pozytywna opinia.",
        " negatywna opinia.",
        "sum",
    ),
]


def predict_construction(reviews, context_of, positive, negative, how):
    pairs = []
    for review in reviews:
        context = context_of(review)
        pairs.append((context, positive))
        pairs.append((context, negative))
    sums, means = continuation_scores(pairs)
    values = sums if how == "sum" else means
    predictions = []
    for index in range(len(reviews)):
        positive_score = values[2 * index]
        negative_score = values[2 * index + 1]
        predictions.append("pozytywna" if positive_score > negative_score else "negatywna")
    return predictions


def majority(votes):
    return max(set(votes), key=votes.count)


def evaluate_all(dataset):
    """Każda konstrukcja głosuje. Przy trzech głosach zawsze jest większość."""
    print("\n--- Ewaluacja ---")
    reviews = [review for review, _ in dataset]
    columns = []
    for name, context_of, positive, negative, how in CONSTRUCTIONS:
        predictions = predict_construction(reviews, context_of, positive, negative, how)
        correct = sum(pred == true for pred, (_, true) in zip(predictions, dataset))
        accuracy = 100.0 * correct / len(dataset)
        print(f"Skuteczność ({name}): {accuracy:.2f}% ({correct}/{len(dataset)})")
        columns.append(predictions)

    votes = [majority(item) for item in zip(*columns)]
    correct = sum(pred == true for pred, (_, true) in zip(votes, dataset))
    accuracy = 100.0 * correct / len(dataset)
    print(f"Skuteczność (głosowanie większościowe): {accuracy:.2f}% ({correct}/{len(dataset)})")


if __name__ == "__main__":
    dataset = []
    label_mapping = {"GOOD": "pozytywna", "BAD": "negatywna"}
    reviews_file = Path(__file__).with_name("reviews_for_task3.txt")
    with reviews_file.open(encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            label, review = line.split(maxsplit=1)
            dataset.append((review, label_mapping[label]))

    evaluate_all(dataset)
