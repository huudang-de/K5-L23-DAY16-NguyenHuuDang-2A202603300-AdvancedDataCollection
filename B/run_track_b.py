"""
Day 16 - Track B: Natural Language Search for Rare Events
Compare Baseline (COCO metadata label filtering) vs Proposed (CLIP ViT-B/32 Prompt Ensembling)
on a fixed 200-image candidate pool from COCO 2017 Validation.
"""

import csv
import hashlib
import json
import os
import random
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import clip
import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFont

# --- Configuration ---
BASE_DIR = Path(__file__).resolve().parent
CACHE_DIR = BASE_DIR / "data_cache"
IMAGES_DIR = CACHE_DIR / "images"
EVIDENCE_DIR = BASE_DIR / "evidence"
ANNOTATIONS_ZIP = CACHE_DIR / "annotations.zip"
ANNOTATIONS_JSON = CACHE_DIR / "annotations" / "instances_val2017.json"

POOL_SEED = 16
BASELINE_SEED = 42
POOL_SIZE = 200
TOP_K = 10

SCENARIO = "A pedestrian walking on the street holding an open umbrella."

SINGLE_PROMPT = "a pedestrian walking on the street holding an open umbrella"
ENSEMBLE_PROMPTS = [
    "a street photo of a pedestrian walking while holding an open umbrella",
    "a person walking on a city sidewalk under an open umbrella",
    "a pedestrian carrying an open umbrella on a rainy street",
]


def ensure_annotations() -> dict:
    """Extract instances_val2017.json from cached zip and load it."""
    if not ANNOTATIONS_JSON.exists():
        if not ANNOTATIONS_ZIP.exists():
            raise FileNotFoundError(f"Missing {ANNOTATIONS_ZIP}. Please download annotations_trainval2017.zip first.")
        print(f"Extracting instances_val2017.json from {ANNOTATIONS_ZIP}...")
        with zipfile.ZipFile(ANNOTATIONS_ZIP, "r") as zf:
            zf.extract("annotations/instances_val2017.json", CACHE_DIR)
    print(f"Loading {ANNOTATIONS_JSON}...")
    with open(ANNOTATIONS_JSON, "r", encoding="utf-8") as f:
        return json.load(f)


def build_candidate_pool(coco_data: dict) -> tuple[list[dict], dict[int, set[str]]]:
    """
    Deterministically select 200 images from COCO 2017 val (seed=16):
    - 60 images containing 'umbrella' (includes street pedestrians, beach umbrellas, indoor, etc.)
    - 60 street-like distractors containing 'person' and ('car' or 'bus' or 'bicycle') without 'umbrella'
    - 80 random remaining images from val2017
    """
    cat_id_to_name = {c["id"]: c["name"] for c in coco_data["categories"]}
    img_id_to_info = {img["id"]: img for img in coco_data["images"]}
    img_id_to_cats: dict[int, set[str]] = {img["id"]: set() for img in coco_data["images"]}

    for ann in coco_data["annotations"]:
        cat_name = cat_id_to_name.get(ann["category_id"])
        if cat_name and ann["image_id"] in img_id_to_cats:
            img_id_to_cats[ann["image_id"]].add(cat_name)

    rng = random.Random(POOL_SEED)

    umbrella_ids = sorted([iid for iid, cats in img_id_to_cats.items() if "umbrella" in cats])
    street_ids = sorted([
        iid for iid, cats in img_id_to_cats.items()
        if "umbrella" not in cats and "person" in cats and ({"car", "bus", "bicycle"} & cats)
    ])

    selected_umbrella = rng.sample(umbrella_ids, min(60, len(umbrella_ids)))
    selected_street = rng.sample(street_ids, min(60, len(street_ids)))

    used_ids = set(selected_umbrella) | set(selected_street)
    remaining_ids = sorted([iid for iid in img_id_to_info.keys() if iid not in used_ids])
    selected_random = rng.sample(remaining_ids, POOL_SIZE - len(used_ids))

    pool_ids = sorted(list(used_ids | set(selected_random)))
    pool_images = [img_id_to_info[iid] for iid in pool_ids]

    pool_file = CACHE_DIR / "pool_200.json"
    with open(pool_file, "w", encoding="utf-8") as f:
        json.dump(
            [
                {
                    "id": img["id"],
                    "file_name": img["file_name"],
                    "coco_url": img["coco_url"],
                    "flickr_url": img.get("flickr_url", ""),
                    "categories": sorted(list(img_id_to_cats[img["id"]])),
                }
                for img in pool_images
            ],
            f,
            indent=2,
        )
    print(f"Fixed candidate pool of {len(pool_images)} images saved to {pool_file}")
    return pool_images, img_id_to_cats


def download_one(img_info: dict) -> tuple[int, Path, str]:
    """Download a single image if not cached and return (id, path, sha256)."""
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    out_path = IMAGES_DIR / img_info["file_name"]
    if not out_path.exists():
        urllib.request.urlretrieve(img_info["coco_url"], out_path)
    data = out_path.read_bytes()
    sha256 = hashlib.sha256(data).hexdigest()[:16]
    return img_info["id"], out_path, sha256


def download_pool_images(pool_images: list[dict]) -> dict[int, tuple[Path, str]]:
    """Download all 200 pool images concurrently."""
    print(f"Downloading/verifying {len(pool_images)} pool images...")
    results: dict[int, tuple[Path, str]] = {}
    with ThreadPoolExecutor(max_workers=12) as ex:
        futures = [ex.submit(download_one, img) for img in pool_images]
        for fut in as_completed(futures):
            iid, path, sha = fut.result()
            results[iid] = (path, sha)
    print("All pool images ready.")
    return results


def run_baseline(pool_images: list[dict], img_id_to_cats: dict[int, set[str]]) -> list[dict]:
    """
    Baseline: Filter images containing BOTH 'person' and 'umbrella' in COCO metadata,
    then sample K images deterministically with seed=42.
    """
    candidates = [
        img for img in pool_images
        if "person" in img_id_to_cats[img["id"]] and "umbrella" in img_id_to_cats[img["id"]]
    ]
    rng = random.Random(BASELINE_SEED)
    rng.shuffle(candidates)
    print(f"Baseline found {len(candidates)} metadata matches (person & umbrella); taking top {TOP_K}.")
    return candidates[:TOP_K]


def run_clip_search(
    pool_images: list[dict],
    img_paths: dict[int, tuple[Path, str]],
) -> tuple[list[tuple[dict, float]], list[tuple[dict, float]]]:
    """
    Proposed: CLIP ViT-B/32 zero-shot image-text similarity search.
    Returns both (ensemble_top_k, single_prompt_top_k) for ablation comparison.
    """
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Loading CLIP ViT-B/32 on {device}...")
    model, preprocess = clip.load("ViT-B/32", device=device)
    model.eval()

    # Encode all 200 images in batches
    image_features_list = []
    batch_size = 32
    with torch.no_grad():
        for i in range(0, len(pool_images), batch_size):
            batch_imgs = pool_images[i : i + batch_size]
            tensors = torch.stack([
                preprocess(Image.open(img_paths[img["id"]][0]).convert("RGB"))
                for img in batch_imgs
            ]).to(device)
            feats = model.encode_image(tensors)
            feats = feats / feats.norm(dim=-1, keepdim=True)
            image_features_list.append(feats.cpu().numpy())

        E_pool = np.vstack(image_features_list)  # (200, 512)

        # Single prompt embedding
        tokens_single = clip.tokenize([SINGLE_PROMPT]).to(device)
        feat_single = model.encode_text(tokens_single)
        feat_single = (feat_single / feat_single.norm(dim=-1, keepdim=True)).cpu().numpy()[0]

        # Ensemble prompt embedding (mean of L2-normalized prompt embeddings, then re-normalize)
        tokens_ens = clip.tokenize(ENSEMBLE_PROMPTS).to(device)
        feats_ens = model.encode_text(tokens_ens)
        feats_ens = feats_ens / feats_ens.norm(dim=-1, keepdim=True)
        feat_ens = feats_ens.mean(dim=0)
        feat_ens = (feat_ens / feat_ens.norm(dim=-1, keepdim=True)).cpu().numpy()

    scores_single = E_pool @ feat_single
    scores_ens = E_pool @ feat_ens

    order_single = np.argsort(-scores_single)[:TOP_K]
    order_ens = np.argsort(-scores_ens)[:TOP_K]

    top_single = [(pool_images[idx], float(scores_single[idx])) for idx in order_single]
    top_ens = [(pool_images[idx], float(scores_ens[idx])) for idx in order_ens]
    return top_ens, top_single


def make_contact_sheet(items: list[dict], img_paths: dict[int, tuple[Path, str]], out_path: Path, title: str) -> None:
    """Create a 2x5 contact sheet grid with rank and sample_id labels for visual verification."""
    cols, rows = 5, 2
    cell_w, cell_h = 320, 260
    header_h = 44
    canvas = Image.new("RGB", (cols * cell_w, header_h + rows * cell_h), (245, 245, 245))
    draw = ImageDraw.Draw(canvas)
    draw.text((12, 12), title, fill=(20, 20, 20))

    for idx, item in enumerate(items[:10]):
        r, c = divmod(idx, cols)
        x0, y0 = c * cell_w, header_h + r * cell_h
        img_path = img_paths[item["id"]][0]
        im = Image.open(img_path).convert("RGB")
        im.thumbnail((cell_w - 16, cell_h - 44))
        canvas.paste(im, (x0 + 8, y0 + 28))
        sample_id = Path(item["file_name"]).stem
        draw.text((x0 + 8, y0 + 6), f"Rank #{idx + 1} | {sample_id}", fill=(0, 70, 160))

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)
    print(f"Saved contact sheet: {out_path}")


def main() -> None:
    coco_data = ensure_annotations()
    pool_images, img_id_to_cats = build_candidate_pool(coco_data)
    img_paths = download_pool_images(pool_images)

    baseline_top = run_baseline(pool_images, img_id_to_cats)
    proposed_top_with_scores, single_top_with_scores = run_clip_search(pool_images, img_paths)
    proposed_top = [x[0] for x in proposed_top_with_scores]
    single_top = [x[0] for x in single_top_with_scores]

    make_contact_sheet(
        baseline_top,
        img_paths,
        EVIDENCE_DIR / "contact_sheet_baseline.png",
        "BASELINE: Metadata Filter (person & umbrella, seed=42) - Top 10",
    )
    make_contact_sheet(
        proposed_top,
        img_paths,
        EVIDENCE_DIR / "contact_sheet_proposed.png",
        "PROPOSED: CLIP ViT-B/32 Prompt Ensembling - Top 10",
    )
    make_contact_sheet(
        single_top,
        img_paths,
        EVIDENCE_DIR / "contact_sheet_ablation_single.png",
        "ABLATION: CLIP ViT-B/32 Single Prompt - Top 10",
    )

    # Save raw run output for traceability
    run_summary = {
        "pool_size": len(pool_images),
        "baseline": [
            {"rank": i + 1, "sample_id": Path(x["file_name"]).stem, "id": x["id"], "cats": sorted(list(img_id_to_cats[x["id"]]))}
            for i, x in enumerate(baseline_top)
        ],
        "proposed": [
            {"rank": i + 1, "sample_id": Path(x["file_name"]).stem, "id": x["id"], "score": round(s, 4), "cats": sorted(list(img_id_to_cats[x["id"]]))}
            for i, (x, s) in enumerate(proposed_top_with_scores)
        ],
        "ablation_single": [
            {"rank": i + 1, "sample_id": Path(x["file_name"]).stem, "id": x["id"], "score": round(s, 4), "cats": sorted(list(img_id_to_cats[x["id"]]))}
            for i, (x, s) in enumerate(single_top_with_scores)
        ],
    }
    with open(EVIDENCE_DIR / "run_results.json", "w", encoding="utf-8") as f:
        json.dump(run_summary, f, indent=2)

    # Generate draft data_manifest.csv for all unique samples in baseline + proposed
    seen_ids = {}
    for item in baseline_top + proposed_top:
        seen_ids[item["id"]] = item

    manifest_path = BASE_DIR / "data_manifest.csv"
    with open(manifest_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "sample_id", "source_name", "source_url", "source_version", "source_item_id",
            "access_date", "license_ref", "rights_status", "approved_use",
            "rights_checked_on", "rights_checked_by", "share_allowed",
            "transformations", "checksum", "role", "group_id",
        ])
        for iid, item in sorted(seen_ids.items()):
            sid = Path(item["file_name"]).stem
            sha = img_paths[iid][1]
            writer.writerow([
                sid, "COCO-2017", item["coco_url"], "val2017", str(iid),
                "2026-11-30", "COCO-Terms-Flickr", "allowed", "lab",
                "2026-11-30", "NguyenHuuDang", "yes",
                "none", sha, "pool", f"coco-{sid}",
            ])

    # Generate template evidence/selected.csv (verified left blank or pending visual check)
    selected_path = EVIDENCE_DIR / "selected.csv"
    with open(selected_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["method", "rank", "sample_id", "verified", "reference"])
        for i, item in enumerate(baseline_top):
            writer.writerow(["baseline", i + 1, Path(item["file_name"]).stem, "PENDING", "evidence/contact_sheet_baseline.png"])
        for i, item in enumerate(proposed_top):
            writer.writerow(["proposed", i + 1, Path(item["file_name"]).stem, "PENDING", "evidence/contact_sheet_proposed.png"])

    print("Done! Contact sheets and draft CSVs generated. Please visually verify selected.csv.")


if __name__ == "__main__":
    main()
