import os
import sys
import argparse
import subprocess
import glob

def main():
    parser = argparse.ArgumentParser(description="Wrapper inteligente para saltar ejecuciones si el output existe.")
    
    # Argumentos
    parser.add_argument("--check", required=True, help="Ruta del archivo, carpeta o patrón (ej: *.csv) que debería generar este comando.")
    parser.add_argument("--cmd", required=True, help="El comando real a ejecutar si el archivo no existe (entre comillas).")
    parser.add_argument("--force", action="store_true", help="Si se activa, ejecuta el comando aunque el archivo exista.")
    parser.add_argument("--job", required=True, help="Nombre del job actual")
    args = parser.parse_args()
    
    only_run_env = os.environ.get("ONLY_RUN", "").strip()
    if only_run_env:
        # Convertimos "job1, job2" en una lista limpia
        allowed_jobs = [j.strip() for j in only_run_env.split(",")]
        if args.job not in allowed_jobs:
            print(f"🎯 [MODO FRANCOTIRADOR] El job '{args.job}' no está en la variable ONLY_RUN.")
            print("⏩ Saltando ejecución y forzando éxito (pass-through).")
            sys.exit(0)
    # Combinamos el argumento --force con la variable de entorno de GitLab
    env_force = os.environ.get("FORCE_RESTART", "false").lower() == "true"
    force_execution = args.force or env_force

    is_completed = False
    matched_path = args.check

    # 1. Verificación de existencia (Soporte para Wildcards y Carpetas)
    if '*' in args.check or '?' in args.check:
        # Si tiene asteriscos, usamos glob para buscar coincidencias
        matching_files = glob.glob(args.check)
        if matching_files:
            is_completed = True
            matched_path = matching_files[0] # Cogemos el primero que coincida como prueba de que existe
    else:
        # Si es una ruta estática (archivo directo o carpeta)
        if os.path.exists(args.check):
            if os.path.isdir(args.check):
                # Si es una carpeta, comprobamos que NO esté vacía
                if os.listdir(args.check):
                    is_completed = True
                else:
                    print(f"⚠️ [WRAPPER] La carpeta '{args.check}' existe pero está VACÍA.")
            else:
                # Si es un archivo normal y existe
                is_completed = True

    # 2. Lógica de Salto (Skip)
    if is_completed and not force_execution:
        print(f"✅ [SMART SKIP] ¡Paso ya completado! Detectado: '{matched_path}'. Saltando ejecución.")
        sys.exit(0) # Salimos con éxito (GitLab lo verá verde y pasará al siguiente job en 1 segundo)

    # 3. Preparación para Ejecución
    if force_execution:
        print(f"⚠️ [FORCE] Se ha forzado la regeneración. Ignorando si '{args.check}' existía.")
    else:
        print(f"⚙️ [EXEC] El objetivo '{args.check}' no se encontró o está vacío. Iniciando proceso...")

    # 4. Ejecución real
    try:
        # Ejecutamos el comando pasado en --cmd
        subprocess.run(args.cmd, shell=True, check=True)
        
        # 5. Verificación post-ejecución (Opcional)
        # Volvemos a comprobar si el archivo/patrón se ha generado
        success_check = False
        if '*' in args.check or '?' in args.check:
            success_check = len(glob.glob(args.check)) > 0
        else:
            success_check = os.path.exists(args.check) and (not os.path.isdir(args.check) or len(os.listdir(args.check)) > 0)

        if not success_check:
            print(f"⚠️ [WARNING] El comando terminó con éxito pero no parece haber generado el objetivo: '{args.check}'.")

    except subprocess.CalledProcessError as e:
        print(f"❌ [ERROR] El comando falló con código de salida: {e.returncode}")
        sys.exit(e.returncode)

if __name__ == "__main__":
    main()