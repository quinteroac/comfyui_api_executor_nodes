# Nodos personalizados para ComfyUI - Experimental_Nodes
# Nodos para crear duplas [valor, jq_field] para WorkflowAPIExecutor

from typing import Tuple, Any, Optional


class TextInputPair:
	"""
	Nodo que produce una dupla [texto, jq_field] para conectar a WorkflowAPIExecutor.
	"""
	def __init__(self):
		pass

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {
				"text": ("STRING", {
					"multiline": False,
					"default": "",
				}),
				"jq_field": ("STRING", {
					"multiline": False,
					"default": "",
				}),
			}
		}

	RETURN_TYPES = ("STRING", "STRING")
	RETURN_NAMES = ("text", "jq_field")
	FUNCTION = "run"
	CATEGORY = "Comfy_API_Executors_Nodes"
	OUTPUT_NODE = False

	def run(self, text: str, jq_field: str):
		"""
		Devuelve el texto y el campo jq como una dupla.
		En ComfyUI, esto se manejará como dos outputs separados.
		"""
		return (text, jq_field)


class IntInputPair:
	"""
	Nodo que produce una dupla [int, jq_field] para conectar a WorkflowAPIExecutor.
	"""
	def __init__(self):
		pass

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {
				"value": ("INT", {
					"default": 0,
					"min": -2147483648,
					"max": 2147483647,
				}),
				"jq_field": ("STRING", {
					"multiline": False,
					"default": "",
				}),
			}
		}

	RETURN_TYPES = ("INT", "STRING")
	RETURN_NAMES = ("value", "jq_field")
	FUNCTION = "run"
	CATEGORY = "Comfy_API_Executors_Nodes"
	OUTPUT_NODE = False

	def run(self, value: int, jq_field: str):
		"""
		Devuelve el valor int y el campo jq como una dupla.
		"""
		return (value, jq_field)


class ImageInputPair:
	"""
	Nodo que produce una dupla [image, jq_field] para conectar a WorkflowAPIExecutor.
	"""
	def __init__(self):
		pass

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {
				"image": ("IMAGE",),
				"jq_field": ("STRING", {
					"multiline": False,
					"default": "",
				}),
			}
		}

	RETURN_TYPES = ("IMAGE", "STRING")
	RETURN_NAMES = ("image", "jq_field")
	FUNCTION = "run"
	CATEGORY = "Comfy_API_Executors_Nodes"
	OUTPUT_NODE = False

	def run(self, image: Any, jq_field: str):
		"""
		Devuelve la imagen y el campo jq como una dupla.
		"""
		return (image, jq_field)


class VideoInputPair:
	"""
	Nodo que produce una dupla [video, jq_field] para conectar a WorkflowAPIExecutor.
	"""
	def __init__(self):
		pass

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {
				"video": ("VIDEO",),
				"jq_field": ("STRING", {
					"multiline": False,
					"default": "",
				}),
			}
		}

	RETURN_TYPES = ("VIDEO", "STRING")
	RETURN_NAMES = ("video", "jq_field")
	FUNCTION = "run"
	CATEGORY = "Comfy_API_Executors_Nodes"
	OUTPUT_NODE = False

	def run(self, video: Any, jq_field: str):
		"""
		Devuelve el video y el campo jq como una dupla.
		"""
		return (video, jq_field)


NODE_CLASS_MAPPINGS = {
	"TextInputPair": TextInputPair,
	"IntInputPair": IntInputPair,
	"ImageInputPair": ImageInputPair,
	"VideoInputPair": VideoInputPair,
}

NODE_DISPLAY_NAME_MAPPINGS = {
	"TextInputPair": "Text Input Pair",
	"IntInputPair": "Int Input Pair",
	"ImageInputPair": "Image Input Pair",
	"VideoInputPair": "Video Input Pair",
}

