# Mask Everything, and Fine-Tune SAM2

Use this to segment every object in an image with no prompt, or to adapt SAM2 to your own masks. It follows the Transformers task guide `references/docs/source-2-mask_generation.md` (v5.27.0).

## Two modes

- **Prompting mode:** a point or box gives the masks of that object. This is the root workflow.
- **Segment everything:** the model runs a grid of points over the image and returns every mask.
- **Video tracking:** a separate model (SAM2 Video) that this skill doesn't cover.

## Segment everything: the pipeline

```python
from transformers import pipeline
generator = pipeline("mask-generation", model="facebook/sam2.1-hiera-large", device=0)
out = generator(image, points_per_batch=64)        # or a URL
out["masks"], out["scores"]                         # boolean masks, one score each
```

- `device=0` is the first CUDA GPU. On a Mac, pass `device="mps"`.
- `points_per_batch` runs grid points in parallel: faster, but it uses more memory. The guide notes that SAM batches points only, not images.
- `pred_iou_thresh=0.88` (from the guide's example) keeps only confident masks.
- The SAM2 page runs the same pipeline with `facebook/sam2.1-hiera-large` (39 masks on the truck image). The guide uses `facebook/sam2-hiera-base-plus`.
- Masks come back at full image size. Visualize them by overlaying each with low alpha (the guide's matplotlib loop).

## Pitfall: the guide's prompting examples use the original SAM

"Point Prompting" and "Box Prompting" in the guide use `SamModel`/`SamProcessor` with `facebook/sam-vit-base`. That is the first SAM, not SAM2. Its API differs:

- SAM's `processor.image_processor.post_process_masks` needs `original_sizes` **and `reshaped_input_sizes`**. SAM2's `processor.post_process_masks` takes only `original_sizes`.
- The SAM box example nests as `input_boxes=[[[box]]]`. SAM2 uses `[[box]]` per image, as in its fine-tuning code and model page.
- The guide's SAM point example writes `[[[x, y]]]`, three levels. SAM2's examples use four: image → object → point → x, y.

For SAM2 prompting, follow the root guide instead.

## Fine-tuning SAM2.1 ("Fine-tuning for Mask Generation")

The guide fine-tunes `facebook/sam2.1-hiera-small` on `merve/MicroMat-mini`, with box prompts. It needs `datasets`, `monai` (the Dice loss) and `trackio` (logging).

1. **Dataset:** a `torch.utils.data.Dataset` that runs `processor(image, input_boxes=[[bbox]], return_tensors="pt")` per item. It adds the ground-truth mask, binarized with `> 0`, and the original image size.
2. **Collate:** concatenate `pixel_values` and `input_boxes`, and stack `original_sizes`. **Resize the ground-truth masks to 256×256 with nearest-neighbor**, the resolution of `pred_masks`.
3. **Freeze** the parameters whose names start with `vision_encoder` or `prompt_encoder`, so only the **mask decoder** trains.
4. **Optimizer and loss:** `Adam(model.mask_decoder.parameters(), lr=1e-5)` and `monai.losses.DiceCELoss(sigmoid=True, squared_pred=True)`.
5. **Loop:** call the model with `multimask_output=False`, apply `pred_masks.squeeze(1)`, compute the loss against the 256×256 targets, then backpropagate.
6. **Evaluate:** run `processor.post_process_masks(outputs.pred_masks.cpu(), inputs["original_sizes"])` and threshold at 0 for display. The guide reports a clear improvement after 20 epochs (it runs 30).

The dataset's prompts are JSON strings, loaded with `json.loads(...)["bbox"]`. The guide sometimes uses `eval` on them, but `json.loads` is the safe choice.

## Source docs

- `references/docs/source-2-mask_generation.md`
