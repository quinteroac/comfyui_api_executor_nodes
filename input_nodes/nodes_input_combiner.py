# Nodos personalizados para ComfyUI - Experimental_Nodes
# Nodos combinadores para permitir múltiples conexiones a WorkflowAPIExecutor

from typing import Any, List, Tuple


class TextInputCombiner:
	"""
	Nodo que combina múltiples conexiones de texto y campos jq.
	Permite conectar múltiples TextInputPair a WorkflowAPIExecutor.
	"""
	def __init__(self):
		pass

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {},
			"optional": {
				"text_1": ("STRING", {"forceInput": True}),
				"jq_1": ("STRING", {"forceInput": True}),
				"text_2": ("STRING", {"forceInput": True}),
				"jq_2": ("STRING", {"forceInput": True}),
				"text_3": ("STRING", {"forceInput": True}),
				"jq_3": ("STRING", {"forceInput": True}),
				"text_4": ("STRING", {"forceInput": True}),
				"jq_4": ("STRING", {"forceInput": True}),
			}
		}

	RETURN_TYPES = ("STRING", "STRING")
	RETURN_NAMES = ("text", "jq_field")
	FUNCTION = "run"
	CATEGORY = "Comfy_API_Executors_Nodes"
	OUTPUT_NODE = False

	def run(self, text_1: str = None, jq_1: str = None, text_2: str = None, jq_2: str = None,
	        text_3: str = None, jq_3: str = None, text_4: str = None, jq_4: str = None):
		"""
		Combina múltiples pares texto-jq_field.
		Devuelve el primer par encontrado para que WorkflowAPIExecutor pueda procesarlo.
		Para múltiples pares, usa múltiples combinadores o conecta directamente.
		"""
		# Procesar en orden y devolver el primer par válido
		pairs = [
			(text_1, jq_1) if text_1 is not None else None,
			(text_2, jq_2) if text_2 is not None else None,
			(text_3, jq_3) if text_3 is not None else None,
			(text_4, jq_4) if text_4 is not None else None,
		]
		
		# Encontrar el primer par válido
		for pair in pairs:
			if pair and pair[0] is not None:
				return (pair[0], pair[1] if pair[1] else "")
		
		return ("", "")


class IntInputCombiner:
	"""
	Nodo que combina múltiples conexiones de int y campos jq.
	"""
	def __init__(self):
		pass

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {},
			"optional": {
				"int_1": ("INT", {"forceInput": True}),
				"jq_1": ("STRING", {"forceInput": True}),
				"int_2": ("INT", {"forceInput": True}),
				"jq_2": ("STRING", {"forceInput": True}),
				"int_3": ("INT", {"forceInput": True}),
				"jq_3": ("STRING", {"forceInput": True}),
				"int_4": ("INT", {"forceInput": True}),
				"jq_4": ("STRING", {"forceInput": True}),
			}
		}

	RETURN_TYPES = ("INT", "STRING")
	RETURN_NAMES = ("value", "jq_field")
	FUNCTION = "run"
	CATEGORY = "Comfy_API_Executors_Nodes"
	OUTPUT_NODE = False

	def run(self, int_1: int = None, jq_1: str = None, int_2: int = None, jq_2: str = None,
	        int_3: int = None, jq_3: str = None, int_4: int = None, jq_4: str = None):
		"""
		Combina múltiples pares int-jq_field.
		"""
		values = []
		jqs = []
		
		if int_1 is not None:
			values.append(int_1)
			jqs.append(jq_1 if jq_1 else "")
		if int_2 is not None:
			values.append(int_2)
			jqs.append(jq_2 if jq_2 else "")
		if int_3 is not None:
			values.append(int_3)
			jqs.append(jq_3 if jq_3 else "")
		if int_4 is not None:
			values.append(int_4)
			jqs.append(jq_4 if jq_4 else "")
		
		return (values[0] if values else 0, jqs[0] if jqs else "")


class ImageInputCombiner:
	"""
	Nodo que combina múltiples conexiones de imagen y campos jq.
	"""
	def __init__(self):
		pass

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {},
			"optional": {
				"image_1": ("IMAGE", {"forceInput": True}),
				"jq_1": ("STRING", {"forceInput": True}),
				"image_2": ("IMAGE", {"forceInput": True}),
				"jq_2": ("STRING", {"forceInput": True}),
				"image_3": ("IMAGE", {"forceInput": True}),
				"jq_3": ("STRING", {"forceInput": True}),
				"image_4": ("IMAGE", {"forceInput": True}),
				"jq_4": ("STRING", {"forceInput": True}),
			}
		}

	RETURN_TYPES = ("IMAGE", "STRING")
	RETURN_NAMES = ("image", "jq_field")
	FUNCTION = "run"
	CATEGORY = "Comfy_API_Executors_Nodes"
	OUTPUT_NODE = False

	def run(self, image_1: Any = None, jq_1: str = None, image_2: Any = None, jq_2: str = None,
	        image_3: Any = None, jq_3: str = None, image_4: Any = None, jq_4: str = None):
		"""
		Combina múltiples pares image-jq_field.
		"""
		images = []
		jqs = []
		
		if image_1 is not None:
			images.append(image_1)
			jqs.append(jq_1 if jq_1 else "")
		if image_2 is not None:
			images.append(image_2)
			jqs.append(jq_2 if jq_2 else "")
		if image_3 is not None:
			images.append(image_3)
			jqs.append(jq_3 if jq_3 else "")
		if image_4 is not None:
			images.append(image_4)
			jqs.append(jq_4 if jq_4 else "")
		
		return (images[0] if images else None, jqs[0] if jqs else "")


NODE_CLASS_MAPPINGS = {
	"TextInputCombiner": TextInputCombiner,
	"IntInputCombiner": IntInputCombiner,
	"ImageInputCombiner": ImageInputCombiner,
}

NODE_DISPLAY_NAME_MAPPINGS = {
	"TextInputCombiner": "Text Input Combiner",
	"IntInputCombiner": "Int Input Combiner",
	"ImageInputCombiner": "Image Input Combiner",
}

