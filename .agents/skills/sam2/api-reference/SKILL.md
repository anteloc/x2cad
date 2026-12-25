---
name: api-reference
description: Signatures, parameters, tensor shapes and return values of Sam2Model (forward, get_image_features), Sam2Processor (__call__, post_process_masks), Sam2ImageProcessor, Sam2VisionModel, Sam2HieraDetModel and the Sam2*Config classes. Use when looking up an argument, default, output field or config value.
---

# SAM2 API reference

The arguments, shapes and outputs you need most. The source docs below have every parameter.

Shapes use `B` for images, `N` for objects (or boxes) per image, `P` for points per object and
`M` for masks per object: 3 with `multimask_output=True`, else 1.

## Sam2Processor

```python
Sam2Processor(image_processor, target_size: int | None = None, point_pad_value: int = -10, **kwargs)
```

Get it with `Sam2Processor.from_pretrained(checkpoint)`.

### `processor(...)`

| Argument | Type | Notes |
| --- | --- | --- |
| `images` | PIL image, array, tensor, or a list of them | Pixels from 0 to 255. For 0 to 1, pass `do_rescale=False` |
| `input_points` | 4-level list or tensor | Image, object, point, `[x, y]` |
| `input_labels` | 3-level list or tensor | Image, object, point |
| `input_boxes` | 3-level list or tensor | Image, box, `[x1, y1, x2, y2]` |
| `original_sizes` | `(height, width)` per image | Required when `images` is not given |
| `segmentation_maps` | images | Processed into `labels` |
| `return_tensors` | `"pt"` or `"np"` | Use `"pt"` for the model |

Returns a `BatchEncoding` with `pixel_values`, `original_sizes`, and whichever of `input_points`,
`input_labels`, `input_boxes` and `labels` you gave. It has `.to(device)`.

### `processor.post_process_masks(...)`

```python
post_process_masks(masks, original_sizes, mask_threshold = 0.0, binarize = True, max_hole_area = 0.0,
                   max_sprinkle_area = 0.0, apply_non_overlapping_constraints = False, **kwargs)
```

Scales the masks up to each original size. Returns a list with one tensor `(N, M, height, width)`
per image.

| Argument | Notes |
| --- | --- |
| `masks` | `outputs.pred_masks.cpu()` |
| `original_sizes` | `inputs["original_sizes"]`, as `(height, width)` |
| `mask_threshold` | Scores above it are in the mask. Raise it for tighter masks |
| `binarize` | `False` returns the scores as floats, for smooth outlines |
| `apply_non_overlapping_constraints` | Whether to keep masks from overlapping |
| `max_hole_area`, `max_sprinkle_area` | No effect in 5.27.1 (**Checked**) |

## Sam2Model

Get it with `Sam2Model.from_pretrained(checkpoint)`. `Sam2Model(config)` has **random weights**.

### `model(...)`

| Argument | Shape | Notes |
| --- | --- | --- |
| `pixel_values` | `(B, 3, 1024, 1024)` | Either this or `image_embeddings`, not both |
| `input_points` | `(B, N, P, 2)` | From the processor, already scaled |
| `input_labels` | `(B, N, P)` | `1` object, `0` not the object, `-1` background, `-10` padding |
| `input_boxes` | `(B, N, 4)` | From the processor, already scaled |
| `input_masks` | `(B, 1, 256, 256)` | From an earlier `pred_masks`. Other sizes are resized (**Checked**) |
| `image_embeddings` | list of feature maps | From `outputs.image_embeddings` or `get_image_embeddings` |
| `multimask_output` | `bool = True` | 3 masks per object, or the best one |
| `attention_similarity`, `target_embedding` | tensors | Only for personalization, as in [PerSAM](https://huggingface.co/papers/2305.03048) |

Call `model(...)`, not `model.forward(...)`, which skips the hooks.

Returns a `Sam2ImageSegmentationOutput`:

| Field | Shape | Meaning |
| --- | --- | --- |
| `pred_masks` | `(B, N, M, 256, 256)` | Low-resolution scores, above 0 in the object |
| `iou_scores` | `(B, N, M)` | Estimated fit of each mask |
| `object_score_logits` | `(B, N, 1)` | Whether an object is present |
| `image_embeddings` | feature maps | Reuse them for more prompts |
| `vision_hidden_states` | tuple | Only with `output_hidden_states=True` |
| `vision_attentions`, `mask_decoder_attentions` | tuples | Only with `output_attentions=True` |

### Encoding only

| Method | Returns |
| --- | --- |
| `get_image_embeddings(pixel_values)` | What `image_embeddings` takes. The docs name it without a section of its own |
| `get_image_features(pixel_values)` | `Sam2VisionEncoderOutput` with `fpn_hidden_states` and `fpn_position_encoding`, for work on the features themselves |

## Sam2ImageProcessor

The image half of `Sam2Processor`, which calls it for you. Defaults: resize to 1024 × 1024 without
keeping the proportions, rescale by 1/255, normalize with mean `[0.485, 0.456, 0.406]` and std
`[0.229, 0.224, 0.225]`.

## Vision models and configs

You need these only to build or change an architecture, not to use a checkpoint.

| Class | What it holds |
| --- | --- |
| `Sam2VisionModel` | The vision model, without any head on top |
| `Sam2HieraDetModel` | The Hiera backbone |
| `Sam2Config` | `vision_config`, `prompt_encoder_config`, `mask_decoder_config`, `initializer_range` |
| `Sam2VisionConfig` | `backbone_config`, and the feature pyramid (`fpn_*`, `num_feature_levels=3`) |
| `Sam2HieraDetConfig` | `hidden_size=96`, `blocks_per_stage=[1, 2, 7, 2]`, `embed_dim_per_stage=[96, 192, 384, 768]`, ... |
| `Sam2PromptEncoderConfig` | `hidden_size=256`, `image_size=1024`, `patch_size=16`, ... |
| `Sam2MaskDecoderConfig` | `hidden_size=256`, `num_multimask_outputs=3`, `iou_head_depth=3`, ... |

The defaults match `facebook/sam2.1-hiera-tiny`. Read a checkpoint's own values from
`model.config`.

## Source docs

Verbatim copies, for details not covered above:

- [model.md](references/model.md)
- [processor.md](references/processor.md)
- [config.md](references/config.md)
