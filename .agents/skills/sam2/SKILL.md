---
name: sam2
description: 'Segment images with SAM 2 / SAM 2.1 (Segment Anything Model 2) in Hugging Face Transformers: turn points, boxes or earlier masks into pixel masks of any object, or mask everything in an image. Covers Sam2Model, Sam2Processor, post_process_masks, pred_masks, iou_scores, multimask_output, the mask-generation pipeline and the facebook/sam2.1-hiera-* checkpoints. Use when writing, fixing or reviewing Python code that imports Sam2Model or Sam2Processor, or when asked to segment, cut out, mask or outline objects in photos with SAM.'
---

# SAM2 in Transformers

SAM 2 (Segment Anything Model 2) turns a prompt on an image into a pixel mask. The prompt is a
point, a box or an earlier mask. It finds *the thing you point at*: it has no class names and no
text prompts. This skill covers images. For tracking objects in video, use `Sam2VideoModel`:
<https://huggingface.co/docs/transformers/v5.27.0/en/model_doc/sam2_video.md>.

Written from the Transformers v5.27.0 docs. Lines marked **Checked** are not in the docs, or
correct them: they come from running transformers 5.27.1 with `facebook/sam2.1-hiera-small`.

## Install

```bash
pip install transformers torch torchvision pillow
```

Checkpoints download from the Hugging Face Hub on first use. The docs name
`facebook/sam2.1-hiera-tiny` and `facebook/sam2.1-hiera-large`. `-small` works the same way.

## The pattern

Every task has the same four steps: load, process, run, post-process.

```python
import torch
from PIL import Image
from transformers import Sam2Model, Sam2Processor

checkpoint = "facebook/sam2.1-hiera-large"
device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
model = Sam2Model.from_pretrained(checkpoint).to(device).eval()
processor = Sam2Processor.from_pretrained(checkpoint)

image = Image.open("truck.jpg").convert("RGB")
inputs = processor(images=image, input_boxes=[[[75, 275, 1725, 850]]], return_tensors="pt").to(device)

with torch.no_grad():
    outputs = model(**inputs, multimask_output=False)

masks = processor.post_process_masks(outputs.pred_masks.cpu(), inputs["original_sizes"])[0]
mask = masks[0, 0].numpy()  # Booleans, (height, width) of the photo: object 0, mask 0.
score = outputs.iou_scores[0, 0, 0].item()  # The model's own estimate of the fit, up to 1.
```

Load the model once and reuse it.

## Conventions

- **Coordinates** are pixels of the original image, `x` (across) then `y` (down), from the top
  left. The processor scales them to the 1024 × 1024 input. Never scale them yourself.
- **Sizes** are the other way round: `original_sizes` holds `(height, width)`.
- **Prompts are nested lists**, always with the image level first, even for one image:

  | Argument | Levels | One image, one object |
  | --- | --- | --- |
  | `input_points` | image, object, point, `[x, y]` | `[[[[500, 375]]]]` |
  | `input_labels` | image, object, point | `[[[1]]]` |
  | `input_boxes` | image, box, `[x_min, y_min, x_max, y_max]` | `[[[75, 275, 1725, 850]]]` |

- **Labels:** `1` is on the object, `0` is not on the object.
- **`multimask_output`:** `True` (the default) gives 3 candidate masks per object, for prompts
  that could mean several things, such as one click. `False` gives the single best one.
- **`outputs.pred_masks`** are low-resolution scores, `(image, object, mask, 256, 256)`. Always
  pass them through `post_process_masks`, which returns a list with one boolean tensor
  `(object, mask, height, width)` per image.

## Mask everything in an image

Without prompts, use the `mask-generation` pipeline:

```python
from transformers import pipeline

generator = pipeline("mask-generation", model="facebook/sam2.1-hiera-large", device=0)
outputs = generator("truck.jpg", points_per_batch=64)

len(outputs["masks"])  # Number of masks generated
```

`outputs["masks"]` and `outputs["scores"]` have one entry per object found. On a Mac, pass
`device="mps"`.

It needs a lot of memory on large photos, because it scales 3 masks per point up to the full image,
for all the points of a batch at once. With 64 points per batch on a 2250 × 1500 photo, a 16 GB
Mac stalled. Shrink the photo first, or lower `points_per_batch` (**Checked**).

## Pitfalls

All **Checked**:

- **The 3 masks are not sorted by score**, although a comment in the docs says so. Pick with
  `iou_scores.argmax`, never by taking index 0.
- **Name the classes `Sam2Model` and `Sam2Processor`.** For the `facebook/sam2.1-*` checkpoints,
  `AutoModel` and `AutoProcessor` load the video classes instead.
- **"You are using a model of type `sam2_video` to instantiate a model of type `sam2`"** is
  expected: the checkpoints hold both. Ignore it.
- **`device_map="auto"`**, used all over the docs, needs the `accelerate` package. `.to(device)`
  does not.
- **`max_hole_area` and `max_sprinkle_area` do nothing** in `post_process_masks`, although it
  accepts them. Remove holes and specks yourself, for example with `scipy.ndimage` or OpenCV.
- **A high score does not mean the right object.** A click on empty background returns the
  background, with a score of 0.99. Look at the mask before using it.

## Coding Golden Rules (MANDATORY)

Always honour these when writing code:

- **KISS:** do **NOT** write **overcomplicated** code!
- **Principle of Least Surprise:** do **NOT** surprise other code readers!
- Make code **intuitive:**
    - So **familiar** it's easy to **learn**.
    - So **simple** it's easy to **understand**.
    - So **idiomatic** it's easy to **read and write**.
    - So **self-explanatory** that **code documentation** is mostly **code itself**.
    - So **lean** there is **just what's needed**, no more no less.
- **Add code comments** for other agents to follow:
    - **ONLY** when strictly required, i.e. when code itself would't be enough.
    - **Helpful** for **understanding the codebase.**
    - **Useful** to resume work by other agents.
    - **Same intuitiveness principles** as for code.

## Subskills

Read the one that matches your task:

- [prompting](prompting/SKILL.md): Segment chosen objects in one image: positive and negative points, bounding boxes, a box with points, several objects at once, picking the best of 3 masks, refining with a previous mask (input_masks), and encoding an image once for many prompts (image_embeddings). Use when building input_points, input_labels or input_boxes, when a mask is wrong or covers too much, or on errors about nesting levels.
- [batch-inference](batch-inference/SKILL.md): Segment several images in one forward pass, with one or more objects, points or boxes per image, and handle the padding (label -10) that uneven batches need. Use when passing a list of images to Sam2Processor, or on errors about inconsistent dimensions of points, labels or boxes.
- [api-reference](api-reference/SKILL.md): Signatures, parameters, tensor shapes and return values of Sam2Model (forward, get_image_features), Sam2Processor (__call__, post_process_masks), Sam2ImageProcessor, Sam2VisionModel, Sam2HieraDetModel and the Sam2*Config classes. Use when looking up an argument, default, output field or config value.

## Source docs

Verbatim copies, for details not covered above:

- [index.md](references/index.md)
- [mask-generation.md](references/mask-generation.md)
