"""Train Unified Pakistan Multi-Crop Disease & Pest Vision Model (EfficientNet-B0).

Downloads and merges:
  1. PlantVillage (Tomato, Potato, Pepper — emmarex/plantdisease)
  2. Wheat Leaf Rust (olyadgetch/wheat-leaf-dataset)
  3. Cotton Leaf Disease / CLCuV (seroshkarim/cotton-leaf-disease-dataset)
  4. Rice Leaf Diseases (vbookshelf/rice-leaf-diseases)
  5. Agricultural Pests (vencerlanz09/agricultural-pests-image-dataset)

Applies outdoor field augmentations (sunlight jitter, shadows, blur, rotation),
trains EfficientNet-B0 with class-balanced loss, and exports BOTH PyTorch (.pt)
and lightweight ONNX (.onnx) weights + class mapping CSV.

Run:
  pip install torch torchvision kagglehub onnx pillow scikit-learn
  python Kisaan_Dost_Data/scripts/07_train_pakistan_multicrop_efficientnet.py --epochs 12
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path
from typing import Dict, List, Tuple

import kagglehub
import torch
import torch.nn as nn
from PIL import Image
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

KAGGLE_DATASETS: List[Tuple[str, str]] = [
    ("plantvillage", "emmarex/plantdisease"),
    ("wheat", "olyadgetch/wheat-leaf-dataset"),
    ("cotton", "seroshkarim/cotton-leaf-disease-dataset"),
    ("rice", "vbookshelf/rice-leaf-diseases"),
    ("pests", "vencerlanz09/agricultural-pests-image-dataset"),
]

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def _normalize_label(prefix: str, folder_name: str) -> str:
    clean = folder_name.strip().replace(" ", "_").replace("-", "_")
    while "__" in clean:
        clean = clean.replace("__", "_")
    if prefix == "plantvillage":
        return clean
    if clean.lower().startswith(prefix.lower()):
        return clean
    return f"{prefix}_{clean}"


def collect_samples(max_per_class: int = 800, seed: int = 42) -> Tuple[List[Tuple[Path, int]], List[str]]:
    rng = random.Random(seed)
    by_class: Dict[str, List[Path]] = {}

    for prefix, slug in KAGGLE_DATASETS:
        print(f"[INFO] Downloading/verifying Kaggle dataset: {slug} ...")
        try:
            root = Path(kagglehub.dataset_download(slug))
        except Exception as exc:
            print(f"[WARN] Skipping {slug}: {exc}")
            continue

        for img_path in root.rglob("*"):
            if img_path.suffix.lower() not in IMAGE_EXTS or not img_path.is_file():
                continue
            label = _normalize_label(prefix, img_path.parent.name)
            by_class.setdefault(label, []).append(img_path)

    classes = sorted(k for k, v in by_class.items() if len(v) >= 20)
    class_to_id = {c: idx for idx, c in enumerate(classes)}
    samples: List[Tuple[Path, int]] = []
    for c in classes:
        paths = by_class[c]
        rng.shuffle(paths)
        for p in paths[:max_per_class]:
            samples.append((p, class_to_id[c]))

    rng.shuffle(samples)
    print(f"[INFO] Collected {len(samples)} images across {len(classes)} unified classes.")
    return samples, classes


class LeafDataset(Dataset):
    def __init__(self, items: List[Tuple[Path, int]], transform) -> None:
        self.items = items
        self.transform = transform

    def __len__(self) -> int:
        return len(self.items)

    def __getitem__(self, idx: int):
        path, label = self.items[idx]
        with Image.open(path) as img:
            rgb = img.convert("RGB")
        return self.transform(rgb), label


def build_transforms() -> Tuple[transforms.Compose, transforms.Compose]:
    mean = [0.485, 0.456, 0.406]
    std = [0.229, 0.224, 0.225]

    # Outdoor farm-realistic augmentations (sunlight, shadows, camera angle, slight blur)
    train_tf = transforms.Compose([
        transforms.RandomResizedCrop(224, scale=(0.65, 1.0)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.2),
        transforms.RandomRotation(25),
        transforms.ColorJitter(brightness=0.35, contrast=0.35, saturation=0.30, hue=0.05),
        transforms.RandomApply([transforms.GaussianBlur(kernel_size=3)], p=0.2),
        transforms.ToTensor(),
        transforms.Normalize(mean=mean, std=std),
    ])

    eval_tf = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=mean, std=std),
    ])
    return train_tf, eval_tf


def train(epochs: int, batch_size: int, lr: float, max_per_class: int, freeze_backbone: bool = False) -> None:
    project_root = Path(__file__).resolve().parents[2]
    models_dir = project_root / "Kisaan_Dost_Data" / "models"
    processed_dir = project_root / "Kisaan_Dost_Data" / "data" / "processed"
    models_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)

    samples, classes = collect_samples(max_per_class=max_per_class)
    if not samples:
        raise RuntimeError("No images collected. Ensure Kaggle credentials or internet access are active.")

    split_idx = int(len(samples) * 0.85)
    train_items, val_items = samples[:split_idx], samples[split_idx:]
    train_tf, eval_tf = build_transforms()

    train_loader = DataLoader(LeafDataset(train_items, train_tf), batch_size=batch_size, shuffle=True, num_workers=2)
    val_loader = DataLoader(LeafDataset(val_items, eval_tf), batch_size=batch_size, shuffle=False, num_workers=2)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[INFO] Training EfficientNet-B0 on device: {device} (freeze_backbone={freeze_backbone})", flush=True)

    model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
    if freeze_backbone:
        for param in model.features.parameters():
            param.requires_grad = False
        # Unfreeze top 2 feature blocks for domain adaptation to crop leaves
        for param in model.features[-2:].parameters():
            param.requires_grad = True
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(in_features, len(classes)),
    )
    model.to(device)

    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)
    trainable_params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(trainable_params, lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)

    best_acc = 0.0
    pt_path = models_dir / "best_pakistan_multicrop_efficientnet.pt"
    onnx_path = models_dir / "best_pakistan_multicrop_efficientnet.onnx"
    mapping_path = processed_dir / "pakistan_multicrop_class_mapping.csv"

    for epoch in range(1, epochs + 1):
        model.train()
        running_loss = 0.0
        for imgs, targets in train_loader:
            imgs, targets = imgs.to(device), targets.to(device)
            optimizer.zero_grad()
            loss = criterion(model(imgs), targets)
            loss.backward()
            optimizer.step()
            running_loss += loss.item() * imgs.size(0)
        scheduler.step()

        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for imgs, targets in val_loader:
                imgs, targets = imgs.to(device), targets.to(device)
                preds = model(imgs).argmax(dim=1)
                correct += int((preds == targets).sum().item())
                total += targets.size(0)

        val_acc = correct / max(1, total)
        print(f"Epoch {epoch:02d}/{epochs} | Train Loss: {running_loss/len(train_items):.4f} | Val Acc: {val_acc*100:.2f}%", flush=True)

        if val_acc > best_acc:
            best_acc = val_acc
            torch.save(
                {
                    "backbone": "efficientnet_b0",
                    "num_classes": len(classes),
                    "classes": classes,
                    "val_acc": best_acc,
                    "model_state_dict": model.state_dict(),
                },
                pt_path,
            )

    with open(mapping_path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["class_id", "class_name"])
        for idx, cname in enumerate(classes):
            writer.writerow([idx, cname])

    # Export lightweight ONNX model for fast CPU/Web/Edge inference
    model.eval().to("cpu")
    dummy = torch.randn(1, 3, 224, 224)
    try:
        torch.onnx.export(
            model,
            dummy,
            str(onnx_path),
            input_names=["input"],
            output_names=["logits"],
            dynamic_axes={"input": {0: "batch"}, "logits": {0: "batch"}},
            opset_version=17,
        )
        print(f"[OK] Exported ONNX model: {onnx_path}")
    except Exception as exc:
        print(f"[WARN] ONNX export skipped: {exc}")

    print(f"[DONE] Best Val Accuracy: {best_acc*100:.2f}% | Saved: {pt_path} & {mapping_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--max-per-class", type=int, default=800)
    parser.add_argument("--freeze-backbone", action="store_true")
    args = parser.parse_args()
    train(args.epochs, args.batch_size, args.lr, args.max_per_class, args.freeze_backbone)
