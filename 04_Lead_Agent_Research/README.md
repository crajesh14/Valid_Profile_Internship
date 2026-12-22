# Lead Agent research · AI content generation

Valid Profile internship · 22 December 2026 · Rajesh and Praneet

This study explores three steps in a recruitment content workflow. Can a text prompt produce a suitable office portrait? Can a video model animate that portrait while preserving its appearance? Can a clipping tool turn a presentation into short videos that are readable on a phone?

The [combined research report](04_Research_Report/Lead_Agent_Research_Review_v2.pdf) includes sample images, video frames and export checks.

## Findings

| Experiment | Evidence | Recommendation |
| --- | --- | --- |
| Text to image | Four distinct 1024 × 1024 portraits. Rajesh reported 8 seconds for FLUX.1 Schnell and 10 seconds for Z-Image Turbo. | Try FLUX first when clothing and lighting matter. Check hand positions and repeat timing tests. |
| Text to video | A 704 × 512 office scene with limited typing motion. | Use text prompts to explore a scene. |
| Image to video | A 768 × 768 clip preserved the glasses, shirt and setting of the source portrait. | Start with an approved portrait when appearance matters. |
| YouTube to Shorts | OpusClip processed a 4 min 56 s presentation in over 2 minutes. It used 4 credits and produced six previews lasting 33–56 seconds. | Review caption accuracy and slide readability before sharing. |

Both video generation samples contain 57 frames at 30 fps. Each plays for 1.90 seconds. Generation times were not recorded separately. The video workflow used the LTX Video Fast demo according to the test sequence. The files alone do not identify the model.

## Export check

The third OpusClip export measured 33.28 seconds at 1080 × 1920, 25 fps, with stereo audio. The white captions were difficult to read on pale slides. At about 24 seconds, the caption differed from the organisation name on the slide. Listen to the quiet passage from 9.47 to 14.15 seconds before deciding whether to trim it. Only this export was inspected in detail.

## Repeat the tests

1. Generate a baseline portrait with “An Indian software engineer working on a laptop in a modern office.”
2. Repeat with the same detailed prompt on each model. Record resolution, settings, queue time and total wait. Compare clothing, light, background, hand positions and overall realism.
3. Generate a typing scene with text alone, then animate the approved portrait. Compare the opening, middle and final frames for changes in appearance.
4. Clip the same presentation into vertical segments of 30–60 seconds. Compare selected moments, subtitles, credit use and exported resolution.

**Reusable prompt** — [Subject] performing [action] in [setting], wearing [clothing]. Include [required objects]. Use [lighting], [camera angle] and [visual style].

## Open checks

- Confirm the second portrait pair’s model attribution. Timing figures are individual observations. Hosted queues can affect results.
- Repeat the recruitment poster test. The submitted poster file duplicated an existing portrait.
- Retry WAN 2.1 after the ZeroGPU quota resets and compare another clipping tool using the same input.

## Tools and credits

- [FLUX.1 Schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell) and [Z-Image Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo)
- [LTX Video Fast](https://huggingface.co/spaces/Lightricks/ltx-video-distilled), [WAN 2.1 Fast](https://huggingface.co/spaces/multimodalart/wan2-1-fast) and [ZeroGPU usage limits](https://huggingface.co/docs/hub/spaces-zerogpu)
- [OpusClip plans](https://www.opus.pro/pricing)
- Source video by Wikimedia UK, [WikiWomen: an Erasmus+ Programme for minority languages](https://www.youtube.com/watch?v=Q-Uzj_QFJo0), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The excerpt was shortened, reframed vertically and given a headline and captions.
