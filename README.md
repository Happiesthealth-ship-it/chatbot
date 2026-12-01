# WhatsApp Chatbot - Setup Guide (no coding needed)

## What it does
- Greets customers with 3 buttons: Prices, Opening hours, Talk to a person
- Understands simple words like "price", "address", "timing"
- Logs a "HANDOFF REQUESTED" line when someone wants a human

## Step 1: Edit your business details
Open `app.py` and change the BUSINESS section (name, prices, hours, address).

## Step 2: Put the bot online (Render, free plan works for testing)
1. Create a free account at https://github.com and upload these files into a new repository.
2. Create a free account at https://render.com -> New -> Web Service -> connect your repository.
3. Settings:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app`
4. Add Environment Variables (from `.env.example`):
   - VERIFY_TOKEN = any secret word you choose
   - ACCESS_TOKEN = from Meta (step 3)
   - PHONE_NUMBER_ID = from Meta (step 3)
5. Deploy. You will get a URL like `https://your-bot.onrender.com`.
   (Free Render apps sleep when idle, so the first reply may be slow.)

## Step 3: Get your Meta details
1. Go to https://developers.facebook.com -> My Apps -> Create App -> type "Business".
2. Add the "WhatsApp" product.
3. Open WhatsApp -> API Setup. Copy the **Phone number ID** and the **Access token**.
   (The temporary token lasts about 24 hours. For longer use, create a permanent
   token via a System User in Meta Business Settings.)
4. Under "To", add your own phone number as a test recipient and verify it.

## Step 4: Connect the webhook
1. In WhatsApp -> Configuration -> Webhook, click Edit.
2. Callback URL: `https://your-bot.onrender.com/webhook`
3. Verify token: the same VERIFY_TOKEN you set on Render.
4. Click Verify and Save, then subscribe to the **messages** field.

## Step 5: Test
Send "hi" from your test phone to the Meta test number. You should get the buttons.

## Notes
- Customers can only get replies within 24 hours of their last message. To message
  customers first, you need approved templates and your real number.
- Never share your ACCESS_TOKEN publicly or upload it to GitHub.
- Meta API versions change over time. If you see a version error in the logs,
  set an API_VERSION environment variable to a current version.
