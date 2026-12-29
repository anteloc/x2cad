---
name: sam2
description: 'Segment images with SAM 2 / SAM 2.1 (Segment Anything Model 2) in Hugging Face Transformers 5.27: turn points, boxes or earlier masks into pixel masks of any object, mask everything in an image with the mask-generation pipeline, or fine-tune SAM2 on your own masks. Covers Sam2Model, Sam2Processor, Sam2ImageProcessor, post_process_masks, pred_masks, iou_scores, multimask_output, batching images, objects and points, the Sam2 config classes and the facebook/sam2.1-hiera-* checkpoints. Use when writing, fixing or reviewing Python code that imports Sam2Model or Sam2Processor, or when asked to segment, cut out, mask or outline objects in photos with SAM.'
---

# SAM 2 in Hugging Face Transformers

SAM 2 (Segment Anything Model 2) turns a **prompt** on an image (points, a box or an earlier mask) into pixel masks of the object you point at. This skill follows the Transformers **v5.27.0** docs, which match the project's transformers 5.27.1. The full model page, with every class signature, is [the SAM2 page](references/docs/source-1-sam2.md). To mask *everything* in an image, or to fine-tune, see the mask-generation topic.

## Quickstart: one click

```python
import torch
from PIL import Image
from transformers import Sam2Model, Sam2Processor

device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
model = Sam2Model.from_pretrained("facebook/sam2.1-hiera-large").to(device)
processor = Sam2Processor.from_pretrained("facebook/sam2.1-hiera-large")

image = Image.open("photo.jpg").convert("RGB")
inputs = processor(images=image, input_points=[[[[500, 375]]]], input_labels=[[[1]]],
                   return_tensors="pt").to(model.device)
with torch.no_grad():
    outputs = model(**inputs)
masks = processor.post_process_masks(outputs.pred_masks.cpu(), inputs["original_sizes"])[0]
# masks: (objects, 3 candidates, H, W) binary masks; pick a candidate with outputs.iou_scores
```

The checkpoints are `facebook/sam2.1-hiera-*` (the examples use `-large`). The docs load the model with `device_map="auto"`, which needs the `accelerate` package. x2cad doesn't install it, so use `.to(device)` as above.

## Prompt shapes: the main source of bugs

| Prompt | Nesting | Example |
|---|---|---|
| `input_points` | image → object → point → (x, y) | `[[[[500, 375]]]]` is one image, one object, one point |
| `input_labels` | image → object → label per point | `[[[1]]]` |
| `input_boxes` | image → box → `[x_min, y_min, x_max, y_max]` | `[[[75, 275, 1725, 850]]]` |
| `input_masks` | a tensor of earlier logits | `outputs.pred_masks[:, :, best]` |

- **Coordinates are pixels of the original image.** The processor rescales them to the model's 1024×1024 input.
- The forward docstring calls x "vertical" and y "horizontal", but the examples use ordinary x (column) and y (row). Follow the examples.
- **Labels:** 1 = on the object (positive), 0 = not on it (negative). The docstring adds −1 (background) and −10 (padding, which the processor adds for ragged batches). Never write −10 yourself.
- **One object with several points** goes in *one* inner list (`[[[[x1, y1], [x2, y2]]]]`). **Several objects** each get their own list (`[[[[x1, y1]], [[x2, y2]]]]`).
- Objects and points per object may differ between images. The processor pads them.
- The forward example under `Sam2Model` passes `input_points=[[[400, 650]]]`, with only three levels. The usage examples consistently use four.

## Outputs and post-processing

- `pred_masks`: **low-resolution logits**, shaped (images, objects, masks, h, w). Always pass them through `processor.post_process_masks(masks, inputs["original_sizes"])` to get full-size boolean masks, one tensor per image.
- `iou_scores`: (images, objects, masks), the predicted quality of each candidate. `object_score_logits`: whether an object is present. `image_embeddings`: reusable features.
- **`multimask_output`** (default: 3 candidates per prompt) suits ambiguous single clicks; pick the best by `iou_scores`. Pass `multimask_output=False` for one mask per object, as the batched examples do.
- `post_process_masks(masks, original_sizes, mask_threshold=0.0, binarize=True, max_hole_area=0.0, max_sprinkle_area=0.0, apply_non_overlapping_constraints=False)`. Set `binarize=False` to keep logits. The docs say `max_hole_area` fills holes and `max_sprinkle_area` removes specks, but see below.

## Refining and reusing

- **Refine with an earlier mask:** pass the best candidate as `input_masks`, plus new points. Pass `image_embeddings=outputs.image_embeddings` and `original_sizes=` to the processor instead of the image, so the image encoder doesn't run again. The full example is "Using Previous Masks as Input" on the SAM2 page.
- **Embed once, prompt many times:** `model.get_image_features(pixel_values)` returns the vision features. The `image_embeddings` docstring mentions a `get_image_embeddings` method, which the API section doesn't list. The page doesn't show feeding features back in, so reusing `outputs.image_embeddings` as above is the documented path.
- **Batching:** pass lists of images with matching prompt lists. The four patterns (batched images, objects per image, images × objects × points, boxes) are under "Batch Inference".

## Where things are on the SAM2 page

- **Usage example:** pipeline, single point, multiple points, box, multiple objects, batching, previous masks.
- **Sam2Processor:** `__call__` (images, `input_points`, `input_labels`, `input_boxes`, `original_sizes`, `return_tensors`) and `post_process_masks`. Its `point_pad_value` is −10.
- **Sam2ImageProcessor:** resizes to 1024×1024, rescales by 1/255, normalizes with ImageNet mean and std, and has optional padding and `mask_size` for segmentation maps.
- **Sam2Model:** `forward` (also `attention_similarity` and `target_embedding` for PerSAM-style personalization) and `get_image_features`.
- **Sam2Config** with `Sam2VisionConfig`, `Sam2HieraDetConfig`, `Sam2PromptEncoderConfig` and `Sam2MaskDecoderConfig`, plus `Sam2HieraDetModel` and `Sam2VisionModel` for the backbone alone.

## Checked on this machine (transformers 5.27.1), not in the docs

These come from runs in this project, and the old version of this skill recorded them.

- **The 3 candidate masks are not sorted by score**, although a docs comment says they are. Pick with `iou_scores.argmax()`, never index 0.
- **Use `Sam2Model` and `Sam2Processor` by name.** For the `facebook/sam2.1-*` checkpoints, `AutoModel` and `AutoProcessor` load the video classes.
- The warning "You are using a model of type `sam2_video` to instantiate a model of type `sam2`" is expected, because the checkpoints hold both.
- **`max_hole_area` and `max_sprinkle_area` do nothing.** Clean masks yourself, for example with `scipy.ndimage` or OpenCV.
- **A high score doesn't mean the right object.** A click on empty background returns the background with a score of 0.99, so look at the mask.
- The `mask-generation` pipeline needs a lot of memory on large photos. With 64 points per batch on a 2250 × 1500 photo, a 16 GB Mac stalled. Shrink the photo or lower `points_per_batch`.

[Documentation](https://huggingface.co/docs/transformers/v5.27.0/en/model_doc/sam2.md) · [Documentation](https://huggingface.co/docs/transformers/v5.27.0/tasks/mask_generation.md)

## Topics

- [mask-generation-and-fine-tuning](references/mask-generation-and-fine-tuning.md) — Mask everything with the mask-generation pipeline, prompt the original SAM for comparison, and fine-tune SAM2 on a dataset of images, boxes and masks. · [mask_generation](references/docs/source-2-mask_generation.md)

## Source docs

- [sam2](references/docs/source-1-sam2.md)

Use the numbered contents in long documents to read one section.
