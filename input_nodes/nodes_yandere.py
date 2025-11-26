# Nodos personalizados para ComfyUI - Experimental_Nodes
# Nodo: YandereRandomTags - Obtiene tags de un post aleatorio de Yande.re

import requests
import xml.etree.ElementTree as ET
import random

class YandereRandomTags:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "tags": ("STRING", {
                    "default": "",
                    "multiline": False,
                    "placeholder": "Ej: 1girl (deja vacío para random)",
                }),
                "rating": (["safe", "questionable", "explicit", "any"], {"default": "any"}),
            },
            "optional": {
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
            }
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        return float("nan")

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("tags",)
    FUNCTION = "run"
    CATEGORY = "Comfy_API_Executors_Nodes"
    OUTPUT_NODE = False

    def run(self, tags="", rating="any", seed=0):
        # Yande.re API (XML) - Usamos order:random para obtener posts aleatorios
        api_url = "https://yande.re/post.xml"
        
        # Construir query
        query_parts = []
        if tags and tags.strip():
            query_parts.append(tags.strip())
        
        # Siempre añadimos order:random para obtener variabilidad
        if "order:random" not in query_parts:
            query_parts.append("order:random")
            
        if rating != "any":
            query_parts.append(f"rating:{rating}")
            
        final_tags = " ".join(query_parts)
        
        try:
            params = {
                "limit": 1,
                "tags": final_tags
            }

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
            }
            
            print(f"[YandereRandomTags] Requesting: {api_url} with tags: '{final_tags}'")
            
            response = requests.get(api_url, params=params, headers=headers, timeout=15)
            response.raise_for_status()
            
            # Parsear XML
            root = ET.fromstring(response.content)
            
            # Buscar el primer elemento 'post'
            post = root.find('post')
            
            if post is not None:
                raw_tags = post.get('tags', '')
                # Yande.re devuelve tags separados por espacios
                formatted_tags = raw_tags.replace(" ", ", ")
                print(f"[YandereRandomTags] Success! Post ID: {post.get('id')}")
                return (formatted_tags,)
            else:
                print(f"[YandereRandomTags] No se encontraron posts para: {final_tags}")
                return ("",)
            
        except Exception as e:
            print(f"[YandereRandomTags] Error: {e}")
            return ("",)

NODE_CLASS_MAPPINGS = {
    "YandereRandomTags": YandereRandomTags,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "YandereRandomTags": "Yande.re Random Tags",
}

