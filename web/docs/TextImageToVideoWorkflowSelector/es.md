# Selector de Workflow Texto+Imagen a Video

Este nodo selecciona y carga un workflow de texto+imagen a video desde un directorio predefinido, permitiéndote combinar prompts y una imagen de entrada con plantillas de workflow para generación de video.

## Descripción General

El nodo `TextImageToVideoWorkflowSelector` te permite seleccionar un archivo JSON de workflow desde tu directorio de workflows y combinarlo con prompts positivos y negativos junto con una imagen de entrada. Esto es útil para gestionar múltiples plantillas de workflow imagen a video y cambiar rápidamente entre ellas.

## Parámetros

- **positive_prompt** (STRING): El prompt positivo que describe lo que quieres generar en el video. Soporta texto multilínea.
- **negative_prompt** (STRING): El prompt negativo que describe lo que quieres evitar en la generación del video. Soporta texto multilínea.
- **image** (IMAGE): La imagen de entrada que se usará como base o frame inicial para la generación de video.
- **workflow** (SELECT): Un selector desplegable que lista todos los archivos JSON de workflow disponibles en el directorio de workflows.

## Salidas

- **positive_prompt** (STRING): Devuelve el prompt positivo de entrada sin cambios.
- **negative_prompt** (STRING): Devuelve el prompt negativo de entrada sin cambios.
- **image** (IMAGE): Devuelve la imagen de entrada sin cambios.
- **workflow** (STRING): Devuelve el workflow JSON completo como una cadena formateada.

## Directorio de Workflows

El nodo busca archivos de workflow en:
- `$COMFY_HOME/workflows/text-image-to-video` (si la variable de entorno `COMFY_HOME` está configurada)
- `ComfyUI/workflows/text-image-to-video` (fallback)

El directorio se creará automáticamente si no existe. Solo se listan archivos `.json` en el selector de workflow.

## Uso

1. Coloca tus archivos JSON de workflow en el directorio de workflows (`$COMFY_HOME/workflows/text-image-to-video` o `ComfyUI/workflows/text-image-to-video`).
2. Añade el nodo `TextImageToVideoWorkflowSelector` a tu workflow.
3. Conecta una imagen de entrada al input `image`.
4. Introduce tus prompts positivos y negativos para la generación de video.
5. Selecciona el workflow deseado del menú desplegable.
6. Conecta las salidas a nodos ejecutores de workflow u otros nodos de procesamiento.

## Notas

- Los archivos de workflow se ordenan automáticamente alfabéticamente en el menú desplegable.
- Si no se encuentran archivos de workflow, estará disponible una opción vacía.
- El workflow JSON se formatea con indentación adecuada para facilitar la lectura.
- Los errores al leer o parsear archivos de workflow se registrarán en la consola.
- La imagen de entrada se pasa sin cambios, permitiéndote usarla en nodos posteriores.
- Los workflows de generación de video típicamente requieren más recursos computacionales que la generación de imágenes.

