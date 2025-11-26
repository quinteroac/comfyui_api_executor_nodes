# Text To Image Workflow Selector

This node selects and loads a text-to-image workflow from a predefined directory, allowing you to combine prompts with workflow templates.

## Overview

The `TextToImageWorkflowSelector` node enables you to select a workflow JSON file from your workflows directory and combine it with positive and negative prompts. This is useful for managing multiple workflow templates and quickly switching between them.

## Parameters

- **positive_prompt** (STRING): The positive prompt describing what you want to generate. Supports multiline text.
- **negative_prompt** (STRING): The negative prompt describing what you want to avoid in the generation. Supports multiline text.
- **workflow** (SELECT): A dropdown selector listing all available JSON workflow files from the workflows directory.

## Outputs

- **positive_prompt** (STRING): Returns the input positive prompt unchanged.
- **negative_prompt** (STRING): Returns the input negative prompt unchanged.
- **workflow** (STRING): Returns the complete workflow JSON as a formatted string.

## Workflow Directory

The node looks for workflow files in:
- `$COMFY_HOME/workflows/text-to-image` (if `COMFY_HOME` environment variable is set)
- `ComfyUI/workflows/text-to-image` (fallback)

The directory will be automatically created if it doesn't exist. Only `.json` files are listed in the workflow selector.

## Usage

1. Place your workflow JSON files in the workflows directory (`$COMFY_HOME/workflows/text-to-image` or `ComfyUI/workflows/text-to-image`).
2. Add the `TextToImageWorkflowSelector` node to your workflow.
3. Enter your positive and negative prompts.
4. Select the desired workflow from the dropdown.
5. Connect the outputs to workflow executor nodes or other processing nodes.

## Notes

- Workflow files are automatically sorted alphabetically in the dropdown.
- If no workflow files are found, an empty option will be available.
- The workflow JSON is formatted with proper indentation for readability.
- Errors reading or parsing workflow files will be logged to the console.

