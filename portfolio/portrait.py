from io import BytesIO
from PIL import Image, ImageOps, UnidentifiedImageError

def normalize_photo(data):
    """Accept raster photos only, strip metadata, limit decoded pixels and output."""
    try:
        with Image.open(BytesIO(data)) as image:
            if image.format not in ('JPEG','PNG','WEBP') or image.width*image.height>20_000_000 or getattr(image,'is_animated',False):
                raise ValueError('Use a still JPG, PNG or WebP image under 20 megapixels.')
            image=ImageOps.exif_transpose(image)
            image.thumbnail((1200,1200))
            image=image.convert('RGB')
            output=BytesIO(); image.save(output,format='JPEG',quality=88,optimize=True)
            return output.getvalue()
    except (UnidentifiedImageError,OSError,Image.DecompressionBombError, SyntaxError) as exc:
        raise ValueError('The image is invalid or too large.') from exc
