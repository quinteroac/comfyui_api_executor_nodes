# Nodos personalizados para ComfyUI - Experimental_Nodes
# Nodo: AnyTo - Convierte un tipo any a tipos específicos (image, video)

import json
import requests
from typing import Optional, Any
from PIL import Image
import io
import os
import numpy as np
import torch
import time
from datetime import datetime
import shutil

# Intentar importar las utilidades de video y paths de ComfyUI
try:
	from comfy.utils import load_video
except ImportError:
	try:
		from comfy_extras.nodes_video import load_video
	except ImportError:
		load_video = None

try:
	import folder_paths
except ImportError:
	folder_paths = None

# Intentar importar moviepy para preview de video
try:
	from moviepy.editor import VideoFileClip
	MOVIEPY_AVAILABLE = True
except ImportError:
	try:
		from moviepy import VideoFileClip
		MOVIEPY_AVAILABLE = True
	except ImportError:
		MOVIEPY_AVAILABLE = False
		VideoFileClip = None


class AnyTo:
	def __init__(self):
		pass
	

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {
				"any_input": ("*",),  # Input de tipo any
				"output_type": (["image", "video"],),  # Selector de tipo de salida
			},
			"optional": {
				"api_base": ("STRING", {
					"default": "http://127.0.0.1:8188",
					"multiline": False,
				}),  # API base para descargar imágenes remotas
			}
		}
	
	@classmethod
	def IS_CHANGED(cls, **kwargs):
		# Forzar actualización cuando cambian los inputs
		return float("nan")

	RETURN_TYPES = ("IMAGE",)
	RETURN_NAMES = ("image",)
	FUNCTION = "run"
	CATEGORY = "Comfy_API_Executors_Nodes"
	OUTPUT_NODE = True  # Cambiar a True para que sea un nodo de output

	def _extract_images_from_response(self, response_data: Any, api_base: str = None) -> list:
		"""
		Extrae imágenes de la respuesta del workflow.
		Returns: Lista de tuplas (tensor, filename) donde filename puede ser None
		"""
		"""
		Extrae imágenes de la respuesta del workflow.
		La respuesta puede venir en diferentes formatos dependiendo de la API de ComfyUI.
		"""
		images = []
		
		if not response_data:
			print(f"[AnyTo] response_data está vacío o es None")
			return images
		
		print(f"[AnyTo] Tipo de response_data: {type(response_data)}")
		if isinstance(response_data, dict):
			print(f"[AnyTo] Claves en response_data: {list(response_data.keys())}")
		
		# Si response_data es un diccionario con estructura de ComfyUI
		if isinstance(response_data, dict):
			# Formato típico: {"outputs": {"node_id": {"images": [...]}}}
			if "outputs" in response_data:
				print(f"[AnyTo] Encontrado 'outputs' en response_data")
				print(f"[AnyTo] Tipo de outputs: {type(response_data['outputs'])}")
				print(f"[AnyTo] Contenido de outputs: {response_data['outputs']}")
				
				if isinstance(response_data["outputs"], dict):
					print(f"[AnyTo] outputs es un diccionario con {len(response_data['outputs'])} nodos")
					for node_id, node_output in response_data["outputs"].items():
						print(f"[AnyTo] Procesando nodo {node_id}, tipo: {type(node_output)}")
						if isinstance(node_output, dict):
							print(f"[AnyTo] Claves del nodo {node_id}: {list(node_output.keys())}")
							if "images" in node_output:
								print(f"[AnyTo] Encontradas {len(node_output['images'])} imágenes en nodo {node_id}")
								for image_info in node_output["images"]:
									filename = image_info.get("filename")
									subfolder = image_info.get("subfolder", "")
									image_type = image_info.get("type", "output")
									
									print(f"[AnyTo] Intentando obtener imagen: filename={filename}, subfolder={subfolder}, type={image_type}, api_base={api_base}")
									
									if filename and api_base:
										# Descargar la imagen desde el servidor remoto
										try:
											url = f"{api_base}/view"
											params = {
												"filename": filename,
												"subfolder": subfolder,
												"type": image_type
											}
											print(f"[AnyTo] Descargando desde: {url} con params: {params}")
											# Usar context manager para asegurar que la conexión se cierre correctamente
											with requests.get(url, params=params, timeout=30, stream=False) as response:
												response.raise_for_status()  # Lanzar excepción si hay error HTTP
												if response.status_code == 200:
													img = Image.open(io.BytesIO(response.content))
													# Convertir a tensor PyTorch [batch, height, width, channels] con valores en [0, 1]
													img_array = np.array(img.convert("RGB")).astype(np.float32) / 255.0
													img_array = np.expand_dims(img_array, axis=0)  # Agregar dimensión batch
													img_tensor = torch.from_numpy(img_array)
													images.append((img_tensor, filename))  # Guardar tupla (tensor, filename)
													print(f"[AnyTo] Imagen descargada exitosamente: {img_array.shape}, filename: {filename}")
												else:
													print(f"[AnyTo] Error HTTP al obtener imagen: {response.status_code}")
										except requests.exceptions.ConnectionError as e:
											print(f"[AnyTo] Error de conexión al obtener imagen {filename}: {e}")
										except requests.exceptions.Timeout as e:
											print(f"[AnyTo] Timeout al obtener imagen {filename}: {e}")
										except requests.exceptions.RequestException as e:
											print(f"[AnyTo] Error HTTP al obtener imagen {filename}: {e}")
										except Exception as e:
											print(f"[AnyTo] Error inesperado al obtener imagen {filename}: {e}")
									else:
										print(f"[AnyTo] No se puede obtener imagen: filename={filename}, api_base={api_base}")
			
			# También buscar imágenes directamente en el diccionario
			if "images" in response_data:
				for image_info in response_data["images"]:
					if isinstance(image_info, dict):
						filename = image_info.get("filename")
						if filename and api_base:
							try:
								url = f"{api_base}/view"
								params = {
									"filename": filename,
									"subfolder": image_info.get("subfolder", ""),
									"type": image_info.get("type", "output")
								}
								# Usar context manager para asegurar que la conexión se cierre correctamente
								with requests.get(url, params=params, timeout=30, stream=False) as response:
									response.raise_for_status()  # Lanzar excepción si hay error HTTP
									if response.status_code == 200:
										img = Image.open(io.BytesIO(response.content))
										img_array = np.array(img.convert("RGB")).astype(np.float32) / 255.0
										img_array = np.expand_dims(img_array, axis=0)
										img_tensor = torch.from_numpy(img_array)
										images.append((img_tensor, filename))  # Guardar tupla (tensor, filename)
							except requests.exceptions.ConnectionError as e:
								print(f"[AnyTo] Error de conexión al obtener imagen {filename}: {e}")
							except requests.exceptions.Timeout as e:
								print(f"[AnyTo] Timeout al obtener imagen {filename}: {e}")
							except requests.exceptions.RequestException as e:
								print(f"[AnyTo] Error HTTP al obtener imagen {filename}: {e}")
							except Exception as e:
								print(f"[AnyTo] Error inesperado al obtener imagen {filename}: {e}")
		
		# Si response_data es una lista, buscar imágenes en cada elemento
		elif isinstance(response_data, list):
			for item in response_data:
				item_images = self._extract_images_from_response(item, api_base)
				images.extend(item_images)
		
		return images

	def _extract_videos_from_response(self, response_data: Any, api_base: str = None) -> list:
		"""
		Extrae videos de la respuesta del workflow.
		Los videos en ComfyUI se manejan como rutas de archivo o como objetos especiales.
		"""
		videos = []
		
		if not response_data:
			return videos
		
		print(f"[AnyTo] Extrayendo videos, tipo de response_data: {type(response_data)}")
		
		# Si response_data es un diccionario con estructura de ComfyUI
		if isinstance(response_data, dict):
			# Formato típico: {"outputs": {"node_id": {"videos": [...]}}}
			if "outputs" in response_data:
				print(f"[AnyTo] Buscando videos en 'outputs'")
				for node_id, node_output in response_data["outputs"].items():
					print(f"[AnyTo] Procesando nodo {node_id} para videos, claves: {list(node_output.keys()) if isinstance(node_output, dict) else 'no es dict'}")
					if isinstance(node_output, dict):
						# Buscar en todas las claves posibles que puedan contener videos
						# Algunos nodos usan "videos", otros usan "gifs" para animaciones
						# Revisar todas las claves disponibles para encontrar videos
						possible_video_keys = ["videos", "gifs"]
						
						# Si no encontramos en las claves estándar, buscar cualquier clave que contenga "video" o "gif"
						if not any(key in node_output for key in possible_video_keys):
							for key in node_output.keys():
								if "video" in key.lower() or "gif" in key.lower():
									if key not in possible_video_keys:
										possible_video_keys.append(key)
						
						for video_key in possible_video_keys:
							if video_key in node_output:
								video_list = node_output[video_key]
								print(f"[AnyTo] Encontrados {len(video_list)} elementos en clave '{video_key}' del nodo {node_id}")
								for video_info in video_list:
									filename = video_info.get("filename") if isinstance(video_info, dict) else video_info
									subfolder = video_info.get("subfolder", "") if isinstance(video_info, dict) else ""
									video_type = video_info.get("type", "output") if isinstance(video_info, dict) else "output"
									
									print(f"[AnyTo] Video/GIF encontrado: filename={filename}, subfolder={subfolder}, type={video_type}, api_base={api_base}")
									
									if filename:
										if api_base:
											# Construir la ruta completa del video
											# En ComfyUI, los videos se manejan como rutas de archivo
											# Formato: [{"filename": "video.mp4", "subfolder": "", "type": "output"}]
											video_path = {
												"filename": filename,
												"subfolder": subfolder,
												"type": video_type
											}
											videos.append(video_path)
										else:
											# Si no hay api_base, devolver solo el filename
											videos.append(filename)
			
			# También buscar videos directamente en el diccionario (tanto "videos" como "gifs")
			video_keys = ["videos", "gifs"]
			for video_key in video_keys:
				if video_key in response_data:
					print(f"[AnyTo] Buscando {video_key} directamente en response_data")
					for video_info in response_data[video_key]:
						if isinstance(video_info, dict):
							filename = video_info.get("filename")
							if filename:
								videos.append(video_info)
						elif isinstance(video_info, str):
							videos.append(video_info)
		
		# Si response_data es una lista, buscar videos en cada elemento
		elif isinstance(response_data, list):
			for item in response_data:
				item_videos = self._extract_videos_from_response(item, api_base)
				videos.extend(item_videos)
		
		print(f"[AnyTo] Total de videos extraídos: {len(videos)}")
		return videos

	def _extract_video_frames(self, video_path: str) -> Optional[torch.Tensor]:
		"""
		Extrae todos los frames del video usando moviepy.
		Args:
			video_path: Ruta al archivo de video
		Returns: Tensor con todos los frames [num_frames, height, width, channels] o None si hay error
		"""
		if not MOVIEPY_AVAILABLE or VideoFileClip is None:
			print(f"[AnyTo] moviepy no está disponible, no se pueden extraer frames del video")
			return None
		
		try:
			print(f"[AnyTo] Extrayendo frames del video: {video_path}")
			clip = VideoFileClip(video_path)
			fps = clip.fps
			duration = clip.duration
			total_frames = int(fps * duration)
			
			print(f"[AnyTo] Video info: fps={fps}, duration={duration}s, total_frames={total_frames}")
			
			# Extraer todos los frames del video
			frames = []
			for i in range(total_frames):
				t = i / fps
				try:
					frame = clip.get_frame(t)
					# Convertir de numpy array a tensor normalizado [0, 1]
					frame_array = np.array(frame).astype(np.float32) / 255.0
					# Asegurar que sea RGB (3 canales)
					if len(frame_array.shape) == 2:
						# Escala de grises, convertir a RGB
						frame_array = np.stack([frame_array] * 3, axis=-1)
					elif frame_array.shape[2] == 4:
						# RGBA, convertir a RGB
						frame_array = frame_array[:, :, :3]
					frames.append(frame_array)
				except Exception as e:
					print(f"[AnyTo] Error al extraer frame {i} en tiempo {t}s: {e}")
					# Continuar con el siguiente frame
					continue
			
			clip.close()
			
			if not frames:
				print(f"[AnyTo] No se pudieron extraer frames del video")
				return None
			
			# Convertir lista de frames a tensor [num_frames, height, width, channels]
			frames_array = np.stack(frames, axis=0)
			frames_tensor = torch.from_numpy(frames_array)
			
			print(f"[AnyTo] Frames extraídos exitosamente: {frames_tensor.shape}")
			return frames_tensor
			
		except Exception as e:
			print(f"[AnyTo] Error al extraer frames del video: {e}")
			return None

	def _save_image_to_output(self, image_tensor: torch.Tensor, original_filename: Optional[str] = None, prefix: str = "AnyTo") -> Optional[str]:
		"""
		Guarda una imagen en la carpeta output de ComfyUI.
		Args:
			image_tensor: Tensor de la imagen a guardar
			original_filename: Nombre de archivo original del backend remoto (opcional)
			prefix: Prefijo para el nombre del archivo si no se proporciona original_filename
		Returns: El nombre del archivo guardado o None si hay error
		"""
		try:
			# Obtener la ruta de output
			if folder_paths:
				output_dir = folder_paths.get_output_directory()
			else:
				# Fallback: intentar encontrar la carpeta output
				comfyui_base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
				output_dir = os.path.join(comfyui_base, "output")
			
			# Crear la carpeta si no existe
			os.makedirs(output_dir, exist_ok=True)
			
			# Usar el nombre original si está disponible, sino generar uno único
			if original_filename:
				# Limpiar el nombre del archivo (eliminar rutas y caracteres especiales)
				filename = os.path.basename(original_filename)
				# Asegurar que tenga extensión .png
				if not filename.lower().endswith(('.png', '.jpg', '.jpeg')):
					filename = os.path.splitext(filename)[0] + '.png'
			else:
				# Generar nombre de archivo único
				timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
				filename = f"{prefix}_{timestamp}_{int(time.time() * 1000) % 10000}.png"
			
			filepath = os.path.join(output_dir, filename)
			
			# Convertir tensor a PIL Image y guardar
			if len(image_tensor.shape) == 4:
				# [batch, height, width, channels]
				img_array = image_tensor[0].cpu().numpy()
			elif len(image_tensor.shape) == 3:
				# [height, width, channels]
				img_array = image_tensor.cpu().numpy()
			else:
				raise ValueError(f"Formato de imagen no soportado: {image_tensor.shape}")
			
			# Asegurar que los valores estén en [0, 255]
			if img_array.max() <= 1.0:
				img_array = (img_array * 255).astype(np.uint8)
			else:
				img_array = img_array.astype(np.uint8)
			
			# Convertir a PIL Image y guardar
			img = Image.fromarray(img_array)
			img.save(filepath)
			
			print(f"[AnyTo] Imagen guardada en: {filepath}")
			return filename
			
		except Exception as e:
			print(f"[AnyTo] Error al guardar imagen: {e}")
			return None

	def _save_video_to_output(self, video_path: str, original_filename: Optional[str] = None, prefix: str = "AnyTo") -> Optional[str]:
		"""
		Copia un video a la carpeta output de ComfyUI.
		Args:
			video_path: Ruta del archivo de video a copiar
			original_filename: Nombre de archivo original del backend remoto (opcional)
			prefix: Prefijo para el nombre del archivo si no se proporciona original_filename
		Returns: El nombre del archivo guardado o None si hay error
		"""
		try:
			# Obtener la ruta de output
			if folder_paths:
				output_dir = folder_paths.get_output_directory()
			else:
				# Fallback: intentar encontrar la carpeta output
				comfyui_base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
				output_dir = os.path.join(comfyui_base, "output")
			
			# Crear la carpeta si no existe
			os.makedirs(output_dir, exist_ok=True)
			
			# Usar el nombre original si está disponible, sino generar uno único
			if original_filename:
				# Limpiar el nombre del archivo (eliminar rutas y caracteres especiales)
				filename = os.path.basename(original_filename)
			else:
				# Generar nombre de archivo único
				timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
				ext = os.path.splitext(video_path)[1] or ".mp4"
				filename = f"{prefix}_{timestamp}_{int(time.time() * 1000) % 10000}{ext}"
			
			output_path = os.path.join(output_dir, filename)
			
			# Copiar el archivo
			shutil.copy2(video_path, output_path)
			
			print(f"[AnyTo] Video guardado en: {output_path}")
			return filename
			
		except Exception as e:
			print(f"[AnyTo] Error al guardar video: {e}")
			return None

	def run(self, any_input: Any, output_type: str, api_base: str = "http://127.0.0.1:8188"):
		"""
		Convierte un input de tipo any a tipos específicos según el selector.
		
		Args:
			any_input: Input de tipo any (típicamente la respuesta de RemoteWorkflowAPIExecutor)
			output_type: Tipo de salida seleccionado ("image" por ahora)
			api_base: URL base de la API para descargar imágenes remotas
		"""
		# Limpiar la URL base
		api_base = api_base.rstrip('/') if api_base else None
		
		# Variable para almacenar el preview del video si se crea
		preview_image = None
		
		# Procesar según el tipo de salida seleccionado
		if output_type == "image":
			# Intentar extraer imágenes del input
			images = []
			
			# Si el input es directamente un tensor de PyTorch
			if isinstance(any_input, torch.Tensor):
				if len(any_input.shape) >= 3:
					images.append((any_input, None))  # Guardar tupla (tensor, None)
			
			# Si el input es directamente un array de numpy
			elif isinstance(any_input, np.ndarray):
				if len(any_input.shape) >= 3:
					# Convertir a tensor PyTorch
					if len(any_input.shape) == 3:
						any_input = np.expand_dims(any_input, axis=0)
					img_tensor = torch.from_numpy(any_input.astype(np.float32))
					images.append((img_tensor, None))  # Guardar tupla (tensor, None)
			
			# Si el input es una lista de arrays o tensores
			elif isinstance(any_input, (list, tuple)):
				for item in any_input:
					if isinstance(item, torch.Tensor) and len(item.shape) >= 3:
						images.append((item, None))  # Guardar tupla (tensor, None)
					elif isinstance(item, np.ndarray) and len(item.shape) >= 3:
						if len(item.shape) == 3:
							item = np.expand_dims(item, axis=0)
						img_tensor = torch.from_numpy(item.astype(np.float32))
						images.append((img_tensor, None))  # Guardar tupla (tensor, None)
			
			# Si el input es un diccionario, intentar extraer imágenes
			elif isinstance(any_input, dict):
				print(f"[AnyTo] any_input es un diccionario, claves: {list(any_input.keys())}")
				images = self._extract_images_from_response(any_input, api_base)
				print(f"[AnyTo] Se extrajeron {len(images)} imágenes del diccionario")
			
			# Si encontramos imágenes, guardar y devolver la primera
			if images:
				# Extraer tensor y filename de la tupla
				if isinstance(images[0], tuple):
					image_output, original_filename = images[0]
				else:
					# Compatibilidad con código antiguo (si no es tupla)
					image_output = images[0]
					original_filename = None
				
				print(f"[AnyTo] Devolviendo primera imagen encontrada, shape: {image_output.shape}, filename: {original_filename}")
				
				# Guardar la imagen en la carpeta output usando el nombre original si está disponible
				saved_filename = self._save_image_to_output(image_output, original_filename=original_filename, prefix="AnyTo_Image")
				if saved_filename:
					print(f"[AnyTo] Imagen guardada: {saved_filename}")
			else:
				# Crear una imagen negra por defecto si no se encontraron imágenes (como tensor PyTorch)
				print(f"[AnyTo] No se encontraron imágenes, creando imagen negra por defecto")
				image_output = torch.zeros((1, 512, 512, 3), dtype=torch.float32)
			
			return (image_output,)
		
		elif output_type == "video":
			# Extraer videos del input
			videos = []
			
			print(f"[AnyTo] Modo video seleccionado, procesando any_input")
			
			# Si el input es un diccionario, intentar extraer videos
			if isinstance(any_input, dict):
				videos = self._extract_videos_from_response(any_input, api_base)
			
			# Si el input es una lista, buscar videos en cada elemento
			elif isinstance(any_input, (list, tuple)):
				for item in any_input:
					if isinstance(item, dict):
						item_videos = self._extract_videos_from_response(item, api_base)
						videos.extend(item_videos)
			
			# Devolver el primer video encontrado o None
			# En ComfyUI, VIDEO puede ser una lista de diccionarios cuando viene de la API remota
			# El formato esperado es: [{"filename": "video.mp4", "subfolder": "", "type": "output"}]
			# NOTA: Algunos nodos esperan un objeto VIDEO con métodos, pero cuando el video viene
			# de un servidor remoto, generalmente se maneja como lista de diccionarios
			if videos:
				video_info = videos[0]
				
				# Obtener la información del video
				if isinstance(video_info, dict):
					filename = video_info.get("filename")
					subfolder = video_info.get("subfolder", "")
					video_type = video_info.get("type", "output")
				elif isinstance(video_info, str):
					filename = video_info
					subfolder = ""
					video_type = "output"
				else:
					video_output = None
					print(f"[AnyTo] Formato de video no reconocido: {type(video_info)}")
					filename = None
				
				if filename:
					# Si tenemos api_base (servidor remoto), necesitamos descargar el video
					# y cargarlo como objeto VIDEO válido para ComfyUI
					if api_base:
						# Descargar el video desde el servidor remoto
						try:
							url = f"{api_base}/view"
							params = {
								"filename": filename,
								"subfolder": subfolder,
								"type": video_type
							}
							print(f"[AnyTo] Descargando video desde servidor remoto: {url} con params: {params}")
							
							# Usar context manager para asegurar que la conexión se cierre correctamente
							import tempfile
							with requests.get(url, params=params, timeout=60, stream=True) as response:
								response.raise_for_status()
								
								# Guardar el video temporalmente
								with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_file:
									tmp_path = tmp_file.name
									try:
										for chunk in response.iter_content(chunk_size=8192):
											if chunk:  # Filtrar keep-alive chunks vacíos
												tmp_file.write(chunk)
									except Exception as e:
										# Si hay error durante la descarga, limpiar el archivo temporal
										try:
											os.unlink(tmp_path)
										except:
											pass
										raise e
							
							print(f"[AnyTo] Video descargado temporalmente en: {tmp_path}")
							
							# Guardar el video en la carpeta output de ComfyUI usando el nombre original
							saved_video_filename = self._save_video_to_output(tmp_path, original_filename=filename, prefix="AnyTo_Video")
							
							# Extraer todos los frames del video y enviarlos al output de imágenes
							frames_tensor = self._extract_video_frames(tmp_path)
							if frames_tensor is not None:
								num_frames = frames_tensor.shape[0]
								print(f"[AnyTo] {num_frames} frames extraídos del video, enviando al output de imágenes")
								preview_image = frames_tensor  # Enviar todos los frames al output
							else:
								preview_image = None
							
							# Intentar cargar el video usando load_video si está disponible
							if load_video:
								try:
									# Cargar desde la carpeta output donde lo guardamos
									if folder_paths:
										output_dir = folder_paths.get_output_directory()
									else:
										comfyui_base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
										output_dir = os.path.join(comfyui_base, "output")
									
									output_video_path = os.path.join(output_dir, saved_video_filename) if saved_video_filename else tmp_path
									video_output = load_video(output_video_path)
									print(f"[AnyTo] Video cargado exitosamente como objeto VIDEO")
									if saved_video_filename:
										print(f"[AnyTo] Video guardado: {saved_video_filename}")
									
									# Limpiar el archivo temporal después de cargar
									try:
										os.unlink(tmp_path)
									except:
										pass
								except Exception as e:
									print(f"[AnyTo] Error al cargar video con load_video: {e}")
									# Si falla, usar formato de diccionario como fallback
									if saved_video_filename:
										video_output = [{"filename": saved_video_filename, "subfolder": "", "type": "output"}]
										print(f"[AnyTo] Video guardado: {saved_video_filename}")
									else:
										video_output = [{"filename": filename, "subfolder": subfolder, "type": video_type}]
							else:
								# Si load_video no está disponible, usar formato de diccionario
								if saved_video_filename:
									video_output = [{"filename": saved_video_filename, "subfolder": "", "type": "output"}]
									print(f"[AnyTo] Video guardado: {saved_video_filename}")
								else:
									video_output = [{"filename": os.path.basename(tmp_path), "subfolder": "", "type": "temp"}]
								print(f"[AnyTo] load_video no disponible, usando formato de diccionario")
							
							# Limpiar el archivo temporal si aún existe
							try:
								if os.path.exists(tmp_path):
									os.unlink(tmp_path)
							except:
								pass
						except requests.exceptions.RequestException as e:
							print(f"[AnyTo] Error al descargar video desde servidor remoto: {e}")
							# Fallback: devolver formato de diccionario
							video_output = [{"filename": filename, "subfolder": subfolder, "type": video_type}]
						except Exception as e:
							print(f"[AnyTo] Error inesperado al descargar video: {e}")
							# Fallback: devolver formato de diccionario
							video_output = [{"filename": filename, "subfolder": subfolder, "type": video_type}]
					else:
						# Si no hay api_base, intentar cargar desde el sistema de archivos local
						try:
							# Intentar obtener la ruta base de ComfyUI
							comfyui_base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
							
							# Construir la ruta del archivo de video
							if video_type == "output":
								video_path = os.path.join(comfyui_base, "output", subfolder, filename) if subfolder else os.path.join(comfyui_base, "output", filename)
							elif video_type == "input":
								video_path = os.path.join(comfyui_base, "input", subfolder, filename) if subfolder else os.path.join(comfyui_base, "input", filename)
							else:
								video_path = os.path.join(comfyui_base, video_type, subfolder, filename) if subfolder else os.path.join(comfyui_base, video_type, filename)
							
							# Si el archivo existe localmente, intentar cargarlo
							if os.path.exists(video_path) and load_video:
								print(f"[AnyTo] Cargando video desde ruta local: {video_path}")
								try:
									video_output = load_video(video_path)
									print(f"[AnyTo] Video cargado exitosamente")
								except Exception as e:
									print(f"[AnyTo] Error al cargar video con load_video: {e}, usando formato de diccionario")
									video_output = [{"filename": filename, "subfolder": subfolder, "type": video_type}]
							else:
								# Si no existe localmente, usar formato de diccionario
								video_output = [{"filename": filename, "subfolder": subfolder, "type": video_type}]
								print(f"[AnyTo] Video no encontrado localmente, usando formato de diccionario: {video_output}")
						except Exception as e:
							print(f"[AnyTo] Error al procesar video: {e}, usando formato de diccionario")
							video_output = [{"filename": filename, "subfolder": subfolder, "type": video_type}]
			else:
				# Devolver None - el output de video es opcional
				video_output = None
				print(f"[AnyTo] No se encontraron videos, devolviendo None")
			
			# Si tenemos frames extraídos del video, devolverlos como imagen en el output
			if preview_image is not None:
				# Devolver los frames como imagen en el output
				return (preview_image,)
			
			# Crear una imagen negra por defecto para el output de imagen
			image_output = torch.zeros((1, 512, 512, 3), dtype=torch.float32)
			
			return (image_output,)
		
		else:
			# Tipo no soportado aún
			# Devolver valores por defecto
			image_output = torch.zeros((1, 512, 512, 3), dtype=torch.float32)
			return (image_output,)


NODE_CLASS_MAPPINGS = {
	"AnyTo": AnyTo,
}

NODE_DISPLAY_NAME_MAPPINGS = {
	"AnyTo": "Any To",
}

