# Usa una imagen base ligera para ARM (ideal para RPi Zero)
# Usamos python:3.11-slim-bookworm ya que es compatible con ARMv7/v6 (RPi Zero)
FROM python:3.11-slim-bookworm AS base

# Establece el directorio de trabajo dentro del contenedor
WORKDIR /app

# Copia los requirements e instala las dependencias primero para cachear la capa
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia el código de la aplicación
COPY app.py .

# Expone el puerto que usa Flask
EXPOSE 5000

# Comando para iniciar la aplicación (usando Flask para simplicidad)
# Si instalaste gunicorn, el comando ideal sería: CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
CMD ["python", "app.py"]