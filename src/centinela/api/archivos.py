"""Lectura segura de archivos .cnl subidos (RNF6: máximo 1 MB)."""

from fastapi import HTTPException, UploadFile

from centinela.config import obtener_configuracion

EXTENSION = ".cnl"


async def leer_cnl(archivo: UploadFile) -> str:
    nombre = archivo.filename or ""
    if not nombre.lower().endswith(EXTENSION):
        raise HTTPException(415, f"Solo se aceptan archivos {EXTENSION}.")
    limite = obtener_configuracion().max_tamano_archivo_bytes
    contenido = await archivo.read(limite + 1)
    if len(contenido) > limite:
        raise HTTPException(413, f"El archivo supera el máximo de {limite // 1024} KB.")
    try:
        return contenido.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(422, "El archivo debe estar en UTF-8.") from None
