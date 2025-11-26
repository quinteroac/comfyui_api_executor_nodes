# Experimental Nodes for ComfyUI

This nodes enable execution of ComfyUI workflows via API on either local or remote backends. This allows you to simplify your workflow or run specific parts of the pipeline on remote servers, for example, using serverless platforms like Modal or RunPod.

## Installation

1. Clone or download this repository into your ComfyUI `custom_nodes` directory:
   ```
   ComfyUI/custom_nodes/Experimental_Nodes/
   ```

2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Requirements

- `moviepy>=1.0.3` - For video frame extraction
- `requests>=2.28.0` - For HTTP requests to ComfyUI API

## Node Categories

The nodes are organized into the following categories:

### Executor Nodes (`executor_nodes/`)

Nodes that execute workflows via the ComfyUI API:

- **SimpleWorkflowAPIExecutor** - Executes workflows via API without waiting for a response. Returns a job ID.
- **WorkflowAPIExecutor** - Executes workflows via API with support for multiple connections to inputs (text, int, image, video). Returns a prompt ID.
- **RemoteWorkflowAPIExecutor** - Executes workflows on a remote ComfyUI backend and retrieves the complete response. Returns response data of type `Any`.

### Selector Nodes (`selector_nodes/`)

Nodes that select and load workflows:

- **TextToImageWorkflowSelector** - Selects a text-to-image workflow from JSON files in `$COMFY_HOME/workflows/text-to-image` directory. Returns the selected workflow JSON along with positive and negative prompts.

### Input Nodes (`input_nodes/`)

Nodes that provide input handling and pairing:

- **SimpleText** - Simple text pass-through node with multiline support.
- **TextInputPair**, **IntInputPair**, **ImageInputPair**, **VideoInputPair** - Helper nodes that output `[value, jq_field]` pairs for workflow execution.
- **TextInputCombiner**, **IntInputCombiner**, **ImageInputCombiner**, **VideoInputCombiner** - Helper nodes that combine multiple input pairs.

### Output Nodes (`output_nodes/`)

Nodes that handle output processing:

- **AnyTo** - Converts an `Any` type input to specific types (image, video). When processing videos, automatically extracts all frames and sends them to the image output. Saves images and videos to ComfyUI's `output` directory.

## Usage Examples

### Executing a Simple Workflow

1. Use `SimpleWorkflowAPIExecutor` to send a workflow JSON to the ComfyUI backend.
2. The workflow will be queued and executed without waiting for completion.
3. The node returns a job ID that can be used to track the workflow.

### Executing a Workflow with Multiple Inputs

1. Use `TextInputPair`, `IntInputPair`, `ImageInputPair`, or `VideoInputPair` to create input pairs with JQ field paths.
2. Connect multiple pairs to `WorkflowAPIExecutor` inputs.
3. The executor will inject all inputs into the workflow using JQ notation paths.

### Executing a Remote Workflow

1. Use `RemoteWorkflowAPIExecutor` with a remote API URL.
2. Provide inputs using the same pairing system as `WorkflowAPIExecutor`.
3. The node will poll the remote backend until completion and return the full response.

### Converting Remote Workflow Response to Images

1. Connect `RemoteWorkflowAPIExecutor` output to `AnyTo` node.
2. Select output type (image or video).
3. For videos, all frames will be automatically extracted and sent to the image output.
4. Images and videos are automatically saved to ComfyUI's `output` directory.

### Selecting a Workflow

1. Use `TextToImageWorkflowSelector` to select a workflow from the workflows directory.
2. Provide positive and negative prompts.
3. The node returns the prompts and the selected workflow JSON.

## Directory Structure

```
Experimental_Nodes/
├── executor_nodes/          # Workflow execution nodes
├── selector_nodes/          # Workflow selection nodes
├── input_nodes/            # Input handling nodes
├── output_nodes/           # Output processing nodes
├── __init__.py             # Main module initialization
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Configuration

### Workflow Directory

The `TextToImageWorkflowSelector` node looks for workflows in:
- `$COMFY_HOME/workflows/text-to-image` (if `COMFY_HOME` environment variable is set)
- `ComfyUI/workflows/text-to-image` (fallback)

### API Base URL

Executor nodes use the following API base URLs:
- Local: `http://127.0.0.1:8188` (default)
- Remote: Configure via `remote_api` input in `RemoteWorkflowAPIExecutor`
- Environment variable: `COMFYUI_API_BASE` (for some nodes)

## Notes

- All executor nodes support JQ notation for specifying field paths in workflows.
- Video processing requires `moviepy` to be installed.
- Output nodes automatically save images and videos to ComfyUI's `output` directory.
- When processing videos with `AnyTo`, all frames are extracted and sent to the image output.

## License

This project is provided as-is for experimental use with ComfyUI.
