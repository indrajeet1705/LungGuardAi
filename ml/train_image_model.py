"""
Lung Cancer CT Scan Image Classification
Model: EfficientNet-B0 (transfer learning)
Classes: adenocarcinoma, large_cell_carcinoma, normal, squamous_cell_carcinoma
"""

import os
import json
import torch
import torch.nn as nn
import torchvision.transforms as transforms
import torchvision.models as models
from torch.utils.data import Dataset, DataLoader
from PIL import Image
from pathlib import Path

# Normalize long train/valid folder names to short class names
FOLDER_TO_CLASS = {
    "adenocarcinoma_left.lower.lobe_T2_N0_M0_Ib": "adenocarcinoma",
    "large.cell.carcinoma_left.hilum_T2_N2_M0_IIIa": "large_cell_carcinoma",
    "squamous.cell.carcinoma_left.hilum_T1_N2_M0_IIIa": "squamous_cell_carcinoma",
    "normal": "normal",
    "adenocarcinoma": "adenocarcinoma",
    "large.cell.carcinoma": "large_cell_carcinoma",
    "squamous.cell.carcinoma": "squamous_cell_carcinoma",
}

CLASSES = sorted(["adenocarcinoma", "large_cell_carcinoma", "normal", "squamous_cell_carcinoma"])
CLASS_TO_IDX = {c: i for i, c in enumerate(CLASSES)}
IDX_TO_CLASS = {i: c for c, i in CLASS_TO_IDX.items()}

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD  = [0.229, 0.224, 0.225]


class LungCTDataset(Dataset):
    def __init__(self, root_dir, transform=None):
        self.transform = transform
        self.samples = []
        root = Path(root_dir)
        for folder in root.iterdir():
            if not folder.is_dir():
                continue
            class_name = FOLDER_TO_CLASS.get(folder.name)
            if class_name is None:
                print(f"  [SKIP] Unknown folder: {folder.name}")
                continue
            label = CLASS_TO_IDX[class_name]
            for ext in ("*.png", "*.jpg", "*.jpeg"):
                for img_path in folder.glob(ext):
                    self.samples.append((str(img_path), label))
        print(f"  Loaded {len(self.samples)} images from {root_dir}")

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        path, label = self.samples[idx]
        img = Image.open(path).convert("RGB")
        if self.transform:
            img = self.transform(img)
        return img, label


def build_model(num_classes=4):
    try:
        model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
    except AttributeError:
        model = models.efficientnet_b0(pretrained=True)
    model.classifier[1] = nn.Linear(model.classifier[1].in_features, num_classes)
    return model


def evaluate(model, loader, device):
    model.eval()
    criterion = nn.CrossEntropyLoss()
    total_loss, correct, total = 0.0, 0, 0
    with torch.no_grad():
        for images, labels in loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            total_loss += criterion(outputs, labels).item()
            _, pred = outputs.max(1)
            correct += pred.eq(labels).sum().item()
            total += labels.size(0)
    return total_loss / len(loader), 100.0 * correct / total


def train():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    train_tf = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(p=0.2),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.1),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])
    eval_tf = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])

    base = Path("../data/images/chest_ctscan")
    print("\nLoading datasets...")
    train_ds = LungCTDataset(base / "train", transform=train_tf)
    val_ds   = LungCTDataset(base / "valid", transform=eval_tf)
    test_ds  = LungCTDataset(base / "test",  transform=eval_tf)

    train_dl = DataLoader(train_ds, batch_size=16, shuffle=True,  num_workers=0, pin_memory=True)
    val_dl   = DataLoader(val_ds,   batch_size=16, shuffle=False, num_workers=0)
    test_dl  = DataLoader(test_ds,  batch_size=16, shuffle=False, num_workers=0)

    model     = build_model(num_classes=len(CLASSES)).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=20)

    os.makedirs("saved_models", exist_ok=True)
    best_val_acc = 0.0
    NUM_EPOCHS   = 20

    print(f"\nClasses: {CLASSES}")
    print(f"Training for {NUM_EPOCHS} epochs...\n")

    for epoch in range(1, NUM_EPOCHS + 1):
        model.train()
        total_loss, correct, total = 0.0, 0, 0

        for images, labels in train_dl:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            _, pred = outputs.max(1)
            correct += pred.eq(labels).sum().item()
            total += labels.size(0)

        train_acc = 100.0 * correct / total
        val_loss, val_acc = evaluate(model, val_dl, device)
        scheduler.step()

        print(f"Epoch {epoch:2d}/{NUM_EPOCHS} | "
              f"Train Acc: {train_acc:.1f}% | "
              f"Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.1f}%")

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            torch.save({
                "model_state_dict": model.state_dict(),
                "classes":          CLASSES,
                "class_to_idx":     CLASS_TO_IDX,
                "idx_to_class":     IDX_TO_CLASS,
                "val_acc":          val_acc,
            }, "saved_models/image_model.pth")
            print(f"           >> Saved best model (val_acc={val_acc:.1f}%)")

    # Final test accuracy
    ckpt = torch.load("saved_models/image_model.pth", map_location=device)
    model.load_state_dict(ckpt["model_state_dict"])
    _, test_acc = evaluate(model, test_dl, device)

    print(f"\nBest Val Acc : {best_val_acc:.2f}%")
    print(f"Test Acc     : {test_acc:.2f}%")

    meta = {
        "classes":      CLASSES,
        "class_to_idx": CLASS_TO_IDX,
        "idx_to_class": IDX_TO_CLASS,
        "best_val_acc": best_val_acc,
        "test_acc":     test_acc,
    }
    with open("saved_models/image_model_meta.json", "w") as f:
        json.dump(meta, f, indent=2)

    print("\nDone! Model saved to ml/saved_models/image_model.pth")


if __name__ == "__main__":
    train()
