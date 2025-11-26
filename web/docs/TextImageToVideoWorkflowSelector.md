# Text Image To Video Workflow Selector

This node selects and loads a text+image-to-video workflow from a predefined directory, allowing you to combine prompts and an input image with workflow templates for video generation.

## Overview

The `TextImageToVideoWorkflowSelector` node enables you to select a workflow JSON file from your workflows directory and combine it with positive and negative prompts along with an input image. This is useful for managing multiple image-to-video workflow templates and quickly switching between them.

## Parameters

- **positive_prompt** (STRING): The positive prompt describing what you want to generate in the video. Supports multiline text.
- **negative_prompt** (STRING): The negative prompt describing what you want to avoid in the video generation. Supports multiline text.
- **image** (IMAGE): The input image that will be used as a base or starting frame for video generation.
- **workflow** (SELECT): A dropdown selector listing all available JSON workflow files from the workflows directory.

## Outputs

- **positive_prompt** (STRING): Returns the input positive prompt unchanged.
- **negative_prompt** (STRING): Returns the input negative prompt unchanged.
- **image** (IMAGE): Returns the input image unchanged.
- **workflow** (STRING): Returns the complete workflow JSON as a formatted string.

## Workflow Directory

The node looks for workflow files in:
- `$COMFY_HOME/workflows/text-image-to-video` (if `COMFY_HOME` environment variable is set)
- `ComfyUI/workflows/text-image-to-video` (fallback)

The directory will be automatically created if it doesn't exist. Only `.json` files are listed in the workflow selector.

## Usage

1. Place your workflow JSON files in the workflows directory (`$COMFY_HOME/workflows/text-image-to-video` or `ComfyUI/workflows/text-image-to-video`).
2. Add the `TextImageToVideoWorkflowSelector` node to your workflow.
3. Connect an input image to the `image` input.
4. Enter your positive and negative prompts for video generation.
5. Select the desired workflow from the dropdown.
6. Connect the outputs to workflow executor nodes or other processing nodes.

## Notes

- Workflow files are automatically sorted alphabetically in the dropdown.
- If no workflow files are found, an empty option will be available.
- The workflow JSON is formatted with proper indentation for readability.
- Errors reading or parsing workflow files will be logged to the console.
- The input image is passed through unchanged, allowing you to use it in downstream nodes.
- Video generation workflows typically require more computational resources than image generation.

