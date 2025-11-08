# 🚀 Streamlit Cloud Deployment Guide

## Complete Step-by-Step Instructions

### ✅ Pre-Deployment Checklist

Your project is now ready for deployment! Here's what was prepared:

- ✅ `.streamlit/config.toml` - Streamlit configuration with theme
- ✅ `.gitignore` - Prevents sensitive files from being committed
- ✅ `packages.txt` - System dependencies for PyTorch
- ✅ `requirements.txt` - Python dependencies
- ✅ Updated `supabase_client.py` - Works with Streamlit Cloud secrets
- ✅ Clean project structure - Only essential files

---

## 📋 Deployment Steps

### Step 1: Create GitHub Repository

1. **Go to GitHub**: https://github.com/new

2. **Create repository**:
   - Repository name: `grape-disease-detector` (or any name you prefer)
   - Description: "AI-powered grape leaf disease detection app"
   - Keep it **Public** (required for free Streamlit Cloud)
   - **DO NOT** check "Initialize with README" (you already have one)
   - Click "Create repository"

### Step 2: Push Your Code to GitHub

Open terminal in your project folder and run:

```bash
# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit your code
git commit -m "Initial commit: Grape Disease Detector with Streamlit"

# Add GitHub remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/grape-disease-detector.git

# Push to GitHub
git branch -M main
git push -u origin main
```

**Example**:
```bash
# If your GitHub username is "john_doe":
git remote add origin https://github.com/john_doe/grape-disease-detector.git
git branch -M main
git push -u origin main
```

### Step 3: Deploy on Streamlit Cloud

1. **Go to Streamlit Cloud**: https://share.streamlit.io

2. **Sign in with GitHub**

3. **Click "New app"** button (top right)

4. **Fill in deployment settings**:
   - **Repository**: Select `YOUR_USERNAME/grape-disease-detector`
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - **App URL**: Choose a custom URL (e.g., `grape-disease-detector`)

5. **Click "Deploy!"**

6. **Wait 2-5 minutes** for deployment to complete

7. **Your app will be live** at: `https://your-app-name.streamlit.app`

---

## 🔐 Optional: Configure Supabase (for History Feature)

The app works perfectly **without Supabase** - you can skip this if you don't need history tracking.

### If you want history tracking:

1. **Create Supabase account**: https://supabase.com

2. **Create new project** in Supabase dashboard

3. **Run SQL setup**:
   - Go to Supabase Dashboard → SQL Editor
   - Click "New Query"
   - Copy content from `setup_supabase_table.sql`
   - Click "Run"

4. **Get credentials**:
   - Go to Project Settings → API
   - Copy **Project URL** (e.g., `https://xxxxx.supabase.co`)
   - Copy **anon public** key

5. **Add secrets to Streamlit Cloud**:
   - Go to your Streamlit app dashboard
   - Click **"Settings"** (⚙️ icon)
   - Click **"Secrets"**
   - Paste the following (update with your values):
   
   ```toml
   [default]
   SUPABASE_URL = "https://your-project.supabase.co"
   SUPABASE_KEY = "your-anon-key-here"
   SUPABASE_BUCKET = "road2tech"
   MODEL_PATH = "grape_disease_model.pth"
   ```

6. **Save** - Your app will automatically restart with history enabled!

---

## 🎯 What Happens Next

### During Deployment:
1. Streamlit Cloud clones your GitHub repo
2. Installs system packages from `packages.txt`
3. Installs Python packages from `requirements.txt`
4. Loads your model file (`grape_disease_model.pth`)
5. Starts your app on a public URL

### After Deployment:
- ✅ Your app is **live and accessible worldwide**
- ✅ Auto-deploys when you **push to GitHub**
- ✅ Free **HTTPS** and **custom domain**
- ✅ **Automatic restarts** if app crashes

---

## 📱 Sharing Your App

Once deployed, share your app with:

```
https://your-app-name.streamlit.app
```

**Example URLs**:
- `https://grape-disease-detector.streamlit.app`
- `https://grape-ai.streamlit.app`
- `https://farmcare-ai.streamlit.app`

---

## 🔄 Updating Your Deployed App

To update your app after making changes:

```bash
# Make your code changes
# Then commit and push:
git add .
git commit -m "Updated feature X"
git push
```

Streamlit Cloud will **automatically redeploy** within 1-2 minutes!

---

## ⚠️ Important Notes

1. **Model File Size**: Your `grape_disease_model.pth` file should be < 1GB for smooth deployment

2. **Public Repository**: Free Streamlit Cloud requires **public** GitHub repos

3. **Secrets**: Never commit `.env` or real credentials to GitHub (already in `.gitignore`)

4. **Cold Start**: First load may take 10-20 seconds (model loading)

5. **Resource Limits**: Free tier has 1GB RAM limit (sufficient for this app)

---

## 🐛 Troubleshooting

### Issue: "App failed to deploy"
- Check logs in Streamlit Cloud dashboard
- Verify `requirements.txt` has all packages
- Ensure `grape_disease_model.pth` is in repo

### Issue: "Module not found"
- Add missing package to `requirements.txt`
- Push changes to GitHub

### Issue: "Out of memory"
- Model might be too large
- Check model file size: `ls -lh grape_disease_model.pth`

### Issue: "History not working"
- Check if Supabase secrets are configured
- Verify SQL table was created
- App works fine without history - it's optional!

---

## 📞 Need Help?

- **Streamlit Docs**: https://docs.streamlit.io/streamlit-cloud
- **Community Forum**: https://discuss.streamlit.io
- **GitHub Issues**: Create an issue in your repo

---

## 🎉 Success!

Once deployed, you'll have a **professional, production-ready AI app** that anyone can use!

**Next steps**:
1. Test your live app
2. Share the URL with friends/colleagues
3. Add custom domain (optional, in Streamlit settings)
4. Monitor usage in Streamlit dashboard

---

**Made with ❤️ using Streamlit**
