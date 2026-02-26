# 🚀 AWS Deployment Guide

## 🔐 API Key Setup for AWS Cloud

### **Choose ONE Method:**

## **Method 1: AWS Secrets Manager (Most Secure)**
```bash
# 1. Store your API key
aws secretsmanager create-secret \
    --name "openai-api-key" \
    --secret-string "your_actual_api_key_here" \
    --description "OpenAI API Key for Legal AI Assistant"

# 2. Your app will automatically load it
```

## **Method 2: AWS Systems Manager Parameter Store**
```bash
# 1. Store your API key
aws ssm put-parameter \
    --name "/myapp/openai-api-key" \
    --value "your_actual_api_key_here" \
    --type "SecureString" \
    --description "OpenAI API Key"

# 2. Your app will automatically load it
```

## **Method 3: Elastic Beanstalk Environment Variables**
In your EB environment configuration:
```
Environment Properties:
  OPENAI_API_KEY: your_actual_api_key_here
```

## **Method 4: EC2 User Data**
When launching EC2, add this user data:
```bash
#!/bin/bash
echo "export OPENAI_API_KEY=your_actual_api_key_here" >> /etc/environment
```

## 🛠️ Deployment Steps

### **1. Push to GitHub**
```bash
git add .
git commit -m "Secure API key for AWS deployment"
git push origin main
```

### **2. Deploy to AWS**
```bash
# For Elastic Beanstalk
eb create legal-ai-assistant

# For EC2
# Clone repo and run:
pip install -r requirements.txt
python app.py
```

## 🔍 How It Works

Your application will try to load the API key in this order:
1. **Environment variable** (OPENAI_API_KEY)
2. **AWS Parameter Store** (/myapp/openai-api-key)
3. **AWS Secrets Manager** (openai-api-key)
4. **Fallback to .env file**

## ✅ Security Benefits

- ✅ **No hardcoded keys** in code
- ✅ **Encrypted storage** in AWS
- ✅ **Automatic loading** with fallbacks
- ✅ **Git-safe** - no secrets in repo
- ✅ **Production ready** for cloud deployment

## 🚨 Important

- **Never commit** API keys to Git
- **Use IAM roles** with least privilege
- **Enable encryption** at rest
- **Monitor access** with CloudTrail

**Your app is now AWS-ready with secure API key management!** 🎉
