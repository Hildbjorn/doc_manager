"""
Утилиты для работы с файлами и изображениями.
"""

import hashlib
import os
import re

import pytils
from PIL import Image


class FileUtils:
    """Утилиты для работы с файлами."""

    @staticmethod
    def set_correct_file_path(instance, filename):
        """Формирует путь сохранения файла по классу, объекту и каталогу."""
        try:
            value = pytils.translit.translify(f'{filename}')
        except Exception:
            value = filename

        name, ext = os.path.splitext(value)
        name = re.sub(r'[\W]', '_', name.strip())[:50]
        file_name = f'{name}{ext}'.lower()

        class_name = instance.__class__.__name__.lower()
        dir_name = getattr(instance.__class__, 'dir_name', 'files').lower()

        named_folder = (
            getattr(instance, 'slug', None)
            or getattr(instance, 'nic_name', None)
            or str(getattr(instance, 'id', 'no_id'))
        )

        if named_folder:
            named_folder = re.sub(r'[\W]', '_', str(named_folder).strip())
            if len(named_folder) > 50:
                digest = hashlib.md5(named_folder.encode()).hexdigest()[:8]
                named_folder = f'{named_folder[:20]}_{digest}'
        else:
            named_folder = 'no_id'

        path = f'{class_name}/{named_folder}/{dir_name}/'
        file_path = path + file_name

        if len(file_path) > 200:
            short_hash = hashlib.md5(named_folder.encode()).hexdigest()[:12]
            path = f'{class_name}/{short_hash}/{dir_name}/'
            file_path = path + file_name

        return file_path

    @staticmethod
    def remove_empty_dirs(path):
        """Удаляет пустые каталоги в указанной директории."""
        for root, dirs, _files in os.walk(path, topdown=False):
            for dir_name in dirs:
                dir_path = os.path.join(root, dir_name)
                try:
                    os.rmdir(dir_path)
                except OSError:
                    pass

    @staticmethod
    def generate_file_path(instance, filename: str, directory: str = 'files') -> str:
        """Генерирует путь для сохранения файла."""
        try:
            transliterated = pytils.translit.translify(filename)
            name, ext = os.path.splitext(transliterated)
            name = re.sub(r'[\W]+', '_', name.strip())
            file_name = f'{name}{ext}'.lower()

            class_name = instance.__class__.__name__.lower()
            named_folder = (
                getattr(instance, 'slug', None)
                or getattr(instance, 'nic_name', None)
                or str(getattr(instance, 'id', 'no_id'))
            )
            named_folder = (
                re.sub(r'[\W]+', '_', str(named_folder).strip())
                if named_folder
                else 'no_id'
            )

            return os.path.join(
                f'{class_name}/{named_folder}/{directory}/',
                file_name,
            )
        except Exception:
            return f'uploads/{filename}'

    @staticmethod
    def resize_and_crop_image(
        image_path: str,
        max_size: tuple[int, int] = (150, 150),
        quality: int = 85,
    ) -> None:
        """Вписывает изображение в холст ровно max_size с сохранением пропорций."""
        if not os.path.exists(image_path):
            raise FileNotFoundError(f'Файл не найден: {image_path}')

        if max_size[0] <= 0 or max_size[1] <= 0:
            raise ValueError('Размер должен быть положительным числом.')

        try:
            with Image.open(image_path) as img:
                width, height = img.size
                if width == max_size[0] and height == max_size[1]:
                    return

                scale = min(max_size[0] / width, max_size[1] / height)
                new_width = int(width * scale)
                new_height = int(height * scale)
                img = img.resize((new_width, new_height), Image.LANCZOS)

                paste_x = (max_size[0] - new_width) // 2
                paste_y = (max_size[1] - new_height) // 2

                is_png = image_path.lower().endswith(('.png', '.gif', '.bmp'))
                if is_png:
                    if img.mode != 'RGBA':
                        img = img.convert('RGBA')
                    canvas = Image.new('RGBA', max_size, (0, 0, 0, 0))
                    canvas.paste(img, (paste_x, paste_y), img)
                    canvas.save(image_path, optimize=True)
                else:
                    if img.mode != 'RGB':
                        img = img.convert('RGB')
                    canvas = Image.new('RGB', max_size, (255, 255, 255))
                    canvas.paste(img, (paste_x, paste_y))
                    canvas.save(image_path, 'JPEG', quality=quality, optimize=True)
        except Exception as exc:
            raise RuntimeError(f'Ошибка при обработке изображения: {exc}') from exc

    @staticmethod
    def resize_with_transparent_background(
        image_path: str,
        max_size: tuple[int, int] = (150, 150),
        background_color: tuple[int, int, int, int] = (255, 255, 255, 0),
    ) -> None:
        """Изменяет размер изображения с прозрачным фоном."""
        if not os.path.exists(image_path):
            raise FileNotFoundError(f'Файл не найден: {image_path}')

        try:
            with Image.open(image_path) as img:
                width, height = img.size
                scale = (
                    max_size[0] / width
                    if width > height
                    else max_size[1] / height
                )
                new_width = int(width * scale)
                new_height = int(height * scale)
                img = img.resize((new_width, new_height), Image.LANCZOS)

                new_img = Image.new('RGBA', max_size, background_color)
                left = (max_size[0] - new_width) // 2
                top = (max_size[1] - new_height) // 2
                if img.mode == 'RGBA':
                    new_img.paste(img, (left, top), img)
                else:
                    new_img.paste(img, (left, top))
                new_img.save(image_path, 'PNG', optimize=True)
        except Exception as exc:
            raise RuntimeError(f'Ошибка при обработке изображения: {exc}') from exc

    @staticmethod
    def remove_empty_directories(root_path: str, dry_run: bool = False) -> int:
        """Удаляет пустые директории и возвращает количество удалённых."""
        if not os.path.exists(root_path):
            raise FileNotFoundError(f'Директория не найдена: {root_path}')

        removed_count = 0
        try:
            for root, dirs, _files in os.walk(root_path, topdown=False):
                for dir_name in dirs:
                    dir_path = os.path.join(root, dir_name)
                    try:
                        if not os.listdir(dir_path):
                            if not dry_run:
                                os.rmdir(dir_path)
                            removed_count += 1
                    except (OSError, PermissionError):
                        continue
        except Exception:
            pass
        return removed_count

    @staticmethod
    def get_file_size(file_path: str, human_readable: bool = True) -> str:
        """Получает размер файла."""
        try:
            size = os.path.getsize(file_path)
            if human_readable:
                for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
                    if size < 1024.0:
                        return f'{size:.1f} {unit}'
                    size /= 1024.0
                return f'{size:.1f} PB'
            return str(size)
        except (OSError, FileNotFoundError):
            return '0 B'
