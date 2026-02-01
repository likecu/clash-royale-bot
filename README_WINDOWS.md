# Windows Training Setup Instructions

## 1. Prerequisites
- Python 3.9+ installed and added to PATH.
- CUDA compatible GPU (NVIDIA) is recommended for training, though CPU will work (slowly).

## 2. Setup
Open a terminal (PowerShell or CMD) in this directory:

```powershell
# Create virtual environment (Optional but recommended)
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 3. Prepare Dataset
The dataset is not included in the repo to save space. You must download it:

```powershell
python download_dataset.py
```
*Note: This will download `Clash-royale-6` into `datasets/` folder.*

## 4. Train Model
Run the training script:

```powershell
python train_model.py
```
- If you have an NVIDIA GPU, ensure you have installed the correct PyTorch version with CUDA support (see [pytorch.org](https://pytorch.org/get-started/locally/)).
- The script attempts to use `device='mps'` (Mac) or falls back to 'cpu'.
- **For Windows GPU**: Edit `train_model.py` and change `device='mps'` to `device='0'` or `device='cuda'`.

## 5. Verify
Run the verification script:

```powershell
python test_model.py
```
