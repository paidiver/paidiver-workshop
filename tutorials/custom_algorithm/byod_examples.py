"""Ten image-level Custom Layer examples for Tutorial 5."""

import cv2
import numpy as np
from paidiverpy.custom_layer import CustomLayer


def _unit_image(image):
    """Convert an unsigned integer image or a unit-range float image."""
    scale = np.iinfo(image.dtype).max if np.issubdtype(image.dtype, np.unsignedinteger) else 1
    return image.astype(np.float32) / scale, scale


def _restore(image, scale, dtype):
    return (np.clip(image, 0, 1) * scale).astype(dtype)


class ImageExamples(CustomLayer):
    """Choose a static method by setting the custom step's YAML name."""

    @staticmethod
    def lift_shadows(image_data, params=None, **kwargs):
        """Apply a gentle gamma curve."""
        image, scale = _unit_image(image_data)
        return _restore(image**0.85, scale, image_data.dtype)

    @staticmethod
    def reduce_brightness(image_data, params=None, **kwargs):
        """Lower image brightness by multiplying by 0.9."""
        image, scale = _unit_image(image_data)
        return _restore(image * 0.9, scale, image_data.dtype)

    @staticmethod
    def stretch_contrast(image_data, params=None, **kwargs):
        """Stretch the shared 2nd to 98th percentile range."""
        image, scale = _unit_image(image_data)
        low, high = np.percentile(image, [2, 98])
        if high <= low:
            return image_data.copy()
        return _restore((image - low) / (high - low), scale, image_data.dtype)

    @staticmethod
    def rebalance_rgb(image_data, params=None, **kwargs):
        """Apply mild channel gains to RGB images."""
        if image_data.shape[-1] != 3:
            return image_data.copy()
        image, scale = _unit_image(image_data)
        gains = np.array([1.10, 1.0, 0.95], dtype=np.float32)
        return _restore(image * gains, scale, image_data.dtype)

    @staticmethod
    def reduce_speckle(image_data, params=None, **kwargs):
        """Use a three-pixel median filter, independently on each channel."""
        return np.stack(
            [cv2.medianBlur(band, 3) for band in np.moveaxis(image_data, -1, 0)],
            axis=-1,
        )

    @staticmethod
    def smooth_texture(image_data, params=None, **kwargs):
        """Gently smooth texture with a Gaussian filter."""
        result = cv2.GaussianBlur(image_data, (0, 0), sigmaX=0.7)
        return result.reshape(image_data.shape)

    @staticmethod
    def sharpen_edges(image_data, params=None, **kwargs):
        """Add a small amount of high-frequency detail."""
        image, scale = _unit_image(image_data)
        blurred = cv2.GaussianBlur(image, (0, 0), sigmaX=1.0).reshape(image.shape)
        return _restore(image + 0.35 * (image - blurred), scale, image_data.dtype)

    @staticmethod
    def flatten_illumination(image_data, params=None, **kwargs):
        """Subtract part of a broad brightness gradient."""
        image, scale = _unit_image(image_data)
        background = cv2.GaussianBlur(image, (0, 0), sigmaX=16).reshape(image.shape)
        corrected = image - 0.4 * (background - background.mean(axis=(0, 1)))
        return _restore(corrected, scale, image_data.dtype)

    @staticmethod
    def emphasize_bright_objects(image_data, params=None, **kwargs):
        """Extract small bright features with a morphological top hat."""
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
        result = cv2.morphologyEx(image_data, cv2.MORPH_TOPHAT, kernel)
        return result.reshape(image_data.shape)

    @staticmethod
    def invert_intensity(image_data, params=None, **kwargs):
        """Reverse the intensity range of each channel."""
        image, scale = _unit_image(image_data)
        return _restore(1 - image, scale, image_data.dtype)
