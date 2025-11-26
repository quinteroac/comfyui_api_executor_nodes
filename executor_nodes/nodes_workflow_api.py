# Nodos personalizados para ComfyUI - Experimental_Nodes
# Nodo: SimpleWorkflowAPIExecutor - Ejecuta workflows vía API sin esperar respuesta

import json
import time
import requests
from typing import Optional, Any
from PIL import Image
import io
import os
import numpy as np


class SimpleWorkflowAPIExecutor:
	def __init__(self):
		# Configuración por defecto de la API de ComfyUI
		self.api_base = os.getenv("COMFYUI_API_BASE", "http://127.0.0.1:8188")
		pass

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {
				"json_workflow": ("STRING",),
			},
			"optional": {
				"prompt": ("STRING",),
				"prompt_field": ("STRING",),
				"image": ("IMAGE",),
				"image_field": ("STRING",),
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
		Ejemplos:
		- ".prompt.5.inputs.text" -> ["prompt", "5", "inputs", "text"]
		- '.prompt["5"].inputs.text' -> ["prompt", "5", "inputs", "text"]
		- ".prompt[5].inputs.text" -> ["prompt", 5, "inputs", "text"]
		"""
		if not jq_path or not jq_path.startswith('.'):
			return []
		
		# Remover el punto inicial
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
				# Buscar el cierre del corchete
				i += 1
				start = i
				if i < len(path) and path[i] == '"':
					# String entre comillas: ["key"]
					i += 1
					start = i
					while i < len(path) and path[i] != '"':
						i += 1
					if i < len(path):
						parts.append(path[start:i])
						i += 1  # Saltar la comilla de cierre
				else:
					# Número: [5]
					start = i
					while i < len(path) and path[i].isdigit():
						i += 1
					if i > start:
						parts.append(int(path[start:i]))
				# Saltar el corchete de cierre
				if i < len(path) and path[i] == ']':
					i += 1
			else:
				# Identificador simple: .key
				start = i
				while i < len(path) and path[i] not in ['.', '[']:
					i += 1
				if i > start:
					parts.append(path[start:i])
		
		return parts

	def _set_value_by_jq_path(self, obj: dict, jq_path: str, value: Any) -> bool:
		"""
		Establece un valor en el objeto usando una ruta jq.
		Retorna True si se pudo establecer el valor, False en caso contrario.
		"""
		try:
			parts = self._parse_jq_path(jq_path)
			if not parts:
				return False
			
			# Navegar hasta el penúltimo elemento
			current = obj
			for part in parts[:-1]:
				if isinstance(part, int):
					# Intentar como índice de lista primero
					if isinstance(current, list) and part < len(current):
						current = current[part]
					# Si es un diccionario, intentar convertir el entero a string
					# (útil para IDs de nodos en ComfyUI que son strings numéricos)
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
			
			# Establecer el valor en el último elemento
			last_part = parts[-1]
			if isinstance(last_part, int):
				# Intentar como índice de lista primero
				if isinstance(current, list) and last_part < len(current):
					current[last_part] = value
					return True
				# Si es un diccionario, intentar convertir el entero a string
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

	def _modify_workflow(self, workflow_json: dict, prompt: Optional[str] = None, 
	                     prompt_field: Optional[str] = None) -> dict:
		"""
		Modifica el workflow JSON con los parámetros opcionales usando rutas jq.
		"""
		workflow = workflow_json.copy()
		
		# Modificar prompt si se proporciona
		if prompt and prompt_field:
			success = self._set_value_by_jq_path(workflow, prompt_field, prompt)
			if not success:
				print(f"[WorkflowAPIExecutor] Advertencia: No se pudo establecer el prompt en la ruta jq '{prompt_field}'")
		
		# Nota: La modificación de imágenes se maneja en el método run() 
		# porque requiere subir la imagen al servidor primero
		
		return workflow

	def _upload_image(self, image_tensor, api_base: str) -> Optional[str]:
		"""
		Sube una imagen al servidor de ComfyUI y devuelve el nombre del archivo.
		Las imágenes en ComfyUI tienen forma [batch, height, width, channels] con valores en [0, 1].
		"""
		try:
			# Convertir tensor a numpy array
			if hasattr(image_tensor, 'numpy'):
				img_array = image_tensor.numpy()
			else:
				img_array = np.array(image_tensor)
			
			# Asegurarse de que tiene la forma correcta [batch, H, W, C]
			if len(img_array.shape) == 4:
				img_array = img_array[0]  # Tomar la primera imagen del batch
			
			# Normalizar a [0, 255] y convertir a uint8
			if img_array.max() <= 1.0:
				img_array = (img_array * 255.0).astype(np.uint8)
			else:
				img_array = img_array.astype(np.uint8)
			
			# Convertir a PIL Image (espera formato [H, W, C])
			if img_array.shape[2] == 4:  # RGBA
				pil_image = Image.fromarray(img_array, 'RGBA')
			else:  # RGB
				pil_image = Image.fromarray(img_array, 'RGB')
			
			# Guardar en bytes
			img_bytes = io.BytesIO()
			pil_image.save(img_bytes, format='PNG')
			img_bytes.seek(0)
			
			# Subir al servidor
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

	def _get_history(self, prompt_id: str, api_base: str) -> Optional[dict]:
		"""
		Obtiene el historial de ejecución de un workflow.
		"""
		try:
			response = requests.get(f"{api_base}/history/{prompt_id}")
			if response.status_code == 200:
				return response.json()
			return None
		except Exception as e:
			print(f"[WorkflowAPIExecutor] Excepción al obtener historial: {e}")
			return None

	def _wait_for_completion(self, prompt_id: str, api_base: str, timeout: int = 300) -> Optional[dict]:
		"""
		Espera a que el workflow se complete y devuelve el resultado.
		La API de ComfyUI devuelve el historial cuando el workflow está completo.
		"""
		start_time = time.time()
		last_history_check = None
		
		while time.time() - start_time < timeout:
			history = self._get_history(prompt_id, api_base)
			
			# Si el historial tiene datos y es diferente del anterior, el workflow puede haber terminado
			if history and prompt_id in history:
				current_data = history[prompt_id]
				
				# Verificar si tiene outputs (indica que terminó)
				if "outputs" in current_data:
					# Esperar un poco más para asegurarse de que todas las imágenes estén listas
					time.sleep(0.5)
					return current_data
				
				# Verificar si tiene errores
				if "status" in current_data:
					if current_data.get("status") in ["success", "error"]:
						return current_data
				
				last_history_check = current_data
			else:
				# Si no hay historial aún, el workflow puede no haberse iniciado
				# Verificar el estado del prompt con /queue endpoint
				try:
					queue_response = requests.get(f"{api_base}/queue")
					if queue_response.status_code == 200:
						queue_data = queue_response.json()
						# Verificar si el prompt_id está en la cola
						found_in_queue = False
						for queue_type in ["queue_running", "queue_pending"]:
							if queue_type in queue_data:
								for item in queue_data[queue_type]:
									if item[1] == prompt_id:
										found_in_queue = True
										break
								if found_in_queue:
									break
						
						if not found_in_queue and last_history_check is None:
							# No está en la cola y no hay historial, puede haber un error
							time.sleep(1)
							continue
				except:
					pass
			
			time.sleep(1)  # Esperar 1 segundo antes de revisar nuevamente
		
		print(f"[WorkflowAPIExecutor] Timeout esperando la finalización del workflow")
		return None

	def _get_output_images(self, output_data: dict, api_base: str) -> list:
		"""
		Extrae las imágenes de salida del resultado del workflow.
		"""
		images = []
		if "outputs" in output_data:
			for node_id, node_output in output_data["outputs"].items():
				if "images" in node_output:
					for image_info in node_output["images"]:
						filename = image_info.get("filename")
						subfolder = image_info.get("subfolder", "")
						image_type = image_info.get("type", "output")
						
						if filename:
							# Construir URL para obtener la imagen
							url = f"{api_base}/view"
							params = {
								"filename": filename,
								"subfolder": subfolder,
								"type": image_type
							}
							
							try:
								response = requests.get(url, params=params)
								if response.status_code == 200:
									img = Image.open(io.BytesIO(response.content))
									# Convertir a tensor numpy [batch, height, width, channels] con valores en [0, 1]
									img_array = np.array(img.convert("RGB")).astype(np.float32) / 255.0
									img_array = np.expand_dims(img_array, axis=0)  # Agregar dimensión batch
									images.append(img_array)
							except Exception as e:
								print(f"[WorkflowAPIExecutor] Error al obtener imagen {filename}: {e}")
		
		return images

	def run(self, json_workflow: str, prompt: str = "", prompt_field: str = "", 
	        image: Optional[Any] = None, image_field: str = ""):
		"""
		Envía el workflow a la API sin esperar respuesta.
		No retorna ningún output.
		
		Args:
			json_workflow: Workflow en formato JSON API (obligatorio)
			prompt: Texto del prompt (opcional)
			prompt_field: Ruta jq al campo donde establecer el prompt (opcional)
				Ejemplo: ".prompt.5.inputs.text" o '.prompt["5"].inputs.text'
			image: Imagen de entrada (opcional)
			image_field: Ruta jq al campo donde establecer la imagen (opcional)
				Ejemplo: ".prompt.3.inputs.image" o '.prompt["3"].inputs.image'
		"""
		try:
			# Parsear el workflow JSON
			workflow_dict = json.loads(json_workflow)
			
			# Modificar workflow con parámetros opcionales
			if prompt and prompt_field:
				workflow_dict = self._modify_workflow(
					workflow_dict, 
					prompt=prompt,
					prompt_field=prompt_field
				)
			
			# Si hay una imagen, subirla primero y luego modificar el workflow
			if image is not None and image_field:
				uploaded_filename = self._upload_image(image, self.api_base)
				if uploaded_filename:
					# Modificar el workflow para usar la imagen subida usando la ruta jq
					success = self._set_value_by_jq_path(workflow_dict, image_field, uploaded_filename)
					if not success:
						print(f"[WorkflowAPIExecutor] Advertencia: No se pudo establecer la imagen en la ruta jq '{image_field}'")
			
			# Enviar workflow a la API (sin esperar respuesta)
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
	"SimpleWorkflowAPIExecutor": SimpleWorkflowAPIExecutor,
}

NODE_DISPLAY_NAME_MAPPINGS = {
	"SimpleWorkflowAPIExecutor": "Simple Workflow API Executor",
}


