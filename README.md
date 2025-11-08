# 🍇 Grape Leaf Disease Detector

AI-powered web application for detecting diseases in grape leaves using deep learning.

**Live Demo**: [Your Streamlit App URL will appear here after deployment]

## Features

- **Disease Detection**: Identifies Black Measles, Black Rot, Isariopsis Leaf Spot, and Healthy leaves
- **High Accuracy**: 99.9% validation accuracy using ResNet50
- **History Tracking**: Stores detection history in Supabase (optional)
- **Clean UI**: Minimal, professional interface

## 🚀 Deploy to Streamlit Cloud

### Prerequisites
- GitHub account
- Streamlit Cloud account (free at [share.streamlit.io](https://share.streamlit.io))

### Step 1: Push to GitHub

1. **Initialize Git repository** (if not already done)
   ```bash
   git init
   git add .
   git commit -m "Initial commit - Grape Disease Detector"
   ```

2. **Create GitHub repository**
   - Go to [GitHub](https://github.com/new)
   - Create a new repository (e.g., `grape-disease-detector`)
   - Don't initialize with README (you already have one)

3. **Push your code**
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/grape-disease-detector.git
   git branch -M main
   git push -u origin main
   ```

### Step 2: Deploy on Streamlit Cloud

1. **Go to [share.streamlit.io](https://share.streamlit.io)**
2. **Sign in with GitHub**
3. **Click "New app"**
4. **Configure deployment:**
   - Repository: `YOUR_USERNAME/grape-disease-detector`
   - Branch: `main`
   - Main file path: `app.py`
5. **Click "Deploy"**

### Step 3: Configure Secrets (Optional - for History Feature)

If you want to enable history tracking with Supabase:

1. In Streamlit Cloud dashboard, go to your app
2. Click "Settings" → "Secrets"
3. Add the following (copy from `.streamlit/secrets.toml.example`):
   ```toml
   [default]
   SUPABASE_URL = "https://your-project.supabase.co"
   SUPABASE_KEY = "your-anon-key-here"
   SUPABASE_BUCKET = "your-bucket-name"
   MODEL_PATH = "grape_disease_model.pth"
   ```
4. Save and your app will automatically restart

**Note**: The app works perfectly WITHOUT Supabase - it just won't save history.

## 💻 Local Development

1. **Install dependencies**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Run the app**
   ```bash
   streamlit run app.py
   ```

3. **Access the app**
   - Open http://localhost:8501 in your browser
   - Upload a grape leaf image
   - Get instant disease detection results

## Optional: Enable History

To enable history tracking:

1. Create a Supabase account at https://supabase.com
2. Create a new project
3. Run `setup_supabase_table.sql` in SQL Editor
4. Update `.env` file with your credentials:
   ```
   SUPABASE_URL=your_project_url
   SUPABASE_KEY=your_anon_key
   SUPABASE_BUCKET=your_bucket_name
   ```

## Files

- `app.py` - Main Streamlit application
- `model.py` - PyTorch model loading and inference
- `supabase_client.py` - Database integration
- `grape_disease_model.pth` - Trained ResNet50 model
- `labels.json` - Disease class labels
- `requirements.txt` - Python dependencies
- `setup_supabase_table.sql` - Database schema (optional)
- `.env` - Configuration (create from example below)

## Environment Variables

Create a `.env` file (optional, only for history feature):
```
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_anon_key
SUPABASE_BUCKET=your_bucket_name
MODEL_PATH=grape_disease_model.pth
```

## Disease Classes

1. **Black Measles** (Esca)
2. **Black Rot**
3. **Healthy**
4. **Isariopsis Leaf Spot**

## Tech Stack

- **Streamlit** - Web framework
- **PyTorch** - Deep learning
- **ResNet50** - Model architecture
- **Supabase** - Database & Storage (optional)
- **Pillow** - Image processing

## License

MIT
