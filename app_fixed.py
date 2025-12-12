import chainlit as cl
from PIL import Image
import os
import logging
import torch
import torch.nn.functional as F
from torchvision import transforms, models
import json
import requests
from io import BytesIO

# Set up logging first
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import huggingface_hub for model downloading
try:
    from huggingface_hub import hf_hub_download, snapshot_download
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False
    logger.warning("huggingface_hub not available. Install it with: pip install huggingface_hub")

# Global variables for model
model = None
model_is_trained = False  # Track if model is trained or untrained
CLASS_NAMES = None  # Will be loaded from model checkpoint dynamically
NUM_CLASSES = None  # Will be determined from model output dynamically

def get_disease_name(class_idx: int) -> str:
    """Get human-readable disease name from class index.
    Uses class names from the loaded model, not hardcoded values."""
    global CLASS_NAMES, NUM_CLASSES
    
    # If class names are loaded from model, use them
    if CLASS_NAMES is not None and len(CLASS_NAMES) > 0:
        if 0 <= class_idx < len(CLASS_NAMES):
            name = CLASS_NAMES[class_idx]
            # Format the name nicely
            if isinstance(name, str):
                # Handle different formats
                if "___" in name:
                    crop, disease = name.split("___", 1)
                    crop = crop.replace("_", " ").replace("(including sour)", "(Including Sour)")
                    disease = disease.replace("_", " ")
                    return f"{crop} - {disease}"
                elif "_" in name:
                    return name.replace("_", " ")
                else:
                    return name
            return str(name)
        return f"Unknown Class {class_idx} (model has {len(CLASS_NAMES)} classes)"
    
    # Fallback if no class names loaded
    if NUM_CLASSES is not None:
        if 0 <= class_idx < NUM_CLASSES:
            return f"Class {class_idx}"
        return f"Unknown Class {class_idx} (model has {NUM_CLASSES} classes)"
    
    # Last resort fallback
    return f"Class {class_idx}"

# Image preprocessing pipeline
preprocess = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

def download_pretrained_model():
    """Download a pre-trained plant disease model from Hugging Face."""
    if not HF_AVAILABLE:
        logger.warning("huggingface_hub not available. Cannot download pre-trained model.")
        logger.info("Install it with: pip install huggingface_hub")
        return None
    
    # Create models directory if it doesn't exist
    models_dir = "./models"
    os.makedirs(models_dir, exist_ok=True)
    
    # List of pre-trained models to try (in order of preference)
    # Note: These models may have different architectures, so we'll try to load them flexibly
    model_repos = [
        {
            "repo_id": "Abuzaid01/plant_detector",
            "description": "EfficientNet-B2 trained on PlantVillage"
        },
        {
            "repo_id": "kero2111/Plant_Disease",
            "description": "InceptionResNetV2 trained on PlantVillage (38 classes)"
        }
    ]
    
    for model_info in model_repos:
        try:
            logger.info(f"🔍 Attempting to download model from: {model_info['repo_id']}")
            logger.info(f"   Description: {model_info['description']}")
            
            # Try to download the entire repository first (more reliable)
            try:
                repo_path = snapshot_download(
                    repo_id=model_info['repo_id'],
                    cache_dir=None,
                    local_dir=os.path.join(models_dir, model_info['repo_id'].replace('/', '_')),
                    local_dir_use_symlinks=False
                )
                logger.info(f"✅ Successfully downloaded repository to: {repo_path}")
                
                # Look for model files in the downloaded directory
                possible_filenames = [
                    "pytorch_model.bin",
                    "model.safetensors",
                    "model.pt",
                    "pytorch_model.pt",
                    "model.pth",
                    "best_model.pth",
                    "checkpoint.pth"
                ]
                
                for filename in possible_filenames:
                    model_path = os.path.join(repo_path, filename)
                    if os.path.exists(model_path):
                        logger.info(f"✅ Found model file: {model_path}")
                        return model_path
                
                # If no specific file found, return the directory
                logger.info(f"✅ Using repository directory: {repo_path}")
                return repo_path
                
            except Exception as e:
                logger.debug(f"Failed to download repository: {str(e)}")
                # Try individual file download as fallback
                possible_filenames = [
                    "pytorch_model.bin",
                    "model.safetensors",
                    "model.pt",
                    "pytorch_model.pt"
                ]
                
                for filename in possible_filenames:
                    try:
                        downloaded_path = hf_hub_download(
                            repo_id=model_info['repo_id'],
                            filename=filename,
                            cache_dir=None,
                            local_dir=os.path.join(models_dir, model_info['repo_id'].replace('/', '_')),
                            local_dir_use_symlinks=False
                        )
                        if os.path.exists(downloaded_path):
                            logger.info(f"Successfully downloaded model: {downloaded_path}")
                            return downloaded_path
                    except Exception:
                        continue
                
        except Exception as e:
            logger.warning(f"Failed to download from {model_info['repo_id']}: {str(e)}")
            continue
    
    logger.warning("Could not download any pre-trained model from Hugging Face")
    logger.info("You can manually download a model and place it in the project directory")
    return None

def load_efficientnet_model():
    """Load a pre-trained EfficientNet model for plant disease detection.
    First tries to load a trained model file, otherwise uses ImageNet weights.
    """
    global model_is_trained  # Declare global at the start of the function
    try:
        # Check for trained model files (including downloaded models)
        # The app will look for models in this order - place your downloaded model in the project root!
        model_paths = [
            "plant_disease_model.pth",  # ← PUT YOUR DOWNLOADED MODEL HERE (rename it to this)
            "mobilenetv2_plant.pth",
            "efficientnet_plant_disease.pth",
            "model.pth",
            "best_model.pth",
            "best_plant_model.pth",
            "plant_disease_classifier.pth",
            "trained_model.pt",
            # Check in models directory for downloaded models
            os.path.join("models", "plant_disease_model.pth"),
            os.path.join("models", "Abuzaid01_plant_detector", "best_plant_model.pth"),
            os.path.join("models", "Abuzaid01_plant_detector", "plant_disease_classifier.pth"),
            os.path.join("models", "kero2111_Plant_Disease", "pytorch_model.bin"),
            os.path.join("models", "kero2111_Plant_Disease", "model.pt"),
        ]
        
        trained_model_path = None
        logger.info("🔍 Searching for trained model files...")
        for path in model_paths:
            if os.path.exists(path):
                trained_model_path = path
                logger.info(f"Found model at: {os.path.abspath(path)}")
                break
            else:
                logger.debug(f"   Not found: {path}")
        
        if not trained_model_path:
            logger.warning("No trained model file found in any of the expected locations")
        
        if trained_model_path:
            logger.info(f"Found trained model file: {trained_model_path}")
            logger.info(f"   File size: {os.path.getsize(trained_model_path) / (1024*1024):.1f} MB")
            logger.info("Loading trained plant disease model...")
            
            # Try loading the checkpoint first to understand its structure
            try:
                checkpoint = torch.load(trained_model_path, map_location='cpu')
                logger.info(f"   Checkpoint type: {type(checkpoint)}")
                
                # Determine the model architecture from the checkpoint
                if isinstance(checkpoint, dict):
                    # Get the state dict
                    if 'model_state_dict' in checkpoint:
                        state_dict = checkpoint['model_state_dict']
                    elif 'state_dict' in checkpoint:
                        state_dict = checkpoint['state_dict']
                    elif 'model' in checkpoint:
                        state_dict = checkpoint['model']
                    else:
                        state_dict = checkpoint
                    
                    logger.info(f"   State dict keys: {len(state_dict.keys())} parameters")
                    
                    # Try to determine architecture from layer names
                    first_key = list(state_dict.keys())[0] if state_dict else None
                    logger.info(f"   First layer: {first_key}")
                    
                    # Check if state dict has 'backbone.' prefix (common in some models)
                    has_backbone_prefix = any('backbone.' in k for k in state_dict.keys())
                    
                    # Check how many classes the model was trained on - USE MODEL'S ACTUAL VALUE
                    num_classes_in_model = None
                    global CLASS_NAMES, NUM_CLASSES
                    
                    if 'class_names' in checkpoint:
                        CLASS_NAMES = checkpoint['class_names']
                        num_classes_in_model = len(CLASS_NAMES)
                        logger.info(f"   ✅ Model was trained on {num_classes_in_model} classes")
                        logger.info(f"   ✅ Loaded {len(CLASS_NAMES)} class names from model checkpoint")
                        logger.info(f"   First few classes: {CLASS_NAMES[:3]}")
                    else:
                        # Try to infer from classifier layer size
                        classifier_keys = [k for k in state_dict.keys() if 'classifier' in k and 'weight' in k]
                        if classifier_keys:
                            # Get the last classifier layer (output layer)
                            last_classifier_key = sorted(classifier_keys)[-1]
                            num_classes_in_model = state_dict[last_classifier_key].shape[0]
                            logger.info(f"   Detected {num_classes_in_model} classes from model structure")
                            # Create generic class names
                            CLASS_NAMES = [f"Class_{i}" for i in range(num_classes_in_model)]
                    
                    if num_classes_in_model is None:
                        logger.warning("   ⚠️ Could not determine number of classes, will detect from model output")
                        num_classes_in_model = 38  # Fallback only - will be overridden by actual output
                    
                    NUM_CLASSES = num_classes_in_model
                    
                    # Try different EfficientNet architectures
                    architectures = [
                        ('efficientnet_b2', models.efficientnet_b2, 1408),  # Try B2 first (most likely)
                        ('efficientnet_b0', models.efficientnet_b0, 1280),
                        ('efficientnet_b1', models.efficientnet_b1, 1280),
                        ('efficientnet_b3', models.efficientnet_b3, 1536),
                        ('efficientnet_b4', models.efficientnet_b4, 1792),
                    ]
                    
                    model_loaded = False
                    for arch_name, arch_func, num_features in architectures:
                        try:
                            logger.info(f"   Trying {arch_name}...")
                            model = arch_func(weights=None)
                            
                            # Check if the checkpoint has a custom classifier structure
                            classifier_layers = sorted([k for k in state_dict.keys() if 'classifier' in k])
                            if classifier_layers:
                                # Analyze classifier structure from checkpoint
                                layer_indices = set()
                                for k in classifier_layers:
                                    parts = k.split('.')
                                    if len(parts) > 1 and parts[1].isdigit():
                                        layer_indices.add(int(parts[1]))
                                
                                logger.info(f"   Found custom classifier structure with layers: {sorted(layer_indices)}")
                                
                                # Check for the specific structure: Linear -> BN -> Linear -> BN -> Linear
                                # Based on the checkpoint, it seems to be: 1408 -> 512 -> 256 -> 29
                                if 1 in layer_indices and 5 in layer_indices and 9 in layer_indices:
                                    # Recreate the exact structure
                                    logger.info("   Recreating custom classifier: Linear(1408->512) -> BN -> Linear(512->256) -> BN -> Linear(256->29)")
                                    model.classifier = torch.nn.Sequential(
                                        torch.nn.Linear(num_features, 512),  # classifier.1
                                        torch.nn.BatchNorm1d(512),            # classifier.2
                                        torch.nn.ReLU(inplace=True),
                                        torch.nn.Dropout(p=0.4, inplace=True),
                                        torch.nn.Linear(512, 256),           # classifier.5
                                        torch.nn.BatchNorm1d(256),            # classifier.6
                                        torch.nn.ReLU(inplace=True),
                                        torch.nn.Dropout(p=0.4, inplace=True),
                                        torch.nn.Linear(256, num_classes_in_model)  # classifier.9
                                    )
                                else:
                                    # Fallback to simple structure
                                    model.classifier = torch.nn.Sequential(
                                        torch.nn.Dropout(p=0.4, inplace=True),
                                        torch.nn.Linear(num_features, num_classes_in_model)
                                    )
                            else:
                                # Standard classifier
                                model.classifier = torch.nn.Sequential(
                                    torch.nn.Dropout(p=0.4, inplace=True),
                                    torch.nn.Linear(num_features, num_classes_in_model)
                                )
                            
                            # Handle 'backbone.' prefix by creating a new state dict
                            if has_backbone_prefix:
                                logger.info(f"   Removing 'backbone.' prefix from layer names...")
                                new_state_dict = {}
                                for key, value in state_dict.items():
                                    # Remove 'backbone.' prefix if present
                                    new_key = key.replace('backbone.', '') if 'backbone.' in key else key
                                    new_state_dict[new_key] = value
                                state_dict_to_load = new_state_dict
                            else:
                                state_dict_to_load = state_dict
                            
                            # Try to recreate the exact classifier structure from checkpoint
                            classifier_layers_in_checkpoint = sorted([k for k in state_dict_to_load.keys() if 'classifier' in k])
                            
                            if classifier_layers_in_checkpoint:
                                # The checkpoint uses non-sequential indices: 1, 2, 5, 6, 9
                                # We need to create a custom module structure to match
                                logger.info(f"   Recreating exact classifier structure from checkpoint...")
                                
                                # Create a custom classifier module that matches checkpoint structure
                                class CustomClassifier(torch.nn.Module):
                                    def __init__(self, num_features, num_classes):
                                        super().__init__()
                                        self.classifier_1 = torch.nn.Linear(num_features, 512)
                                        self.classifier_2 = torch.nn.BatchNorm1d(512)
                                        self.relu1 = torch.nn.ReLU(inplace=True)
                                        self.dropout1 = torch.nn.Dropout(p=0.4, inplace=True)
                                        self.classifier_5 = torch.nn.Linear(512, 256)
                                        self.classifier_6 = torch.nn.BatchNorm1d(256)
                                        self.relu2 = torch.nn.ReLU(inplace=True)
                                        self.dropout2 = torch.nn.Dropout(p=0.4, inplace=True)
                                        self.classifier_9 = torch.nn.Linear(256, num_classes)
                                    
                                    def forward(self, x):
                                        x = self.classifier_1(x)
                                        x = self.classifier_2(x)
                                        x = self.relu1(x)
                                        x = self.dropout1(x)
                                        x = self.classifier_5(x)
                                        x = self.classifier_6(x)
                                        x = self.relu2(x)
                                        x = self.dropout2(x)
                                        x = self.classifier_9(x)
                                        return x
                                
                                model.classifier = CustomClassifier(num_features, num_classes_in_model)
                                logger.info(f"   Created custom classifier: {num_features} -> 512 -> 256 -> {num_classes_in_model}")
                                
                                # Map checkpoint keys to match custom classifier structure
                                mapped_state_dict = {}
                                for key, value in state_dict_to_load.items():
                                    if 'classifier.1' in key:
                                        new_key = key.replace('classifier.1', 'classifier.classifier_1')
                                    elif 'classifier.2' in key:
                                        new_key = key.replace('classifier.2', 'classifier.classifier_2')
                                    elif 'classifier.5' in key:
                                        new_key = key.replace('classifier.5', 'classifier.classifier_5')
                                    elif 'classifier.6' in key:
                                        new_key = key.replace('classifier.6', 'classifier.classifier_6')
                                    elif 'classifier.9' in key:
                                        new_key = key.replace('classifier.9', 'classifier.classifier_9')
                                    else:
                                        new_key = key
                                    mapped_state_dict[new_key] = value
                                
                                state_dict_to_load = mapped_state_dict
                                logger.info(f"   Mapped classifier keys to match custom structure")
                            
                            # Try loading ALL weights including classifier
                            missing_keys, unexpected_keys = model.load_state_dict(state_dict_to_load, strict=False)
                            
                            # Check if we got a good match
                            match_ratio = 1 - (len(missing_keys) / len(state_dict_to_load.keys())) if state_dict_to_load else 0
                            logger.info(f"   Overall match ratio: {match_ratio*100:.1f}% ({len(missing_keys)} missing, {len(unexpected_keys)} unexpected)")
                            
                            # If we got a good match (especially if classifier loaded), use it
                            if match_ratio > 0.7 or (len(missing_keys) < 50 and len(classifier_layers_in_checkpoint) > 0):
                                logger.info(f"   ✅ Successfully loaded model with {arch_name}!")
                                if len(classifier_layers_in_checkpoint) > 0:
                                    logger.info(f"   ✅ Classifier weights loaded from checkpoint!")
                                model.eval()
                                model_is_trained = True
                                model_loaded = True  # Mark as loaded
                                NUM_CLASSES = num_classes_in_model  # Set global NUM_CLASSES
                                logger.info(f"✅ Trained model loaded successfully! ({num_classes_in_model} classes)")
                                if CLASS_NAMES:
                                    logger.info(f"   Class names: {CLASS_NAMES[:5]}... (total: {len(CLASS_NAMES)})")
                                
                                # Test the model to verify it's working
                                test_input = torch.randn(1, 3, 224, 224)
                                with torch.no_grad():
                                    test_output = model(test_input)
                                    test_probs = F.softmax(test_output, dim=1)
                                    max_prob = test_probs.max().item()
                                    logger.info(f"   Test prediction max confidence: {max_prob*100:.1f}%")
                                    if max_prob > 0.1:
                                        logger.info("   ✅ Model appears to be working correctly!")
                                    else:
                                        logger.warning("   ⚠️ Model confidence is low - may need fine-tuning")
                                
                                return model
                            else:
                                logger.warning(f"   {arch_name} didn't match well enough ({match_ratio*100:.1f}%)")
                        except Exception as e:
                            logger.warning(f"   {arch_name} failed: {str(e)}")
                            import traceback
                            logger.debug(f"   Full error: {traceback.format_exc()}")
                            continue
                    
                    # If architecture matching failed, try loading the entire checkpoint as a model
                    if not model_loaded:
                        logger.warning("Could not match model architecture. Trying alternative loading methods...")
                        logger.info("   Trying to load checkpoint as complete model...")
                        if isinstance(checkpoint, dict) and 'model' in checkpoint:
                            model = checkpoint['model']
                        elif hasattr(checkpoint, 'eval'):
                            model = checkpoint
                        else:
                            raise Exception("Could not determine model architecture")
                        model.eval()
                        model_is_trained = True
                        logger.info("Trained model loaded successfully!")
                        return model
                        
                else:
                    # Checkpoint is the model itself
                    logger.info("   Checkpoint appears to be a complete model")
                    model = checkpoint
                    if hasattr(model, 'eval'):
                        model.eval()
                    model_is_trained = True
                    logger.info("Trained model loaded successfully!")
                    return model
                    
            except Exception as e:
                logger.error(f"Error loading model weights: {str(e)}")
                logger.error(f"   Error type: {type(e).__name__}")
                import traceback
                logger.error(f"   Full traceback:\n{traceback.format_exc()}")
                logger.warning("Falling back to untrained model...")
                # Don't return here, let it fall through to untrained model
                # But make sure we don't mark as trained
                model_is_trained = False
        
        # Check if models were downloaded but not found in initial search
        downloaded_model_paths = [
            os.path.join("models", "Abuzaid01_plant_detector", "best_plant_model.pth"),
            os.path.join("models", "Abuzaid01_plant_detector", "plant_disease_classifier.pth"),
            os.path.join("models", "kero2111_Plant_Disease", "pytorch_model.bin"),
        ]
        
        for model_path in downloaded_model_paths:
            if os.path.exists(model_path):
                logger.info(f"Found downloaded model: {model_path}")
                logger.info("Loading downloaded pre-trained model...")
                
                try:
                    # Try EfficientNet-B4 architecture first
                    model = models.efficientnet_b4(weights=None)
                    model.classifier = torch.nn.Sequential(
                        torch.nn.Dropout(p=0.4, inplace=True),
                        torch.nn.Linear(1792, 38)
                    )
                    
                    checkpoint = torch.load(model_path, map_location='cpu')
                    if isinstance(checkpoint, dict):
                        if 'model_state_dict' in checkpoint:
                            model.load_state_dict(checkpoint['model_state_dict'], strict=False)
                        elif 'state_dict' in checkpoint:
                            model.load_state_dict(checkpoint['state_dict'], strict=False)
                        elif 'model' in checkpoint:
                            # Some models store the model under 'model' key
                            model.load_state_dict(checkpoint['model'], strict=False)
                        else:
                            # Try loading the entire dict as state_dict
                            model.load_state_dict(checkpoint, strict=False)
                    else:
                        model.load_state_dict(checkpoint, strict=False)
                    
                    model.eval()
                    model_is_trained = True
                    logger.info("Pre-trained model loaded successfully!")
                    return model
                except Exception as e:
                    logger.warning(f"Could not load downloaded model {model_path}: {str(e)}")
                    logger.debug(f"Error details: {type(e).__name__}")
                    continue
        
        # No local model found - try downloading from Hugging Face if not already downloaded
        if not any(os.path.exists(p) for p in downloaded_model_paths):
            logger.info("🔍 No local trained model found. Attempting to download pre-trained model...")
            downloaded_model_path = download_pretrained_model()
            
            if downloaded_model_path and os.path.exists(downloaded_model_path):
                # Try to find model files in the downloaded directory
                if os.path.isdir(downloaded_model_path):
                    possible_files = [
                        "best_plant_model.pth",
                        "plant_disease_classifier.pth",
                        "pytorch_model.bin",
                        "model.pt",
                        "model.pth"
                    ]
                    for filename in possible_files:
                        file_path = os.path.join(downloaded_model_path, filename)
                        if os.path.exists(file_path):
                            downloaded_model_path = file_path
                            break
                
                if os.path.isfile(downloaded_model_path):
                    logger.info(f"Downloaded model found: {downloaded_model_path}")
                    logger.info("Loading downloaded pre-trained model...")
                    
                    try:
                        # Try EfficientNet-B4 architecture first
                        model = models.efficientnet_b4(weights=None)
                        model.classifier = torch.nn.Sequential(
                            torch.nn.Dropout(p=0.4, inplace=True),
                            torch.nn.Linear(1792, 38)
                        )
                        
                        checkpoint = torch.load(downloaded_model_path, map_location='cpu')
                        if isinstance(checkpoint, dict):
                            if 'model_state_dict' in checkpoint:
                                model.load_state_dict(checkpoint['model_state_dict'], strict=False)
                            elif 'state_dict' in checkpoint:
                                model.load_state_dict(checkpoint['state_dict'], strict=False)
                            elif 'model' in checkpoint:
                                model.load_state_dict(checkpoint['model'], strict=False)
                            else:
                                model.load_state_dict(checkpoint, strict=False)
                        else:
                            model.load_state_dict(checkpoint, strict=False)
                        
                        model.eval()
                        model_is_trained = True
                        logger.info("Pre-trained model loaded successfully from Hugging Face!")
                        return model
                    except Exception as e:
                        logger.warning(f"Could not load downloaded model: {str(e)}")
                        logger.info("Falling back to untrained model...")
        
        # No trained model found - use ImageNet weights with random classifier
        logger.warning("No trained model file found!")
        logger.info("Loading EfficientNet-B4 with ImageNet weights (feature extraction only)...")
        logger.warning("Classifier layer is RANDOMLY INITIALIZED - predictions will be unreliable!")
        logger.warning("For accurate predictions, you need to train the model on plant disease data.")
        
        model = models.efficientnet_b4(weights='IMAGENET1K_V1')
        
        # Modify the classifier for custom number of classes
        # WARNING: This layer has RANDOM weights - not trained!
        num_classes = 38
        model.classifier = torch.nn.Sequential(
            torch.nn.Dropout(p=0.4, inplace=True),
            torch.nn.Linear(1792, num_classes)
        )
        
        model.eval()
        
        # Test model with dummy input to verify architecture
        dummy_input = torch.randn(1, 3, 224, 224)
        with torch.no_grad():
            test_output = model(dummy_input)
            logger.info(f"Model output shape: {test_output.shape}")
        
        # Mark as untrained
        model_is_trained = False
        
        logger.info("Model architecture loaded (UNTRAINED classifier)")
        return model
        
    except Exception as e:
        logger.error(f"Error loading EfficientNet model: {str(e)}")
        # Fallback
        logger.info("Falling back to basic ImageNet weights...")
        model = models.efficientnet_b4(weights='IMAGENET1K_V1')
        model.classifier = torch.nn.Sequential(
            torch.nn.Dropout(p=0.4, inplace=True),
            torch.nn.Linear(1792, 38)
        )
        model.eval()
        # Mark as untrained
        model_is_trained = False
        
        logger.warning("Using untrained model - predictions will be unreliable!")
        return model


# Removed: get_disease_recommendations function - no hardcoded recommendations
# Using only raw model predictions

def predict_plant_disease(img: Image.Image):
    """Predict plant disease using EfficientNet."""
    try:
        # Check if model is loaded
        global model
        if model is None:
            raise Exception("Model not loaded. Please refresh the page.")
        
        # Ensure image is in RGB format (handles RGBA/PNG transparency)
        if img.mode != 'RGB':
            img = img.convert('RGB')
            logger.info(f"Converted image from {img.mode} to RGB format")
        
        # Preprocess image
        input_tensor = preprocess(img).unsqueeze(0)
        logger.info(f"Input tensor shape: {input_tensor.shape}")
        
        # Verify tensor shape before prediction
        expected_shape = (1, 3, 224, 224)
        if input_tensor.shape != expected_shape:
            raise Exception(f"Input tensor shape {input_tensor.shape} doesn't match expected {expected_shape}")
        
        # Make prediction
        with torch.no_grad():
            output = model(input_tensor)
            logger.info(f"Model output shape: {output.shape}")
            probabilities = F.softmax(output, dim=1)
            confidence, class_idx = torch.max(probabilities, 1)
        
        class_idx = class_idx.item()
        confidence_score = confidence.item()
        
        # Get actual number of classes from model output (NOT hardcoded!)
        num_classes = output.shape[1]
        global NUM_CLASSES
        NUM_CLASSES = num_classes  # Update global with actual model output
        logger.info(f"Model has {num_classes} output classes (detected from output)")
        
        # Get top 5 predictions with disease names
        top_k = min(5, num_classes)
        top_probs, top_indices = torch.topk(probabilities, top_k, dim=1)
        top_predictions = []
        for i in range(top_k):
            pred_idx = top_indices[0][i].item()
            pred_conf = top_probs[0][i].item()
            disease_name = get_disease_name(pred_idx)
            # Store as (disease_name, confidence)
            top_predictions.append((disease_name, pred_conf))
        
        return class_idx, confidence_score, top_predictions
        
    except Exception as e:
        logger.error(f"Error during prediction: {str(e)}")
        raise

@cl.on_chat_start
async def start():
    """Initialize the chat session."""
    global model, model_is_trained
    
    welcome_msg = cl.Message(
            content="**Welcome to FarmAI Plant Image Analyzer!**\n\n"
                    "I can analyze plant images using AI. "
                    "Upload a clear photo of a plant leaf or affected area, and I'll show you the model's predictions.\n\n"
                    "**Supported formats:** JPG, PNG\n"
                    "**Max size:** 5MB\n\n"
                    "**Loading AI model...** Please wait."
        )
    await welcome_msg.send()
    
    try:
        # Load model
        with cl.Step("Loading AI Model"):
            model = await cl.make_async(load_efficientnet_model)()
        
        # Verify model loaded successfully
        if model is None:
            raise Exception("Failed to load AI model")
        
        logger.info(f"Model loaded successfully: {type(model)}")
        
        # Success message - different based on training status
        if model_is_trained:
            success_msg = cl.Message(
                content="**✅ Trained Model Loaded Successfully!**\n\n"
                        "I'm ready to analyze your plant images with trained AI model.\n\n"
                        "**How to use:**\n"
                        "• Click the attachment button to attach a plant image\n"
                        "• Add any text describing what you want me to analyze\n"
                        "• Send your message and I'll provide disease diagnosis\n\n"
                        "**Example:** \"Can you check if this tomato plant has any diseases?\"\n\n"
                        f"**Model Info:** {NUM_CLASSES if NUM_CLASSES else 'Unknown'} classes detected from model"
            )
        else:
            success_msg = cl.Message(
                content="**Model Loaded (UNTRAINED)**\n\n"
                        "**Important Notice:**\n"
                        "The model is using ImageNet weights for feature extraction, but the classifier layer is **NOT TRAINED** on plant disease data.\n\n"
                        "**What this means:**\n"
                        "• Predictions will have very low confidence (~2-3%)\n"
                        "• Results are essentially random guesses\n"
                        "• Not suitable for actual disease diagnosis\n\n"
                        "**To get accurate predictions:**\n"
                        "• Train the model on a plant disease dataset (e.g., PlantVillage)\n"
                        "• Or load a pre-trained model file (plant_disease_model.pth)\n\n"
                        "**You can still test the app**, but predictions won't be reliable.\n\n"
                        "**Powered by EfficientNet-B4 - Untrained Model (Demo Mode)**"
        )
        await success_msg.send()
        
    except Exception as e:
        error_msg = cl.Message(
            content=f"**Error loading model:** {str(e)}\n\n"
                    "Please try refreshing the page or contact support if the problem persists."
        )
        await error_msg.send()
        return

@cl.on_message
async def handle_message(message: cl.Message):
    """Handle incoming messages with image attachments."""
    try:
        # Check if message has image elements
        if not hasattr(message, 'elements') or not message.elements:
            await cl.Message(
                content="**Please attach an image** using the 📎 button above the text box.\n\n"
                        "I need to see the plant to provide an accurate diagnosis!"
            ).send()
            return

        # Find image element
        image_element = None
        for element in message.elements:
            if hasattr(element, 'type') and element.type == 'image':
                image_element = element
                break

        if not image_element:
            await cl.Message(
                content="**No image found!** Please attach an image using the 📎 button."
            ).send()
            return

        # Extract user text
        user_text = message.content.strip() if message.content else "What plant disease is this?"
        
        # Validate image size
        try:
            file_size = int(image_element.size) if isinstance(image_element.size, str) else image_element.size
            if file_size > 5 * 1024 * 1024:  # 5MB
                await cl.Message(
                    content="**Image too large!** Please use an image smaller than 5MB."
                ).send()
                return
        except (ValueError, TypeError):
            # If size is not a number, continue (e.g., "medium", "large")
            pass

        # Show processing message
        processing_msg = cl.Message(content="**Analyzing your plant image...**\n\nPlease wait while I process the image.")
        await processing_msg.send()

        # Process image
        try:
            # Open image and convert to RGB (handles RGBA/PNG transparency)
            img = Image.open(image_element.path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
                logger.info(f"Converted image from {img.mode} to RGB format")
            
            # Validate image dimensions
            if img.size[0] < 50 or img.size[1] < 50:
                await processing_msg.remove()
                await cl.Message(
                    content="**Image too small!** Please upload a larger, clearer image of the plant."
                ).send()
                return
            
            # Make prediction
            try:
                class_idx, confidence, top_predictions = await cl.make_async(predict_plant_disease)(img)
            except Exception as pred_error:
                logger.error(f"Prediction error: {str(pred_error)}")
                await processing_msg.remove()
                await cl.Message(
                    content=f"**AI Analysis Error:** {str(pred_error)}\n\n"
                            "This might be due to an unsupported image format or corrupted image. "
                            "Please try uploading a different image (JPG or PNG)."
                ).send()
                return
            
            # Remove processing message
            await processing_msg.remove()
            
            # Format confidence as percentage
            confidence_percent = confidence * 100
            
            # Get disease name for the predicted class
            predicted_disease = get_disease_name(class_idx)
            
            # Check if confidence is suspiciously low (indicates untrained model)
            is_low_confidence = confidence_percent < 10.0
            
            # Create result with disease names
            result_content = f"""**Plant Image Analysis Complete!**

**Your request:** {user_text}

**Model Prediction:**
- **Predicted Disease:** {predicted_disease}
- **Confidence:** {confidence_percent:.1f}%

"""
            
            # Add warning if confidence is very low
            if is_low_confidence:
                result_content += f"⚠️ **WARNING: Low Confidence Detected!**\n\n"
                result_content += f"The model's confidence is very low ({confidence_percent:.1f}%), which suggests:\n"
                result_content += f"• The model may not be trained on plant disease data\n"
                result_content += f"• Predictions are likely unreliable (near-random guessing)\n"
                result_content += f"• You should train the model on a plant disease dataset for accurate results\n\n"
            
            result_content += f"**Top 5 Predictions:**\n"
            
            for i, (disease_name, conf) in enumerate(top_predictions, 1):
                conf_percent = conf * 100
                result_content += f"{i}. {disease_name}: {conf_percent:.1f}% confidence\n"
            
            if is_low_confidence:
                result_content += f"\n\n**Important:** These predictions are NOT reliable. "
                # Use actual number of classes from model, not hardcoded
                actual_num_classes = NUM_CLASSES if NUM_CLASSES is not None else 38
                result_content += f"The model appears to be untrained. All classes have similar low confidence (~{100/actual_num_classes:.1f}%), "
                result_content += f"which indicates random predictions rather than actual disease detection.\n\n"
                result_content += f"**To fix this:** Train the model on a plant disease dataset (e.g., PlantVillage dataset) "
                result_content += f"or load a pre-trained model file.\n\n"
            else:
                result_content += f"\n\n**Note:** These predictions are based on AI model analysis. "
                result_content += f"For accurate diagnosis and treatment recommendations, please consult with agricultural experts.\n\n"
            
            result_content += f"**Image analyzed:** {getattr(image_element, 'name', 'Uploaded Image')}"
            result_content += f"\n\n---"
            result_content += f"\n**Powered by EfficientNet-B4 - AI Plant Disease Detection**"
            
            await cl.Message(content=result_content).send()
            
            # Ask if user wants to analyze another image
            await cl.Message(
                content="**Ready for more analysis!**\n\n"
                        "Attach another plant image using the 📎 button and add any text describing what you'd like me to analyze.\n\n"
                        "**Examples:**\n"
                        "• \"Is this leaf healthy?\"\n"
                        "• \"What disease does this plant have?\"\n"
                        "• \"Check if my tomatoes are okay\"\n\n"
                        "Feel free to come back anytime for more plant disease detection!"
            ).send()

        except Exception as e:
            await processing_msg.remove()
            logger.error(f"Error processing image: {str(e)}")
            await cl.Message(
                content=f"**Error processing image:** {str(e)}\n\n"
                        "Please try uploading a different image or contact support. "
                        "Make sure the image is clear and shows the plant clearly."
            ).send()

    except Exception as e:
        logger.error(f"Error in handle_message: {str(e)}")
        await cl.Message(
            content=f"**Unexpected error:** {str(e)}\n\nPlease try again or contact support."
        ).send()

@cl.on_chat_end
async def end():
    await cl.Message(
        content="**Thank you for using FarmAI!**\n\n"
                "I hope I helped you identify and understand your plant's health. "
                "Feel free to come back anytime for more plant disease detection!"
    ).send()
