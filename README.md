# Narrative Flow

Narrative Flow is an AI-powered workflow that takes a text transcript and automatically extracts specific segments of the text based on predefined definitions. While extracting these segments, the AI also identifies key structural and semantic elements—such as the subject/actor, the action/predicate, the action qualifier, the object/target, and the temporal reference—and saves all of these results neatly into a CSV (spreadsheet) file.

## Setup

### 1. Install the Tool Manager (`uv`)

This project uses a fast tool called `uv`. The best part is that `uv` will automatically download and manage Python for you behind the scenes, so you don't need to install Python yourself!

First, open your Terminal or Command Prompt:
- **Mac:** Press `Cmd + Space`, type "Terminal", and press Enter.
- **Windows:** Press the Windows Key, type "cmd", and press Enter.

Go to the official `uv` installation page and follow the simple instructions for your computer:
[https://docs.astral.sh/uv/getting-started/installation/](https://docs.astral.sh/uv/getting-started/installation/)

*(You may need to restart your terminal after installing `uv` to make sure it is recognized).*

### 2. Get Your API Keys

An API key is like a secret password that allows our program to communicate with the AI models. You can use DeepSeek, Gemini, or both.

#### DeepSeek API Key
1. Go to the DeepSeek platform to sign up or log in: [https://platform.deepseek.com/](https://platform.deepseek.com/)
2. **Top up your account:** You will need a small balance to use the AI. Go to the Top up/Billing section and add some funds ($2 should be more than enough to get started).
3. Navigate to the API Keys page: [https://platform.deepseek.com/api_keys](https://platform.deepseek.com/api_keys)
4. Click the button to "Create new API key".
5. Give it a descriptive name (like "Narrative Flow") and create it.
6. **Copy the key immediately.** It will look like a long string of random characters. Keep this window open or paste the key somewhere safe for a moment.

#### Gemini API Key
1. Go to Google AI Studio: [https://aistudio.google.com/](https://aistudio.google.com/)
2. Sign in with your Google account.
3. Click on "Get API key" in the left sidebar (or navigate to [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)).
4. Click "Create API key".
5. **Copy the key immediately.** Keep this window open or paste the key somewhere safe for a moment.

### 3. Set Up Your `.env` File

The program needs your API keys to function. We store them in a special hidden configuration file called `.env`.

1. Open the main folder of this project.
2. Create a new plain text file and name it exactly `.env` (make sure there is a dot at the beginning and no `.txt` at the end).
3. Open this new `.env` file using a simple text editor (like Notepad on Windows or TextEdit on Mac).
4. Type or paste the following lines into the file, replacing the placeholders with your actual keys (you only need to provide the ones you plan to use):
   ```text
   DEEPSEEK_API_KEY=your_deepseek_key_here
   GEMINI_API_KEY=your_gemini_key_here
   ```
5. Save the file and close it.

## Usage

To run the program, go back to your Terminal or Command Prompt. 

First, you must navigate to your project folder using the `cd` command. For example: `cd Documents/narrative-flow`.

### Run the Main Script

To run the main program that extracts data from a text transcript, type this command and press Enter (the `uv run` command will automatically set up Python for you the first time you run it!):
```bash
uv run scripts/run_extract_units.py ./transscripts/speech_1.txt ./outputs/output.csv
```

**Parameters:**
- `[first]`: path to input transcript
- `[second]`: output file (or output directory)

### Run the Tests

To make sure everything is working perfectly, you can run the built-in tests using this command:
```bash
uv run pytest -v -s
```