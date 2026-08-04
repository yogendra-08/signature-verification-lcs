from dataclasses import dataclass


@dataclass
class Config:
    image_width: int = 300
    image_height: int = 150
    blur_kernel: tuple = (5, 5)
    threshold_block_size: int = 11
    threshold_C: int = 2
    similarity_threshold: float = 65.0  # percent


cfg = Config()
