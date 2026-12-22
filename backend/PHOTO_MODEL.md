# Local research model

The app loads ml/checkpoints/photos.pt alongside the original synthetic best_model.pt. The new disease classifier uses a frozen ViT-Tiny backbone and a fitted linear head. Weights came from https://huggingface.co/timm/vit_tiny_patch16_224.augreg_in21k_ft_in1k (model.safetensors, saved as data/research/vit.safetensors).

From this backend folder run ../../runtime/python.exe -m ml.train_photos to retrain using the three ZIP archives in data/research. The source links and example credits are in ../frontend/public/examples/sources.txt. The viral, skin and scabies archives are named viral.zip, skin.zip and scabies.zip respectively. Keep use local and noncommercial. Check underlying image rights and consent before any redistribution. Do not publish the research directory.

The training manifest records archive paths, classes and split assignments. The script excludes named viral augmentations and Roboflow variants, deduplicates resized pixels and groups viral cases by inferred filename IDs. Patient identifiers were unavailable for some collections. Related images may overlap, and dataset-specific backgrounds, watermarks and collection methods can bias classification. The split is not an external clinical evaluation.

The 736 training images fit the disease head only. The raw photo classifier correctly classified 129 of 179 held-out images. See data/research/metrics.json for per-class performance. The eight gallery photos are drawn from this holdout. Example symptoms are illustrative. No matched symptom or severity records were available. The combined app uses a bounded, unvalidated adjustment from the synthetic model relative to default symptoms, and its original severity output and SHAP background. The photo classifier metrics do not describe the combined predictions. There is no healthy or unknown class. Do not use results for diagnosis or treatment.

To restore the previous predictor, move photos.pt out of the checkpoint directory and restart the app. Do not use the legacy train.py folder loader for real-only training, as missing clinical records trigger simulated data.
