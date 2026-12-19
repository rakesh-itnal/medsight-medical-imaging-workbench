from __future__ import annotations

import argparse
import json
import os
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def load_config(path: Path) -> dict[str, Any]:
    try:
        import yaml
    except ImportError as exc:
        raise RuntimeError("Install the training extra to use PyYAML and MONAI") from exc
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the MedSight MSD BrainTumour baseline")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(os.getenv("MEDSIGHT_TRAINING_CONFIG", "configs/training.yaml")),
    )
    args = parser.parse_args()
    config = load_config(args.config)

    try:
        import numpy as np
        import torch
        from monai.data import CacheDataset, DataLoader, decollate_batch, load_decathlon_datalist
        from monai.inferers import sliding_window_inference
        from monai.losses import DiceCELoss
        from monai.metrics import DiceMetric
        from monai.networks.nets import UNet
        from monai.transforms import (
            AsDiscrete,
            Compose,
            CropForegroundd,
            EnsureChannelFirstd,
            EnsureTyped,
            Lambdad,
            LoadImaged,
            NormalizeIntensityd,
            Orientationd,
            RandCropByPosNegLabeld,
            RandFlipd,
            RandRotate90d,
            Spacingd,
        )
    except ImportError as exc:
        raise RuntimeError("Install PyTorch and the backend training extra before training") from exc

    data_cfg = config["dataset"]
    train_cfg = config["training"]
    model_cfg = config["model"]
    root_env = str(data_cfg["root_env"])
    dataset_root_raw = os.getenv(root_env)
    if not dataset_root_raw:
        raise RuntimeError(f"Set {root_env} to the extracted MSD Task01_BrainTumour directory")
    dataset_root = Path(dataset_root_raw).expanduser().resolve()
    dataset_json = dataset_root / str(data_cfg["dataset_json"])
    if not dataset_json.is_file():
        raise FileNotFoundError(f"Dataset descriptor not found: {dataset_json}")

    seed = int(train_cfg["seed"])
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = bool(train_cfg["deterministic"])
    torch.backends.cudnn.benchmark = not bool(train_cfg["deterministic"])

    all_items = load_decathlon_datalist(str(dataset_json), True, "training")
    if len(all_items) < 3:
        raise RuntimeError("At least three training cases are required for a train/validation split")
    indices = np.random.default_rng(seed).permutation(len(all_items)).tolist()
    val_count = max(1, int(round(len(indices) * float(data_cfg["validation_fraction"]))))
    val_indices = indices[:val_count]
    train_indices = indices[val_count:]
    train_items = [all_items[index] for index in train_indices]
    val_items = [all_items[index] for index in val_indices]

    def remap_label(label: Any) -> Any:
        return torch.where(label == 4, 3, label).long()

    common = [
        LoadImaged(keys=["image", "label"]),
        EnsureChannelFirstd(keys=["image"], channel_dim=-1),
        EnsureChannelFirstd(keys=["label"], channel_dim="no_channel"),
        Orientationd(keys=["image", "label"], axcodes=str(data_cfg["orientation"])),
        Spacingd(
            keys=["image", "label"],
            pixdim=tuple(float(value) for value in data_cfg["spacing_mm"]),
            mode=("bilinear", "nearest"),
        ),
        NormalizeIntensityd(keys="image", nonzero=True, channel_wise=True),
        CropForegroundd(keys=["image", "label"], source_key="image"),
        Lambdad(keys="label", func=remap_label),
    ]
    train_transforms = Compose(
        common
        + [
            RandCropByPosNegLabeld(
                keys=["image", "label"],
                label_key="label",
                spatial_size=tuple(int(value) for value in train_cfg["crop_size"]),
                pos=1,
                neg=1,
                num_samples=int(train_cfg["samples_per_volume"]),
                image_key="image",
                image_threshold=0,
            ),
            RandFlipd(keys=["image", "label"], spatial_axis=0, prob=float(train_cfg["flip_probability"])),
            RandFlipd(keys=["image", "label"], spatial_axis=1, prob=float(train_cfg["flip_probability"])),
            RandFlipd(keys=["image", "label"], spatial_axis=2, prob=float(train_cfg["flip_probability"])),
            RandRotate90d(keys=["image", "label"], prob=float(train_cfg["rotate_probability"]), max_k=3),
            EnsureTyped(keys=["image", "label"]),
        ]
    )
    validation_transforms = Compose(common + [EnsureTyped(keys=["image", "label"])])

    cache_rate = float(data_cfg["cache_rate"])
    train_ds = CacheDataset(data=train_items, transform=train_transforms, cache_rate=cache_rate, num_workers=0)
    val_ds = CacheDataset(data=val_items, transform=validation_transforms, cache_rate=cache_rate, num_workers=0)
    train_loader = DataLoader(
        train_ds,
        batch_size=int(train_cfg["batch_size"]),
        shuffle=True,
        num_workers=int(train_cfg["workers"]),
        pin_memory=torch.cuda.is_available(),
    )
    val_loader = DataLoader(val_ds, batch_size=1, shuffle=False, num_workers=int(train_cfg["workers"]))

    requested_device = str(train_cfg["device"])
    device = torch.device("cuda" if requested_device == "auto" and torch.cuda.is_available() else
                          "cpu" if requested_device == "auto" else requested_device)
    model = UNet(
        spatial_dims=3,
        in_channels=int(model_cfg["input_channels"]),
        out_channels=int(model_cfg["output_classes"]),
        channels=tuple(int(value) for value in model_cfg["channels"]),
        strides=tuple(int(value) for value in model_cfg["strides"]),
        num_res_units=int(model_cfg["residual_units"]),
    ).to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(train_cfg["learning_rate"]),
        weight_decay=float(train_cfg["weight_decay"]),
    )
    loss_function = DiceCELoss(to_onehot_y=True, softmax=True)
    dice_metric = DiceMetric(include_background=False, reduction="mean")
    post_pred = AsDiscrete(argmax=True, to_onehot=int(model_cfg["output_classes"]))
    post_label = AsDiscrete(to_onehot=int(model_cfg["output_classes"]))

    output_dir = Path(str(train_cfg["output_dir"])).expanduser()
    output_dir.mkdir(parents=True, exist_ok=True)
    best_model_path = output_dir / str(train_cfg["checkpoint_name"])
    history_path = output_dir / "history.jsonl"
    best_metric = -1.0

    for epoch in range(1, int(train_cfg["epochs"]) + 1):
        model.train()
        running_loss = 0.0
        batch_count = 0
        for batch in train_loader:
            inputs = batch["image"].to(device)
            labels = batch["label"].to(device)
            optimizer.zero_grad(set_to_none=True)
            outputs = model(inputs)
            loss = loss_function(outputs, labels)
            loss.backward()
            optimizer.step()
            running_loss += float(loss.item())
            batch_count += 1

        model.eval()
        dice_metric.reset()
        with torch.no_grad():
            for batch in val_loader:
                inputs = batch["image"].to(device)
                labels = batch["label"].to(device)
                outputs = sliding_window_inference(
                    inputs,
                    roi_size=tuple(int(value) for value in train_cfg["validation_roi_size"]),
                    sw_batch_size=int(train_cfg["inference_batch_size"]),
                    predictor=model,
                )
                predictions = [post_pred(item) for item in decollate_batch(outputs)]
                targets = [post_label(item) for item in decollate_batch(labels)]
                dice_metric(y_pred=predictions, y=targets)
        validation_dice = float(dice_metric.aggregate().item())
        mean_loss = running_loss / max(batch_count, 1)
        event = {
            "epoch": epoch,
            "training_loss": mean_loss,
            "validation_dice_mean": validation_dice,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        with history_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event) + "\n")
        print(json.dumps(event), flush=True)

        if validation_dice > best_metric:
            best_metric = validation_dice
            torch.save(
                {
                    "state_dict": model.state_dict(),
                    "epoch": epoch,
                    "validation_dice_mean": best_metric,
                    "model_config": model_cfg,
                    "training_config": train_cfg,
                    "dataset_descriptor": str(dataset_json),
                    "seed": seed,
                },
                best_model_path,
            )

    print(json.dumps({"best_validation_dice_mean": best_metric, "checkpoint": str(best_model_path)}))


if __name__ == "__main__":
    main()
