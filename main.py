import os
import time
from multiprocessing import Pool
from PIL import Image


def process_single_image(args):
    filename, src_dir, dest_dir = args
    src_path = os.path.join(src_dir, filename)
    dest_path = os.path.join(dest_dir, f"out_{filename}")

    try:
        with Image.open(src_path) as img:
            img = img.transpose(Image.ROTATE_270)
            img = img.resize((800, 600), Image.LANCZOS)
            img = img.convert("L")
            img.save(dest_path, "JPEG")
    except Exception as e:
        print(f"Ошибка при обработке файла {filename}: {e}")


def run_sequential(files, src_dir, dest_dir):
    for file in files:
        process_single_image((file, src_dir, dest_dir))


def run_parallel(files, src_dir, dest_dir):
    tasks = [(file, src_dir, dest_dir) for file in files]
    with Pool() as pool:
        pool.map(process_single_image, tasks)


if __name__ == "__main__":
    SRC_DIR = "source_images"
    DEST_DIR = "processed"

    if not os.path.exists(DEST_DIR):
        os.makedirs(DEST_DIR)

    if not os.path.exists(SRC_DIR):
        print(f"Ошибка: Исходная папка '{SRC_DIR}' не найдена!")
        exit()

    image_files = [
        f
        for f in os.listdir(SRC_DIR)
        if f.lower().endswith((".jpg", ".jpeg"))
    ]

    if not image_files:
        print(f"В папке '{SRC_DIR}' не найдено изображений формата JPG/JPEG.")
        exit()

    print(f"Найдено файлов для обработки: {len(image_files)}\n")

    print("Запуск последовательной обработки...")
    start_time = time.time()
    run_sequential(image_files, SRC_DIR, DEST_DIR)
    seq_duration = time.time() - start_time
    print(f"Последовательная обработка завершена за: {seq_duration:.4f} сек.\n")

    for f in os.listdir(DEST_DIR):
        try:
            os.remove(os.path.join(DEST_DIR, f))
        except Exception:
            pass

    print("Запуск параллельной обработки (multiprocessing)...")
    start_time = time.time()
    run_parallel(image_files, SRC_DIR, DEST_DIR)
    para_duration = time.time() - start_time
    print(f"Параллельная обработка завершена за: {para_duration:.4f} сек.\n")

    print("-" * 40)
    print(f"Ускорение: в {seq_duration / para_duration:.2f} раз(а).")
    print("-" * 40)