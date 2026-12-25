---
name: prompting
description: 'Segment chosen objects in one image: positive and negative points, bounding boxes, a box with points, several objects at once, picking the best of 3 masks, refining with a previous mask (input_masks), and encoding an image once for many prompts (image_embeddings). Use when building input_points, input_labels or input_boxes, when a mask is wrong or covers too much, or on errors about nesting levels.'
---

# Prompting SAM2 on one image

Point at objects in one image and get a mask for each. The examples go on from the parent skill's
`model`, `processor`, `image` and `device`. After each one, get the masks the same way:

```python
masks = processor.post_process_masks(outputs.pred_masks.cpu(), inputs["original_sizes"])[0]
```

## Which prompt

| You know | Use | `multimask_output` |
| --- | --- | --- |
| Where the object starts and ends | A box: the least ambiguous prompt | `False` |
| One spot on the object | One point, then pick the best mask | `True` |
| Which spots the mask got wrong | More points, labelled `1` or `0` | `False` |
| The box, but it also holds other things | The box and points together | `False` |

## Box

```python
input_boxes = [[[75, 275, 1725, 850]]]  # [x_min, y_min, x_max, y_max]

inputs = processor(images=image, input_boxes=input_boxes, return_tensors="pt").to(device)

with torch.no_grad():
    outputs = model(**inputs, multimask_output=False)
```

## One point, and the best of its masks

One click can mean the wheel, the car or both, so ask for 3 masks and keep the best:

```python
input_points = [[[[500, 375]]]]
input_labels = [[[1]]]

inputs = processor(images=image, input_points=input_points, input_labels=input_labels, return_tensors="pt").to(device)

with torch.no_grad():
    outputs = model(**inputs)

masks = processor.post_process_masks(outputs.pred_masks.cpu(), inputs["original_sizes"])[0]
best = outputs.iou_scores[0].argmax(dim=-1).cpu()  # One index per object.
chosen = masks[torch.arange(len(masks)), best]  # (object, height, width)
```

## Several points

Put all the points of one object in the same list, each with its label:

```python
input_points = [[[[500, 375], [1125, 625]]]]
input_labels = [[[1, 1]]]  # Use 0 for a point that must stay out of the mask.
```

## Box and points together

Give one list of points per box, in the same order (**Checked**):

```python
input_boxes = [[[75, 275, 1725, 850]]]
input_points = [[[[500, 375], [1125, 625]]]]
input_labels = [[[1, 0]]]

inputs = processor(
    images=image, input_boxes=input_boxes, input_points=input_points, input_labels=input_labels, return_tensors="pt"
).to(device)
```

## Several objects

Add one entry per object at the object level. Each one gets its own mask:

```python
input_points = [[[[500, 375]], [[650, 750]]]]  # Two objects, one point each.
input_labels = [[[1], [1]]]

inputs = processor(images=image, input_points=input_points, input_labels=input_labels, return_tensors="pt").to(device)

with torch.no_grad():
    outputs = model(**inputs, multimask_output=False)

masks = processor.post_process_masks(outputs.pred_masks.cpu(), inputs["original_sizes"])[0]
masks.shape[0]  # 2: masks[0, 0] is the first object, masks[1, 0] the second.
```

For several boxes: `input_boxes = [[[75, 275, 1725, 850], [425, 600, 700, 875]]]`.

## Refine a mask with more points

Pass the low-resolution mask back as `input_masks`, with the new points. Reuse
`image_embeddings` so that the image is not encoded again, and give the processor
`original_sizes` in place of the image:

```python
input_points = [[[[500, 375]]]]
input_labels = [[[1]]]
inputs = processor(images=image, input_points=input_points, input_labels=input_labels, return_tensors="pt").to(device)

with torch.no_grad():
    outputs = model(**inputs)

# Use the best mask as input for refinement
mask_input = outputs.pred_masks[:, :, torch.argmax(outputs.iou_scores.squeeze())]

# Add additional points with the mask input
refined_inputs = processor(
    input_points=[[[[500, 375], [450, 300]]]],
    input_labels=[[[1, 1]]],
    original_sizes=inputs["original_sizes"],
    return_tensors="pt",
).to(device)

with torch.no_grad():
    refined_outputs = model(
        **refined_inputs,
        input_masks=mask_input,
        image_embeddings=outputs.image_embeddings,
        multimask_output=False,
    )

masks = processor.post_process_masks(refined_outputs.pred_masks.cpu(), inputs["original_sizes"])[0]
```

Refine **one object per call**: `input_masks` with two objects fails (**Checked**).

## Many prompts on one image

Encoding the image is the slow part. Do it once, then prompt as often as you like (**Checked**):

```python
encoded = processor(images=image, return_tensors="pt").to(device)

with torch.no_grad():
    embeddings = model.get_image_embeddings(encoded["pixel_values"])


def segment(box):
    prompt = processor(input_boxes=[[box]], original_sizes=encoded["original_sizes"], return_tensors="pt").to(device)
    with torch.no_grad():
        outputs = model(**prompt, image_embeddings=embeddings, multimask_output=False)
    return processor.post_process_masks(outputs.pred_masks.cpu(), encoded["original_sizes"])[0][0, 0]
```

Do not use `get_image_features` for this: it returns the raw features, in another shape.

## Errors

| Message | Fix |
| --- | --- |
| `Input points must be a nested list with 4 levels` | Add the missing level: `[[[[x, y]]]]`. The example under `Sam2Model.forward` in the docs has only 3 levels, and fails |
| `Input points and labels have inconsistent dimensions` | Give each point one label, nested the same way |
| `You should provide as many bounding boxes as input points per box` | Give each box its own list of points |
| `Exactly one of pixel_values or image_embeddings must be provided` | With `image_embeddings`, call the processor without `images` |
| `Either images or original_sizes must be provided` | Without `images`, pass `original_sizes` |

## When the mask is wrong

1. Draw the prompt and the mask over the image, and look. Swapped `x` and `y` is a common cause.
2. If the mask covers too much, use a box, or add points with label `0` on the extra area.
3. If it misses a part, add a point with label `1` there.
4. If a small object comes out coarse, crop the image around it and segment the crop: the mask is
   only 256 × 256 for the whole input. Shift the coordinates by the crop's corner.

## Source docs

Verbatim copies, for details not covered above:

- [image-segmentation.md](references/image-segmentation.md)
- [previous-masks.md](references/previous-masks.md)
