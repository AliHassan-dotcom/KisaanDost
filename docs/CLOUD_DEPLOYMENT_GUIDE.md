# KisaanDost Backend: Cloud Deployment Guide (Free Tiers)

This guide details how to deploy the KisaanDost FastAPI backend to free cloud hosting platforms, including **AWS Free Tier**, **Render.com**, **Koyeb**, and **Hugging Face**.

---

## 1. Cloud Provider Comparison for KisaanDost

| Cloud Provider | Cost / Free Tier | Credit Card Required? | Free Public HTTPS Domain? | Suitability for KisaanDost |
|---|---|:---:|:---:|---|
| **Render.com** | **100% Free Forever** (750 hrs/mo) | ❌ **No** | ✅ Yes (`*.onrender.com`) | 🥇 **Recommended (Easiest & Zero Setup)** |
| **Koyeb** | **100% Free Forever** (Eco Nano 512MB) | ❌ **No** | ✅ Yes (`*.koyeb.app`) | 🥈 Excellent alternative with fast edge routing |
| **Hugging Face Spaces** | **100% Free Forever** (2 vCPU, 16GB RAM) | ❌ **No** | ✅ Yes (`*.hf.space`) | 🥉 **Best for large PyTorch ML models** |
| **AWS (Amazon Web Services)** | **12 Months Free** (750 hrs/mo `t2.micro`) | ⚠️ **Yes (Required at signup)** | ⚠️ Requires Route53/Elastic IP | Great for production scale, requires manual setup |
| **Railway.app** | $5 Free Trial Credit | ❌ No for trial | ✅ Yes (`*.up.railway.app`) | Good for quick prototype testing |

---

## 2. Option A: Render.com (Recommended — 1-Click Free Deployment)

Render allows you to deploy the backend with zero credit card and zero terminal commands:

1. **Sign Up:** Create a free account at [render.com](https://render.com).
2. **Connect GitHub:** In the Render Dashboard, click **New +** $\to$ **Web Service**.
3. **Select Repository:** Connect your GitHub repository (`KisaanDost`).
4. **Configuration:**
   * **Name:** `kisaandost-backend`
   * **Language / Environment:** `Docker`
   * **Dockerfile Path:** `./Dockerfile` (already configured in root)
   * **Region:** Oregon (US) or Frankfurt (EU)
   * **Instance Type:** `Free`
5. **Environment Variables:**
   * `ENVIRONMENT` = `production`
   * `USE_DATABASE` = `false`
   * `JWT_SECRET_KEY` = `your-secure-random-key`
6. **Click "Create Web Service"**:
   * Render will automatically build the Dockerfile and launch the FastAPI server.
   * You will receive a public HTTPS URL:
     ```
     https://kisaandost-backend.onrender.com
     ```
   * Health check endpoint: `https://kisaandost-backend.onrender.com/health`

---

## 3. Option B: AWS Free Tier (EC2 t2.micro / t3.micro)

AWS offers 750 hours/month of free Linux computing for 12 months under its Free Tier.

### Step 1: Launch an EC2 Instance
1. Log in to the [AWS Management Console](https://aws.amazon.com/console/).
2. Navigate to **EC2** $\to$ **Launch Instance**.
3. **Name:** `kisaandost-backend`
4. **AMI:** `Ubuntu Server 24.04 LTS` (Free tier eligible).
5. **Instance Type:** `t2.micro` (or `t3.micro` in regions where available).
6. **Key Pair:** Create or select an existing `.pem` key pair for SSH access.
7. **Network Settings (Security Group):**
   * Check **Allow SSH traffic** (Port 22).
   * Check **Allow HTTP traffic from the internet** (Port 80).
   * Check **Allow HTTPS traffic from the internet** (Port 443).
   * Add Custom TCP Rule: **Port 8000** (Source: `0.0.0.0/0`).

### Step 2: Automated Deployment (User Data Script)
Expand **Advanced Details** $\to$ **User Data**, and paste the following bash script to auto-deploy on startup:

```bash
#!/bin/bash
set -e

# Update and install Docker
apt-get update -y
apt-get install -y docker.io git

systemctl start docker
systemctl enable docker

# Clone repository
cd /home/ubuntu
git clone https://github.com/AliHassan-dotcom/KisaanDost.git
cd KisaanDost

# Build Docker image
docker build -t kisaandost-backend .

# Run container on port 80
docker run -d \
  --name kisaan_api \
  --restart always \
  -p 80:8000 \
  -e ENVIRONMENT=production \
  -e USE_DATABASE=false \
  -e JWT_SECRET_KEY=kisaan_secure_aws_key_2026 \
  kisaandost-backend
```

### Step 3: Access Your AWS Backend
Once the EC2 instance status is **Running**, copy its **Public IPv4 address** (e.g., `http://3.85.120.45`).
* Test in browser: `http://3.85.120.45/health` (should return `{"status":"ok"}`).

---

## 4. Option C: Hugging Face Spaces (100% Free Forever — 16 GB RAM!)

Hugging Face Spaces is the most generous free platform for AI/ML projects like KisaanDost, providing **2 vCPUs and 16 GB RAM** for free with no credit card required.

### Step-by-Step Deployment:
1. **Create an Account:** Sign up for free at [huggingface.co](https://huggingface.co/).
2. **Create a Space:**
   * Click your profile picture $\to$ **New Space**.
   * **Space name:** e.g. `kisaandost-api`
   * **License:** `apache-2.0` (or `mit`)
   * **Select the Space SDK:** Choose **Docker** $\to$ **Blank**.
   * **Space hardware:** **CPU basic · 2 vCPU · 16 GB · Free**.
   * **Privacy:** **Public** (required so mobile apps can access the API).
3. **Upload / Push Code to Space:**
   * Hugging Face Spaces gives you a Git repository (e.g. `https://huggingface.co/spaces/<your-username>/kisaandost-api`).
   * Push your project files (including the root `Dockerfile`, `requirements.txt`, `app/`, and `Kisaan_Dost_Data/`) to the Space repository:
     ```bash
     git remote add space https://huggingface.co/spaces/<your-username>/kisaandost-api
     git push space main
     ```
   * *Alternatively*, you can link your GitHub repository directly under Space **Settings** $\to$ **Connected GitHub Repository**.
4. **Get Your Direct Public API URL:**
   * Once built, Hugging Face serves the container on port `7860`.
   * Your public direct API URL will be:
     ```
     https://<your-username>-kisaandost-api.hf.space
     ```
   * Test the health check in your browser:
     `https://<your-username>-kisaandost-api.hf.space/health` $\to$ `{"status":"ok"}`
   * Interactive Swagger docs:
     `https://<your-username>-kisaandost-api.hf.space/api/docs`

---

## 5. Option D: Koyeb (100% Free Docker Hosting)

1. Sign up at [koyeb.com](https://www.koyeb.com) (No credit card needed).
2. Click **Create App** $\to$ **GitHub**.
3. Select the `KisaanDost` repository.
4. Builder: Select **Dockerfile**.
5. Instance size: **Eco (Nano)** (Free).
6. Click **Deploy**.
7. Koyeb provides an automated SSL domain: `https://kisaandost-<your-id>.koyeb.app`.

---

## 6. Connecting Your Cloud Backend to the Mobile App

Once your backend is live (e.g., on Render or AWS), connect the mobile app with a single configuration change:

1. Open `mobile_app/.env` and update `API_BASE_URL`:
   ```bash
   API_BASE_URL=https://kisaandost-backend.onrender.com
   ```
2. Build the final standalone release APK:
   ```bash
   cd mobile_app
   flutter build apk --release --dart-define=API_BASE_URL=https://kisaandost-backend.onrender.com
   ```
3. Distribute the APK file (`build/app/outputs/flutter-apk/app-release.apk`). Any user installing the APK can now use KisaanDost anywhere with zero IP entry or local servers!
