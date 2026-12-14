from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, ImageDraw, ImageFilter

from app.utils.image_preprocessing import (
    image_quality_metadata,
    prepare_pil_image,
    save_rgb_jpeg,
)


class ImagePreprocessingTests(unittest.TestCase):
    def test_blur_reduces_edge_variance(self):
        image = Image.new("RGB", (80, 100), "white")
        ImageDraw.Draw(image).rectangle((10, 20, 50, 60), fill="black")
        blurred = image.filter(ImageFilter.GaussianBlur(3))
        self.assertGreater(
            image_quality_metadata(image)["edge_variance"],
            image_quality_metadata(blurred)["edge_variance"],
        )

    def test_storage_retains_dimensions_and_inference_resizes_to_rgb(self):
        data = BytesIO()
        image = Image.new("RGBA", (32, 97), "white")
        ImageDraw.Draw(image).rectangle((10, 20, 20, 60), fill="black")
        image.save(data, format="PNG")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "image.jpg"
            metadata = save_rgb_jpeg(data.getvalue(), path)
            self.assertEqual((metadata["width"], metadata["height"]), (32, 97))
            self.assertEqual(metadata["format"], "JPEG")
            self.assertGreater(metadata["edge_variance"], 0)
            with Image.open(path) as stored:
                self.assertEqual((stored.format, stored.mode, stored.size), ("JPEG", "RGB", (32, 97)))
            prepared = prepare_pil_image(str(path))
            self.assertEqual((prepared.mode, prepared.size), ("RGB", (224, 224)))
