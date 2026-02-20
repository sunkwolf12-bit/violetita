import subprocess
import time
import re

def send_message(text):
    cmd = [
        "/root/.nvm/versions/node/v22.22.0/bin/openclaw",
        "message", "send",
        "--channel", "telegram",
        "--target", "1148328817",
        "--message", text
    ]
    subprocess.run(cmd)

with open("/root/.openclaw/workspace/memory/20_historias_raras.md", "r") as f:
    content = f.read()

# Extract stories using regex
stories = re.findall(r"\d+\.\s+\*\*.*?\*\*.*?(?=\n\d+\.\s+\*\*|\n#|$)", content, re.DOTALL)

# Send stories 2 to 20 (index 1 to 19)
for i in range(1, len(stories)):
    story_text = stories[i].strip()
    # Ensure short enough for TTS
    if len(story_text) > 550:
        story_text = story_text[:547] + "..."
    
    send_message(story_text)
    time.sleep(20)
