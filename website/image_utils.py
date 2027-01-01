
from PIL import Image, UnidentifiedImageError
import uuid
import warnings


ALLOWED_IMAGE_FORMATS = {
    "JPEG",
    "PNG",
    "WEBP"
}

MAX_IMAGE_DIMENSIONS = (2000, 2000)

IMAGE_EXTENSIONS = {
    "JPEG": "jpg",
    "PNG": "png",
    "WEBP": "webp"
}


def validate_image(image_file):

    try:
        image_file.seek(0)

        # Treat Pillow's decompression warnings as errors.
        with warnings.catch_warnings():
            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )

            # First check the image format and dimensions.
            with Image.open(image_file) as image:

                if image.format not in ALLOWED_IMAGE_FORMATS:
                    return False

                if image.width > MAX_IMAGE_DIMENSIONS[0]:
                    return False

                if image.height > MAX_IMAGE_DIMENSIONS[1]:
                    return False

                image.verify()

            # Reopen and fully decode the image.
            image_file.seek(0)

            with Image.open(image_file) as image:

                if image.format not in ALLOWED_IMAGE_FORMATS:
                    return False

                if image.width > MAX_IMAGE_DIMENSIONS[0]:
                    return False

                if image.height > MAX_IMAGE_DIMENSIONS[1]:
                    return False

                image.load()

        return True

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning
    ):
        return False

    finally:
        image_file.seek(0)


def generate_image_filename(image_file):

    image_file.seek(0)

    with Image.open(image_file) as image:
        image_format = image.format

    if image_format not in IMAGE_EXTENSIONS:
        raise ValueError("Unsupported image format.")

    extension = IMAGE_EXTENSIONS[image_format]

    filename = f"{uuid.uuid4().hex}.{extension}"

    image_file.seek(0)

    return filename
