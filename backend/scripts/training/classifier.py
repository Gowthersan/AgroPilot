"""Model and input transforms shared by training and offline inference."""
from PIL import Image, ImageOps
from torch import nn
from torchvision import transforms
from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

WEIGHTS = MobileNet_V3_Small_Weights.IMAGENET1K_V1
MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)


def format_leaf(picture: Image.Image) -> Image.Image:
    rgb = ImageOps.exif_transpose(picture).convert("RGB")
    return ImageOps.pad(rgb, (256, 256), method=Image.Resampling.LANCZOS)


def image_transform(training: bool = False) -> transforms.Compose:
    steps = [transforms.Resize((224, 224), antialias=True)]
    if training:
        steps.extend([
            transforms.RandomHorizontalFlip(),
            transforms.RandomAffine(12, translate=(0.04, 0.04)),
            transforms.ColorJitter(brightness=0.10, contrast=0.10, saturation=0.08),
        ])
    return transforms.Compose([*steps, transforms.ToTensor(), transforms.Normalize(MEAN, STD)])


def build_classifier(class_count: int, pretrained: bool = False) -> nn.Module:
    model = mobilenet_v3_small(weights=WEIGHTS if pretrained else None)
    model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, class_count)
    return model
