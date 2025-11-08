import io
import time
from typing import List, Tuple

from PIL import Image
import torch
from torchvision import transforms, models


DEFAULT_LABELS = [
    "Black Measles",
    "Black Rot", 
    "Healthy",
    "Isariopsis Leaf Spot",
]


def build_model(num_classes: int, device: torch.device):
    """Build a ResNet18 base model and return it on the given device.

    Assumption: the provided .pth is a ResNet18 state_dict. If your model
    uses a different architecture, update this function accordingly.
    """
    model = models.resnet18(pretrained=False)
    model.fc = torch.nn.Linear(model.fc.in_features, num_classes)
    model = model.to(device)
    model.eval()
    return model


def build_model_by_name(name: str, num_classes: int, device: torch.device, use_custom_head: bool = True):
    """Create model by name. Supports common torchvision backbones used in checkpoints."""
    name = (name or "").lower()
    if "resnet18" in name or name == "resnet":
        m = models.resnet18(pretrained=False)
    elif "resnet34" in name:
        m = models.resnet34(pretrained=False)
    elif "resnet50" in name:
        m = models.resnet50(pretrained=False)
    elif "resnet101" in name:
        m = models.resnet101(pretrained=False)
    elif "resnet152" in name:
        m = models.resnet152(pretrained=False)
    elif "mobilenet" in name:
        m = models.mobilenet_v2(pretrained=False)
    else:
        # fallback to resnet18
        m = models.resnet18(pretrained=False)

    # adapt final layer
    if hasattr(m, "fc"):
        in_features = m.fc.in_features
        if use_custom_head:
            # Create a custom classifier head matching the checkpoint structure
            # Checkpoint has fc.1 and fc.4, so we need indices to match:
            # [0] Identity, [1] Linear, [2] ReLU, [3] Dropout, [4] Linear
            m.fc = torch.nn.Sequential(
                torch.nn.Identity(),  # [0] - placeholder to match checkpoint indexing
                torch.nn.Linear(in_features, 512),  # [1]
                torch.nn.ReLU(),  # [2]
                torch.nn.Dropout(0.5),  # [3]
                torch.nn.Linear(512, num_classes)  # [4]
            )
        else:
            m.fc = torch.nn.Linear(in_features, num_classes)
    elif hasattr(m, "classifier"):
        # mobilenet has classifier as sequential
        try:
            in_f = m.classifier[-1].in_features
            m.classifier[-1] = torch.nn.Linear(in_f, num_classes)
        except Exception:
            m.classifier = torch.nn.Linear(m.classifier.in_features, num_classes)

    m = m.to(device)
    m.eval()
    return m


def load_model(path: str, labels: List[str] = None, device: torch.device = None):
    """Attempt to load a model from path. Returns (model, labels).

    Loading strategy:
    1. Try loading state_dict into ResNet18 (common pattern for small projects).
    2. Try torch.jit.load (scripted/traced model).
    If both fail, an exception is raised with instructions.
    """
    if device is None:
        device = torch.device("cpu")

    if labels is None:
        labels = None  # allow checkpoint to override if it contains class names

    num_classes = len(labels) if labels is not None else len(DEFAULT_LABELS)

    # First, try to torch.load the file and inspect what we got. This covers
    # state_dicts, saved dicts, or even pickled nn.Modules.
    try:
        raw = torch.load(path, map_location=device)
    except Exception as e_load:
        # If torch.load fails, try torch.jit.load (scripted/traced model)
        try:
            m = torch.jit.load(path, map_location=device)
            m.eval()
            return m, labels
        except Exception as e_jit:
            raise RuntimeError(
                f"Failed to load file '{path}' using torch.load and torch.jit.load.\n"
                "torch.load error: {0}\n".format(e_load)
                + "torch.jit.load error: {0}\n".format(e_jit)
                + "If your model is a TorchScript file, ensure it is a valid scripted/traced model.\n"
                "If it's a state_dict, ensure it's compatible with ResNet18 or update `build_model()` accordingly."
            )

    # If torch.load succeeded, try to interpret `raw`.
    # Case A: it's an actual Module (pickled model)
    if isinstance(raw, torch.nn.Module):
        raw.eval()
        # try to infer labels from raw if possible
        if labels is None and isinstance(getattr(raw, "class_names", None), (list, tuple)):
            labels = list(raw.class_names)
        return raw, labels or DEFAULT_LABELS

    # Case B: it's a dict. It may contain a state_dict under several common keys.
    if isinstance(raw, dict):
        # Common keys that may contain the state dict
        for key in ("state_dict", "model_state_dict", "model", "state", "net", "model_state"):
            if key in raw:
                state = raw[key]
                break
        else:
            state = raw

        # If checkpoint contains class names, prefer them as labels
        if labels is None and "class_names" in raw and isinstance(raw["class_names"], (list, tuple)):
            labels = list(raw["class_names"])
        if labels is None and "class_to_idx" in raw and isinstance(raw["class_to_idx"], dict):
            # try to recover class order from class_to_idx mapping
            try:
                labels = [None] * len(raw["class_to_idx"])
                for k, v in raw["class_to_idx"].items():
                    labels[v] = k
            except Exception:
                labels = None

        # If state looks like a mapping of parameter tensors, try to load into a reconstructed model
        if isinstance(state, dict):
            # Heuristic: check if any value is a Tensor
            some_tensor = any(isinstance(v, torch.Tensor) for v in state.values())
            if some_tensor:
                # if checkpoint contains config with model_type, use it
                ckpt_model_type = None
                if isinstance(raw, dict) and "config" in raw and isinstance(raw["config"], dict):
                    ckpt_model_type = raw["config"].get("model_type")
                    # override num_classes if provided in config
                    num_classes = raw["config"].get("num_classes", num_classes)
                # if labels were not provided, try to infer num_classes from labels or state
                if labels is not None:
                    num_classes = len(labels)

                model = build_model_by_name(ckpt_model_type, num_classes, device)

                # handle wrapped DataParallel keys that start with 'module.' by trying multiple strategies
                try:
                    model.load_state_dict(state)
                except RuntimeError as e_strict:
                    # try relaxed loading by stripping 'module.' prefix and using strict=False
                    new_state = {}
                    for k, v in state.items():
                        new_key = k.replace('module.', '') if k.startswith('module.') else k
                        new_state[new_key] = v
                    try:
                        model.load_state_dict(new_state, strict=False)
                    except Exception:
                        raise RuntimeError(
                            "Failed to load state_dict into model built for checkpoint.\n"
                            "Your checkpoint may use a different/custom architecture. Update `build_model_by_name()` to support it or provide a TorchScript model.\n"
                            f"Underlying error: {e_strict}"
                        )
                model.eval()
                return model, labels

    # Last resort: we couldn't interpret the checkpoint
    raise RuntimeError(
        f"Failed to load model from {path}. Tried torch.load (state_dicts and pickled Modules) and torch.jit.load.\n"
        "Common fixes:\n"
        " - If you saved a full model using `torch.save(model)`, try saving a state_dict instead: `torch.save(model.state_dict(), path)`, or provide the model class to reconstruct it.\n"
        " - If you used a custom architecture, update `build_model()` to reconstruct it before loading the state_dict.\n"
        " - If you have a scripted/traced model, provide a valid TorchScript file and ensure torch.jit.load can read it.\n"
    )


def preprocess_image(image_bytes: bytes) -> torch.Tensor:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    transform = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    return transform(img).unsqueeze(0)


def predict(model, image_bytes: bytes, labels: List[str]):
    device = next(model.parameters()).device if hasattr(model, "parameters") else torch.device("cpu")
    x = preprocess_image(image_bytes).to(device)
    with torch.no_grad():
        out = model(x)
        if isinstance(out, tuple):
            out = out[0]
        probs = torch.nn.functional.softmax(out, dim=1).cpu().numpy()[0]
    top_idx = int(probs.argmax())
    return {
        "disease": labels[top_idx],
        "confidence": float(probs[top_idx]),
        "probabilities": {labels[i]: float(probs[i]) for i in range(len(labels))},
        "timestamp": int(time.time()),
    }
