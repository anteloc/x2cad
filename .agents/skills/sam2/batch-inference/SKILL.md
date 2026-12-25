---
name: batch-inference
description: Segment several images in one forward pass, with one or more objects, points or boxes per image, and handle the padding (label -10) that uneven batches need. Use when passing a list of images to Sam2Processor, or on errors about inconsistent dimensions of points, labels or boxes.
---

# SAM2 on several images at once

Pass lists of images and prompts to segment them in one forward pass. The examples go on from the
parent skill's `model`, `processor` and `device`.

For many prompts on *one* image, see [prompting](../prompting/SKILL.md) instead.

## One object per image

The first level of every prompt is the image, in the same order as `images`:

```python
images = [Image.open(path).convert("RGB") for path in ("truck.jpg", "dog.png")]

input_points = [[[[500, 375]]], [[[770, 200]]]]  # One point for each image
input_labels = [[[1]], [[1]]]

inputs = processor(images=images, input_points=input_points, input_labels=input_labels, return_tensors="pt").to(device)

with torch.no_grad():
    outputs = model(**inputs, multimask_output=False)

all_masks = processor.post_process_masks(outputs.pred_masks.cpu(), inputs["original_sizes"])
```

`all_masks[i]` has the masks of image `i` at its own size, `(object, mask, height, width)`. The
images may differ in size.

## Different numbers of objects or points

The processor pads the points and labels:

```python
input_points = [
    [[[500, 375]], [[650, 750]]],  # Truck image: 2 objects with 1 point each
    [[[400, 300]], [[630, 300], [550, 300]]],  # Groceries image: 1 point, then 2 points
]
input_labels = [
    [[1], [1]],
    [[1], [1, 1]],
]
```

**Drop the padded objects.** With 2 objects in one image and 1 in the other, *both* get 2 masks,
and the extra one is junk with a high score (**Checked**). Keep only the objects you asked for:

```python
all_masks = [masks[: len(objects)] for masks, objects in zip(all_masks, input_points)]
```

## Boxes

Every image needs the **same number** of boxes, because boxes cannot be padded:

```python
input_boxes = [
    [[75, 275, 1725, 850], [425, 600, 700, 875]],  # Truck image: 2 boxes
    [[450, 170, 520, 350], [350, 190, 450, 350]],  # Groceries image: 2 boxes
]

inputs = processor(images=images, input_boxes=input_boxes, return_tensors="pt").to(device)

with torch.no_grad():
    outputs = model(**inputs, multimask_output=False)
```

If the numbers differ, run the images one at a time, or group those with equal numbers.

## Errors

| Message | Fix |
| --- | --- |
| `Input boxes have inconsistent dimensions that would require padding` | Give every image the same number of boxes |
| `Input points and labels have inconsistent dimensions` | Nest the labels like the points, one per point |
| Out of memory | Send fewer images per call |

## Source docs

Verbatim copies, for details not covered above:

- [batch-inference.md](references/batch-inference.md)
