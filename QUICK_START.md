# Quick Start - MongoDB Setup

## The Error You're Seeing

```
NoneType object has no attribute find_one
```

This means MongoDB is not running or not installed.

## Solution

### Step 1: Install MongoDB

**macOS (using Homebrew):**
```bash
brew tap mongodb/brew
brew install mongodb-community
```

**If you don't have Homebrew:**
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Step 2: Start MongoDB

```bash
brew services start mongodb-community
```

### Step 3: Verify MongoDB is Running

```bash
brew services list | grep mongodb
```

You should see `mongodb-community` with status `started`.

### Step 4: Test Connection

```bash
cd backend
python3 -c "from database import db; print('Connected!' if db else 'Not connected')"
```

### Step 5: Restart Flask Server

After MongoDB is running, restart your Flask server:
```bash
cd backend
python server.py
```

## Alternative: Use MongoDB Atlas (Cloud)

If you don't want to install MongoDB locally, you can use MongoDB Atlas (free tier available):

1. Sign up at https://www.mongodb.com/cloud/atlas
2. Create a free cluster
3. Get your connection string
4. Update `.env` file:
   ```env
   MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/
   DATABASE_NAME=moodstudy
   ```

## Troubleshooting

### MongoDB won't start
```bash
# Check if port 27017 is in use
lsof -i :27017

# Check MongoDB logs
tail -f /usr/local/var/log/mongodb/mongo.log
```

### Still getting errors
1. Make sure MongoDB is running: `brew services list`
2. Check `.env` file has correct `MONGO_URI`
3. Restart Flask server after starting MongoDB

