# Nodos personalizados para ComfyUI - Experimental_Nodes
# Nodo: WorkflowAPIExecutor - Ejecuta workflows vía API con inputs que aceptan múltiples conexiones

import json
import requests
from typing import Optional, Any, List, Tuple
from PIL import Image
import io
import os
import numpy as np


class WorkflowAPIExecutor:
	def __init__(self):
		# Configuración por defecto de la API de ComfyUI
		self.api_base = os.getenv("COMFYUI_API_BASE", "http://127.0.0.1:8188")
		pass

	@classmethod
	def INPUT_TYPES(cls):
		"""
		Inputs que aceptan múltiples conexiones.
		Cada tipo de input tiene dos puertos: uno para el valor y otro para el campo jq.
		Cuando hay múltiples conexiones, ComfyUI las agrupa en listas y se asocian por índice.
		Usamos "*" para permitir múltiples conexiones.
		"""
		return {
			"required": {
				"json_workflow": ("STRING",),
			},
			"optional": {
				"text_input": ("STRING",),  # Valores de texto (puede recibir múltiples conexiones)
				"text_input_jq": ("STRING",),  # Campos jq para los textos
				"int_input": ("INT",),  # Valores int (puede recibir múltiples conexiones)
				"int_input_jq": ("STRING",),  # Campos jq para los ints
				"image_input": ("IMAGE",),  # Imágenes (puede recibir múltiples conexiones)
				"image_input_jq": ("STRING",),  # Campos jq para las imágenes
				"video_input": ("VIDEO",),  # Videos (puede recibir múltiples conexiones)
				"video_input_jq": ("STRING",),  # Campos jq para los videos
			}
		}

	RETURN_TYPES = ("STRING",)
	RETURN_NAMES = ("prompt_id",)
	FUNCTION = "run"
	CATEGORY = "Comfy_API_Executors_Nodes"
	OUTPUT_NODE = False

	def _parse_jq_path(self, jq_path: str) -> list:
		"""
		Parsea una ruta jq simple y devuelve una lista de claves/índices.
		"""
		if not jq_path or not jq_path.startswith('.'):
			return []
		
		path = jq_path[1:]
		if not path:
			return []
		
		parts = []
		i = 0
		while i < len(path):
			if path[i] == '.':
				i += 1
				continue
			elif path[i] == '[':
				i += 1
				start = i
				if i < len(path) and path[i] == '"':
					i += 1
					start = i
					while i < len(path) and path[i] != '"':
						i += 1
					if i < len(path):
						parts.append(path[start:i])
						i += 1
				else:
					start = i
					while i < len(path) and path[i].isdigit():
						i += 1
					if i > start:
						parts.append(int(path[start:i]))
				if i < len(path) and path[i] == ']':
					i += 1
			else:
				start = i
				while i < len(path) and path[i] not in ['.', '[']:
					i += 1
				if i > start:
					parts.append(path[start:i])
		
		return parts

	def _set_value_by_jq_path(self, obj: dict, jq_path: str, value: Any) -> bool:
		"""
		Establece un valor en el objeto usando una ruta jq.
		"""
		try:
			parts = self._parse_jq_path(jq_path)
			if not parts:
				return False
			
			current = obj
			for part in parts[:-1]:
				if isinstance(part, int):
					if isinstance(current, list) and part < len(current):
						current = current[part]
					elif isinstance(current, dict):
						str_part = str(part)
						if str_part in current:
							current = current[str_part]
						else:
							return False
					else:
						return False
				else:
					if isinstance(current, dict) and part in current:
						current = current[part]
					else:
						return False
			
			last_part = parts[-1]
			if isinstance(last_part, int):
				if isinstance(current, list) and last_part < len(current):
					current[last_part] = value
					return True
				elif isinstance(current, dict):
					str_part = str(last_part)
					current[str_part] = value
					return True
			else:
				if isinstance(current, dict):
					current[last_part] = value
					return True
			
			return False
		except Exception as e:
			print(f"[WorkflowAPIExecutor] Error al establecer valor con ruta jq '{jq_path}': {e}")
			return False

	def _upload_image(self, image_tensor, api_base: str) -> Optional[str]:
		"""
		Sube una imagen al servidor de ComfyUI y devuelve el nombre del archivo.
		"""
		try:
			if hasattr(image_tensor, 'numpy'):
				img_array = image_tensor.numpy()
			else:
				img_array = np.array(image_tensor)
			
			if len(img_array.shape) == 4:
				img_array = img_array[0]
			
			if img_array.max() <= 1.0:
				img_array = (img_array * 255.0).astype(np.uint8)
			else:
				img_array = img_array.astype(np.uint8)
			
			if img_array.shape[2] == 4:
				pil_image = Image.fromarray(img_array, 'RGBA')
			else:
				pil_image = Image.fromarray(img_array, 'RGB')
			
			img_bytes = io.BytesIO()
			pil_image.save(img_bytes, format='PNG')
			img_bytes.seek(0)
			
			files = {"image": ("image.png", img_bytes, "image/png")}
			response = requests.post(
				f"{api_base}/upload/image", 
				files=files,
				timeout=30
			)
			
			if response.status_code == 200:
				result = response.json()
				return result.get("name")
			else:
				print(f"[WorkflowAPIExecutor] Error al subir imagen: {response.status_code}")
				return None
		except requests.exceptions.ConnectionError as e:
			print(f"[WorkflowAPIExecutor] Error de conexión al subir imagen: No se pudo conectar al servidor en {api_base}")
			return None
		except requests.exceptions.Timeout as e:
			print(f"[WorkflowAPIExecutor] Timeout al subir imagen: El servidor no respondió a tiempo.")
			return None
		except Exception as e:
			print(f"[WorkflowAPIExecutor] Excepción al subir imagen: {e}")
			return None

	def _queue_workflow(self, workflow: dict, api_base: str) -> Optional[str]:
		"""
		Envía el workflow a la API de ComfyUI y devuelve el prompt_id.
		"""
		try:
			response = requests.post(
				f"{api_base}/prompt",
				json={"prompt": workflow},
				timeout=30
			)
			
			if response.status_code == 200:
				result = response.json()
				return result.get("prompt_id")
			else:
				print(f"[WorkflowAPIExecutor] Error al enviar workflow: {response.status_code} - {response.text}")
				return None
		except requests.exceptions.ConnectionError as e:
			print(f"[WorkflowAPIExecutor] Error de conexión: No se pudo conectar al servidor en {api_base}. Asegúrate de que ComfyUI esté corriendo.")
			return None
		except requests.exceptions.Timeout as e:
			print(f"[WorkflowAPIExecutor] Timeout: El servidor no respondió a tiempo.")
			return None
		except Exception as e:
			print(f"[WorkflowAPIExecutor] Excepción al enviar workflow: {e}")
			return None

	def _process_input(self, value: Any, jq_field: str, workflow_dict: dict, input_type: str) -> None:
		"""
		Procesa un valor y lo aplica al workflow usando el campo jq.
		"""
		if not jq_field or value is None:
			return
		
		if input_type == "text":
			if value:
				success = self._set_value_by_jq_path(workflow_dict, jq_field, value)
				if not success:
					print(f"[WorkflowAPIExecutor] Advertencia: No se pudo establecer text_input en '{jq_field}'")
		
		elif input_type == "int":
			success = self._set_value_by_jq_path(workflow_dict, jq_field, value)
			if not success:
					print(f"[WorkflowAPIExecutor] Advertencia: No se pudo establecer int_input en '{jq_field}'")
		
		elif input_type == "image":
			uploaded_filename = self._upload_image(value, self.api_base)
			if uploaded_filename:
				success = self._set_value_by_jq_path(workflow_dict, jq_field, uploaded_filename)
				if not success:
						print(f"[WorkflowAPIExecutor] Advertencia: No se pudo establecer image_input en '{jq_field}'")
		
		elif input_type == "video":
			# Por ahora, tratar video como string (nombre de archivo)
			if isinstance(value, str):
				success = self._set_value_by_jq_path(workflow_dict, jq_field, value)
				if not success:
						print(f"[WorkflowAPIExecutor] Advertencia: No se pudo establecer video_input en '{jq_field}'")
	
	def _process_multiple_inputs(self, values: Any, jq_fields: Any, workflow_dict: dict, input_type: str) -> None:
		"""
		Procesa múltiples inputs asociando valores con sus campos jq correspondientes.
		Cuando hay múltiples conexiones, ComfyUI agrupa los valores en listas.
		Los valores y campos jq se asocian por índice.
		"""
		if values is None:
			return
		
		# Convertir a lista si es un solo valor
		if not isinstance(values, (list, tuple)):
			values = [values]
		
		# Convertir campos jq a lista si es un solo valor
		if jq_fields is None:
			jq_fields = []
		elif not isinstance(jq_fields, (list, tuple)):
			jq_fields = [jq_fields]
		
		# Procesar cada par valor-jq_field
		for i, value in enumerate(values):
			if value is None:
				continue
			
			# Obtener el campo jq correspondiente (por índice)
			jq_field = ""
			if i < len(jq_fields):
				jq_field = jq_fields[i] if jq_fields[i] else ""
			
			if jq_field:
				self._process_input(value, jq_field, workflow_dict, input_type)
			else:
				print(f"[WorkflowAPIExecutor] Advertencia: Input de tipo {input_type} en índice {i} sin jq_field asociado")

	def run(self, json_workflow: str, text_input: Any = None, text_input_jq: Any = None,
	        int_input: Any = None, int_input_jq: Any = None,
	        image_input: Optional[Any] = None, image_input_jq: Any = None,
	        video_input: Optional[Any] = None, video_input_jq: Any = None):
		"""
		Envía el workflow a la API procesando todos los inputs conectados.
		Cada tipo de input tiene dos puertos: uno para valores y otro para campos jq.
		Los valores y campos jq se asocian por índice cuando hay múltiples conexiones.
		"""
		try:
			# Parsear el workflow JSON
			workflow_dict = json.loads(json_workflow)
			
			# Procesar text inputs
			if text_input is not None:
				self._process_multiple_inputs(text_input, text_input_jq, workflow_dict, "text")
			
			# Procesar int inputs
			if int_input is not None:
				self._process_multiple_inputs(int_input, int_input_jq, workflow_dict, "int")
			
			# Procesar image inputs
			if image_input is not None:
				self._process_multiple_inputs(image_input, image_input_jq, workflow_dict, "image")
			
			# Procesar video inputs
			if video_input is not None:
				self._process_multiple_inputs(video_input, video_input_jq, workflow_dict, "video")
			
			# Enviar workflow a la API
			prompt_id = self._queue_workflow(workflow_dict, self.api_base)
			if not prompt_id:
				raise Exception("No se pudo enviar el workflow a la API")
			
			print(f"[WorkflowAPIExecutor] Workflow enviado con prompt_id: {prompt_id}")
			
			# Devolver el prompt_id como output
			return (prompt_id,)
			
		except json.JSONDecodeError as e:
			raise Exception(f"Error al parsear el workflow JSON: {e}")
		except Exception as e:
			print(f"[WorkflowAPIExecutor] Error: {e}")
			raise


NODE_CLASS_MAPPINGS = {
	"WorkflowAPIExecutor": WorkflowAPIExecutor,
}

NODE_DISPLAY_NAME_MAPPINGS = {
	"WorkflowAPIExecutor": "Workflow API Executor",
}

