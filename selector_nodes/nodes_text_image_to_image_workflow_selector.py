# Nodos personalizados para ComfyUI - Experimental_Nodes
# Nodo: TextImageToImageWorkflowSelector - Selecciona un workflow de texto+imagen a imagen

import json
import os
from typing import Optional, List
from pathlib import Path


class TextImageToImageWorkflowSelector:
	def __init__(self):
		pass

	@classmethod
	def INPUT_TYPES(cls):
		# Obtener la ruta del directorio de workflows
		workflows_dir = cls._get_workflows_directory()
		
		# Obtener lista de archivos JSON disponibles
		workflow_files = cls._get_workflow_files(workflows_dir)
		
		return {
			"required": {
				"positive_prompt": ("STRING", {
					"default": "",
					"multiline": True,
				}),  # Prompt positivo
				"negative_prompt": ("STRING", {
					"default": "",
					"multiline": True,
				}),  # Prompt negativo
				"image": ("IMAGE",),  # Imagen de entrada
				"workflow": (workflow_files, {
					"default": workflow_files[0] if workflow_files else "",
				}),  # Selector de workflow
			}
		}

	@classmethod
	def _get_workflows_directory(cls) -> str:
		"""
		Obtiene el directorio de workflows desde la variable de entorno COMFY_HOME
		o usa una ruta por defecto relativa a ComfyUI.
		"""
		comfy_home = os.getenv("COMFY_HOME")
		if comfy_home:
			workflows_dir = os.path.join(comfy_home, "workflows", "text-image-to-image")
		else:
			# Fallback: buscar relativo a ComfyUI
			# Intentar encontrar la raíz de ComfyUI
			current_file = os.path.abspath(__file__)
			# Subir desde custom_nodes/Experimental_Nodes hasta ComfyUI
			comfyui_base = os.path.dirname(os.path.dirname(os.path.dirname(current_file)))
			workflows_dir = os.path.join(comfyui_base, "workflows", "text-image-to-image")
		
		return workflows_dir

	@classmethod
	def _get_workflow_files(cls, workflows_dir: str) -> List[str]:
		"""
		Obtiene la lista de archivos JSON en el directorio de workflows.
		Returns: Lista de nombres de archivos (sin ruta completa)
		"""
		workflow_files = []
		
		if os.path.exists(workflows_dir) and os.path.isdir(workflows_dir):
			try:
				for file in os.listdir(workflows_dir):
					if file.lower().endswith('.json'):
						workflow_files.append(file)
			except Exception as e:
				print(f"[TextImageToImageWorkflowSelector] Error al leer directorio de workflows: {e}")
		else:
			print(f"[TextImageToImageWorkflowSelector] Directorio de workflows no existe: {workflows_dir}")
			# Crear el directorio si no existe
			try:
				os.makedirs(workflows_dir, exist_ok=True)
				print(f"[TextImageToImageWorkflowSelector] Directorio creado: {workflows_dir}")
			except Exception as e:
				print(f"[TextImageToImageWorkflowSelector] Error al crear directorio: {e}")
		
		# Ordenar alfabéticamente
		workflow_files.sort()
		
		# Si no hay archivos, agregar una opción vacía
		if not workflow_files:
			workflow_files = [""]
		
		return workflow_files

	RETURN_TYPES = ("STRING", "STRING", "IMAGE", "STRING")
	RETURN_NAMES = ("positive_prompt", "negative_prompt", "image", "workflow")
	FUNCTION = "run"
	CATEGORY = "Comfy_API_Executors_Nodes"

	def run(self, positive_prompt: str, negative_prompt: str, image, workflow: str):
		"""
		Selecciona un workflow y devuelve los prompts, la imagen y el workflow JSON.
		
		Args:
			positive_prompt: Prompt positivo
			negative_prompt: Prompt negativo
			image: Imagen de entrada
			workflow: Nombre del archivo de workflow seleccionado
		
		Returns:
			Tupla con (positive_prompt, negative_prompt, image, workflow_json)
		"""
		# Obtener el directorio de workflows
		workflows_dir = self._get_workflows_directory()
		
		# Cargar el contenido del workflow seleccionado
		workflow_json = ""
		if workflow:
			workflow_path = os.path.join(workflows_dir, workflow)
			if os.path.exists(workflow_path):
				try:
					with open(workflow_path, 'r', encoding='utf-8') as f:
						workflow_data = json.load(f)
						# Convertir el diccionario a string JSON
						workflow_json = json.dumps(workflow_data, ensure_ascii=False, indent=2)
						print(f"[TextImageToImageWorkflowSelector] Workflow cargado: {workflow}")
				except json.JSONDecodeError as e:
					print(f"[TextImageToImageWorkflowSelector] Error al parsear JSON del workflow {workflow}: {e}")
					workflow_json = ""
				except Exception as e:
					print(f"[TextImageToImageWorkflowSelector] Error al leer workflow {workflow}: {e}")
					workflow_json = ""
			else:
				print(f"[TextImageToImageWorkflowSelector] Archivo de workflow no encontrado: {workflow_path}")
		else:
			print(f"[TextImageToImageWorkflowSelector] No se seleccionó ningún workflow")
		
		return (positive_prompt, negative_prompt, image, workflow_json)


NODE_CLASS_MAPPINGS = {
	"TextImageToImageWorkflowSelector": TextImageToImageWorkflowSelector,
}

NODE_DISPLAY_NAME_MAPPINGS = {
	"TextImageToImageWorkflowSelector": "Text Image To Image Workflow Selector",
}

