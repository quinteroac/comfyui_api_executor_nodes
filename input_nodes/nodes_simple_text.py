# Nodos personalizados para ComfyUI - Experimental_Nodes
# Nodo: SimpleText - Pasa texto de entrada a salida

class SimpleText:
	def __init__(self):
		pass

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {
				"text": ("STRING", {
					"multiline": True,
					"default": "",
				}),
			}
		}

	RETURN_TYPES = ("STRING",)
	RETURN_NAMES = ("text",)
	FUNCTION = "run"
	CATEGORY = "Comfy_API_Executors_Nodes"
	OUTPUT_NODE = False

	def run(self, text: str):
		"""
		Devuelve el texto de entrada sin modificaciones.
		"""
		return (text,)


NODE_CLASS_MAPPINGS = {
	"SimpleText": SimpleText,
}

NODE_DISPLAY_NAME_MAPPINGS = {
	"SimpleText": "Simple Text",
}


