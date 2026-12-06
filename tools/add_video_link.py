"""
Run this after you have your video link:
  python tools/add_video_link.py "https://loom.com/share/YOUR-LINK-HERE"
"""
import sys, pathlib, subprocess

if len(sys.argv) < 2:
    print("Usage: python tools/add_video_link.py \"https://your-video-link-here\"")
    sys.exit(1)

link = sys.argv[1].strip().strip('"').strip("'")
if not link.startswith("http"):
    print("ERROR: link must start with http")
    sys.exit(1)

readme = pathlib.Path("README.md")
text = readme.read_text(encoding="utf-8")

if "INSERT YOUR" not in text:
    print("Video link already added:", link)
    sys.exit(0)

updated = text.replace(
    "> 📹 **[INSERT YOUR GOOGLE DRIVE / LOOM LINK HERE]**",
    f"> 📹 **[Walkthrough Video]({link})**"
)
readme.write_text(updated, encoding="utf-8")
print(f"README updated with link: {link}")

# Commit
result = subprocess.run(
    ["git", "-c", "user.email=qa@example.com", "-c", "user.name=QA",
     "commit", "-am", "Add walkthrough video link"],
    capture_output=True, text=True
)
print(result.stdout.strip())
if result.returncode != 0:
    print(result.stderr.strip())
else:
    print("Committed. Now run: git push")
