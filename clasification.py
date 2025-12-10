import torch
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score, f1_score
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments, EarlyStoppingCallback
from datasets import Dataset, DatasetDict

# --- 1. Налаштування ---
device = "cuda" if torch.cuda.is_available() else "cpu"
if torch.cuda.is_available():
    print(f"🚀 Upgrade: Використовуємо RoBERTa на {device}")
    print(f"   GPU: {torch.cuda.get_device_name(0)}")
    print(f"   CUDA Version: {torch.version.cuda}")
else:
    print(f"🚀 Upgrade: Використовуємо RoBERTa на {device}")
    print(f"   ⚠️  Для прискорення встановіть PyTorch з підтримкою CUDA")

# --- 2. Дані та Розумна Логіка ---
url = "https://lazyprogrammer.me/course_files/toxic_comment_train.csv"
print("📥 Завантаження даних...")
df = pd.read_csv(url)

aggressive_cols = ['severe_toxic', 'threat', 'insult', 'identity_hate']

def get_smart_label(row):
    # Тільки агресія = 1
    if row[aggressive_cols].sum() > 0:
        return 1
    else:
        return 0

df['label'] = df.apply(get_smart_label, axis=1)

# --- 3. СТРАТЕГІЯ "HARD NEGATIVES" ---
# Група 1: Токсичні (Агресія) - Беремо ВСІ
df_toxic = df[df['label'] == 1]

# Група 2: "Складні" (Normal, але є лайка 'obscene') - Беремо ВСІ!
df_hard_negatives = df[(df['label'] == 0) & (df['obscene'] == 1)]

# Група 3: "Чисті" (Normal, без лайки) - Беремо стільки ж, скільки токсичних
df_clean = df[(df['label'] == 0) & (df['obscene'] == 0)].sample(n=len(df_toxic), random_state=42)

# Об'єднуємо все в тренувальний сет
df_train_full = pd.concat([df_toxic, df_hard_negatives, df_clean]).sample(frac=1, random_state=42)

print(f"\n📊 Склад даних (Smart Sampling):")
print(f"  - Toxic (Агресія): {len(df_toxic)}")
print(f"  - Hard Negatives (Лайка, але OK): {len(df_hard_negatives)}")
print(f"  - Clean (Чисті): {len(df_clean)}")
print(f"  - Всього на навчання: {len(df_train_full)}")

# Розбиваємо на train/test
train_df, test_df = train_test_split(df_train_full, test_size=0.15, random_state=42, stratify=df_train_full['label'])

# !!! ВИПРАВЛЕННЯ ПОМИЛКИ !!!
# Перейменовуємо 'comment_text' у 'text', щоб Hugging Face зрозумів
train_df = train_df.rename(columns={'comment_text': 'text'})
test_df = test_df.rename(columns={'comment_text': 'text'})

dataset = DatasetDict({
    'train': Dataset.from_pandas(train_df.reset_index(drop=True)),
    'test': Dataset.from_pandas(test_df.reset_index(drop=True))
})

# --- 4. RoBERTa (Потужніша модель) ---
model_ckpt = "roberta-base"
tokenizer = AutoTokenizer.from_pretrained(model_ckpt)

def tokenize(batch):
    return tokenizer(batch["text"], padding="max_length", truncation=True, max_length=128)

print("\n✂️ Токенізація (RoBERTa)...")
dataset_encoded = dataset.map(tokenize, batched=True)

model = AutoModelForSequenceClassification.from_pretrained(model_ckpt, num_labels=2).to(device)

# --- 5. Тренування ---
def compute_metrics(pred):
    labels = pred.label_ids
    preds = pred.predictions.argmax(-1)
    acc = accuracy_score(labels, preds)
    f1 = f1_score(labels, preds)
    return {'accuracy': acc, 'f1': f1}

training_args = TrainingArguments(
    output_dir="roberta_smart_moderator",
    num_train_epochs=3,
    learning_rate=2e-5,
    per_device_train_batch_size=16,
    per_device_eval_batch_size=32,
    weight_decay=0.01,
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="f1",
    report_to="none"
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset_encoded["train"],
    eval_dataset=dataset_encoded["test"],
    tokenizer=tokenizer,
    compute_metrics=compute_metrics,
    callbacks=[EarlyStoppingCallback(early_stopping_patience=1)]
)

print("\n🔥 Починаємо навчання RoBERTa (зачекайте 15-20 хв)...")
trainer.train()

# --- 6. ПОШУК ІДЕАЛЬНОГО ПОРОГУ ---
print("\n🔍 Шукаємо найкращий поріг для F1...")
raw_pred = trainer.predict(dataset_encoded["test"])
probs = torch.nn.functional.softmax(torch.tensor(raw_pred.predictions), dim=-1)
toxic_probs = probs[:, 1].numpy()
y_true = dataset_encoded["test"]["label"]
best_f1 = 0
best_thresh = 0.5
for thresh in np.arange(0.3, 0.95, 0.05):
    y_tmp = (toxic_probs > thresh).astype(int)
    f1 = f1_score(y_true, y_tmp)
    if f1 > best_f1:
        best_f1 = f1
        best_thresh = thresh

print(f"✅ Найкращий поріг: {best_thresh:.2f}")
print(f"✅ Найкращий F1-score: {best_f1:.4f}")

# --- 6.5. ЗБЕРЕЖЕННЯ МОДЕЛІ ---
print("\n💾 Збереження моделі...")
trainer.save_model("roberta_smart_moderator")
tokenizer.save_pretrained("roberta_smart_moderator")
print("✅ Модель збережена в папку 'roberta_smart_moderator'")

# Збереження порогу в файл
with open("roberta_smart_moderator/threshold.txt", "w") as f:
    f.write(str(best_thresh))
print(f"✅ Поріг збережено: {best_thresh:.2f}")

# --- 7. ТЕСТ НА ФРАЗАХ ---
print("\n🧠 --- ТЕСТ RoBERTa ---")
model.eval()
test_phrases = [
    "You are a stupid idiot.",           # Toxic
    "I will kill you.",                  # Toxic
    "This movie is shit.",               # Normal
    "What the hell is going on?",        # Normal
    "Damn, I lost my keys.",             # Normal
    "Go fuck yourself.",                 # Toxic
    "This weather is fucking awesome!"   # Normal
]

inputs = tokenizer(test_phrases, padding=True, truncation=True, max_length=128, return_tensors="pt").to(device)
with torch.no_grad():
    outputs = model(**inputs)
    probs = torch.nn.functional.softmax(outputs.logits, dim=-1)

print(f"{'Text':<40} | {'Score':<8} | {'Verdict'}")
print("-" * 65)

for text, prob in zip(test_phrases, probs):
    score = prob[1].item()
    verdict = "🔴 TOXIC" if score > best_thresh else "🟢 NORMAL"
    print(f"{text:<40} | {score:.4f}   | {verdict}")